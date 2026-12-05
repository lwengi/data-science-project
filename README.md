# Contrasting Seismicity and Population Exposure Between the Asia-Pacific and the US West Coast, 1990–2023
Class A, Team 03 | CISC7204 Final Project

## Research Question
Between 1990 and 2023, how do the Asia-Pacific region and the US West Coast differ in:
earthquake frequency, magnitude distribution, focal depth and exposed population?

## Submission Contents
Extract `cisc7204-Class_A-Team_03-FinalProjectArchive.zip` to obtain the project root folder.
It contains the complete local analysis, selected input snapshots, field definitions, saved notebook outputs, tables and PNG/SVG figures.

## Repository Structure
```
├── requirements.txt
├── config.json
├── tests/
│   └── test_declustering_time_units.py
├── docs/
│   ├── DATA_DICTIONARY.md
│   ├── README_legacy_california_only.md
│   ├── VALIDATION.md
│   ├── VISUAL_DESIGN_REVIEW.md
│   ├── FINAL_ARCHIVE_VALIDATION.json
│   ├── PROPOSAL_REVIEW.md
│   └── REVISION_SUMMARY.md
├── README.md
├── results/
│   ├── asia_pacific_comparison/
│   │   ├── tables/
│   │   ├── figures/
│   │   ├── analysis_results.json
│   │   ├── analysis_report.html
│   │   └── findings.md
│   ├── tables/
│   ├── figures/
│   ├── validation_summary.json
│   ├── analysis_results.json
│   ├── annual_summary.xlsx
│   ├── analysis_report.html
│   └── findings.md
├── data/
│   ├── source_provenance.json
│   ├── manifests/
│   ├── processed/
│   │   ├── california_region/
│   │   └── asia_pacific/
│   ├── raw/
│   │   ├── boundaries/
│   │   ├── population/
│   │   ├── usgs_comcat_completeness/
│   │   └── usgs_comcat/
│   └── reference/
├── notebooks/
│   └── CA_Earthquake_Improved.ipynb
└── src/
    ├── validate_archive.py
    ├── run_analysis.py
    ├── methodology_analysis.py
    ├── download_methodology_data.py
    ├── download_catalogs.py
    ├── add_methodology_completion.py
    ├── add_asia_pacific_extension.py
    └── add_proposal_alignment_extension.py
```

## Install and Test-run
Use Python 3.11 or 3.12.
Dependency versions in `requirements.txt` are pinned; Python 3.14 is not recommended.
No API keys or live online downloads are required to rerun the included snapshots; package installation requires internet.

Open a terminal inside the extracted project root:
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m ipykernel install --sys-prefix --name cisc7204-team03 --display-name "CISC7204 Team 03"
python src/validate_archive.py
python -m jupyterlab notebooks/CA_Earthquake_Improved.ipynb
```
On Windows, activate with:
```bash
.venv\Scripts\activate
```
Inside Jupyter, select the kernel `CISC7204 Team 03` → `Restart Kernel and Run All Cells`.
Keep `data/`, `src/`, `config.json` and the notebook together.

To run fully without a browser:
```
python src/run_analysis.py
python -B -m unittest discover -s tests -v
python src/validate_archive.py
```
The runner executes all cells and writes outputs back into the notebook. Raw input data remains unchanged.
Completeness bootstraps and declustering are the slowest computation stages.
If imports fail, verify the selected kernel matches the active virtual environment.

## Expected Outputs
- 55 executed code cells with no errors
- 20 figure groups (7 California-only + 13 regional comparisons)
- Cleaned earthquake catalogs, CSV summary tables
- Two offline self-contained HTML reports:
  - `results/analysis_report.html`
  - `results/asia_pacific_comparison/analysis_report.html`
- Record counts for included snapshots:
  - Original California selection: 60,332 cleaned records
  - M≥4.5 comparison: 547 California-region, 122,507 Asia-Pacific records

Run validation:
```
python src/validate_archive.py
```

This checks required files, 140 manifest entries and SHA-256 hashes, record counts, figures, executed outputs, and all 20 five-question visual design reviews.
Validation output is saved to `docs/FINAL_ARCHIVE_VALIDATION.json`.

## Visual Storytelling Requirement
Each figure-producing cell is followed by a Markdown review covering:
1. Effective visual design
2. Truthful
3. Functional
4. Beautiful
5. Insightful

Section 14 contains the overall assessment and APA-style references.
`docs/VISUAL_DESIGN_REVIEW.md` is a supplementary readable copy; the required evaluations are embedded inside the `.ipynb`.

## Project Component Overview
### Code
- `notebooks/CA_Earthquake_Improved.ipynb`: full executable analysis
- `src/download_catalogs.py`: reproducible USGS downloader for regional comparison datasets
- `src/add_asia_pacific_extension.py`: script to refresh Asia-Pacific extension cells
- `src/add_proposal_alignment_extension.py`: catalog reconciliation, deep-event analysis, period comparisons and revised report
- `src/download_methodology_data.py`: download completeness slices, population and boundary sources
- `src/methodology_analysis.py`: Mc, b-value, Gardner–Knopoff and normalization functions
- `src/add_methodology_completion.py`: integrate required proposal methods into the notebook
- `config.json`: California settings + Asia-Pacific bounds and thresholds
- `requirements.txt`: Python dependencies
- `src/run_analysis.py`: run all notebook cells in a fresh kernel
- `src/validate_archive.py`: archive validation script

### Data
- `data/raw/CA_earthquake_*.csv`: original California snapshot files
- `data/raw/usgs_comcat/california_region/`: yearly USGS extracts for comparison
- `data/raw/usgs_comcat/asia_pacific/`: yearly USGS extracts for comparison
- `data/raw/usgs_comcat_completeness/`: annual M3.5–4.49 slices for completeness, b-value and declustering
- `data/raw/population/`: World Bank population and California CAPOP series
- `data/raw/boundaries/`: Natural Earth country polygons
- `data/manifests/`: query URLs, counts, file metadata and SHA-256 hashes
- `data/processed/`: cleaned catalogs, M≥4.5 regional catalogs and background catalogs
- `data/reference/`: legacy California reference file

Only files used by the notebook or legacy comparison are included.

### Results
- `results/figures/`: seven California figure groups
- `results/asia_pacific_comparison/figures/`: thirteen comparison figure groups (PNG + SVG)
- `results/asia_pacific_comparison/tables/`: summaries, Mc, b-value, declustering, area and population-normalized metrics
- `results/asia_pacific_comparison/findings.md`: interpretation and limitations
- `results/asia_pacific_comparison/analysis_results.json`: machine-readable outputs
- `results/asia_pacific_comparison/analysis_report.html`: offline comparison report

### Documentation
- `docs/DATA_DICTIONARY.md`: field definitions, units and selection rules
- `docs/VALIDATION.md`: execution and delivery checks
- `docs/VISUAL_DESIGN_REVIEW.md`: supplementary visual design reviews
- `docs/FINAL_ARCHIVE_VALIDATION.json`: final validation output
- `docs/PROPOSAL_REVIEW.md`: proposal consistency review
- `docs/REVISION_SUMMARY.md`: summary of revisions

## Comparison Scope
- Time window: 1990–2023 (UTC)
- Primary comparison threshold: M≥4.5
- California region: 32–43°N, 125–113°W
- Asia-Pacific: 45°S–55°N, 60–180°E
- Source: USGS ComCat FDSN Event Web Service

These rectangular boundaries are not official administrative or tectonic polygons.
The notebook reports raw and Gardner–Knopoff declustered results, plus rates normalized by box area and population proxy.
Magnitude types are mixed.
This analysis is **not earthquake prediction, causal inference, hazard assessment or risk evaluation**.

## Proposal-aligned Additions
- Reconcile historical and new California M≥4.5 catalogs by event ID
- Estimate proportion of events deeper than 70 km with Wilson 95% confidence intervals
- Compare early and recent periods with equal 11-year windows plus sensitivity splits
- Estimate full and split-period Mc by maximum curvature with 1,000 bootstrap replicates
- Estimate Aki–Utsu b-values with Shi–Bolt standard errors for raw and declustered catalogs
- Apply Gardner–Knopoff mainshock declustering windows
- Normalize annual rates per 10,000 km² and per million people (population as proxy)
- Label figures with source, period, event type and magnitude threshold
- Export all new tables and embed comparison figures into the offline HTML report

## Final Verification Note
The final run was validated in a separate Python 3.11.16 environment matching the pinned versions in `requirements.txt`.
The declustering routine normalizes datetime precision before calculating time separation.
Background counts, b-values, normalized rates and figures were regenerated.
`tests/test_declustering_time_units.py` guards against misclassifying events far apart in time.
See `docs/VALIDATION.md` for full details.

## Visualisation

<img width="1937" height="1436" alt="02_monthly_heatmap" src="https://github.com/user-attachments/assets/00613bdc-bc93-446a-9471-c9a23dfb318b" />

<img width="2048" height="1163" alt="04_spatial_distribution" src="https://github.com/user-attachments/assets/abe64654-8e9f-4dd4-bb45-7bce145f6d0e" />

## Project Repository 
🔗 https://github.com/lwengi/data-science-project

If you want to run these notebooks on your own computer, you can download them individually from GitHub or [download the submitted final project archive here](https://github.com/lwengi/data-science-project/releases/download/v1.0/cisc7204-Class_A-Team_03-FinalProjectArchive.zip).

#### Key Findings
- The regional earthquake catalogue exhibits strong interannual variability, with reproducible peaks in 1992, 2010 and 2019.
- No statistically significant long‑term linear trend was detected at the 0.05 level; non‑significance does not imply stable hazard.
- A consistent pattern of missing observations on the final day of each raw time partition was observed.

#### Limitations
- Original data query parameters are unavailable. Magnitude homogenisation was not completed, and negative depth values remain unmodified. Missing end‑of‑partition records may reflect selection bias rather than zero seismic activity.
- Aftershocks are included in the analysis. Welch inference assumes independent annual observations, an assumption compromised by clustering and variable catalogue coverage. HAC standard errors offer only partial robustness, and exploratory thresholds/lags have no multiple‑testing adjustment.
- Scatter plots are not hazard/density maps, and rectangular study boundaries do not correspond to uniform tectonic or administrative zones. Population‑normalised counts do not equal individual risk. The area‑weighted exposure model assumes uniform national population, and overlapping event buffers lack a clear counting rule.

## Data Sources
- U.S. Geological Survey. (n.d.). FDSN Event Web Service. [https://earthquake.usgs.gov/fdsnws/event/1/](https://earthquake.usgs.gov/fdsnws/event/1/)
- U.S. Geological Survey. (n.d.). ANSS Comprehensive Earthquake Catalog (ComCat). [https://earthquake.usgs.gov/data/comcat/](https://earthquake.usgs.gov/data/comcat/)
- World Bank. (n.d.). Population, total (SP.POP.TOTL). [https://data.worldbank.org/indicator/SP.POP.TOTL](https://data.worldbank.org/indicator/SP.POP.TOTL)
- Federal Reserve Bank of St. Louis. (n.d.). Resident population in California (CAPOP). [https://fred.stlouisfed.org/series/CAPOP](https://fred.stlouisfed.org/series/CAPOP)
- Natural Earth. (n.d.). Admin 0 – Countries, 1:110m. [https://www.naturalearthdata.com/](https://www.naturalearthdata.com/)



