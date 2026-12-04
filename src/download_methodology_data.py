"""Download the additional sources required by the proposal methods.

The main comparison remains M>=4.5.  This script downloads only the lower
M3.5<=M<4.5 slice needed to estimate catalog completeness, plus the small
population and boundary sources needed for population-normalized rates.
Every downloaded file is hashed and recorded in a separate manifest.
"""

from __future__ import annotations

import csv
import hashlib
import json
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


PROJECT_ROOT = Path(__file__).resolve().parents[1]
START_YEAR = 1990
END_YEAR = 2023
LOW_MAGNITUDE = 3.5
HIGH_MAGNITUDE_EXCLUSIVE = 4.5
USER_AGENT = "CISC7204-Team03-Earthquake-Project/1.1 (academic use)"

REGIONS = {
    "asia_pacific": {
        "minlatitude": -45.0,
        "maxlatitude": 55.0,
        "minlongitude": 60.0,
        "maxlongitude": 180.0,
    },
    "california_region": {
        "minlatitude": 32.0,
        "maxlatitude": 43.0,
        "minlongitude": -125.0,
        "maxlongitude": -113.0,
    },
}

WORLD_BANK_URL = (
    "https://api.worldbank.org/v2/country/all/indicator/SP.POP.TOTL"
    "?format=json&per_page=20000&date=1990%3A2023"
)
CALIFORNIA_POPULATION_URL = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=CAPOP"
NATURAL_EARTH_URL = (
    "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/"
    "ne_110m_admin_0_countries.geojson"
)


def request_bytes(url: str, attempts: int = 4, timeout: int = 120) -> bytes:
    last_error = None
    for attempt in range(attempts):
        try:
            request = Request(url, headers={"User-Agent": USER_AGENT})
            with urlopen(request, timeout=timeout) as response:
                return response.read()
        except (HTTPError, URLError, TimeoutError) as exc:
            last_error = exc
            if attempt + 1 < attempts:
                time.sleep(2**attempt)
    raise RuntimeError(f"Request failed after {attempts} attempts: {url}") from last_error


def write_atomic(path: Path, payload: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".part")
    temporary.write_bytes(payload)
    temporary.replace(path)


def csv_rows(payload: bytes) -> int:
    text = payload.decode("utf-8-sig")
    rows = list(csv.reader(line for line in text.splitlines() if line.strip()))
    if not rows or rows[0][0].strip().lower() != "time":
        raise ValueError("USGS response does not have the expected CSV header")
    return len(rows) - 1


def usgs_urls(year: int, region: dict) -> tuple[str, str]:
    common = {
        "starttime": f"{year}-01-01T00:00:00.000",
        "endtime": f"{year}-12-31T23:59:59.999",
        "minlatitude": region["minlatitude"],
        "maxlatitude": region["maxlatitude"],
        "minlongitude": region["minlongitude"],
        "maxlongitude": region["maxlongitude"],
        "minmagnitude": LOW_MAGNITUDE,
        "maxmagnitude": HIGH_MAGNITUDE_EXCLUSIVE - 1e-6,
        "eventtype": "earthquake",
    }
    count_url = "https://earthquake.usgs.gov/fdsnws/event/1/count?" + urlencode(
        common | {"format": "text"}
    )
    query_url = "https://earthquake.usgs.gov/fdsnws/event/1/query?" + urlencode(
        common | {"format": "csv", "orderby": "time-asc", "limit": 20000}
    )
    return count_url, query_url


def source_record(source: str, path: Path, url: str, payload: bytes, **extra) -> dict:
    return {
        "source": source,
        "relative_path": path.relative_to(PROJECT_ROOT).as_posix(),
        "url": url,
        "bytes": len(payload),
        "sha256": hashlib.sha256(payload).hexdigest(),
        "accessed_at_utc": datetime.now(timezone.utc).isoformat(),
        **extra,
    }


def download_completeness_slices(records: list[dict]) -> None:
    base = PROJECT_ROOT / "data" / "raw" / "usgs_comcat_completeness"
    for region_name, region in REGIONS.items():
        for year in range(START_YEAR, END_YEAR + 1):
            count_url, query_url = usgs_urls(year, region)
            expected = int(request_bytes(count_url).decode("ascii").strip())
            payload = request_bytes(query_url)
            rows = csv_rows(payload)
            if rows != expected:
                raise ValueError(
                    f"USGS completeness slice {region_name} {year}: "
                    f"expected {expected}, downloaded {rows}"
                )
            path = base / region_name / f"{year}.csv"
            write_atomic(path, payload)
            records.append(
                source_record(
                    "USGS ComCat completeness slice",
                    path,
                    query_url,
                    payload,
                    region=region_name,
                    year=year,
                    minimum_magnitude=LOW_MAGNITUDE,
                    maximum_magnitude_exclusive=HIGH_MAGNITUDE_EXCLUSIVE,
                    expected_rows=expected,
                    downloaded_rows=rows,
                )
            )
            print(f"USGS completeness {region_name} {year}: {rows:,} rows")


def download_population_sources(records: list[dict]) -> None:
    population_dir = PROJECT_ROOT / "data" / "raw" / "population"
    boundary_dir = PROJECT_ROOT / "data" / "raw" / "boundaries"

    wb_payload = request_bytes(WORLD_BANK_URL)
    wb_data = json.loads(wb_payload)
    if not isinstance(wb_data, list) or len(wb_data) != 2:
        raise ValueError("Unexpected World Bank API response")
    wb_path = population_dir / "world_bank_population_total_1990_2023.json"
    write_atomic(wb_path, wb_payload)
    records.append(source_record("World Bank WDI SP.POP.TOTL", wb_path, WORLD_BANK_URL, wb_payload))

    csv_path = population_dir / "world_bank_population_total_1990_2023.csv"
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    rows = []
    for item in wb_data[1]:
        iso3 = item.get("countryiso3code")
        value = item.get("value")
        year = item.get("date")
        if iso3 and len(iso3) == 3 and year and value is not None:
            rows.append(
                {
                    "iso3": iso3,
                    "country": item["country"]["value"],
                    "year": int(year),
                    "population": int(value),
                }
            )
    with csv_path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=["iso3", "country", "year", "population"])
        writer.writeheader()
        writer.writerows(sorted(rows, key=lambda row: (row["iso3"], row["year"])))
    csv_payload = csv_path.read_bytes()
    records.append(
        source_record(
            "World Bank WDI SP.POP.TOTL (normalized CSV)",
            csv_path,
            WORLD_BANK_URL,
            csv_payload,
            downloaded_rows=len(rows),
        )
    )

    ca_payload = request_bytes(CALIFORNIA_POPULATION_URL)
    ca_path = population_dir / "california_population_fred_CAPOP.csv"
    write_atomic(ca_path, ca_payload)
    records.append(
        source_record(
            "FRED CAPOP (source: U.S. Census Bureau)",
            ca_path,
            CALIFORNIA_POPULATION_URL,
            ca_payload,
        )
    )

    ne_payload = request_bytes(NATURAL_EARTH_URL)
    ne_data = json.loads(ne_payload)
    if ne_data.get("type") != "FeatureCollection" or not ne_data.get("features"):
        raise ValueError("Unexpected Natural Earth GeoJSON response")
    ne_path = boundary_dir / "ne_110m_admin_0_countries.geojson"
    write_atomic(ne_path, ne_payload)
    records.append(
        source_record(
            "Natural Earth 1:110m admin-0 countries",
            ne_path,
            NATURAL_EARTH_URL,
            ne_payload,
            feature_count=len(ne_data["features"]),
        )
    )


def write_manifest(records: list[dict]) -> None:
    manifest_dir = PROJECT_ROOT / "data" / "manifests"
    manifest_dir.mkdir(parents=True, exist_ok=True)
    json_path = manifest_dir / "methodology_source_manifest.json"
    csv_path = manifest_dir / "methodology_source_manifest.csv"
    json_path.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
    fields = sorted({key for record in records for key in record})
    with csv_path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(records)
    print(f"Manifest: {csv_path}")


def main() -> None:
    records: list[dict] = []
    download_completeness_slices(records)
    download_population_sources(records)
    write_manifest(records)
    print(f"Completed {len(records)} source records.")


if __name__ == "__main__":
    main()
