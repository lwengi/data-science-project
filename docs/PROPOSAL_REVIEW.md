# CISC7204 Team 3 Proposal Review

## Implementation update — 4 November 2026

This file began as a gap review of the California-only package. The separate revised project now includes the Asia-Pacific catalog, fresh California reconciliation, maximum-curvature Mc, Aki–Utsu b-values with uncertainty, Gardner–Knopoff raw/background comparisons, and rates normalized by coordinate-box area and a documented population proxy. A true gridded population-near-earthquake exposure model and the optional dashboard are still not implemented.

## Overall assessment

The original proposal meets the basic submission format: it is an eight-page A4 PDF, includes the six team members, states a research question, provides more than two data links, defines tasks and success criteria, includes a four-week schedule, and lists more than seven references.

Its main weakness is not missing sections but scope-to-evidence inconsistency. The proposal describes a new Asia-Pacific versus US West Coast study with population exposure, magnitude-of-completeness estimation, b-values, declustering, multiple notebooks and a Dash application. The supplied `CA_Earthquake_Improved` folder currently implements a California-region catalog analysis only.

## What the supplied folder actually contains

- Five California-region USGS-style CSV snapshots covering 1990-2023.
- A rectangular study area of 32-43 degrees N and 125-113 degrees W.
- 60,332 raw and cleaned event records, with zero excluded records in the saved run.
- One principal Notebook with 29 executed code cells and no saved cell errors.
- Data-quality checks, event-ID de-duplication, annual and monthly summaries, magnitude/depth summaries, spatial plots, threshold sensitivity, HAC trend intervals and a Welch comparison between 1990-2000 and 2013-2023.
- Seven PNG/SVG figure groups, summary tables, an offline HTML report, validation files and an editable Excel summary.
- Important documented limitations: original query parameters and download dates are unknown; the data cover a rectangle rather than the California state polygon; catalog completeness is not certified; aftershocks remain; magnitude types are mixed; each raw partition has no records on its final December 31.

## Original proposal versus folder

| Proposal item | Present in folder? | Recommended treatment |
| --- | --- | --- |
| California-region data and validation | Yes | Keep as the verified baseline. |
| Asia-Pacific catalog | No | Label as a planned extension and save full query provenance. |
| Fresh California ComCat query | No | Add as a reconciliation source; do not append it to the historical snapshots. |
| Population exposure | Partial | Regional population-normalized rates are implemented as a labelled proxy; a gridded 50/100 km exposure headcount remains future work. |
| Magnitude of completeness and b-value | Yes | Full/split-period Mc and raw/background b-values with uncertainty are exported. |
| Gardner-Knopoff declustering | Yes | Raw and filtered results are reported together and the regional transfer limitation is explicit. |
| Magnitude conversion | No | Do not promise conversion without a cited, scale-specific relation. Report magnitude-type composition and use sensitivity thresholds. |
| Multiple numbered notebooks | No | Align the deliverables with the existing single-Notebook structure. |
| Plotly/Dash dashboard | No | Make optional; it must not be a success criterion. |
| Eight comparative figures | Partly | Reuse the seven validated figure groups and add comparative panels. |

## P0 issues fixed in the revised proposal

1. The previous phrase "US West Coast" was broader than the 32-43 degrees N box and incorrectly referred to the Cascadia margin, which extends north of the stated boundary. The revised title uses "California Region."
2. Planned additions are now explicitly separated from completed baseline work.
3. The unsafe population-exposure proxy was removed from the core analysis.
4. Space-time matching is now used for cross-source review rather than automatic deletion, reducing the risk of merging distinct events in dense sequences.
5. The headline comparison now requires a common defensible magnitude threshold and reports lower-threshold California results separately.
6. The schedule freezes the analytical package by 3 December, within four weeks of the 5 November proposal date. The final two days are administrative upload only.

## P1 improvements included

- Added NCEDC and SCEDC public catalog links in addition to USGS ComCat.
- Aligned the final package with the supplied folder: one principal Notebook, configuration, data dictionary, provenance, raw/processed data, tables, figures, validation and report.
- Added measurable success criteria for source links, query logs, hashes, consistency, uncertainty, visual quality and reproducibility.
- Added explicit stop rules so Mc, b-value, declustering and interactive work cannot delay the core project.
- Added a transparent ChatGPT citation and AI-use disclosure.
- Standardised APA-style references and added DOI links where canonical metadata was verified.

## Proposal QA score

| Dimension | Original | Revised | Comment |
| --- | ---: | ---: | --- |
| Research question clarity | 8.0 | 9.0 | Revised question is precise about catalog data, thresholds and coverage. |
| Scientific tension | 8.0 | 8.5 | Monitoring and catalog effects are integrated into the comparison. |
| Evidence match | 5.5 | 8.5 | Completed and planned work are no longer conflated. |
| Logic chain | 7.0 | 8.5 | Objectives, methods, outputs and criteria now map directly. |
| Feasibility | 5.0 | 8.0 | Core scope uses the existing validated pipeline; high-risk methods are stretch tasks. |
| Contribution | 7.5 | 8.0 | Contribution is an auditable cross-region extension rather than an overbroad hazard claim. |
| Risk boundaries | 7.5 | 9.0 | Explicit validation gates, stop rules and interpretation limits are included. |
| Language and format | 8.0 | 8.5 | The document is concise, consistent and submission-oriented. |

**Overall:** original 7.1/10; revised 8.5/10.

## Remaining team decisions

- Confirm that all six names and student IDs are spelled exactly as required by UMMoodle.
- Confirm whether the team will keep the current population-normalized regional proxy or later add a gridded 50/100 km exposure model.
- Decide whether the Asia-Pacific headline threshold will remain M >= 4.5 after the Week 2 completeness diagnostics.
- Confirm that the member roles and Wednesday 20:30 meeting schedule reflect the first meeting minutes.
- Before submission, every member should separately upload the same final PDF through their own UMMoodle account.
