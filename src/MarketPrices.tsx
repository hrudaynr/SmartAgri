import { useEffect, useMemo, useState } from "react";
import "./MarketPrices.css";

// Backend API configuration
const API_BASE_URL = (
  import.meta.env.VITE_API_URL ||
  (import.meta.env.DEV
    ? "http://127.0.0.1:8000"
    : "https://smartagri-1-bzov.onrender.com")
).replace(/\/+$/, "");

const API_URL = `${API_BASE_URL}/api/market-prices`;
const OPTIONS_URL = `${API_BASE_URL}/api/market-options`;

const PAGE_SIZE = 10;

interface MarketRecord {
  state: string;
  district: string;
  market: string;
  commodity: string;
  variety: string;
  grade: string;
  arrival_date: string;
  min_price: number;
  max_price: number;
  modal_price: number;
}

interface MarketResponse {
  success: boolean;
  total: number;
  count: number;
  offset: number;
  limit: number;
  records: MarketRecord[];
  message?: string;
}

interface MarketOptions {
  success: boolean;
  source?: string;
  states: string[];
  districts: string[];
  markets: string[];
  commodities: string[];
  message?: string;
}

interface Filters {
  state: string;
  district: string;
  market: string;
  commodity: string;
}

const EMPTY_FILTERS: Filters = {
  state: "",
  district: "",
  market: "",
  commodity: "",
};

const icons: Record<string, string> = {
  tomato: "🍅",
  rice: "🌾",
  paddy: "🌾",
  wheat: "🌿",
  maize: "🌽",
  potato: "🥔",
  onion: "🧅",
  banana: "🍌",
  mango: "🥭",
  cabbage: "🥬",
  brinjal: "🍆",
  default: "🌱",
};

function cropIcon(crop: string) {
  const normalized = (crop || "").toLowerCase();
  const key = Object.keys(icons).find(
    (item) => item !== "default" && normalized.includes(item)
  );
  return key ? icons[key] : icons.default;
}

function money(value: number | string | null | undefined) {
  const numericValue = Number(value ?? 0);
  return (Number.isFinite(numericValue) ? numericValue : 0).toLocaleString(
    "en-IN",
    { maximumFractionDigits: 2 }
  );
}

function cleanOptions(values: unknown): string[] {
  if (!Array.isArray(values)) return [];

  return Array.from(
    new Set(
      values
        .filter((value): value is string => typeof value === "string")
        .map((value) => value.trim())
        .filter(Boolean)
    )
  ).sort((a, b) => a.localeCompare(b));
}

function sameOption(a: string, b: string) {
  return a.trim().toLocaleLowerCase() === b.trim().toLocaleLowerCase();
}

async function requestOptions(
  selectedState: string,
  selectedDistrict: string,
  selectedMarket: string,
  signal: AbortSignal
): Promise<MarketOptions> {
  const params = new URLSearchParams();

  if (selectedState.trim()) params.set("state", selectedState.trim());
  if (selectedDistrict.trim()) {
    params.set("district", selectedDistrict.trim());
  }
  if (selectedMarket.trim()) params.set("market", selectedMarket.trim());

  const query = params.toString();
  const response = await fetch(
    query ? `${OPTIONS_URL}?${query}` : OPTIONS_URL,
    {
      method: "GET",
      headers: { Accept: "application/json" },
      cache: "no-store",
      signal,
    }
  );

  const body = await response.json().catch(() => null);

  if (!response.ok) {
    throw new Error(
      body?.detail ||
        body?.message ||
        `Market options request failed (${response.status}).`
    );
  }

  if (!body || body.success !== true) {
    throw new Error(
      body?.message || "The market options service returned no options."
    );
  }

  return {
    success: true,
    source: body.source,
    states: cleanOptions(body.states),
    districts: cleanOptions(body.districts),
    markets: cleanOptions(body.markets),
    commodities: cleanOptions(body.commodities),
  };
}

export default function MarketPrices() {
  const [records, setRecords] = useState<MarketRecord[]>([]);
  const [total, setTotal] = useState(0);

  // Draft selections shown in the dropdowns.
  const [state, setState] = useState("");
  const [district, setDistrict] = useState("");
  const [market, setMarket] = useState("");
  const [commodity, setCommodity] = useState("");

  // Options for the cascading dropdowns.
  const [states, setStates] = useState<string[]>([]);
  const [districts, setDistricts] = useState<string[]>([]);
  const [markets, setMarkets] = useState<string[]>([]);
  const [commodities, setCommodities] = useState<string[]>([]);
  const [optionsLoading, setOptionsLoading] = useState(false);
  const [optionsError, setOptionsError] = useState("");
  const [optionsSource, setOptionsSource] = useState("");

  // Filters currently applied to the price table.
  const [filters, setFilters] = useState<Filters>(EMPTY_FILTERS);
  const [offset, setOffset] = useState(0);
  const [refreshKey, setRefreshKey] = useState(0);

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [selected, setSelected] = useState<MarketRecord | null>(null);
  const [quantity, setQuantity] = useState("100");

  // -------------------------------------------------------
  // LOAD OPTIONS FOR THE CURRENT CASCADE LEVEL
  // The backend must return:
  // - all states when no state is selected
  // - districts belonging to the selected state
  // - markets belonging to the selected state + district
  // - commodities belonging to the selected state + district + market
  // -------------------------------------------------------

  useEffect(() => {
    const controller = new AbortController();

    const loadOptions = async () => {
      setOptionsLoading(true);
      setOptionsError("");

      try {
        const data = await requestOptions(
          state,
          district,
          market,
          controller.signal
        );

        if (controller.signal.aborted) return;

        setStates(data.states);
        setDistricts(data.districts);
        setMarkets(data.markets);
        setCommodities(data.commodities);
        setOptionsSource(data.source || "");

        // Keep a selected value only if the backend says it belongs
        // to the currently selected parent.
        if (
          district &&
          !data.districts.some((item) => sameOption(item, district))
        ) {
          setDistrict("");
          setMarket("");
          setCommodity("");
        } else if (
          market &&
          !data.markets.some((item) => sameOption(item, market))
        ) {
          setMarket("");
          setCommodity("");
        } else if (
          commodity &&
          !data.commodities.some((item) => sameOption(item, commodity))
        ) {
          setCommodity("");
        }
      } catch (err) {
        if (err instanceof Error && err.name === "AbortError") return;

        setOptionsError(
          err instanceof Error
            ? err.message
            : "Could not load market dropdown options."
        );

        // Do not leave stale child options visible after a failed request.
        if (state) {
          setDistricts([]);
          setMarkets([]);
          setCommodities([]);
        } else {
          setStates([]);
          setDistricts([]);
          setMarkets([]);
          setCommodities([]);
        }
      } finally {
        if (!controller.signal.aborted) {
          setOptionsLoading(false);
        }
      }
    };

    void loadOptions();

    return () => controller.abort();
  }, [state, district, market, commodity]);

  // -------------------------------------------------------
  // MARKET PRICE FETCHING
  // Only applied filters are sent to the price endpoint.
  // -------------------------------------------------------

  useEffect(() => {
    const controller = new AbortController();

    async function loadPrices() {
      setLoading(true);
      setError("");

      const params = new URLSearchParams();

      Object.entries(filters).forEach(([key, value]) => {
        const cleaned = value.trim();
        if (cleaned) params.set(key, cleaned);
      });

      params.set("offset", String(offset));
      params.set("limit", String(PAGE_SIZE));

      try {
        const response = await fetch(`${API_URL}?${params.toString()}`, {
          method: "GET",
          headers: { Accept: "application/json" },
          cache: "no-store",
          signal: controller.signal,
        });

        const body = await response.json().catch(() => null);

        if (!response.ok) {
          throw new Error(
            body?.detail ||
              body?.message ||
              `Market API error: ${response.status}`
          );
        }

        if (!body || body.success !== true || !Array.isArray(body.records)) {
          throw new Error(
            body?.message || "Unexpected response from the market prices API."
          );
        }

        const data = body as MarketResponse;

        if (controller.signal.aborted) return;

        setRecords(data.records);
        setTotal(Number(data.total) || 0);
        setSelected((current) => {
          if (!data.records.length) return null;
          // Keep the user's selected record if it is still on this page.
          if (
            current &&
            data.records.some(
              (item) =>
                item.state === current.state &&
                item.district === current.district &&
                item.market === current.market &&
                item.commodity === current.commodity &&
                item.arrival_date === current.arrival_date
            )
          ) {
            return current;
          }
          return data.records[0];
        });
      } catch (err) {
        if (err instanceof Error && err.name === "AbortError") return;

        setRecords([]);
        setTotal(0);
        setSelected(null);
        setError(
          err instanceof Error ? err.message : "Could not load market prices."
        );
      } finally {
        if (!controller.signal.aborted) {
          setLoading(false);
        }
      }
    }

    void loadPrices();

    return () => controller.abort();
  }, [filters, offset, refreshKey]);

  // -------------------------------------------------------
  // DROPDOWN CHANGE HANDLERS
  // -------------------------------------------------------

  const handleStateChange = (value: string) => {
    setState(value);
    setDistrict("");
    setMarket("");
    setCommodity("");

    setDistricts([]);
    setMarkets([]);
    setCommodities([]);
    setOptionsError("");
  };

  const handleDistrictChange = (value: string) => {
    setDistrict(value);
    setMarket("");
    setCommodity("");

    setMarkets([]);
    setCommodities([]);
    setOptionsError("");
  };

  const handleMarketChange = (value: string) => {
    setMarket(value);
    setCommodity("");
    setCommodities([]);
    setOptionsError("");
  };

  const applyFilters = () => {
    const nextFilters: Filters = {
      state: state.trim(),
      district: district.trim(),
      market: market.trim(),
      commodity: commodity.trim(),
    };

    setRecords([]);
    setTotal(0);
    setSelected(null);
    setError("");
    setOffset(0);
    setFilters(nextFilters);
    setRefreshKey((current) => current + 1);
  };

  const clearFilters = () => {
    setState("");
    setDistrict("");
    setMarket("");
    setCommodity("");

    setDistricts([]);
    setMarkets([]);
    setCommodities([]);

    setRecords([]);
    setTotal(0);
    setSelected(null);
    setError("");
    setOptionsError("");
    setOffset(0);
    setFilters(EMPTY_FILTERS);
    setRefreshKey((current) => current + 1);
  };

  const revenue = useMemo(() => {
    if (!selected) return 0;

    const qty = Math.max(0, Number(quantity) || 0);
    const modalPrice = Number(selected.modal_price) || 0;

    return modalPrice * qty;
  }, [selected, quantity]);

  const page = Math.floor(offset / PAGE_SIZE) + 1;
  const pages = Math.max(1, Math.ceil(total / PAGE_SIZE));

  const hasDraftChanges =
    state !== filters.state ||
    district !== filters.district ||
    market !== filters.market ||
    commodity !== filters.commodity;

  return (
    <section className="market-dashboard" id="market">
      <div className="market-heading">
        <div>
          <h2>📈 AI Market Intelligence</h2>
          <p>Explore mandi prices and plan your selling strategy.</p>
        </div>
        <span className="market-badge">🟢 AGMARKNET data</span>
      </div>

      <div className="market-summary">
        <article className="market-summary-card">
          <span>🌾</span>
          <p>Matching records</p>
          <h2>{total.toLocaleString("en-IN")}</h2>
        </article>

        <article className="market-summary-card">
          <span>📊</span>
          <p>Records on this page</p>
          <h2>{records.length}</h2>
        </article>

        <article className="market-summary-card">
          <span>💰</span>
          <p>Price unit</p>
          <h2>₹ / Quintal</h2>
        </article>
      </div>

      <div className="market-table-card">
        <h3>🔍 Find Mandi Prices</h3>

        <div className="market-filters">
          <label>
            State
            <select
              value={state}
              onChange={(event) => handleStateChange(event.target.value)}
              disabled={optionsLoading && states.length === 0}
            >
              <option value="">All States</option>
              {states.map((item) => (
                <option key={item} value={item}>
                  {item}
                </option>
              ))}
            </select>
          </label>

          <label>
            District
            <select
              value={district}
              onChange={(event) => handleDistrictChange(event.target.value)}
              disabled={!state || optionsLoading || districts.length === 0}
            >
              <option value="">All Districts</option>
              {districts.map((item) => (
                <option key={item} value={item}>
                  {item}
                </option>
              ))}
            </select>
          </label>

          <label>
            Market / Mandi
            <select
              value={market}
              onChange={(event) => handleMarketChange(event.target.value)}
              disabled={!district || optionsLoading || markets.length === 0}
            >
              <option value="">All Markets</option>
              {markets.map((item) => (
                <option key={item} value={item}>
                  {item}
                </option>
              ))}
            </select>
          </label>

          <label>
            Commodity
            <select
              value={commodity}
              onChange={(event) => setCommodity(event.target.value)}
              disabled={!market || optionsLoading || commodities.length === 0}
            >
              <option value="">All Commodities</option>
              {commodities.map((item) => (
                <option key={item} value={item}>
                  {item}
                </option>
              ))}
            </select>
          </label>
        </div>

        {optionsLoading && (
          <p className="market-hint">Loading related dropdown options...</p>
        )}

        {optionsError && (
          <p className="market-error" role="alert">
            Unable to load dropdown options: {optionsError}
          </p>
        )}

        {optionsSource && (
          <p className="market-hint">
            Dropdown data: {optionsSource}
          </p>
        )}

        <div className="market-filter-actions">
          <button
            className="market-primary-button"
            onClick={applyFilters}
            disabled={loading || optionsLoading}
          >
            🔍 Search prices
          </button>

          <button onClick={clearFilters} disabled={loading}>
            Clear filters
          </button>

          <button
            onClick={() => setRefreshKey((current) => current + 1)}
            disabled={loading}
          >
            ↻ Refresh
          </button>
        </div>

        <p className="market-hint">
          Select State → District → Market → Commodity, then search to apply
          the filters to the price table.
        </p>

        {hasDraftChanges && (
          <p className="market-hint">
            Your dropdown selections have changed. Press “Search prices” to
            update the table.
          </p>
        )}
      </div>

      <div className="market-table-card">
        <div className="market-section-heading">
          <h3>🌱 Live Mandi Price Comparison</h3>
          {loading && <span className="market-loading">Loading…</span>}
        </div>

        {error && (
          <div className="market-error" role="alert">
            <strong>Unable to load prices</strong>
            <p>{error}</p>
            <button onClick={() => setRefreshKey((current) => current + 1)}>
              Try again
            </button>
          </div>
        )}

        {!loading && !error && records.length === 0 && (
          <p className="market-status">
            No records found for the applied filters. Clear filters or try
            another selection.
          </p>
        )}

        {records.length > 0 && (
          <>
            <div className="market-table-wrapper">
              <table className="market-table">
                <thead>
                  <tr>
                    <th>Commodity</th>
                    <th>State</th>
                    <th>District</th>
                    <th>Market</th>
                    <th>Min price</th>
                    <th>Max price</th>
                    <th>Modal price</th>
                    <th>Arrival date</th>
                    <th>Action</th>
                  </tr>
                </thead>

                <tbody>
                  {records.map((item, index) => (
                    <tr
                      key={`${item.state}-${item.district}-${item.market}-${item.commodity}-${item.arrival_date}-${index}`}
                    >
                      <td>
                        {cropIcon(item.commodity)} {item.commodity}
                      </td>
                      <td>{item.state}</td>
                      <td>{item.district}</td>
                      <td>{item.market}</td>
                      <td>₹{money(item.min_price)}</td>
                      <td>₹{money(item.max_price)}</td>
                      <td>
                        <strong>₹{money(item.modal_price)}</strong>
                      </td>
                      <td>{item.arrival_date}</td>
                      <td>
                        <button
                          className="market-select-button"
                          onClick={() => setSelected(item)}
                        >
                          Select
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>

            <p className="market-note">
              Source: AGMARKNET. Prices are shown in ₹ per quintal. Reporting
              dates depend on the source market.
            </p>

            <div className="market-pagination">
              <button
                onClick={() =>
                  setOffset((current) => Math.max(0, current - PAGE_SIZE))
                }
                disabled={offset === 0 || loading}
              >
                ← Previous
              </button>

              <span>
                Page {page} of {pages} · {total.toLocaleString("en-IN")} records
              </span>

              <button
                onClick={() => setOffset((current) => current + PAGE_SIZE)}
                disabled={offset + records.length >= total || loading}
              >
                Next →
              </button>
            </div>
          </>
        )}
      </div>

      <div className="revenue-calculator">
        <h3>💰 Crop Revenue Calculator</h3>
        <p>Estimate gross revenue using the selected mandi modal price.</p>

        {selected ? (
          <>
            <div className="market-selected-record">
              <strong>
                {cropIcon(selected.commodity)} {selected.commodity}
              </strong>

              <span>
                {selected.market}, {selected.district}, {selected.state}
              </span>

              <span>
                Modal price: ₹{money(selected.modal_price)} / quintal
              </span>
            </div>

            <div className="revenue-inputs">
              <label>
                Quantity (quintals)
                <input
                  type="number"
                  min="0"
                  step="0.1"
                  value={quantity}
                  onChange={(event) => setQuantity(event.target.value)}
                />
              </label>
            </div>

            <div className="revenue-result">
              <span>Estimated gross revenue</span>
              <h2>
                ₹
                {revenue.toLocaleString("en-IN", {
                  maximumFractionDigits: 2,
                })}
              </h2>
              <p>
                {Number(quantity) || 0} quintals × ₹
                {money(selected.modal_price)}
              </p>
            </div>

            <p className="market-note">
              Excludes transport, packaging, commission, taxes and other
              selling costs.
            </p>
          </>
        ) : (
          <p className="market-status">
            Load and select a mandi record to calculate revenue.
          </p>
        )}
      </div>
    </section>
  );
}
