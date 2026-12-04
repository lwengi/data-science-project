# CISC7204 Team 3 — Five-Minute Proposal Video Guide

## Video objective

Introduce the research question, datasets, analysis plan, expected visual outputs, team responsibilities and project schedule. The video should explain the proposal rather than demonstrate every line of code.

## Recommended five-minute structure

### 0:00–0:25 — Title and team

- Show the project title: *Comparative Earthquake Catalog Analysis: California Region and Asia-Pacific, 1990–2023*.
- State the course, Team 3 and the six members.
- Opening line: “Our project compares recorded earthquake activity in a defined California-region box and an Asia-Pacific box from 1990 to 2023.”

### 0:25–1:00 — Research question and motivation

- State the research question in plain language.
- Explain why a table of event records alone is insufficient.
- Emphasise that catalog coverage, magnitude thresholds and magnitude types can affect apparent regional differences.
- State that the study is descriptive and comparative, not an earthquake-prediction model.

### 1:00–1:40 — Regions and datasets

- Show a simple map with the two analytical rectangles.
- California region: 32–43°N and 125–113°W.
- Asia-Pacific region: 45°S–55°N and 60–180°E.
- Introduce USGS ComCat as the main comparable source and NCEDC/SCEDC as California cross-check sources.
- Mention the 1990–2023 period and that query parameters, access dates, row counts and file hashes will be recorded.

### 1:40–2:35 — Data preparation and analysis

- Clean and validate time, coordinates, magnitude, depth, event type and event IDs.
- Use event IDs for de-duplication; do not automatically delete nearby events only because they occur close together.
- Use a common magnitude threshold for the headline comparison, initially considering M ≥ 4.5, and repeat the analysis at adjacent thresholds.
- Compare annual/monthly recorded counts, magnitude distributions, focal-depth distributions, epicentre patterns and temporal changes.
- If the core analysis passes validation, optionally examine magnitude of completeness, b-values and declustering.

### 2:35–3:20 — Visualisation and expected findings

- Show mock-ups or examples of the planned outputs:
  - two-region epicentre maps;
  - annual earthquake-count lines;
  - monthly heatmaps;
  - magnitude and depth distributions;
  - magnitude-type/data-quality panels;
  - threshold-sensitivity comparisons.
- Explain that every visual will state the region, period, threshold, units and source.
- Do not announce a conclusion before the comparative data have been analysed.

### 3:20–4:15 — Team responsibilities

- IAO HOU IP: Team Coordinator.
- LEI WENG I: Scribe.
- WANG XUYANG: Project Analyst.
- LAM CHI HANG: Liaison and Progress Tracker.
- CHEN CHOUCHAK: Quality Reviewer.
- CHENG SHICHUAN: Reporter and Project Developer.
- Briefly explain that major outputs will receive a second-person check and that decisions and actions will be recorded in meeting minutes.

### 4:15–4:45 — Timeline and success criteria

- State that the proposal PDF is due on 5 November 2026.
- Summarise the four implementation weeks: data verification/acquisition, cleaning and core comparison, visualisation and sensitivity analysis, then independent rerun and final packaging.
- Success means reproducible notebooks, auditable data provenance, consistent regional comparison rules, readable figures and conclusions that do not overstate prediction or causality.

### 4:45–5:00 — Closing

- Closing line: “The project will show both the regional earthquake patterns recorded by the catalogs and the data-quality limitations that must be considered when interpreting those differences.”
- End with the project title, member names and data-source acknowledgements.

## Recording checklist

- Keep the finished video close to five minutes.
- Use large text and no more than six or seven slides.
- Display sources on the relevant slide and add a final APA reference slide.
- Use the same colours for California and Asia-Pacific throughout.
- Do not show unverified results as final findings.
- Check that voices are audible, maps and charts are readable, and the exported MP4 plays correctly before upload.
- If ChatGPT was used to help structure the proposal or video, include the same AI-use disclosure shown in the proposal.
