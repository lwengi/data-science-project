"""Download the earthquake-catalog extracts used by the Team 3 project.

Raw responses are cached by source, region and year. The downloader never
overwrites a valid cached file unless --refresh is supplied. Every response is
recorded in a query manifest with its URL, row count, byte size and SHA-256.
"""

from __future__ import annotations

import argparse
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
MIN_MAGNITUDE = 4.5
USER_AGENT = "CISC7204-Team03-Earthquake-Project/1.0 (academic use)"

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


def request_bytes(url: str, attempts: int = 4, timeout: int = 90) -> bytes:
    last_error = None
    for attempt in range(attempts):
        try:
            request = Request(url, headers={"User-Agent": USER_AGENT})
            with urlopen(request, timeout=timeout) as response:
                return response.read()
        except (HTTPError, URLError, TimeoutError) as exc:
            last_error = exc
            if isinstance(exc, HTTPError) and exc.code == 204:
                return b""
            if attempt + 1 < attempts:
                time.sleep(2 ** attempt)
    raise RuntimeError(f"Request failed after {attempts} attempts: {url}") from last_error


def count_data_rows(payload: bytes, delimiter: str) -> int:
    if not payload:
        return 0
    text = payload.decode("utf-8-sig", errors="strict")
    lines = [line for line in text.splitlines() if line.strip() and not line.startswith("#")]
    if not lines:
        return 0
    if delimiter == ",":
        reader = csv.reader(lines)
        rows = list(reader)
        if not rows or not rows[0] or rows[0][0].strip().lower() != "time":
            raise ValueError("USGS CSV response does not have the expected header")
        return len(rows) - 1
    if delimiter == "|":
        # FDSN text headers start with '#', so they were removed above.
        if any("<html" in line.lower() for line in lines[:2]):
            raise ValueError("Catalog service returned HTML instead of event text")
        return len(lines)
    raise ValueError(f"Unsupported delimiter: {delimiter}")


def write_atomic(path: Path, payload: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".part")
    temporary.write_bytes(payload)
    temporary.replace(path)


def usgs_urls(year: int, region: dict) -> tuple[str, str]:
    common = {
        "starttime": f"{year}-01-01T00:00:00.000",
        "endtime": f"{year}-12-31T23:59:59.999",
        "minlatitude": region["minlatitude"],
        "maxlatitude": region["maxlatitude"],
        "minlongitude": region["minlongitude"],
        "maxlongitude": region["maxlongitude"],
        "minmagnitude": MIN_MAGNITUDE,
        "eventtype": "earthquake",
    }
    count_url = "https://earthquake.usgs.gov/fdsnws/event/1/count?" + urlencode(common | {"format": "text"})
    query_url = "https://earthquake.usgs.gov/fdsnws/event/1/query?" + urlencode(
        common | {"format": "csv", "orderby": "time-asc", "limit": 20000}
    )
    return count_url, query_url


def cached_or_download(path: Path, url: str, delimiter: str, refresh: bool) -> tuple[bytes, int, bool]:
    if path.is_file() and not refresh:
        payload = path.read_bytes()
        rows = count_data_rows(payload, delimiter)
        return payload, rows, True
    payload = request_bytes(url)
    if not payload:
        payload = b"# No events returned for this query\n" if delimiter == "|" else b"time,latitude,longitude,depth,mag,magType,nst,gap,dmin,rms,net,id,updated,place,type,horizontalError,depthError,magError,magNst,status,locationSource,magSource\n"
    rows = count_data_rows(payload, delimiter)
    write_atomic(path, payload)
    return payload, rows, False


def manifest_record(source: str, region: str, year: int, path: Path, url: str,
                    payload: bytes, rows: int, cached: bool, expected_count=None) -> dict:
    return {
        "source": source,
        "region": region,
        "year": year,
        "minimum_magnitude": MIN_MAGNITUDE,
        "query_url": url,
        "expected_count": expected_count,
        "downloaded_rows": rows,
        "bytes": len(payload),
        "sha256": hashlib.sha256(payload).hexdigest(),
        "relative_path": path.relative_to(PROJECT_ROOT).as_posix(),
        "used_cached_file": cached,
        "checked_at_utc": datetime.now(timezone.utc).isoformat(),
    }


def download_all(refresh: bool = False) -> list[dict]:
    records = []
    raw = PROJECT_ROOT / "data" / "raw"
    for region_name in ("asia_pacific", "california_region"):
        region = REGIONS[region_name]
        for year in range(START_YEAR, END_YEAR + 1):
            count_url, query_url = usgs_urls(year, region)
            expected = int(request_bytes(count_url).decode("ascii").strip())
            path = raw / "usgs_comcat" / region_name / f"{year}.csv"
            payload, rows, cached = cached_or_download(path, query_url, ",", refresh)
            if rows != expected:
                raise ValueError(f"USGS {region_name} {year}: expected {expected} rows, downloaded {rows}")
            records.append(manifest_record("USGS ComCat", region_name, year, path, query_url,
                                           payload, rows, cached, expected))
            print(f"USGS {region_name} {year}: {rows:,} rows{' (cached)' if cached else ''}")

    return records


def write_manifest(records: list[dict]) -> None:
    csv_path = PROJECT_ROOT / "data" / "manifests" / "catalog_query_manifest.csv"
    json_path = PROJECT_ROOT / "data" / "manifests" / "catalog_query_manifest.json"
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    with csv_path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(records[0]))
        writer.writeheader()
        writer.writerows(records)
    json_path.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Manifest: {csv_path}")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--refresh", action="store_true", help="Replace valid cached responses")
    args = parser.parse_args()
    records = download_all(refresh=args.refresh)
    write_manifest(records)
    print(f"Completed {len(records)} year-source-region extracts.")


if __name__ == "__main__":
    main()
