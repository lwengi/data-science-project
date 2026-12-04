# Contrasting Seismicity and Population Exposure Between the Asia-Pacific and the US West Coast, 1990–2023
**Course: CISC7204 Data Science and Data Analytics**
Student: Lei Weng I
Student ID: MC565244

## Project Overview
This group project compares seismic activity patterns and population exposure to earthquake hazards across the Asia-Pacific region and the US West Coast over the period 1990 to 2023. It aims to identify spatial and temporal differences in earthquake frequency, magnitude distribution, and the population at risk, to support hazard awareness and risk comparison.

## Dataset
- Data source: USGS ANSS Comprehensive Earthquake Catalog (ComCat), California catalogue package prepared by the team (five CSV snapshots, 60,332 cleaned records between 1990-2023),World Bank World Development Indicators: total population, Natural Earth 1:110m country polygons
- Time range: 1990–2023
- Variables: earthquake frequency, magnitude distribution, focal depth and exposed population
- Geographic scope: Asia-Pacific subduction zones and the US West Coast

## Tools & Libraries
Python, Pandas, NumPy, Matplotlib, Plotly, Folium, Scikit-learn, Jupyter Notebook

## Project Workflow
1. Data acquisition and filtering: extract earthquake records, remove invalid entries
2. Geospatial matching: link earthquake events with population grid data
3. Exploratory spatial & temporal analysis: magnitude distribution, annual event trends, geographic mapping
4. Exposure calculation: estimate population within hazard buffers
5. Comparative analysis between the two study regions
6. Visualisation and summary of risk differences

## Key Findings
The Asia-Pacific region records far more frequent large-magnitude earthquakes; however, population exposure patterns differ due to uneven settlement density. The US West Coast shows clustered seismicity along the San Andreas Fault system with well-documented urban exposure.]

## Repository Structure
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
├── documents/
│   ├── meeting_minutes/
│   ├── video/
│   ├── proposal/
│   └── work_plan/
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

## How to Run
1. Clone this repository
2. Install dependencies: `pip install -r requirements.txt`
3. Open the analysis notebooks in the notebooks folder to reproduce filtering, mapping and exposure calculations

## Future Improvements
We could incorporate ground shaking intensity models to refine risk estimation, add temporal population changes year by year, and test statistical significance tests for the regional seismic comparisons.
