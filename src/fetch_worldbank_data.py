"""Download comparable World Bank tourism indicators for Central America.

Run from the project root:
    python src/fetch_worldbank_data.py
"""

from __future__ import annotations

import json
import urllib.parse
import urllib.request
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"

COUNTRIES = {
    "GTM": "Guatemala",
    "CRI": "Costa Rica",
    "SLV": "El Salvador",
    "HND": "Honduras",
    "NIC": "Nicaragua",
    "BLZ": "Belize",
    "PAN": "Panama",
}

INDICATORS = {
    "ST.INT.ARVL": "International tourism, number of arrivals",
    "ST.INT.RCPT.CD": "International tourism, receipts (current US$)",
    "ST.INT.RCPT.XP.ZS": "International tourism, receipts (% of total exports)",
}


def fetch_indicator(indicator_code: str) -> list[dict]:
    countries = ";".join(COUNTRIES)
    query = urllib.parse.urlencode({"format": "json", "per_page": 20000})
    url = (
        f"https://api.worldbank.org/v2/country/{countries}"
        f"/indicator/{indicator_code}?{query}"
    )
    with urllib.request.urlopen(url, timeout=30) as response:
        payload = json.loads(response.read().decode("utf-8"))

    if not isinstance(payload, list) or len(payload) < 2:
        raise RuntimeError(f"Unexpected World Bank response for {indicator_code}")

    metadata, rows = payload[0], payload[1]
    last_updated = metadata.get("lastupdated")
    clean_rows = []
    for row in rows:
        clean_rows.append(
            {
                "country": row["country"]["value"],
                "country_iso3": row["countryiso3code"],
                "year": int(row["date"]),
                "indicator_code": row["indicator"]["id"],
                "indicator_name": row["indicator"]["value"],
                "value": row["value"],
                "source": "World Bank World Development Indicators",
                "last_updated": last_updated,
            }
        )
    return clean_rows


def main() -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    records: list[dict] = []
    for indicator_code in INDICATORS:
        records.extend(fetch_indicator(indicator_code))

    df = pd.DataFrame(records)
    df = df.sort_values(["indicator_code", "country", "year"])
    out = RAW_DIR / "world_bank_tourism_indicators.csv"
    df.to_csv(out, index=False)
    print(f"Saved {len(df):,} rows to {out}")


if __name__ == "__main__":
    main()
