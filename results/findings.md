# Analysis findings

This analysis uses five local historical CSV snapshots, with times aggregated in UTC. The study area is the rectangle spanning 32–43°N and 125–113°W. "California region" refers to California and surrounding areas. No California state polygon was applied, and the original download selection has not been independently certified.

## Data quality

The raw files contain 60,332 records. Validation retains 60,332 records and excludes 0. Checks cover event type, magnitude threshold, time, coordinates and event IDs. Negative reported depths are retained and flagged (4,211 records). Missing optional uncertainty fields remain missing rather than being replaced with zero or mean values.

The final calendar day of each partition has no observations: 1994-12-31, 2000-12-31, 2010-12-31, 2017-12-31, 2023-12-31. This common pattern suggests a possible download end-time issue. The original query parameters are unavailable, so missing downloads cannot be confirmed from these files alone. No events were invented, and zero observations are not treated as certified zero earthquakes.

## Changes over time

Annual recorded counts range from 805 to 7,384. The three highest years are 1992 (7,384 records), 2010 (4,711 records), 2019 (3,730 records). Concentrated activity in individual years does not establish a sustained increase. The centered five-year mean uses full windows only, with no values imputed at either end.

## Magnitude and depth

Recorded magnitudes range from 2.5 to 7.3, with an overall mean of 2.922. Preferred magnitudes mix several magType scales and have not been homogenized. Changes in their mean are descriptive and cannot be interpreted as changes in total released energy.

## Comparison of two periods

The periods 1990–2000 and 2013–2023 each contain 11 annual observations. The early-period mean is 2,276.4 records per year, compared with 1,505.5 in the recent period. The recent-minus-early difference is -770.9 records per year. Its Welch 95% interval is [-2,070.4, 528.5], with exploratory p = 0.225. The t statistic uses recent minus early, so its sign is opposite to the original Notebook while its p value is unchanged.

The interval includes zero. Under this model and the conventional 0.05 threshold, the mean difference is not statistically significant. This does not establish equivalence. Dependence between years and changes in catalog coverage remain possible limitations.

## Long-term trend and sensitivity

An exploratory linear trend is fitted to annual M≥2.5 counts, using HAC standard errors with lag 3. The estimated slope is -28.64 events/year², with a 95% interval of [-74.79, 17.51] and exploratory p = 0.215. Results for M≥3 and M≥4, and HAC lags 1, 3 and 5, are also exported to show sensitivity to magnitude thresholds and error assumptions.

This model describes linear changes in recorded counts. It does not decluster aftershocks, model detection capability or homogenize magnitude scales. HAC does not replace those steps. Multiple exploratory comparisons have not been adjusted for multiplicity; the smallest p value must not be selected as a definitive finding.

## Interpreting the spatial and monthly figures

The coordinate plots show where observations concentrate. They provide neither administrative boundaries, equal-area event densities nor seismic hazard estimates. The monthly heatmap shows when recorded activity concentrates. A single earthquake sequence can produce a monthly peak, so this figure does not establish seasonal causation.

## Conclusion

The local snapshot shows substantial annual variability and several pronounced peaks. The original statements about a sustained recent increase and a mean magnitude near 3.1 should be replaced with the computed results above. Further research should first preserve the complete download parameters, verify partition end dates, define whether state boundaries are required, and assess catalog completeness and aftershock clustering before addressing causes or prediction.
