"""Append the proposal-aligned Asia-Pacific extension to the project notebook."""

from __future__ import annotations

import json
import hashlib
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK = ROOT / "notebooks" / "CA_Earthquake_Improved.ipynb"
if not NOTEBOOK.is_file():
    NOTEBOOK = ROOT / "CA_Earthquake_Improved.ipynb"
TAG = "asia-pacific-extension"


def cell(cell_type: str, source: str) -> dict:
    item = {
        "id": hashlib.sha1((cell_type + "\n" + source).encode("utf-8")).hexdigest()[:12],
        "cell_type": cell_type,
        "metadata": {"tags": [TAG]},
        "source": [line + "\n" for line in source.rstrip().splitlines()],
    }
    if cell_type == "code":
        item.update({"execution_count": None, "outputs": []})
    return item


def main() -> None:
    notebook = json.loads(NOTEBOOK.read_text(encoding="utf-8"))
    notebook["cells"] = [
        c for c in notebook["cells"]
        if TAG not in c.get("metadata", {}).get("tags", [])
    ]
    for existing in notebook["cells"]:
        source = "".join(existing.get("source", []))
        if existing.get("cell_type") == "code" and "candidates = [Path.cwd()" in source:
            replacement = '''import sys
from IPython.display import display, Markdown, Image

search_starts = [Path.cwd(), Path.cwd().parent]
candidates = []
for start in search_starts:
    candidates.extend([start, *start.parents])
ROOT = next((p.resolve() for p in candidates if (p / "config.json").is_file()
             and (p / "data" / "raw").is_dir()), None)
if ROOT is None:
    raise FileNotFoundError("Open the Notebook from inside the project folder and ensure config.json and data/raw are present.")
print("Project:", ROOT)
print("Python:", platform.python_version())
print("pandas:", pd.__version__, "numpy:", np.__version__)
print("matplotlib:", matplotlib.__version__, "scipy:", __import__("scipy").__version__)
print("statsmodels:", __import__("statsmodels").__version__)
'''
            existing["source"] = [line + "\n" for line in replacement.rstrip().splitlines()]
            break

    cells = [
        cell("markdown", r"""
## 12. Asia-Pacific Extension (NEW)

This proposal-aligned extension compares the California region with the wider Asia-Pacific region using a source-consistent catalog selection. Both regions use fresh USGS ComCat extracts for 1990–2023, earthquake events only, and a shared headline threshold of M≥4.5. The California rectangle is 32–43°N, 125–113°W; the Asia-Pacific rectangle is 45°S–55°N, 60–180°E.

The common threshold and source make the comparison more defensible than combining catalogs with different detection limits. Counts are still descriptive: the regions have very different areas and tectonic settings, aftershocks are retained, magnitude types are mixed, and recorded events are not equivalent to seismic hazard or risk. Original California M≥2.5 results remain unchanged in Sections 1–11.
"""),
        cell("code", r"""
EXT_CONFIG = config["asia_pacific_extension"]
EXT_RAW = ROOT / "data" / "raw" / "usgs_comcat"
EXT_PROCESSED = ROOT / "data" / "processed"
EXT_RESULTS = ROOT / "results" / "asia_pacific_comparison"
EXT_FIGURES = EXT_RESULTS / "figures"
EXT_TABLES = EXT_RESULTS / "tables"
for directory in (EXT_PROCESSED, EXT_FIGURES, EXT_TABLES):
    directory.mkdir(parents=True, exist_ok=True)

def load_usgs_region(region_name: str, spec: dict) -> pd.DataFrame:
    # Load the exact annual USGS files required by the extension.
    expected_years = list(range(EXT_CONFIG["start_year"], EXT_CONFIG["end_year"] + 1))
    folder = EXT_RAW / spec["folder"]
    files = [folder / f"{year}.csv" for year in expected_years]
    missing_files = [path.name for path in files if not path.is_file()]
    if missing_files:
        raise FileNotFoundError(f"{region_name}: missing annual files {missing_files}")
    frames = []
    for year, path in zip(expected_years, files):
        frame = pd.read_csv(path, dtype={"id": "string"}, low_memory=False)
        frame["source_file"] = path.relative_to(ROOT).as_posix()
        frame["source_year"] = year
        frames.append(frame)
    df = pd.concat(frames, ignore_index=True)
    for name in NUMERIC:
        if name in df:
            df[name] = pd.to_numeric(df[name], errors="coerce")
    df["time"] = pd.to_datetime(df["time"], utc=True, errors="coerce", format="ISO8601")
    df["updated"] = pd.to_datetime(df["updated"], utc=True, errors="coerce", format="ISO8601")
    df["type"] = df["type"].astype("string").str.lower()
    df["id"] = df["id"].astype("string").str.strip()
    start = pd.Timestamp(f'{EXT_CONFIG["start_year"]}-01-01', tz="UTC")
    end = pd.Timestamp(f'{EXT_CONFIG["end_year"] + 1}-01-01', tz="UTC")
    valid = (
        df["id"].notna()
        & df["time"].between(start, end, inclusive="left")
        & df["type"].eq("earthquake")
        & df["mag"].ge(EXT_CONFIG["headline_min_magnitude"])
        & df["latitude"].between(spec["min_latitude"], spec["max_latitude"])
        & df["longitude"].between(spec["min_longitude"], spec["max_longitude"])
    )
    df = (df.loc[valid]
          .sort_values("updated", ascending=False, na_position="last", kind="stable")
          .drop_duplicates("id", keep="first")
          .sort_values(["time", "id"])
          .reset_index(drop=True))
    df["region"] = region_name
    df["year"] = df["time"].dt.year
    df["month"] = df["time"].dt.month
    df["flag_missing_depth"] = df["depth"].isna()
    df["flag_negative_depth"] = df["depth"].lt(0)
    if df.empty:
        raise ValueError(f"{region_name}: no valid events remain")
    return df

regional_frames = {
    name: load_usgs_region(name, spec)
    for name, spec in EXT_CONFIG["regions"].items()
}
comparison_catalog = pd.concat(regional_frames.values(), ignore_index=True)
extension_overview = comparison_catalog.groupby("region").agg(
    records=("id", "size"),
    first_event_utc=("time", "min"),
    last_event_utc=("time", "max"),
    minimum_magnitude=("mag", "min"),
    maximum_magnitude=("mag", "max"),
    median_depth_km=("depth", "median"),
    unique_event_ids=("id", "nunique"),
)
display(extension_overview)
"""),
        cell("markdown", r"""
### 12.1 Download audit and data-quality checks

The downloader stores one verified annual CSV per region to avoid the USGS service row limit. The manifest records each query URL, expected and downloaded row counts, byte size, SHA-256 hash, and access time. The analysis never appends the original M≥2.5 California snapshots to these M≥4.5 comparison extracts.
"""),
        cell("code", r"""
manifest_path = ROOT / "data" / "manifests" / "catalog_query_manifest.csv"
download_manifest = pd.read_csv(manifest_path)
download_audit = download_manifest.groupby("region").agg(
    annual_files=("relative_path", "count"),
    downloaded_rows=("downloaded_rows", "sum"),
    expected_rows=("expected_count", "sum"),
    first_year=("year", "min"),
    last_year=("year", "max"),
)
download_audit["row_count_match"] = download_audit["downloaded_rows"].eq(download_audit["expected_rows"])
assert download_audit["annual_files"].eq(34).all()
assert download_audit["row_count_match"].all()
assert comparison_catalog["id"].notna().all()
assert comparison_catalog.groupby("region")["id"].apply(lambda values: values.is_unique).all()
display(download_audit)
"""),
        cell("markdown", r"""
### 12.2 Regional summaries and exploratory trend estimates

Annual and monthly counts are computed on a complete 1990–2023 grid. Exploratory linear slopes use HAC standard errors with lag 3. These models summarize recorded counts; they do not correct for aftershock dependence, changing catalog practices, unequal region size, or differences in exposed population.
"""),
        cell("code", r"""
EXT_YEARS = pd.Index(range(EXT_CONFIG["start_year"], EXT_CONFIG["end_year"] + 1), name="year")

def regional_summaries(catalog: pd.DataFrame):
    annual_parts, monthly_parts = [], []
    for region, frame in catalog.groupby("region", sort=False):
        annual = frame.groupby("year").agg(
            count=("id", "size"), mean_magnitude=("mag", "mean"),
            median_magnitude=("mag", "median"), max_magnitude=("mag", "max"),
            median_depth_km=("depth", "median"),
        ).reindex(EXT_YEARS)
        annual["count"] = annual["count"].fillna(0).astype(int)
        for threshold in EXT_CONFIG["magnitude_thresholds"]:
            column = f"count_m{threshold:g}".replace(".", "_")
            annual[column] = (frame.loc[frame["mag"].ge(threshold)]
                              .groupby("year").size().reindex(EXT_YEARS, fill_value=0))
        annual["region"] = region
        annual_parts.append(annual.reset_index())
        grid = pd.MultiIndex.from_product([EXT_YEARS, range(1, 13)], names=["year", "month"])
        monthly = frame.groupby(["year", "month"]).size().reindex(grid, fill_value=0).rename("count").reset_index()
        monthly["region"] = region
        monthly_parts.append(monthly)
    return pd.concat(annual_parts, ignore_index=True), pd.concat(monthly_parts, ignore_index=True)

extension_annual, extension_monthly = regional_summaries(comparison_catalog)
assert int(extension_annual["count"].sum()) == len(comparison_catalog)
assert int(extension_monthly["count"].sum()) == len(comparison_catalog)

def extension_trends(annual: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for region, part in annual.groupby("region", sort=False):
        years = part["year"].to_numpy(dtype=float)
        design = sm.add_constant(years - years.mean())
        for threshold in EXT_CONFIG["magnitude_thresholds"]:
            column = f"count_m{threshold:g}".replace(".", "_")
            fit = sm.OLS(part[column].to_numpy(dtype=float), design).fit(
                cov_type="HAC", cov_kwds={"maxlags": 3}, use_t=True)
            interval = np.asarray(fit.conf_int())[1]
            rows.append({
                "region": region, "minimum_magnitude": threshold,
                "n_years": len(part), "hac_lag": 3,
                "mean_annual_count": float(part[column].mean()),
                "slope_events_per_year_per_year": float(fit.params[1]),
                "slope_ci95_low": float(interval[0]),
                "slope_ci95_high": float(interval[1]),
                "p_value_exploratory": float(fit.pvalues[1]),
            })
    return pd.DataFrame(rows)

extension_trend_table = extension_trends(extension_annual)
display(extension_annual.groupby("region")["count"].describe().round(2))
display(extension_trend_table.round(4))
"""),
        cell("markdown", r"""
### 12.3 Figure 1 — annual recorded counts

The first two panels use region-specific vertical scales because Asia-Pacific contains far more events. The indexed panel sets each region's 1990–2023 mean to 100, making relative departures visible without implying equal absolute activity.
"""),
        cell("code", r"""
extension_figure_paths = {}

def save_extension_figure(fig, name: str):
    fig.savefig(EXT_FIGURES / f"{name}.png", dpi=220, bbox_inches="tight", facecolor="white")
    fig.savefig(EXT_FIGURES / f"{name}.svg", bbox_inches="tight", facecolor="white")
    extension_figure_paths[name] = EXT_FIGURES / f"{name}.png"
    plt.show()
    plt.close(fig)

region_colors = {"California region": PALETTE["rust"], "Asia-Pacific": PALETTE["teal"]}
fig, axes = plt.subplots(1, 3, figsize=(15, 4.8), layout="constrained")
for ax, region in zip(axes[:2], EXT_CONFIG["regions"]):
    part = extension_annual.loc[extension_annual["region"].eq(region)]
    ax.plot(part["year"], part["count"], ".-", color=region_colors[region], lw=1.5)
    ax.set(title=region, xlabel="Year (UTC)", ylabel="Recorded M≥4.5 events", ylim=(0, None))
for region, part in extension_annual.groupby("region", sort=False):
    indexed = part["count"] / part["count"].mean() * 100
    axes[2].plot(part["year"], indexed, ".-", label=region, color=region_colors[region], lw=1.4)
axes[2].axhline(100, color=PALETTE["gray"], ls="--", lw=1)
axes[2].set(title="Relative annual count", xlabel="Year (UTC)", ylabel="Index (regional mean = 100)")
axes[2].legend(frameon=False)
save_extension_figure(fig, "01_annual_counts_common_threshold")
"""),
        cell("markdown", r"""
### 12.4 Figure 2 — monthly count patterns

Color encodes log(1 + count) separately for each region, so colors should not be compared as equal absolute counts across panels. Peaks can reflect individual earthquake sequences and do not establish seasonality.
"""),
        cell("code", r"""
fig, axes = plt.subplots(1, 2, figsize=(15, 7), layout="constrained")
for ax, region in zip(axes, EXT_CONFIG["regions"]):
    matrix = (extension_monthly.loc[extension_monthly["region"].eq(region)]
              .pivot(index="year", columns="month", values="count").sort_index())
    image = ax.imshow(np.log1p(matrix.to_numpy()), aspect="auto", origin="lower", cmap="mako" if "mako" in plt.colormaps() else "viridis")
    ax.set(title=region, xlabel="Month", ylabel="Year (UTC)", xticks=np.arange(12), xticklabels=np.arange(1, 13))
    positions = np.arange(0, len(matrix), 5)
    ax.set_yticks(positions, matrix.index.to_numpy()[positions])
    colorbar = fig.colorbar(image, ax=ax, shrink=0.88)
    colorbar.set_label("log(1 + recorded events)")
save_extension_figure(fig, "02_monthly_heatmaps")
"""),
        cell("markdown", r"""
### 12.5 Figure 3 — spatial distributions

Hexagons summarize event-coordinate density within each rectangular study region. Coordinates are not projected to equal area, no administrative or tectonic boundary is drawn, and the figure is not a hazard map.
"""),
        cell("code", r"""
fig, axes = plt.subplots(1, 2, figsize=(15, 5.5), layout="constrained")
for ax, region in zip(axes, EXT_CONFIG["regions"]):
    frame = regional_frames[region]
    hb = ax.hexbin(frame["longitude"], frame["latitude"], gridsize=45, mincnt=1,
                   bins="log", cmap="viridis", linewidths=0.1)
    ax.set(title=region, xlabel="Longitude (degrees)", ylabel="Latitude (degrees)")
    colorbar = fig.colorbar(hb, ax=ax, shrink=0.88)
    colorbar.set_label("Recorded events per hexagon (log scale)")
save_extension_figure(fig, "03_spatial_distributions")
"""),
        cell("markdown", r"""
### 12.6 Figure 4 — magnitude and reported-depth distributions

Histograms show within-region proportions, not raw counts. Preferred magnitude types are mixed. Reported depth depends on location methods and reference datums, so these distributions are descriptive.
"""),
        cell("code", r"""
fig, axes = plt.subplots(2, 2, figsize=(14, 9), layout="constrained")
for column, region in enumerate(EXT_CONFIG["regions"]):
    frame = regional_frames[region]
    axes[0, column].hist(frame["mag"].dropna(), bins=np.arange(4.5, 9.6, 0.1), density=True,
                         color=region_colors[region], alpha=0.85)
    axes[0, column].set(title=f"{region}: magnitude", xlabel="Preferred magnitude", ylabel="Density")
    depth = frame.loc[frame["depth"].between(-10, 700), "depth"].dropna()
    axes[1, column].hist(depth, bins=np.arange(-10, 710, 10), density=True,
                         color=region_colors[region], alpha=0.85)
    axes[1, column].set(title=f"{region}: reported depth", xlabel="Depth (km)", ylabel="Density")
save_extension_figure(fig, "04_magnitude_depth_distributions")
"""),
        cell("markdown", r"""
### 12.7 Figure 5 — magnitude-threshold sensitivity

M≥4.5, M≥5.0 and M≥5.5 use identical time and spatial selections within each region. Higher thresholds reduce sensitivity to smaller-event detection and catalog changes, but do not remove aftershock clustering.
"""),
        cell("code", r"""
fig, axes = plt.subplots(1, 2, figsize=(15, 5), layout="constrained")
threshold_colors = [PALETTE["teal"], PALETTE["navy"], PALETTE["rust"]]
for ax, region in zip(axes, EXT_CONFIG["regions"]):
    part = extension_annual.loc[extension_annual["region"].eq(region)]
    for threshold, color in zip(EXT_CONFIG["magnitude_thresholds"], threshold_colors):
        column = f"count_m{threshold:g}".replace(".", "_")
        ax.plot(part["year"], part[column], label=f"M≥{threshold:g}", color=color, lw=1.5)
    ax.set(title=region, xlabel="Year (UTC)", ylabel="Recorded events", ylim=(0, None))
    ax.legend(frameon=False)
save_extension_figure(fig, "05_threshold_sensitivity")
"""),
        cell("markdown", r"""
### 12.8 Figure 6 — catalog composition and missing-depth checks

Magnitude-type composition and missing-depth rates can change over time. These measurement characteristics are shown to discourage overinterpretation of cross-decade differences.
"""),
        cell("code", r"""
fig, axes = plt.subplots(2, 2, figsize=(15, 9), layout="constrained")
for column, region in enumerate(EXT_CONFIG["regions"]):
    frame = regional_frames[region]
    missing_rate = frame["depth"].isna().groupby(frame["year"]).mean().reindex(EXT_YEARS, fill_value=0) * 100
    axes[0, column].plot(missing_rate.index, missing_rate.values, color=region_colors[region], lw=1.7)
    axes[0, column].set(title=f"{region}: missing depth", xlabel="Year", ylabel="Records (%)", ylim=(0, max(1, missing_rate.max() * 1.1)))
    if missing_rate.max() == 0:
        axes[0, column].text(0.5, 0.5, "No missing depth values", transform=axes[0, column].transAxes,
                             ha="center", va="center", color=PALETTE["gray"], fontsize=11)
    mag_types = (frame.assign(magType=frame["magType"].fillna("unknown"))
                 .groupby(["year", "magType"]).size().unstack(fill_value=0).reindex(EXT_YEARS, fill_value=0))
    top = mag_types.sum().nlargest(4).index
    shares = mag_types.div(mag_types.sum(axis=1).replace(0, np.nan), axis=0).fillna(0) * 100
    selected = shares[top].copy()
    selected["other / unknown"] = 100 - selected.sum(axis=1)
    axes[1, column].stackplot(selected.index, selected.to_numpy().T, labels=selected.columns)
    axes[1, column].set(title=f"{region}: preferred magnitude types", xlabel="Year", ylabel="Share (%)", ylim=(0, 100))
    axes[1, column].legend(frameon=False, fontsize=8, ncol=3, loc="upper left")
save_extension_figure(fig, "06_catalog_quality")
"""),
        cell("markdown", r"""
### 12.9 Export extension data, tables and computed findings

Only data actually read by the Notebook are retained. The processed catalogs preserve USGS event identifiers and source-year filenames. Results are separated from the original California analysis.
"""),
        cell("code", r"""
for region, frame in regional_frames.items():
    folder = EXT_PROCESSED / EXT_CONFIG["regions"][region]["folder"]
    folder.mkdir(parents=True, exist_ok=True)
    frame.to_csv(folder / "usgs_comcat_1990_2023_m4_5.csv", index=False,
                 encoding="utf-8-sig", date_format="%Y-%m-%dT%H:%M:%S.%fZ")

extension_overview.reset_index().to_csv(EXT_TABLES / "regional_overview.csv", index=False, encoding="utf-8-sig")
download_audit.reset_index().to_csv(EXT_TABLES / "download_audit.csv", index=False, encoding="utf-8-sig")
extension_annual.to_csv(EXT_TABLES / "annual_summary.csv", index=False, encoding="utf-8-sig")
extension_monthly.to_csv(EXT_TABLES / "monthly_summary.csv", index=False, encoding="utf-8-sig")
extension_trend_table.to_csv(EXT_TABLES / "trend_sensitivity.csv", index=False, encoding="utf-8-sig")

headline = extension_trend_table.loc[extension_trend_table["minimum_magnitude"].eq(4.5)].set_index("region")
findings_extension = f'''# Asia-Pacific extension findings

## Scope

This source-consistent comparison uses USGS ComCat earthquake records from 1990–2023 at M≥4.5. California region is 32–43°N and 125–113°W. Asia-Pacific is 45°S–55°N and 60–180°E. Aftershocks are retained.

## Data

California region contains {len(regional_frames['California region']):,} unique records; Asia-Pacific contains {len(regional_frames['Asia-Pacific']):,}. All 68 annual downloads match the USGS count endpoint, and their queries and SHA-256 hashes are recorded in data/manifests.

## Exploratory annual trends

The California-region M≥4.5 slope is {headline.loc['California region', 'slope_events_per_year_per_year']:+.2f} events/year² (HAC 95% CI {headline.loc['California region', 'slope_ci95_low']:.2f} to {headline.loc['California region', 'slope_ci95_high']:.2f}). The Asia-Pacific slope is {headline.loc['Asia-Pacific', 'slope_events_per_year_per_year']:+.2f} events/year² (HAC 95% CI {headline.loc['Asia-Pacific', 'slope_ci95_low']:.2f} to {headline.loc['Asia-Pacific', 'slope_ci95_high']:.2f}). These describe catalog counts and are not causal estimates or forecasts.

## Interpretation limits

Raw counts must not be interpreted as regional hazard or risk. The two rectangles differ greatly in area, tectonic structure and exposed population. Earthquake sequences create dependence, catalog methods change, preferred magnitude types are mixed, and no declustering, area normalization, population exposure or plate-boundary model is applied.
'''
(EXT_RESULTS / "findings.md").write_text(findings_extension, encoding="utf-8")

extension_payload = {
    "scope": EXT_CONFIG,
    "overview": extension_overview.reset_index().astype({"first_event_utc": "string", "last_event_utc": "string"}).to_dict("records"),
    "trends": extension_trend_table.to_dict("records"),
    "generated_at_utc": datetime.now(timezone.utc).isoformat(),
}
(EXT_RESULTS / "analysis_results.json").write_text(
    json.dumps(extension_payload, ensure_ascii=False, indent=2, allow_nan=False), encoding="utf-8")
display(Markdown(findings_extension))
print("Extension figures:", EXT_FIGURES)
print("Extension tables:", EXT_TABLES)
"""),
        cell("markdown", r"""
### 12.10 Data sources, methodological reference and limitations

1. U.S. Geological Survey. (n.d.). *FDSN Event Web Service*. https://earthquake.usgs.gov/fdsnws/event/1/ (data accessed November 3, 2026).
2. U.S. Geological Survey. (n.d.). *ANSS Comprehensive Earthquake Catalog (ComCat)*. https://earthquake.usgs.gov/data/comcat/
3. Kassis, T., Agarwal, V., He, Y., Patel, D., & Brueckner, A. M. (2026). *Scientific Agent Skills: A library of procedural knowledge for research agents* (arXiv:2609.00065). arXiv. https://arxiv.org/abs/2609.00065

The raw annual extracts are snapshots of a live catalog and may differ from future downloads if event solutions are revised. The extension is exploratory and does not perform earthquake prediction, causal attribution, declustering, catalog-completeness estimation, seismic-hazard analysis, or risk assessment.
"""),
        cell("markdown", r"""
## 13. Limitations and further work

- Spatial scope: both study areas are rectangular coordinate selections, not administrative or tectonic polygons.
- Source consistency: the regional comparison uses fresh USGS ComCat extracts at M≥4.5; the original California analysis remains a separate supplied-snapshot analysis at M≥2.5.
- Catalog completeness: using higher magnitude thresholds improves comparability but does not prove completeness.
- Event dependence: aftershocks and swarms are retained. Peaks do not establish changes in long-term background activity.
- Magnitude scales: preferred `magType` values are mixed and have not been homogenized to moment magnitude.
- Exposure and hazard: raw counts are not normalized by land or ocean area, population, infrastructure, or fault exposure and therefore do not measure hazard or risk.
- Reproducibility: annual query URLs, counts and hashes are retained in `data/manifests`; future catalog revisions may change downloaded records.
"""),
    ]

    # Replace the former limitations cell so the extension becomes Section 12.
    old_limitations = [
        i for i, c in enumerate(notebook["cells"])
        if c.get("cell_type") == "markdown"
        and "## 12. Limitations and further work" in "".join(c.get("source", []))
    ]
    if old_limitations:
        notebook["cells"].pop(old_limitations[-1])
    notebook["cells"].extend(cells)
    NOTEBOOK.write_text(json.dumps(notebook, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Updated {NOTEBOOK} with {len(cells)} extension cells")


if __name__ == "__main__":
    main()
