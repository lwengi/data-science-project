# Execution and delivery checks

- The Notebook contains 117 cells, including 55 code cells. All code cells were executed in order through the submitted `src/run_analysis.py` runner, using a fresh Python 3.11 kernel and no cell errors.
- The saved Notebook includes execution numbers, code, tables and figure outputs.
- Five cleaning checks passed: time and magnitude boundaries, the latest valid duplicate ID, invalid essential fields and non-earthquake types, retention of negative depths, and preservation of missing depths.
- Event IDs, UTC times, magnitudes, coordinates and depths were reconciled record by record between raw and cleaned data. This dataset required no exclusions.
- Annual and monthly totals reconcile to 60,332 records. Summaries at all three magnitude thresholds match record-level selections.
- SHA-256 hashes for the five original snapshots and the legacy reference match their local sources.
- All seven PNG figure groups were visually reviewed. The Notebook and offline HTML each embed all seven figures.
- The supplementary Excel totals, year count, annual minimum and annual maximum reconcile to source results. Formula-error scanning, chart references and exported colors were checked.

## Asia-Pacific extension checks

- The downloader created 68 annual USGS ComCat CSV files: 34 for California region and 34 for Asia-Pacific.
- Every annual CSV row count matches the USGS count endpoint. The manifest records query URLs, expected and downloaded counts, byte sizes, access times and SHA-256 hashes.
- Cleaning retains 547 unique California-region events and 122,507 unique Asia-Pacific events at M≥4.5 for 1990–2023.
- Annual and monthly summaries reconcile exactly to the combined 123,054 extension records.
- All thirteen new PNG/SVG figure groups were generated. Figures 10–13 were visually reviewed after the methodology completion; the missing-depth panels explicitly state that no depth values are missing rather than appearing blank.
- Extension outputs are isolated under `results/asia_pacific_comparison`; they do not overwrite the original California results.
- The final raw data folders contain only sources read by the Notebook: five supplied California snapshots, two USGS regional datasets, the lower-magnitude completeness slices, annual population series and Natural Earth country polygons. The legacy reference remains because a Notebook cell uses it explicitly.

## Proposal-alignment checks

- Historical and fresh California M≥4.5 selections contain the same 547 event IDs: 546 records are identical in the compared fields and one record has a revised magnitude. Historical-only and fresh-only counts are both zero.
- The reconciliation does not append the two California catalogs and exports both record-level and aggregate evidence.
- Reported depth is available for all 547 California and 122,507 Asia-Pacific comparison records. California contains no events deeper than 70 km in this sample; Asia-Pacific contains 27,704 (22.61%). Wilson 95% intervals are exported.
- Period comparisons are exported for 1990–2000 versus 2013–2023 and, as a sensitivity analysis, 1990–2005 versus 2006–2023.
- Every comparison figure contains a source, period, event-type and threshold footer.
- Full-period maximum-curvature Mc is 3.6 for California and 4.4 for Asia-Pacific; the common comparison threshold therefore remains M≥4.5. Split-period and 1,000-replicate bootstrap results are exported.
- Raw b-values are 0.9314 for California and 1.0525 for Asia-Pacific. Gardner–Knopoff background estimates are 0.8463 and 0.9262; Shi–Bolt standard errors and approximate intervals are exported.
- At M≥4.5, the Gardner–Knopoff sensitivity analysis retains 253 of 547 California records and 50,330 of 122,507 Asia-Pacific records.
- Coordinate-box areas are 1.293 million km² for California and 129.749 million km² for Asia-Pacific. Population and area-normalized annual rates reconcile to record-level counts.
- The offline regional report embeds all thirteen PNG comparison figures and the key evidence tables.

The Notebook and report document geographic scope, partition end-date concerns and catalog-completeness limitations. Successful execution does not certify data completeness.


## Final archive verification — December 4, 2026

- Ran all 55 code cells in a fresh Python 3.11.16 Jupyter kernel with zero errors (11.85 seconds on the preparation machine).
- Installed the submitted requirements in a separate Python environment before running; actual tested versions are recorded in the Notebook metadata and `FINAL_ARCHIVE_VALIDATION.json`.
- Added a five-question Markdown assessment after each of the 20 figure groups, plus an overall assessment and APA-style references in Section 14.
- Corrected the Notebook launch path, the introductory dependency description and an outdated limitation sentence; clarified that the regional histograms use density, not percentages. Raw data selections were retained. A datetime-unit correction was applied to the declustering helper, and all dependent results were regenerated.
- The public GitHub repository URL remains outside this preparation and must be supplied by the team.

### Datetime-unit correction

The previous declustering helper assumed all integer datetimes were nanoseconds. A microsecond datetime representation could therefore compress a twenty-year gap into less than one day. It now explicitly converts to nanoseconds before calculating elapsed days. The regression test confirms identical expected classifications for second, millisecond, microsecond and nanosecond storage on both Pandas 2.2.3 and 3.0.3. Old background counts and dependent b-values should not be mixed with this regenerated release.

All 20 PNG figures were decoded and visually inspected after rerunning, including labels, legends and panel layout. The matching SVG files and inline Notebook figures are included.
