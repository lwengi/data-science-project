California-region Earthquake Catalog Analysis, 1990–2023

The main file is CA_Earthquake_Improved.ipynb. All data-cleaning, statistical and plotting code is included directly in its cells. No external Python scripts are required.

Open and rerun

1. Extract the complete project folder, keeping data, results and config.json together.
2. Open a terminal in the project directory and select Python 3.11 or later. Execution was verified with Python 3.13 and the analysis-library versions listed in requirements.txt.
3. If dependencies are missing, run:

       python -m pip install -r requirements.txt

4. Start Jupyter:

       jupyter lab CA_Earthquake_Improved.ipynb

5. Select the matching Python kernel and use Restart Kernel and Run All Cells.

The Notebook includes saved execution outputs. For the figures and conclusions without Jupyter, open results/analysis_report.html. All figures are embedded for offline reading.

Project contents

CA_Earthquake_Improved.ipynb
    Complete analysis code, English explanations, result tables and seven figure groups.

config.json
    Time window, rectangular region, magnitude thresholds, comparison periods and random seed.

data/raw
    Byte-for-byte copies of the five original CSV snapshots.

data/reference
    A legacy CSV used only for comparison, never appended to the main catalog.

data/source_provenance.json
    Original source paths and SHA-256 hashes.

data/processed/earthquakes_clean.csv
    Cleaned catalog with source filenames, original row numbers and quality flags.

data/processed/excluded_records.csv
    Excluded records and reasons. This run produces an empty table with headers.

DATA_DICTIONARY.md
    Field definitions, units and cleaning policies.

VALIDATION.md
    Execution method and delivery checks.

results/analysis_report.html
    English analysis report with embedded figures.

results/findings.md
    Discussion generated from the computed statistical results.

results/figures
    Seven figure groups, each saved separately as PNG and SVG.

results/tables
    Annual, monthly, trend, comparison and quality tables.

results/analysis_results.json
    Numerical results, actual software versions and execution time.

results/validation_summary.json
    Machine-readable execution and reconciliation checks.

results/annual_summary.xlsx
    Supplementary annual summary with formulas and an editable chart.

Improvements over the original project

1. Correct import order, distinct figure filenames and save-before-close behavior.
2. Validate essential fields, preserve source references, deduplicate by event ID and record exclusion reasons.
3. Retain negative depths and missing optional values without introducing imputed precision.
4. Distinguish the rectangular region from California's state boundary and identify the legacy M≥3.0 selection that was labeled M≥2.5.
5. Add a monthly heatmap, spatial distributions, magnitude and depth distributions, quality trends and threshold sensitivity.
6. Report trend slopes, HAC intervals, Welch mean-difference intervals and conclusions based on the computed values.

Data scope and limitations

The project uses five supplied USGS-style historical CSV snapshots containing 60,332 records. Their original download dates and complete query parameters are unknown. Event records were not downloaded again, updated or invented.

Times are aggregated in UTC. The study region spans 32–43°N and 125–113°W and covers California and surrounding areas. No state-boundary polygon is applied.

The final December 31 in each partition has no observations. This may reflect a query end-date issue, but it remains unverified. Outputs describe recorded events rather than claiming complete coverage.

Aftershocks are retained and preferred magnitude types are mixed. Statistical inference is exploratory. The project does not provide causal identification, earthquake prediction or a seismic hazard assessment.

Official documentation and methodological references appear at the end of the Notebook and HTML report. The documentation was consulted on October 28, 2026; that date is not the original snapshot download date.
