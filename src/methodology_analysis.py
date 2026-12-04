"""Proposal methods for completeness, b values, declustering and normalization.

The functions are dependency-light so the project Notebook remains runnable with
the packages already listed in requirements.txt.  They implement descriptive
catalog analyses, not earthquake forecasts or probabilistic hazard estimates.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.spatial import cKDTree


EARTH_RADIUS_KM = 6371.0088


def estimate_mc_maximum_curvature(
    magnitudes,
    bin_width: float = 0.1,
    bootstrap_replicates: int = 1000,
    random_seed: int = 0,
) -> dict:
    """Estimate Mc as the modal magnitude bin with a bootstrap interval.

    Magnitudes are rounded to the stated bin width before counting.  The
    bootstrap resamples the empirical bin counts with a multinomial draw; it
    therefore quantifies sampling variability conditional on the downloaded
    catalog and does not correct catalog or magnitude-type bias.
    """
    values = np.asarray(pd.to_numeric(pd.Series(magnitudes), errors="coerce").dropna(), dtype=float)
    if len(values) < 20:
        raise ValueError("At least 20 finite magnitudes are required for Mc estimation")
    centers = np.arange(
        np.floor(values.min() / bin_width) * bin_width,
        np.ceil(values.max() / bin_width) * bin_width + bin_width / 2,
        bin_width,
    )
    rounded = np.round(values / bin_width) * bin_width
    indices = np.rint((rounded - centers[0]) / bin_width).astype(int)
    counts = np.bincount(indices, minlength=len(centers))
    mc = float(centers[int(np.argmax(counts))])

    rng = np.random.default_rng(random_seed)
    simulated = rng.multinomial(len(values), counts / counts.sum(), size=bootstrap_replicates)
    bootstrap_mc = centers[np.argmax(simulated, axis=1)]
    return {
        "mc": round(mc, 10),
        "mc_bootstrap_ci95_low": float(np.quantile(bootstrap_mc, 0.025)),
        "mc_bootstrap_ci95_high": float(np.quantile(bootstrap_mc, 0.975)),
        "n_events": int(len(values)),
        "bin_width": float(bin_width),
        "bootstrap_replicates": int(bootstrap_replicates),
        "centers": centers,
        "counts": counts,
        "bootstrap_mc": bootstrap_mc,
    }


def estimate_b_aki(magnitudes, mc: float, bin_width: float = 0.1) -> dict:
    """Estimate Gutenberg-Richter b with the binned Aki-Utsu MLE.

    The standard error follows Shi and Bolt (1982).  The interval is a normal
    approximation and should be interpreted together with sample size and the
    assumptions of completeness, independent magnitudes and a stable scale.
    """
    values = np.asarray(pd.to_numeric(pd.Series(magnitudes), errors="coerce").dropna(), dtype=float)
    values = values[values >= mc - 1e-9]
    if len(values) < 20:
        return {
            "b_value": np.nan,
            "b_standard_error": np.nan,
            "b_ci95_low": np.nan,
            "b_ci95_high": np.nan,
            "n_events": int(len(values)),
            "mean_magnitude": float(np.mean(values)) if len(values) else np.nan,
        }
    mean_magnitude = float(values.mean())
    denominator = mean_magnitude - (mc - bin_width / 2)
    if denominator <= 0:
        raise ValueError("Non-positive denominator in b-value estimate")
    b_value = float(np.log10(np.e) / denominator)
    standard_error = float(
        2.30
        * b_value**2
        * np.sqrt(np.sum((values - mean_magnitude) ** 2) / (len(values) * (len(values) - 1)))
    )
    return {
        "b_value": b_value,
        "b_standard_error": standard_error,
        "b_ci95_low": max(0.0, b_value - 1.959963984540054 * standard_error),
        "b_ci95_high": b_value + 1.959963984540054 * standard_error,
        "n_events": int(len(values)),
        "mean_magnitude": mean_magnitude,
    }


def gardner_knopoff_windows(magnitude) -> tuple[np.ndarray, np.ndarray]:
    """Return classic Gardner-Knopoff distance (km) and time (days) windows."""
    magnitude = np.asarray(magnitude, dtype=float)
    distance_km = 10 ** (0.1238 * magnitude + 0.983)
    time_days = np.where(
        magnitude >= 6.5,
        10 ** (0.032 * magnitude + 2.7389),
        10 ** (0.5409 * magnitude - 0.547),
    )
    return distance_km, time_days


def gardner_knopoff_decluster(frame: pd.DataFrame) -> pd.DataFrame:
    """Label smaller, later events inside Gardner-Knopoff windows.

    The method uses great-circle epicentral distance and the original forward
    aftershock window.  Candidate parents are processed by decreasing magnitude,
    then increasing origin time. Only unassigned events start a forward window,
    using the mainshock-window interpretation; the first assigned parent is the
    largest earlier independent candidate.  Depth is not part of the original
    window rule.
    """
    required = {"id", "time", "latitude", "longitude", "mag"}
    missing = required.difference(frame.columns)
    if missing:
        raise ValueError(f"Missing declustering columns: {sorted(missing)}")
    work = frame.copy().reset_index(drop=True)
    work["time"] = pd.to_datetime(work["time"], utc=True, errors="coerce")
    valid = (
        work["time"].notna()
        & pd.to_numeric(work["latitude"], errors="coerce").notna()
        & pd.to_numeric(work["longitude"], errors="coerce").notna()
        & pd.to_numeric(work["mag"], errors="coerce").notna()
    )
    if not valid.all():
        raise ValueError(f"Declustering requires complete time/location/magnitude; invalid rows={int((~valid).sum())}")

    magnitude = work["mag"].to_numpy(dtype=float)
    # Pandas can store datetimes in seconds, milliseconds, microseconds or
    # nanoseconds. Explicitly select nanoseconds before converting to integers;
    # assuming a unit here can turn decades into a fraction of a day.
    time_ns = work["time"].astype("datetime64[ns, UTC]").astype("int64").to_numpy()
    time_days = (time_ns - time_ns.min()).astype(float) / 86_400_000_000_000
    latitude = np.deg2rad(work["latitude"].to_numpy(dtype=float))
    longitude = np.deg2rad(work["longitude"].to_numpy(dtype=float))
    xyz = np.column_stack(
        [np.cos(latitude) * np.cos(longitude), np.cos(latitude) * np.sin(longitude), np.sin(latitude)]
    )
    tree = cKDTree(xyz)
    distance_windows, time_windows = gardner_knopoff_windows(magnitude)
    order = np.lexsort((time_ns, -magnitude))

    is_aftershock = np.zeros(len(work), dtype=bool)
    parent_index = np.full(len(work), -1, dtype=int)
    for i in order:
        # An event already assigned as an aftershock does not start a new
        # aftershock window.  This is the mainshock-window variant rather than
        # the more aggressive linked-window variant.
        if is_aftershock[i]:
            continue
        angular_radius = distance_windows[i] / EARTH_RADIUS_KM
        chord_radius = 2 * np.sin(angular_radius / 2)
        candidates = np.asarray(tree.query_ball_point(xyz[i], chord_radius), dtype=int)
        if not len(candidates):
            continue
        delay = time_days[candidates] - time_days[i]
        mask = (
            (candidates != i)
            & (delay > 0)
            & (delay <= time_windows[i])
            & (magnitude[candidates] < magnitude[i] - 1e-12)
            & (~is_aftershock[candidates])
        )
        children = candidates[mask]
        if len(children):
            is_aftershock[children] = True
            parent_index[children] = i

    work["gk_is_aftershock"] = is_aftershock
    work["gk_is_background"] = ~is_aftershock
    work["gk_parent_id"] = pd.Series(pd.NA, index=work.index, dtype="string")
    assigned = parent_index >= 0
    work.loc[assigned, "gk_parent_id"] = work.loc[parent_index[assigned], "id"].astype("string").to_numpy()
    work["gk_parent_magnitude"] = np.nan
    work.loc[assigned, "gk_parent_magnitude"] = magnitude[parent_index[assigned]]
    return work


def spherical_bbox_area_km2(min_lon: float, max_lon: float, min_lat: float, max_lat: float) -> float:
    """Surface area of a longitude-latitude rectangle on a spherical Earth."""
    longitude_width = np.deg2rad(max_lon - min_lon)
    latitude_term = np.sin(np.deg2rad(max_lat)) - np.sin(np.deg2rad(min_lat))
    return float(EARTH_RADIUS_KM**2 * abs(longitude_width * latitude_term))


def _clip_ring(ring, bounds: tuple[float, float, float, float]):
    min_lon, max_lon, min_lat, max_lat = bounds
    points = [(float(point[0]), float(point[1])) for point in ring]
    if points and points[0] == points[-1]:
        points = points[:-1]

    def clip(points_in, inside, intersect):
        if not points_in:
            return []
        output = []
        previous = points_in[-1]
        previous_inside = inside(previous)
        for current in points_in:
            current_inside = inside(current)
            if current_inside:
                if not previous_inside:
                    output.append(intersect(previous, current))
                output.append(current)
            elif previous_inside:
                output.append(intersect(previous, current))
            previous, previous_inside = current, current_inside
        return output

    def vertical(x_value):
        def intersection(a, b):
            if b[0] == a[0]:
                return x_value, a[1]
            fraction = (x_value - a[0]) / (b[0] - a[0])
            return x_value, a[1] + fraction * (b[1] - a[1])
        return intersection

    def horizontal(y_value):
        def intersection(a, b):
            if b[1] == a[1]:
                return a[0], y_value
            fraction = (y_value - a[1]) / (b[1] - a[1])
            return a[0] + fraction * (b[0] - a[0]), y_value
        return intersection

    points = clip(points, lambda p: p[0] >= min_lon, vertical(min_lon))
    points = clip(points, lambda p: p[0] <= max_lon, vertical(max_lon))
    points = clip(points, lambda p: p[1] >= min_lat, horizontal(min_lat))
    points = clip(points, lambda p: p[1] <= max_lat, horizontal(max_lat))
    return points


def _ring_area_km2(ring) -> float:
    if len(ring) < 3:
        return 0.0
    points = np.asarray(ring, dtype=float)
    if not np.allclose(points[0], points[-1]):
        points = np.vstack([points, points[0]])
    longitude = np.deg2rad(points[:, 0])
    latitude = np.deg2rad(points[:, 1])
    delta_longitude = np.diff(longitude)
    signed = 0.5 * EARTH_RADIUS_KM**2 * np.sum(
        delta_longitude * (np.sin(latitude[:-1]) + np.sin(latitude[1:]))
    )
    return float(abs(signed))


def _polygon_area_km2(rings, bounds=None) -> float:
    areas = []
    for ring in rings:
        selected = _clip_ring(ring, bounds) if bounds is not None else ring
        areas.append(_ring_area_km2(selected))
    if not areas:
        return 0.0
    return max(0.0, areas[0] - sum(areas[1:]))


def natural_earth_country_weights(geojson_path: str | Path, bounds) -> pd.DataFrame:
    """Estimate each country's land-area fraction inside a lon-lat rectangle."""
    collection = json.loads(Path(geojson_path).read_text(encoding="utf-8"))
    rows = []
    for feature in collection["features"]:
        geometry = feature.get("geometry") or {}
        if geometry.get("type") == "Polygon":
            polygons = [geometry["coordinates"]]
        elif geometry.get("type") == "MultiPolygon":
            polygons = geometry["coordinates"]
        else:
            continue
        total_area = sum(_polygon_area_km2(polygon) for polygon in polygons)
        inside_area = sum(_polygon_area_km2(polygon, bounds=bounds) for polygon in polygons)
        if total_area <= 0 or inside_area <= 0:
            continue
        properties = feature.get("properties", {})
        iso3 = properties.get("WB_A3")
        if not iso3 or iso3 == "-99":
            iso3 = properties.get("ISO_A3_EH") or properties.get("ADM0_A3")
        if not iso3 or iso3 == "-99":
            continue
        rows.append(
            {
                "iso3": iso3,
                "country": properties.get("ADMIN") or properties.get("NAME"),
                "country_land_area_km2_ne110m": total_area,
                "land_area_inside_bbox_km2_ne110m": inside_area,
                "area_fraction_inside_bbox": min(1.0, inside_area / total_area),
            }
        )
    table = pd.DataFrame(rows)
    if table.empty:
        raise ValueError("No Natural Earth country polygons intersect the requested bounds")
    return table.groupby(["iso3", "country"], as_index=False).agg(
        country_land_area_km2_ne110m=("country_land_area_km2_ne110m", "sum"),
        land_area_inside_bbox_km2_ne110m=("land_area_inside_bbox_km2_ne110m", "sum"),
        area_fraction_inside_bbox=("area_fraction_inside_bbox", "max"),
    )


def build_population_denominators(
    world_bank_csv: str | Path,
    california_csv: str | Path,
    country_weights: pd.DataFrame,
    years,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Build annual population denominators for the two study regions.

    California uses the annual CAPOP state estimate (thousands converted to
    people).  Asia-Pacific uses World Bank country totals multiplied by the
    Natural Earth land-area fraction inside the study rectangle.  This assumes
    uniform population density within each country and is explicitly an exposure
    proxy rather than a gridded population count.
    """
    years = pd.Index(list(years), name="year")
    wb = pd.read_csv(world_bank_csv)
    wb["year"] = pd.to_numeric(wb["year"], errors="coerce").astype("Int64")
    wb["population"] = pd.to_numeric(wb["population"], errors="coerce")
    weighted = country_weights.merge(wb, on="iso3", how="left", suffixes=("_natural_earth", "_world_bank"))
    weighted = weighted.loc[weighted["year"].isin(years)].copy()
    weighted["weighted_population"] = weighted["population"] * weighted["area_fraction_inside_bbox"]
    ap = weighted.groupby("year")["weighted_population"].sum().reindex(years)

    ca = pd.read_csv(california_csv)
    ca["year"] = pd.to_datetime(ca["observation_date"], errors="coerce").dt.year
    ca["population"] = pd.to_numeric(ca["CAPOP"], errors="coerce") * 1000
    ca_series = ca.set_index("year")["population"].reindex(years)
    if ap.isna().any() or ca_series.isna().any():
        raise ValueError("Population series is incomplete for the requested years")

    table = pd.concat(
        [
            pd.DataFrame(
                {
                    "region": "California region",
                    "year": years,
                    "population": ca_series.to_numpy(),
                    "population_method": "California CAPOP annual state estimate",
                }
            ),
            pd.DataFrame(
                {
                    "region": "Asia-Pacific",
                    "year": years,
                    "population": ap.to_numpy(),
                    "population_method": "World Bank national population weighted by Natural Earth land-area overlap",
                }
            ),
        ],
        ignore_index=True,
    )
    return table, weighted
