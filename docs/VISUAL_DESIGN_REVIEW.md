## 14. Overall visual-design assessment and references

### 01 — Effective visual design
The figure-specific Markdown reviews apply the course checklist to all seven California-only and thirteen regional comparison figure groups. Time series answer temporal questions, histograms show distributions, coordinate plots show recorded spatial concentration, and interval plots keep estimates and uncertainty together. The design follows Cairo's (2019) broader emphasis on interpreting charts with their scales, selections and context in view.

### 02 — Is it truthful?
Readers can inspect exact raw snapshots, query manifests, cleaning exclusions, code, plotted data and exported tables. Figure reviews disclose logarithms, independent panel scales, density normalization, sample selection, confidence intervals and population proxies. Truthfulness does not mean complete or error-free measurement: mixed magnitudes, catalog changes, spatial rectangles and dependence remain explicit limitations.

### 03 — Is it functional?
Each plot has a defined analytical task. Titles, units, region labels, legends and accompanying tables support that task; raw and normalized views answer different questions. The full Notebook contains code, results and interpretation in one order, while PNG/SVG files and offline HTML reports support readers without Jupyter.

### 04 — Is it beautiful?
The intended design uses consistent fonts, white backgrounds, restrained colors, aligned panels and light grids. Labels and legends, and where available line styles or marker shapes, supplement color. Beauty is a reasoned design aim, not a guarantee of accessibility: dense panels should be viewed at full resolution, and the project makes no claim of a formal color-vision or WCAG certification.

### 05 — Is it insightful?
The figures show why the regional comparison requires more than raw event totals: depth distributions differ, catalog choices affect interpretation, earthquake sequences inflate counts under the tested windows, and normalization changes the scale of the contrast. The defensible conclusion concerns recorded seismicity under declared filters; the project does not predict earthquakes or measure hazard, casualties or economic risk.

### References
Cairo, A. (2019). *How charts lie: Getting smarter about visual information*. W. W. Norton & Company. https://wwnorton.co.uk/books/9781324001560-how-charts-lie

Kassis, T., Agarwal, V., He, Y., Patel, D., & Brueckner, A. M. (2026). *Scientific agent skills: A library of procedural knowledge for research agents*. arXiv. https://doi.org/10.48550/arXiv.2609.00065

U.S. Geological Survey. (n.d.). *ANSS comprehensive earthquake catalog (ComCat)*. https://earthquake.usgs.gov/data/comcat/

U.S. Geological Survey. (n.d.). *FDSN event web service*. https://earthquake.usgs.gov/fdsnws/event/1/

The Cairo book metadata were checked against the publisher. The five questions are the assignment's checklist; the figure-specific explanations are this project's own assessment. Scientific Agent Skills informed the visualization audit and is acknowledged above. AI assistance was used to prepare documentation, check code execution and assemble the archive; the team remains responsible for reviewing and submitting the work.


---

#### Visual design review: CA01 — Annual counts

Figure file: `results/figures/01_annual_counts.png`

**01 — Effective visual design** Time-ordered bars show annual counts, while a contrasting line separates the five-year mean from the yearly observations.

**02 — Is it truthful?** The bar axis starts at zero; the centered mean requires five complete years and leaves the ends missing. The line is a descriptive moving average, not a forecast or a fitted regression.

**03 — Is it functional?** Year and event-count labels, a legend and the computed peak-year annotation help readers locate changes and distinguish observations from summaries.

**04 — Is it beautiful?** A restrained teal/rust palette, light grid and clear title keep attention on the data rather than decoration.

**05 — Is it insightful?** Isolated annual peaks and the smoother long-term pattern can be examined together. A peak may reflect a sequence or catalog change and does not establish increased hazard.

---

#### Visual design review: CA02 — Monthly heatmap

Figure file: `results/figures/02_monthly_heatmap.png`

**01 — Effective visual design** A year-by-month grid makes the two time dimensions visible without drawing hundreds of overlapping lines.

**02 — Is it truthful?** The colorbar explicitly identifies logarithmic counts. Empty/zero cells are not evidence that no earthquakes occurred; source coverage remains a limitation.

**03 — Is it functional?** Month labels and the shared colorbar let readers locate unusually active months and compare them within this catalog.

**04 — Is it beautiful?** The sequential light-to-dark palette and aligned cells provide an orderly display without perspective effects.

**05 — Is it insightful?** Clusters of active months can be distinguished from a steady recurring seasonal pattern. The heatmap alone cannot establish seasonality.

---

#### Visual design review: CA03 — Magnitude and depth

Figure file: `results/figures/03_magnitude_depth.png`

**01 — Effective visual design** Separate histograms show the distributions of two different measurements with their own units.

**02 — Is it truthful?** The magnitude count axis is explicitly logarithmic. Negative depths are retained and a zero-depth line is shown; missing depths are excluded without imputation. The stated bins cover the observed values in this supplied catalog.

**03 — Is it functional?** Axis titles distinguish preferred magnitude from depth in kilometres; adjacent panels make the distribution shapes easy to inspect.

**04 — Is it beautiful?** Simple filled bars with fine borders, consistent typography and a white background avoid unnecessary visual detail.

**05 — Is it insightful?** The figure reveals the concentration of smaller events and shallow depths. Mixed magnitude scales and location uncertainty limit physical interpretation.

---

#### Visual design review: CA04 — Spatial distribution

Figure file: `results/figures/04_spatial_distribution.png`

**01 — Effective visual design** A hexbin display reduces point overlap; a separate panel shows larger-event locations, reported depth and a magnitude-size legend.

**02 — Is it truthful?** Longitude/latitude limits state the selected rectangle. The caption discloses that hexagon counts are not area-normalized and that this is not a hazard map. Marker sizes are a visual magnitude key, not earthquake energy.

**03 — Is it functional?** Coordinate axes, colorbars and size examples help readers locate concentrations and interpret the second panel.

**04 — Is it beautiful?** Aligned geographic panels and sequential color scales keep dense spatial information readable.

**05 — Is it insightful?** Recorded events concentrate in particular parts of the study rectangle. The visual does not establish state boundaries, tectonic causes or population risk.

---

#### Visual design review: CA05 — Threshold sensitivity

Figure file: `results/figures/05_threshold_trends.png`

**01 — Effective visual design** Small multiples show the same annual question under three magnitude thresholds instead of hiding the threshold choice.

**02 — Is it truthful?** Each panel has its own labelled count scale with a zero baseline. Its trend interval is an exploratory HAC confidence interval, not a future-count prediction interval.

**03 — Is it functional?** The threshold titles and matched year range help readers check whether a trend depends on smaller earthquakes.

**04 — Is it beautiful?** Repeated panel structure and restrained colors reduce the effort required to read each series.

**05 — Is it insightful?** The reader can assess how sensitive the apparent trend is to the magnitude cutoff. Differences may reflect monitoring or clustering as well as seismic activity.

---

#### Visual design review: CA06 — Catalog quality

Figure file: `results/figures/06_catalog_quality.png`

**01 — Effective visual design** Time series show missingness, while a stacked share plot shows changes in the composition of magnitude measurements.

**02 — Is it truthful?** Both panels explicitly use percentages. Missing optional fields remain missing rather than being replaced by zero measurements, and magnitude types are not silently converted to a common scale.

**03 — Is it functional?** Legends identify the fields and magnitude types, making data-quality changes visible before interpreting trends.

**04 — Is it beautiful?** The aligned year axes, light grid and simple area boundaries organize several series without decorative effects.

**05 — Is it insightful?** Changes in measurement coverage or magnitude-type composition warn that a change in recorded counts may partly reflect catalog practices.

---

#### Visual design review: CA07 — Early and recent periods

Figure file: `results/figures/07_period_comparison.png`

**01 — Effective visual design** A box plot plus annual observations shows spread, while an interval plot shows the estimated mean difference.

**02 — Is it truthful?** Both windows contain 11 years. All annual observations are overlaid even though duplicate box-plot outlier symbols are suppressed. The Welch 95% interval uses years as units and depends on approximate independence.

**03 — Is it functional?** Period labels, individual points and a zero-difference reference let readers compare distributions and uncertainty.

**04 — Is it beautiful?** A pale box fill and sparse interval panel leave the observations and uncertainty prominent.

**05 — Is it insightful?** The visual separates a shift in average recorded counts from year-to-year variation; an interval crossing zero is not proof of equivalence.

---

#### Visual design review: AP01 — Common-threshold annual counts

Figure file: `results/asia_pacific_comparison/figures/01_annual_counts_common_threshold.png`

**01 — Effective visual design** Two count panels preserve absolute values and an indexed panel supports comparison of relative annual departures.

**02 — Is it truthful?** Both regions use the same source, years and M≥4.5 rule. Absolute-count panels use different labelled vertical scales; the index is count divided by the regional mean times 100, not an equal absolute event rate.

**03 — Is it functional?** Region titles, year axes, legends and the index reference at 100 identify the question answered by each panel.

**04 — Is it beautiful?** Consistent regional colors, aligned panels and a short source footer provide a clear visual hierarchy.

**05 — Is it insightful?** Asia-Pacific has more recorded events in this much larger selection, while the index reveals within-region fluctuations. Raw totals cannot rank regional hazard.

---

#### Visual design review: AP02 — Regional monthly heatmaps

Figure file: `results/asia_pacific_comparison/figures/02_monthly_heatmaps.png`

**01 — Effective visual design** Matching year-month grids allow readers to examine the timing of recorded activity within each region.

**02 — Is it truthful?** Color represents log(1 + recorded count), so zero is defined. Each region has a separately scaled colorbar; equal colors across regions do not imply equal counts.

**03 — Is it functional?** Separate region labels and colorbars make the within-region lookup task explicit.

**04 — Is it beautiful?** The two aligned rectangular grids use a consistent sequential palette and uncluttered labels.

**05 — Is it insightful?** The heatmaps reveal concentrated months and years, which can reflect earthquake sequences. They do not alone demonstrate periodic behavior.

---

#### Visual design review: AP03 — Regional spatial distributions

Figure file: `results/asia_pacific_comparison/figures/03_spatial_distributions.png`

**01 — Effective visual design** Hexagons summarize dense event coordinates without obscuring them beneath overlapping symbols.

**02 — Is it truthful?** The maps are longitude-latitude coordinate plots with regional bounds, not equal-area projections. Log-count colorbars and separate spatial scales prevent interpreting hexagon counts as a common per-area hazard measure.

**03 — Is it functional?** Region titles and coordinate axes help readers locate recorded concentrations; each colorbar explains its panel.

**04 — Is it beautiful?** A sequential viridis palette and simple panel framing keep dense patterns visible.

**05 — Is it insightful?** Recorded spatial concentration differs across the two selections. Explaining a concentration requires external geological evidence, and these panels do not measure risk.

---

#### Visual design review: AP04 — Regional magnitude and depth distributions

Figure file: `results/asia_pacific_comparison/figures/04_magnitude_depth_distributions.png`

**01 — Effective visual design** A two-by-two histogram layout separates region and measurement while using common bin definitions for each measurement.

**02 — Is it truthful?** The y-axes are probability densities, not raw counts or percentages: density integrates to one over the displayed bins. Depth is restricted to −10–700 km, covering this supplied sample; preferred magnitude types remain mixed.

**03 — Is it functional?** Titles identify both region and variable; units and density labels support comparison of distribution shape despite unequal sample sizes.

**04 — Is it beautiful?** Consistent regional colors, shared panel structure and plain backgrounds avoid visual clutter.

**05 — Is it insightful?** The Asia-Pacific sample extends to much greater depths, whereas California is concentrated at shallow depths. This is a catalog description, not a causal test.

---

#### Visual design review: AP05 — Regional threshold sensitivity

Figure file: `results/asia_pacific_comparison/figures/05_threshold_sensitivity.png`

**01 — Effective visual design** Several labelled magnitude thresholds are shown over the same years in a separate panel for each region.

**02 — Is it truthful?** M≥4.5, M≥5.0 and M≥5.5 share the same source and regional boundaries. Count scales differ between regions, and stricter thresholds do not remove aftershocks.

**03 — Is it functional?** The legends and zero-based count axes let readers assess whether annual features persist when smaller events are excluded.

**04 — Is it beautiful?** Simple line traces and repeated panel formatting keep threshold comparisons readable.

**05 — Is it insightful?** The figure tests how strongly an apparent temporal pattern depends on magnitude selection; it does not certify completeness or reveal causation.

---

#### Visual design review: AP06 — Regional catalog quality

Figure file: `results/asia_pacific_comparison/figures/06_catalog_quality.png`

**01 — Effective visual design** A grid separates missing-depth rates from magnitude-type composition for each region.

**02 — Is it truthful?** Axes explicitly show shares, and a zero missing-depth rate refers only to the downloaded sample. No missing value is invented or filled to improve the chart.

**03 — Is it functional?** Region/variable titles and composition legends help readers check data quality before comparing distributions.

**04 — Is it beautiful?** The repeated layout and light grid organize the diagnostic information, while explicit zero-missingness annotations prevent an apparently blank panel.

**05 — Is it insightful?** Complete depth fields in this sample do not imply precise depths. Changing magnitude-type shares remain a reason for caution in cross-decade comparisons.

---

#### Visual design review: AP07 — California catalog reconciliation

Figure file: `results/asia_pacific_comparison/figures/07_california_catalog_reconciliation.png`

**01 — Effective visual design** Bar charts compare mutually defined match statuses and identify which recorded fields changed.

**02 — Is it truthful?** The bars start at zero and carry numeric labels, including zero categories. Matches use event identifiers under the common M≥4.5 rule; the old and fresh catalogs are compared rather than appended.

**03 — Is it functional?** Direct count labels expose small differences that would otherwise be hard to see next to the large matched category.

**04 — Is it beautiful?** Two simple panels, restrained colors and rotated category labels keep long status names readable.

**05 — Is it insightful?** The comparison finds the same event identifiers with one revised magnitude, illustrating a catalog revision rather than an additional earthquake.

---

#### Visual design review: AP08 — Deep-event share and median depth

Figure file: `results/asia_pacific_comparison/figures/08_deep_event_comparison.png`

**01 — Effective visual design** A percentage panel compares deep-event prevalence and a separate kilometre panel compares typical depth.

**02 — Is it truthful?** Deep means reported depth >70 km; the denominator is records with available depth. Error bars are Wilson 95% intervals for catalog proportions, not individual depth uncertainty. Zero observed deep events does not prove impossibility.

**03 — Is it functional?** Sample-size labels, percentages, units and region names make both summaries directly interpretable.

**04 — Is it beautiful?** Simple bars, consistent regional colors and short numeric labels emphasize the two comparisons.

**05 — Is it insightful?** Asia-Pacific contains a substantial deep-event component absent from the selected California sample. This supports a depth-distribution comparison, not a prediction or risk ranking.

---

#### Visual design review: AP09 — Regional period comparisons

Figure file: `results/asia_pacific_comparison/figures/09_period_comparisons.png`

**01 — Effective visual design** Box plots with annual observations show within-period variation; a forest panel shows mean differences and uncertainty.

**02 — Is it truthful?** The main windows are pre-specified 1990–2000 and 2013–2023. The full-period split is separately labelled; annual observations are retained, and the Welch intervals do not correct sequence dependence or catalog changes.

**03 — Is it functional?** Period labels, regional panels and the zero-difference line help readers inspect the size and uncertainty of each comparison.

**04 — Is it beautiful?** Pale boxes, modest jitter and a sparse interval panel make observations and estimates easy to distinguish.

**05 — Is it insightful?** The plot shows whether early/recent differences are consistent across period definitions. These descriptive changes do not establish changes in tectonic hazard.

---

#### Visual design review: AP10 — Magnitude of completeness

Figure file: `results/asia_pacific_comparison/figures/10_magnitude_completeness.png`

**01 — Effective visual design** Frequency–magnitude curves show the estimator context, while period panels show Mc estimates and sampling intervals.

**02 — Is it truthful?** The log frequency axes, 0.1-magnitude bins and Mc rule are stated. Lower-magnitude M3.5–4.49 slices avoid forcing Mc to the M4.5 cutoff; bootstrap intervals do not cover all catalog or method uncertainty.

**03 — Is it functional?** Distinct reference line styles separate estimated Mc from the common analysis threshold, and period labels expose temporal variation.

**04 — Is it beautiful?** A regular two-by-two layout and restrained reference lines keep the methodological comparison readable.

**05 — Is it insightful?** The full-period estimates lie below the common M4.5 threshold, but period and method sensitivity still matter. Maximum curvature is not proof of complete detection.

---

#### Visual design review: AP11 — b-values and frequency–magnitude curves

Figure file: `results/asia_pacific_comparison/figures/11_b_values.png`

**01 — Effective visual design** An estimate-and-interval panel is paired with frequency–magnitude curves so the summary can be read beside its distribution.

**02 — Is it truthful?** Each b-value uses the regional Mc, binned Aki–Utsu estimation and an approximate Shi–Bolt 95% interval. Curves use a labelled logarithmic count axis; mixed magnitude types and dependent events limit inference.

**03 — Is it functional?** Marker shapes distinguish raw and background estimates, while line styles and legends identify each catalog curve.

**04 — Is it beautiful?** Sparse error bars and clear panel separation keep uncertainty and the distribution shapes visible.

**05 — Is it insightful?** Declustering changes the estimated magnitude–frequency relationship. Similar estimates or overlapping intervals do not establish identical tectonic processes.

---

#### Visual design review: AP12 — Raw and declustered annual counts

Figure file: `results/asia_pacific_comparison/figures/12_declustered_annual_counts.png`

**01 — Effective visual design** Raw and Gardner–Knopoff background series are overlaid within each region, preserving the original annual counts.

**02 — Is it truthful?** Both series use the common threshold and years. The method is explicitly a window-based sensitivity analysis; its Southern California windows need not transfer equally well to Asia-Pacific.

**03 — Is it functional?** Separate region titles, labelled count axes and the raw/background legend support comparison within each panel.

**04 — Is it beautiful?** A lighter raw line and darker background line provide a clear visual hierarchy without adding decorative elements.

**05 — Is it insightful?** Many events are removed under the chosen windows, showing how strongly recorded counts depend on earthquake sequences. The removed share is method-dependent, not a definitive causal classification.

---

#### Visual design review: AP13 — Raw and normalized rates

Figure file: `results/asia_pacific_comparison/figures/13_normalized_rates.png`

**01 — Effective visual design** Three adjacent panels distinguish raw counts, area-normalized rates and population-normalized rates.

**02 — Is it truthful?** The raw-count axis is logarithmic and numeric values are labelled. Area includes land and ocean; population is an area-weighted proxy. These denominators do not measure shaking, casualties or individual exposure.

**03 — Is it functional?** Panel titles state the rate denominator and marker shapes distinguish raw/background catalogs. Lines link discrete regional categories only as comparison guides, not as a continuous geographic trend.

**04 — Is it beautiful?** Aligned regional positions, short value labels and a consistent legend make the three definitions easy to compare.

**05 — Is it insightful?** Normalization substantially changes the size of the regional contrast, showing why raw counts alone are insufficient. The normalized rates still cannot rank regional hazard or risk.
