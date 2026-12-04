# Data dictionary and cleaning policy

Each row represents one catalog event. Original snapshots remain unchanged in data/raw. These working definitions follow [USGS ComCat](https://earthquake.usgs.gov/data/comcat/) and the [USGS CSV format documentation](https://earthquake.usgs.gov/earthquakes/feed/v1.0/csv.php).

| Field | Meaning and unit | Project handling |
| --- | --- | --- |
| time | Event origin time, UTC | Parse as timezone-aware UTC and validate the selection window |
| latitude | Latitude, decimal degrees | Original analysis: validate 32–43; extension: validate each configured regional bound |
| longitude | Longitude, decimal degrees | Original analysis: validate -125–-113; extension: validate each configured regional bound |
| depth | Reported depth, km | Preserve negative and missing values; add flags |
| mag | Preferred magnitude, dimensionless logarithmic scale | Original analysis: retain ≥2.5; extension: retain ≥4.5; no scale homogenization |
| magType | Preferred magnitude type | Preserve; do not infer missing types |
| nst | Number of stations used for location | Preserve numeric and missing values |
| gap | Largest azimuthal gap, degrees | Preserve numeric and missing values |
| dmin | Horizontal distance to the nearest station, degrees | Preserve numeric and missing values |
| rms | Root-mean-square travel-time residual, seconds | Preserve numeric and missing values |
| net | Preferred source-network identifier | Preserve text |
| id | Event identifier | Preserve as text, trim whitespace and retain the latest valid updated record when duplicated |
| updated | Catalog-record update time, UTC | Parse as UTC; this is neither origin time nor download time |
| place | Location description | Preserve text; do not substitute place names for polygon selection |
| type | Event type | Trim and lowercase; retain earthquake |
| horizontalError | Horizontal location uncertainty, km | Preserve numeric and missing values |
| depthError | Depth uncertainty, km | Preserve numeric and missing values |
| magError | Magnitude uncertainty | Preserve numeric and missing values |
| magNst | Number of stations used for magnitude calculation | Preserve numeric and missing values |
| status | Review status, such as automatic or reviewed | Preserve text |
| locationSource | Source of the preferred location | Preserve text |
| magSource | Source of the preferred magnitude | Preserve text |

## Added fields in the cleaned catalog

| Field | Meaning |
| --- | --- |
| source_file | Original filename in data/raw |
| source_row | Original CSV row number, starting at 2 because row 1 is the header |
| year | UTC year |
| month | UTC month, 1–12 |
| date_utc | UTC calendar date |
| flag_negative_depth | Reported depth is below zero; the record is retained |
| flag_missing_depth | Reported depth is missing; no imputation is performed |
| flag_depth_outside_service_range | Depth is outside the USGS query service range of -100–1000 km; flagged for review without automatic deletion |
| magnitude_band | 2.5–<3, 3–<4, 4–<5, 5–<6 or 6+, with inclusive lower and exclusive upper bounds |

Excluded records receive exclusion_reason. Multiple reasons are separated by semicolons. Reasons distinguish invalid essential fields, non-earthquake events, records outside the selection and older or tied duplicate IDs.

## Summary fields

- count, count_m2_5, count_m3 and count_m4 are recorded counts at different magnitude thresholds within the same spatial and temporal scope.
- change_yoy_pct is the percentage change between adjacent calendar years. The first year is missing.
- rolling_mean_5y is a centered mean requiring a full five-year window. The first and last two years are missing.
- mean_magnitude, median_magnitude and max_magnitude use preferred magnitudes directly, without conversion between scales.
- median_depth_km is the median reported depth, excluding missing values while retaining negative values.

The trend field slope_events_per_year_per_year is measured in events/year². p_value_exploratory and the intervals depend on OLS and HAC assumptions and are not prediction probabilities.

The monthly field recorded_events_per_calendar_day divides recorded counts by calendar days. It is descriptive normalization and does not correct unknown missing download days.

Missing raw quality fields are not replaced with zero. Data provenance, catalog-record update time and project execution time are distinct concepts, recorded in the provenance manifest, updated field and results JSON respectively.

## Asia-Pacific extension

The headline regional comparison uses the annual USGS ComCat files in `data/raw/usgs_comcat`. California region is 32–43°N and 125–113°W; Asia-Pacific is 45°S–55°N and 60–180°E. Both selections cover 1990–2023, retain `type=earthquake`, and apply M≥4.5. The disjoint files in `data/raw/usgs_comcat_completeness` contain M3.5–4.49 events and are used only for Mc, b-value and declustering.

| Added field | Meaning |
| --- | --- |
| region | `California region` or `Asia-Pacific` |
| source_year | Calendar year represented by the annual raw extract |
| source_file | Project-relative path of the annual USGS CSV |
| year | UTC calendar year |
| month | UTC calendar month, 1–12 |
| flag_missing_depth | Reported depth is missing; no imputation |
| flag_negative_depth | Reported depth is below zero; retained for transparency |

The extension summary fields `count_m4_5`, `count_m5` and `count_m5_5` are recorded annual counts at common magnitude thresholds. Query parameters, expected counts, downloaded counts, access times and SHA-256 hashes are stored in `data/manifests`. Raw counts remain available, and separate tables provide Gardner–Knopoff and area/population-normalized views.

## Proposal-alignment tables

- `california_catalog_reconciliation.csv` matches the historical and fresh California M≥4.5 catalogs by event ID and records absolute differences in origin time, magnitude, coordinates and depth.
- `reconciliation_status` is one of `matched_identical`, `matched_updated`, `historical_only` or `fresh_only`. Proximity alone is not used to delete records.
- `deep_event_comparison.csv` defines a deep event as reported depth greater than 70 km. Its denominator is records with an available depth, and its uncertainty is a Wilson 95% confidence interval for the catalog proportion.
- `period_comparisons.csv` reports recent-minus-early differences in mean annual counts and Welch 95% intervals. Years, rather than individual earthquakes, are the sampling units.

## Completeness, declustering and normalization tables

- `magnitude_completeness.csv` reports maximum-curvature Mc for the full, early and recent periods with 1,000-replicate bootstrap intervals.
- `b_values.csv` reports the binned Aki–Utsu b-value, Shi–Bolt standard error and approximate 95% interval above regional Mc.
- `declustering_summary.csv` reports raw, aftershock and Gardner–Knopoff background counts; `declustered_annual_counts.csv` contains the annual M≥4.5 series.
- `region_areas.csv` uses spherical coordinate-rectangle surface area and includes land and ocean.
- `population_denominators.csv` uses California CAPOP and an Asia-Pacific World Bank population proxy weighted by Natural Earth land-area overlap.
- `normalized_annual_rates.csv` reports annual raw/background rates per 10,000 km² and per million people. These are descriptive catalog rates, not hazard or risk estimates.
