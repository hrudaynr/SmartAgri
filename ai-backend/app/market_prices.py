import json
import os
import threading
import time
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from dotenv import load_dotenv


# =========================================================
# ENVIRONMENT CONFIGURATION
# =========================================================

BASE_DIR = Path(__file__).resolve().parents[1]
ENV_PATH = BASE_DIR / ".env"
load_dotenv(ENV_PATH)

API_KEY = os.getenv("DATA_GOV_IN_API_KEY", "").strip()

API_URL = (
    "https://api.data.gov.in/resource/"
    "9ef84268-d588-465a-a308-a864a43d0070"
)


# =========================================================
# CACHE CONFIGURATION
# =========================================================

CACHE_DIR = BASE_DIR / "data"
CACHE_FILE = CACHE_DIR / "market_options_cache.json"

# Cache each filter combination for six hours.
CACHE_DURATION = 6 * 60 * 60

# Keep each API request modest. This is a page size, not the
# total number of records available from AGMARKNET.
API_LIMIT = 100

_cache_lock = threading.RLock()


# =========================================================
# COMMON HELPERS
# =========================================================

def _clean(value):
    """Trim values and convert empty strings to None."""
    if value is None:
        return None
    value = str(value).strip()
    return value or None


def _normalise_record(record):
    """Trim whitespace from string fields in an API record."""
    if not isinstance(record, dict):
        return {}

    return {
        key: value.strip() if isinstance(value, str) else value
        for key, value in record.items()
    }


def _matches(value, selected):
    """Case-insensitive local comparison after trimming whitespace."""
    if not selected:
        return True
    return (_clean(value) or "").casefold() == selected.casefold()


def _empty_options(message, source="AGMARKNET"):
    return {
        "success": False,
        "source": source,
        "message": message,
        "record_count": 0,
        "cache_age_seconds": None,
        "selected_filters": {
            "state": None,
            "district": None,
            "market": None,
        },
        "states": [],
        "districts": [],
        "markets": [],
        "commodities": [],
    }


# =========================================================
# AGMARKNET API REQUEST
# =========================================================

def _make_api_request(params):
    """Make one request to the data.gov.in AGMARKNET resource."""
    if not API_KEY:
        raise RuntimeError(
            "DATA_GOV_IN_API_KEY is missing from ai-backend/.env."
        )

    request_params = {
        **params,
        "api-key": API_KEY,
        "format": "json",
    }

    url = f"{API_URL}?{urlencode(request_params)}"
    request = Request(
        url,
        headers={"User-Agent": "SmartAgricultureAI/1.0"},
    )

    try:
        with urlopen(request, timeout=30) as response:
            payload = response.read().decode("utf-8")
    except HTTPError as error:
        if error.code == 429:
            raise RuntimeError(
                "AGMARKNET rate limit reached (HTTP 429). "
                "Wait before retrying. Previously cached results "
                "will continue to be used."
            ) from error
        raise RuntimeError(
            f"AGMARKNET returned HTTP {error.code}."
        ) from error
    except URLError as error:
        raise RuntimeError(
            f"Could not connect to AGMARKNET: {error.reason}"
        ) from error
    except TimeoutError as error:
        raise RuntimeError("AGMARKNET request timed out.") from error

    try:
        data = json.loads(payload)
    except json.JSONDecodeError as error:
        raise RuntimeError(
            "AGMARKNET returned invalid JSON."
        ) from error

    if not isinstance(data, dict):
        raise RuntimeError("Unexpected AGMARKNET response format.")

    return data


# =========================================================
# MARKET PRICE FETCHING
# =========================================================

def fetch_market_prices(
    state=None,
    district=None,
    market=None,
    commodity=None,
    offset=0,
    limit=10,
):
    """
    Return market prices from AGMARKNET with persistent-cache fallback.

    Fresh cached records are used first. Expired cache entries are refreshed
    from AGMARKNET. If AGMARKNET is unreachable, matching stale cached
    records are returned instead of failing immediately.

    Prices are generally expressed in INR per quintal.
    """

    try:
        offset = int(offset)
        limit = int(limit)
    except (TypeError, ValueError):
        return {
            "success": False,
            "message": "Offset and limit must be integers.",
            "records": [],
        }

    if offset < 0:
        return {
            "success": False,
            "message": "Offset cannot be negative.",
            "records": [],
        }

    if not 1 <= limit <= 100:
        return {
            "success": False,
            "message": "Limit must be between 1 and 100.",
            "records": [],
        }

    filters = {
        "state": _clean(state),
        "district": _clean(district),
        "market": _clean(market),
        "commodity": _clean(commodity),
    }

    try:
        # This helper checks the persistent cache first, refreshes expired
        # entries, and falls back to stale records if the API is unavailable.
        result = _get_market_records(
            state=filters["state"],
            district=filters["district"],
            market=filters["market"],
        )

        records = result["records"]

        # Commodity is filtered locally because the cache key is based on
        # state, district and market.
        if filters["commodity"]:
            records = [
                record
                for record in records
                if _matches(
                    record.get("commodity"),
                    filters["commodity"],
                )
            ]

        total = len(records)
        page_records = records[offset:offset + limit]

        source = result["source"]
        is_stale = source == "stale_local_cache"

        return {
            "success": True,
            "source": source,
            "cache_age_seconds": result["cache_age_seconds"],
            "message": (
                "AGMARKNET is temporarily unavailable. "
                "Showing previously cached market prices."
                if is_stale
                else "Market prices loaded successfully."
            ),
            "total": total,
            "count": len(page_records),
            "offset": offset,
            "limit": limit,
            "filters": filters,
            "records": page_records,
        }

    except Exception as error:
        return {
            "success": False,
            "message": str(error),
            "source": "AGMARKNET",
            "total": 0,
            "count": 0,
            "offset": offset,
            "limit": limit,
            "filters": filters,
            "records": [],
        }
# =========================================================
# PERSISTENT CACHE STORAGE
# =========================================================

def _read_cache_file():
    """
    Read the cache JSON.

    New format:
    {
        "queries": {
            "all": {"timestamp": ..., "records": [...]},
            "Karnataka||": {"timestamp": ..., "records": [...]}
        },
        "legacy_states": [...]
    }

    Old option-only caches are tolerated for their state names,
    but their independent lists are never used for cascading.
    """
    if not CACHE_FILE.exists():
        return {"queries": {}, "legacy_states": []}

    try:
        with CACHE_FILE.open("r", encoding="utf-8") as file:
            raw = json.load(file)
    except (OSError, json.JSONDecodeError):
        return {"queries": {}, "legacy_states": []}

    if not isinstance(raw, dict):
        return {"queries": {}, "legacy_states": []}

    # Previous cache format containing only separate lists.
    legacy_options = raw.get("options")
    legacy_states = []
    if isinstance(legacy_options, dict):
        legacy_states = [
            value.strip()
            for value in legacy_options.get("states", [])
            if isinstance(value, str) and value.strip()
        ]

    queries = raw.get("queries")
    if isinstance(queries, dict):
        return {
            "queries": queries,
            "legacy_states": legacy_states,
        }

    # Previous record-cache format with a single records array.
    old_records = raw.get("records")
    if isinstance(old_records, list) and old_records:
        return {
            "queries": {
                "all": {
                    "timestamp": raw.get("timestamp", 0),
                    "records": [
                        _normalise_record(item)
                        for item in old_records
                        if isinstance(item, dict)
                    ],
                }
            },
            "legacy_states": legacy_states,
        }

    return {"queries": {}, "legacy_states": legacy_states}


def _write_cache_file(cache_data):
    """Write the cache atomically so interrupted writes do not corrupt it."""
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    temporary_file = CACHE_FILE.with_suffix(".tmp")

    with temporary_file.open("w", encoding="utf-8") as file:
        json.dump(
            cache_data,
            file,
            ensure_ascii=False,
            indent=2,
        )

    temporary_file.replace(CACHE_FILE)


def _cache_key(state=None, district=None, market=None):
    """Build a stable key for one filter combination."""
    return "|".join(
        [
            (_clean(state) or "").casefold(),
            (_clean(district) or "").casefold(),
            (_clean(market) or "").casefold(),
        ]
    )


def _get_cached_query(state=None, district=None, market=None):
    """Return cached records and age for an exact filter combination."""
    with _cache_lock:
        cache_data = _read_cache_file()
        key = _cache_key(state, district, market)
        entry = cache_data["queries"].get(key)

        if not isinstance(entry, dict):
            return None

        records = entry.get("records")
        if not isinstance(records, list):
            return None

        try:
            timestamp = float(entry.get("timestamp", 0))
        except (TypeError, ValueError):
            timestamp = 0

        age = max(0, int(time.time() - timestamp))
        return {
            "records": [
                _normalise_record(item)
                for item in records
                if isinstance(item, dict)
            ],
            "timestamp": timestamp,
            "age": age,
            "fresh": 0 <= time.time() - timestamp < CACHE_DURATION,
            "source": "local_cache",
        }


def _save_cached_query(records, state=None, district=None, market=None):
    """Save records for one filter combination."""
    with _cache_lock:
        cache_data = _read_cache_file()
        key = _cache_key(state, district, market)

        cache_data["queries"][key] = {
            "timestamp": time.time(),
            "records": records,
        }

        _write_cache_file(cache_data)


# =========================================================
# FETCH RECORDS FOR A FILTER COMBINATION
# =========================================================

def _fetch_records_from_api(state=None, district=None, market=None):
    """
    Fetch one page of records using the selected filters.

    This deliberately makes one request per unique filter combination.
    Results are cached, so selecting the same values again does not
    repeatedly call the API during the cache lifetime.
    """
    params = {
        "offset": 0,
        "limit": API_LIMIT,
    }

    filters = {
        "state": _clean(state),
        "district": _clean(district),
        "market": _clean(market),
    }

    for field, value in filters.items():
        if value:
            params[f"filters[{field}]"] = value

    data = _make_api_request(params)
    records = data.get("records", [])

    if not isinstance(records, list):
        raise RuntimeError("AGMARKNET returned an invalid records list.")

    cleaned = [
        _normalise_record(record)
        for record in records
        if isinstance(record, dict)
    ]

    # Do not silently cache unrelated records if the provider ignores
    # or interprets a filter differently than expected.
    if filters["state"]:
        cleaned = [
            record for record in cleaned
            if _matches(record.get("state"), filters["state"])
        ]

    if filters["district"]:
        cleaned = [
            record for record in cleaned
            if _matches(record.get("district"), filters["district"])
        ]

    if filters["market"]:
        cleaned = [
            record for record in cleaned
            if _matches(record.get("market"), filters["market"])
        ]

    return cleaned


def _get_market_records(state=None, district=None, market=None):
    """
    Get records for a filter combination.

    Fresh cache is used first. If the cache is expired, attempt one API
    refresh. If refresh fails, use stale matching records if available.
    """
    cached = _get_cached_query(state, district, market)

    if cached and cached["fresh"]:
        return {
            "records": cached["records"],
            "source": "local_cache",
            "cache_age_seconds": cached["age"],
        }

    try:
        records = _fetch_records_from_api(state, district, market)
        _save_cached_query(records, state, district, market)

        return {
            "records": records,
            "source": "AGMARKNET",
            "cache_age_seconds": 0,
        }

    except Exception:
        if cached:
            return {
                "records": cached["records"],
                "source": "stale_local_cache",
                "cache_age_seconds": cached["age"],
            }
        raise


# =========================================================
# CASCADING MARKET FILTER OPTIONS
# =========================================================

def fetch_market_filter_options(
    state=None,
    district=None,
    market=None,
):
    """
    Return dependent dropdown options.

    No state:
        Return the state names known from the general cached/API page.

    State selected:
        Fetch/cache records for that state and return its districts.

    State + district selected:
        Fetch/cache records for that district and return its markets.

    State + district + market selected:
        Fetch/cache records for that market and return its commodities.
    """
    state = _clean(state)
    district = _clean(district)
    market = _clean(market)

    # A district without a state, or a market without a district,
    # is not a valid cascade selection.
    if district and not state:
        return _empty_options("Select a state before selecting a district.")

    if market and not district:
        return _empty_options("Select a district before selecting a market.")

    try:
        # Load the general page to populate the state dropdown.
        # If a state has already been selected, fetch a state-filtered
        # page instead of assuming it exists in the first 100 records.
        base_result = _get_market_records()

        all_states = {
            _clean(record.get("state"))
            for record in base_result["records"]
            if _clean(record.get("state"))
        }

        # Preserve state names from the older options-only cache.
        with _cache_lock:
            cache_data = _read_cache_file()
            all_states.update(
                value for value in cache_data.get("legacy_states", [])
                if value
            )

        if state:
            all_states.add(state)

        if state:
            result = _get_market_records(state=state)
        else:
            result = base_result

        state_records = result["records"]

        # Apply local matching as a safeguard against provider filter
        # inconsistencies and whitespace/case differences.
        if state:
            state_records = [
                record for record in state_records
                if _matches(record.get("state"), state)
            ]

        districts = sorted(
            {
                _clean(record.get("district"))
                for record in state_records
                if _clean(record.get("district"))
            },
            key=str.casefold,
        )

        if district:
            district_records = [
                record for record in state_records
                if _matches(record.get("district"), district)
            ]
        else:
            district_records = state_records

        markets = sorted(
            {
                _clean(record.get("market"))
                for record in district_records
                if _clean(record.get("market"))
            },
            key=str.casefold,
        )

        if market:
            market_records = [
                record for record in district_records
                if _matches(record.get("market"), market)
            ]
        else:
            market_records = district_records

        commodities = sorted(
            {
                _clean(record.get("commodity"))
                for record in market_records
                if _clean(record.get("commodity"))
            },
            key=str.casefold,
        )

        # When a parent selection is active, return only options for
        # that level and its descendants. The frontend uses these arrays.
        return {
            "success": True,
            "source": result["source"],
            "record_count": len(result["records"]),
            "cache_age_seconds": result["cache_age_seconds"],
            "selected_filters": {
                "state": state,
                "district": district,
                "market": market,
            },
            "states": sorted(all_states, key=str.casefold),
            "districts": districts,
            "markets": markets,
            "commodities": commodities,
        }

    except Exception as error:
        return {
            "success": False,
            "source": "AGMARKNET",
            "message": str(error),
            "record_count": 0,
            "cache_age_seconds": None,
            "selected_filters": {
                "state": state,
                "district": district,
                "market": market,
            },
            "states": [state] if state else [],
            "districts": [],
            "markets": [],
            "commodities": [],
        }
