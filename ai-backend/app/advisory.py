import json
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent

ADVISORY_FILE = (
    BASE_DIR
    / "data"
    / "crop_advisory"
    / "crop_calendar.json"
)


def load_advisory_data():

    if not ADVISORY_FILE.exists():
        raise FileNotFoundError(
            f"Advisory database not found: {ADVISORY_FILE}"
        )

    with open(ADVISORY_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def get_crop_advisory(state, district, crop, season):

    data = load_advisory_data()

    for record in data.get("records", []):

        if (
            record["state"].strip().lower() == state.strip().lower()
            and record["district"].strip().lower() == district.strip().lower()
            and record["crop"].strip().lower() == crop.strip().lower()
            and record["season"].strip().lower() == season.strip().lower()
        ):

            return {
                "available": True,
                "advisory": record
            }

    return {
        "available": False,
        "message": (
            "No verified agricultural advisory record "
            "is currently available for this combination."
        )
    }