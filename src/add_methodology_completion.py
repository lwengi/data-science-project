"""Append the four proposal methods that were missing from the revised Notebook."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK = ROOT / "notebooks" / "CA_Earthquake_Improved.ipynb"
TAG = "methodology-completion"


def make_cell(cell_type: str, source: str) -> dict:
    cell = {
        "id": hashlib.sha1((cell_type + "\n" + source).encode("utf-8")).hexdigest()[:12],
        "cell_type": cell_type,
        "metadata": {"tags": [TAG]},
        "source": [line + "\n" for line in source.rstrip().splitlines()],
    }
    if cell_type == "code":
        cell.update({"execution_count": None, "outputs": []})
    return cell


def main() -> None:
    notebook = json.loads(NOTEBOOK.read_text(encoding="utf-8"))
    notebook["cells"] = [
        cell for cell in notebook["cells"] if TAG not in cell.get("metadata", {}).get("tags", [])
    ]

    for cell in notebook["cells"]:
        source = "".join(cell.get("source", []))
        if cell.get("cell_type") == "markdown" and source.lstrip().startswith("## 12. Asia-Pacific Extension"):
            source = source.replace(
                "Counts are still descriptive: the regions have very different areas and tectonic settings, aftershocks are retained, magnitude types are mixed, and recorded events are not equivalent to seismic hazard or risk.",
                "The first descriptive figures retain aftershocks and raw counts. Sections 12.15–12.18 then estimate completeness and b-values, apply Gardner–Knopoff declustering, and add area- and population-normalized rates. Magnitude types remain mixed, and recorded events are not equivalent to seismic hazard or risk.",
            )
            cell["source"] = [line + "\n" for line in source.rstrip().splitlines()]
        if cell.get("cell_type") == "markdown" and source.lstrip().startswith("### 12.14 Export proposal-aligned evidence"):
            source = source.replace(
                "These exports complete the core proposal evidence chain: a catalog reconciliation, a deep-event comparison and two declared period comparisons. Advanced magnitude-of-completeness, b-value and declustering analyses remain optional stretch work.",
                "This intermediate export preserves the catalog reconciliation, deep-event comparison and declared period comparisons. The remaining promised methods are implemented in Sections 12.15–12.19.",
            )
            cell["source"] = [line + "\n" for line in source.rstrip().splitlines()]

    limitation_index = next(
        i for i, cell in enumerate(notebook["cells"])
        if cell.get("cell_type") == "markdown"
        and "".join(cell.get("source", [])).lstrip().startswith("## 13. Limitations")
    )

    new_cells = [
        make_cell("markdown", r'''
### 12.15 Magnitude of completeness (Mc) (NEW)

The maximum-curvature method estimates Mc as the magnitude bin with the largest non-cumulative frequency. The analysis adds a separate USGS M3.5–4.49 slice so the estimate is not forced to equal the M4.5 headline threshold. A 1,000-replicate multinomial bootstrap gives a sampling interval. Mc is estimated for the full period and for 1990–2005 and 2006–2023; the result remains sensitive to mixed magnitude types and catalog changes.
'''),
        make_cell("code", r'''
import sys
SRC_DIR = ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from methodology_analysis import (
    build_population_denominators,
    estimate_b_aki,
    estimate_mc_maximum_curvature,
    gardner_knopoff_decluster,
    natural_earth_country_weights,
    spherical_bbox_area_km2,
)

COMPLETENESS_RAW = ROOT / "data" / "raw" / "usgs_comcat_completeness"

def load_completeness_region(region_name: str, spec: dict) -> pd.DataFrame:
    paths = [COMPLETENESS_RAW / spec["folder"] / f"{year}.csv" for year in EXT_YEARS]
    missing = [path.name for path in paths if not path.is_file()]
    if missing:
        raise FileNotFoundError(f"{region_name}: missing completeness files {missing}")
    lower = pd.concat(
        [pd.read_csv(path, dtype={"id": "string"}, low_memory=False) for path in paths],
        ignore_index=True,
    )
    lower["time"] = pd.to_datetime(lower["time"], utc=True, errors="coerce", format="ISO8601")
    lower["updated"] = pd.to_datetime(lower["updated"], utc=True, errors="coerce", format="ISO8601")
    for column in ("latitude", "longitude", "depth", "mag"):
        lower[column] = pd.to_numeric(lower[column], errors="coerce")
    lower = lower.loc[
        lower["type"].astype("string").str.lower().eq("earthquake")
        & lower["mag"].ge(3.5)
        & lower["mag"].lt(EXT_CONFIG["headline_min_magnitude"])
    ].copy()
    combined = pd.concat([lower, regional_frames[region_name]], ignore_index=True)
    combined = (combined.sort_values("updated", ascending=False, na_position="last", kind="stable")
                .drop_duplicates("id", keep="first")
                .sort_values(["time", "id"]).reset_index(drop=True))
    combined["region"] = region_name
    combined["year"] = combined["time"].dt.year
    combined["month"] = combined["time"].dt.month
    return combined

completeness_frames = {
    region: load_completeness_region(region, spec)
    for region, spec in EXT_CONFIG["regions"].items()
}
display(pd.DataFrame({
    "region": completeness_frames.keys(),
    "M3.5_plus_records": [len(frame) for frame in completeness_frames.values()],
    "M4.5_plus_records": [len(regional_frames[region]) for region in completeness_frames],
}))
'''),
        make_cell("code", r'''
mc_rows = []
mc_full_results = {}
period_definitions = {
    "full 1990–2023": (1990, 2023),
    "early 1990–2005": (1990, 2005),
    "recent 2006–2023": (2006, 2023),
}
for region_index, (region, frame) in enumerate(completeness_frames.items()):
    for period_index, (period, years) in enumerate(period_definitions.items()):
        values = frame.loc[frame["year"].between(*years), "mag"]
        result = estimate_mc_maximum_curvature(
            values, bin_width=0.1, bootstrap_replicates=1000,
            random_seed=config["random_seed"] + region_index * 10 + period_index,
        )
        mc_rows.append({
            "region": region, "period": period, "start_year": years[0], "end_year": years[1],
            "mc_maximum_curvature": result["mc"],
            "mc_bootstrap_ci95_low": result["mc_bootstrap_ci95_low"],
            "mc_bootstrap_ci95_high": result["mc_bootstrap_ci95_high"],
            "n_events": result["n_events"], "bin_width": result["bin_width"],
            "bootstrap_replicates": result["bootstrap_replicates"],
        })
        if period.startswith("full"):
            mc_full_results[region] = result

mc_table = pd.DataFrame(mc_rows)
regional_mc = (mc_table.loc[mc_table["period"].eq("full 1990–2023")]
               .set_index("region")["mc_maximum_curvature"].to_dict())
common_analysis_threshold = max(
    EXT_CONFIG["headline_min_magnitude"],
    max(regional_mc.values()),
)
display(mc_table.round(3))
print(f"Common comparison threshold retained: M≥{common_analysis_threshold:.1f}")
'''),
        make_cell("code", r'''
fig, axes = plt.subplots(2, 2, figsize=(13.5, 9), layout="constrained")
for column, region in enumerate(EXT_CONFIG["regions"]):
    result = mc_full_results[region]
    positive = result["counts"] > 0
    axes[0, column].plot(result["centers"][positive], result["counts"][positive], "o-",
                         color=region_colors[region], ms=4)
    axes[0, column].axvline(result["mc"], color=PALETTE["navy"], ls="--",
                            label=f"Mc={result['mc']:.1f}")
    axes[0, column].axvline(common_analysis_threshold, color=PALETTE["rust"], ls=":",
                            label=f"comparison M≥{common_analysis_threshold:.1f}")
    axes[0, column].set(title=f"{region}: frequency–magnitude curve",
                        xlabel="Preferred magnitude", ylabel="Events per 0.1 bin", yscale="log")
    axes[0, column].legend(frameon=False)

    part = mc_table.loc[mc_table["region"].eq(region)].reset_index(drop=True)
    x = np.arange(len(part))
    estimate = part["mc_maximum_curvature"].to_numpy()
    lower = estimate - part["mc_bootstrap_ci95_low"].to_numpy()
    upper = part["mc_bootstrap_ci95_high"].to_numpy() - estimate
    axes[1, column].errorbar(x, estimate, yerr=np.vstack([lower, upper]), fmt="o",
                             color=region_colors[region], capsize=6)
    axes[1, column].axhline(common_analysis_threshold, color=PALETTE["rust"], ls=":")
    axes[1, column].set(title=f"{region}: Mc by period", ylabel="Magnitude of completeness",
                        xticks=x, xticklabels=["Full", "Early", "Recent"])
save_extension_figure(fig, "10_magnitude_completeness")
'''),
        make_cell("markdown", r'''
### 12.16 Gutenberg–Richter b-values and Gardner–Knopoff declustering (NEW)

b is estimated above each region's full-period Mc with the binned Aki–Utsu maximum-likelihood formula. Shi–Bolt standard errors and approximate 95% intervals are reported. Gardner–Knopoff distance and forward-time windows label smaller later events as aftershocks. This mainshock-window implementation is a sensitivity analysis: the windows were developed for Southern California and may be aggressive when applied to the much larger Asia-Pacific catalog.
'''),
        make_cell("code", r'''
declustered_frames = {
    region: gardner_knopoff_decluster(frame)
    for region, frame in completeness_frames.items()
}

declustering_rows = []
b_rows = []
for region, frame in declustered_frames.items():
    at_common = frame["mag"].ge(common_analysis_threshold)
    declustering_rows.append({
        "region": region,
        "input_events_M3_5_plus": len(frame),
        "background_events_M3_5_plus": int(frame["gk_is_background"].sum()),
        "aftershocks_M3_5_plus": int(frame["gk_is_aftershock"].sum()),
        "aftershock_share_M3_5_plus": float(frame["gk_is_aftershock"].mean()),
        "raw_events_at_common_threshold": int(at_common.sum()),
        "background_events_at_common_threshold": int((at_common & frame["gk_is_background"]).sum()),
        "removed_share_at_common_threshold": float(
            1 - (at_common & frame["gk_is_background"]).sum() / at_common.sum()
        ),
        "common_threshold": common_analysis_threshold,
    })
    mc = regional_mc[region]
    for catalog_type, selected in [
        ("raw", frame),
        ("Gardner–Knopoff background", frame.loc[frame["gk_is_background"]]),
    ]:
        estimate = estimate_b_aki(selected["mag"], mc=mc, bin_width=0.1)
        b_rows.append({
            "region": region, "catalog": catalog_type, "mc_used": mc, **estimate,
        })

declustering_table = pd.DataFrame(declustering_rows)
b_value_table = pd.DataFrame(b_rows)
b_difference_rows = []
for catalog_type, part in b_value_table.groupby("catalog", sort=False):
    indexed = part.set_index("region")
    difference = indexed.loc["Asia-Pacific", "b_value"] - indexed.loc["California region", "b_value"]
    standard_error = np.sqrt(
        indexed.loc["Asia-Pacific", "b_standard_error"]**2
        + indexed.loc["California region", "b_standard_error"]**2
    )
    z_value = difference / standard_error
    b_difference_rows.append({
        "catalog": catalog_type,
        "difference_AsiaPacific_minus_California": difference,
        "difference_standard_error": standard_error,
        "difference_ci95_low": difference - 1.959963984540054 * standard_error,
        "difference_ci95_high": difference + 1.959963984540054 * standard_error,
        "wald_z_exploratory": z_value,
        "wald_p_value_exploratory": 2 * stats.norm.sf(abs(z_value)),
    })
b_difference_table = pd.DataFrame(b_difference_rows)
display(declustering_table.round(3))
display(b_value_table.round(4))
display(b_difference_table.round(4))
'''),
        make_cell("code", r'''
fig, axes = plt.subplots(1, 2, figsize=(13.5, 5), layout="constrained")
catalog_styles = {"raw": ("o", "-"), "Gardner–Knopoff background": ("s", "--")}
positions = np.arange(len(EXT_CONFIG["regions"]), dtype=float)
for offset, (catalog_type, part) in zip((-0.12, 0.12), b_value_table.groupby("catalog", sort=False)):
    ordered = part.set_index("region").loc[list(EXT_CONFIG["regions"])]
    axes[0].errorbar(
        positions + offset, ordered["b_value"],
        yerr=1.959963984540054 * ordered["b_standard_error"],
        fmt=catalog_styles[catalog_type][0], capsize=5, label=catalog_type,
    )
axes[0].set(title="Gutenberg–Richter b-value estimates", ylabel="b-value (approximate 95% interval)",
            xticks=positions, xticklabels=list(EXT_CONFIG["regions"]))
axes[0].legend(frameon=False)

for region in EXT_CONFIG["regions"]:
    frame = declustered_frames[region]
    for catalog_type, selected in [
        ("raw", frame),
        ("Gardner–Knopoff background", frame.loc[frame["gk_is_background"]]),
    ]:
        values = np.sort(selected.loc[selected["mag"].ge(regional_mc[region]), "mag"].to_numpy())
        cumulative = np.arange(len(values), 0, -1)
        marker, line_style = catalog_styles[catalog_type]
        axes[1].plot(values, cumulative, line_style, color=region_colors[region], lw=1.5,
                     label=f"{region}, {catalog_type}")
axes[1].set(title="Cumulative frequency–magnitude distributions", xlabel="Magnitude",
            ylabel="N(M≥m)", yscale="log")
axes[1].legend(frameon=False, fontsize=8)
save_extension_figure(fig, "11_b_values")
'''),
        make_cell("code", r'''
fig, axes = plt.subplots(1, 2, figsize=(14.5, 5), layout="constrained")
declustered_annual_parts = []
for ax, region in zip(axes, EXT_CONFIG["regions"]):
    frame = declustered_frames[region]
    selected = frame.loc[frame["mag"].ge(common_analysis_threshold)]
    raw = selected.groupby("year").size().reindex(EXT_YEARS, fill_value=0)
    background = (selected.loc[selected["gk_is_background"]]
                  .groupby("year").size().reindex(EXT_YEARS, fill_value=0))
    declustered_annual_parts.append(pd.DataFrame({
        "region": region, "year": EXT_YEARS, "raw_count": raw.to_numpy(),
        "background_count": background.to_numpy(),
    }))
    ax.plot(raw.index, raw.values, color=region_colors[region], lw=1.2, alpha=.45, label="Raw")
    ax.plot(background.index, background.values, color=PALETTE["navy"], lw=1.7,
            label="Gardner–Knopoff background")
    ax.set(title=region, xlabel="Year", ylabel=f"Events at M≥{common_analysis_threshold:.1f}", ylim=(0, None))
    ax.legend(frameon=False)
declustered_annual = pd.concat(declustered_annual_parts, ignore_index=True)
save_extension_figure(fig, "12_declustered_annual_counts")
'''),
        make_cell("markdown", r'''
### 12.17 Area and population normalization (NEW)

Area rates divide annual M≥4.5 counts by the spherical surface area of each coordinate rectangle, including land and ocean. Population rates use annual California CAPOP state estimates and an Asia-Pacific proxy formed by multiplying World Bank national populations by the Natural Earth land-area fraction inside the study box. The proxy assumes uniform population within each country, so it is not a gridded exposure count and does not measure earthquake risk.
'''),
        make_cell("code", r'''
population_dir = ROOT / "data" / "raw" / "population"
boundary_path = ROOT / "data" / "raw" / "boundaries" / "ne_110m_admin_0_countries.geojson"
ap_spec = EXT_CONFIG["regions"]["Asia-Pacific"]
ap_bounds = (
    ap_spec["min_longitude"], ap_spec["max_longitude"],
    ap_spec["min_latitude"], ap_spec["max_latitude"],
)
country_area_weights = natural_earth_country_weights(boundary_path, ap_bounds)
population_denominators, population_country_detail = build_population_denominators(
    population_dir / "world_bank_population_total_1990_2023.csv",
    population_dir / "california_population_fred_CAPOP.csv",
    country_area_weights,
    EXT_YEARS,
)

area_rows = []
for region, spec in EXT_CONFIG["regions"].items():
    area_rows.append({
        "region": region,
        "min_longitude": spec["min_longitude"], "max_longitude": spec["max_longitude"],
        "min_latitude": spec["min_latitude"], "max_latitude": spec["max_latitude"],
        "bounding_box_surface_area_km2": spherical_bbox_area_km2(
            spec["min_longitude"], spec["max_longitude"],
            spec["min_latitude"], spec["max_latitude"],
        ),
        "area_definition": "spherical coordinate rectangle; land and ocean included",
    })
area_table = pd.DataFrame(area_rows)

normalized_annual_rates = (declustered_annual
                           .merge(area_table[["region", "bounding_box_surface_area_km2"]], on="region")
                           .merge(population_denominators, on=["region", "year"]))
for catalog_type, count_column in [("raw", "raw_count"), ("Gardner–Knopoff background", "background_count")]:
    normalized_annual_rates[f"{catalog_type}_events_per_10000_km2"] = (
        normalized_annual_rates[count_column] / normalized_annual_rates["bounding_box_surface_area_km2"] * 10_000
    )
    normalized_annual_rates[f"{catalog_type}_events_per_million_people"] = (
        normalized_annual_rates[count_column] / normalized_annual_rates["population"] * 1_000_000
    )

rate_summary_rows = []
for region, part in normalized_annual_rates.groupby("region", sort=False):
    for catalog_type, count_column in [("raw", "raw_count"), ("Gardner–Knopoff background", "background_count")]:
        rate_summary_rows.append({
            "region": region, "catalog": catalog_type,
            "threshold": common_analysis_threshold,
            "mean_annual_count": part[count_column].mean(),
            "mean_events_per_10000_km2_per_year": part[f"{catalog_type}_events_per_10000_km2"].mean(),
            "mean_events_per_million_people_per_year": part[f"{catalog_type}_events_per_million_people"].mean(),
            "mean_population_1990_2023": part["population"].mean(),
            "bounding_box_surface_area_km2": part["bounding_box_surface_area_km2"].iloc[0],
        })
normalized_rate_summary = pd.DataFrame(rate_summary_rows)
display(area_table.round(1))
display(normalized_rate_summary.round(5))
'''),
        make_cell("code", r'''
fig, axes = plt.subplots(1, 3, figsize=(15, 4.8), layout="constrained")
metrics = [
    ("mean_annual_count", "Mean annual count", True),
    ("mean_events_per_10000_km2_per_year", "Events per 10,000 km² per year", False),
    ("mean_events_per_million_people_per_year", "Events per million people per year", False),
]
markers = {"raw": "o", "Gardner–Knopoff background": "s"}
for ax, (metric, title, use_log) in zip(axes, metrics):
    for catalog_type, part in normalized_rate_summary.groupby("catalog", sort=False):
        ordered = part.set_index("region").loc[list(EXT_CONFIG["regions"])]
        ax.plot(np.arange(2), ordered[metric], marker=markers[catalog_type], lw=1.3,
                label=catalog_type)
        for position, value in enumerate(ordered[metric]):
            ax.annotate(f"{value:.3g}", (position, value), xytext=(0, 6),
                        textcoords="offset points", ha="center", fontsize=8)
    ax.set(title=title, xticks=np.arange(2), xticklabels=list(EXT_CONFIG["regions"]))
    if use_log:
        ax.set_yscale("log")
        ax.set_ylabel("Log scale")
axes[0].legend(frameon=False, fontsize=8)
save_extension_figure(fig, "13_normalized_rates")
'''),
        make_cell("markdown", r'''
### 12.18 Interpretation of the four additions (NEW)

- **Completeness:** the full-period estimates are compared with the fixed M4.5 rule. The final common threshold is the larger of M4.5 and the two estimated Mc values.
- **b-values:** the regional magnitude–frequency slopes are shown with uncertainty for the raw and declustered catalogs.
- **Declustering:** raw counts remain available, while the Gardner–Knopoff background series shows how much earthquake sequences inflate recorded totals.
- **Normalization:** the same common-threshold counts are expressed per coordinate-box area and per population proxy. These are descriptive rates, not hazard, exposure-loss or prediction models.
'''),
        make_cell("markdown", r'''
### 12.19 Export the completed proposal evidence (NEW)

The following cell saves all four new evidence tables, the compact background catalogs, four new figure groups and an updated offline report. Raw sources remain unchanged and the original California-only project is not modified.
'''),
        make_cell("code", r'''
mc_table.to_csv(EXT_TABLES / "magnitude_completeness.csv", index=False, encoding="utf-8-sig")
b_value_table.to_csv(EXT_TABLES / "b_values.csv", index=False, encoding="utf-8-sig")
b_difference_table.to_csv(EXT_TABLES / "b_value_differences.csv", index=False, encoding="utf-8-sig")
declustering_table.to_csv(EXT_TABLES / "declustering_summary.csv", index=False, encoding="utf-8-sig")
declustered_annual.to_csv(EXT_TABLES / "declustered_annual_counts.csv", index=False, encoding="utf-8-sig")
area_table.to_csv(EXT_TABLES / "region_areas.csv", index=False, encoding="utf-8-sig")
country_area_weights.to_csv(EXT_TABLES / "asia_pacific_country_area_weights.csv", index=False, encoding="utf-8-sig")
population_denominators.to_csv(EXT_TABLES / "population_denominators.csv", index=False, encoding="utf-8-sig")
normalized_annual_rates.to_csv(EXT_TABLES / "normalized_annual_rates.csv", index=False, encoding="utf-8-sig")
normalized_rate_summary.to_csv(EXT_TABLES / "normalized_rate_summary.csv", index=False, encoding="utf-8-sig")

for region, frame in declustered_frames.items():
    folder = EXT_PROCESSED / EXT_CONFIG["regions"][region]["folder"]
    background = frame.loc[frame["gk_is_background"]].copy()
    background.to_csv(folder / "usgs_comcat_1990_2023_m3_5_gk_background.csv", index=False,
                      encoding="utf-8-sig", date_format="%Y-%m-%dT%H:%M:%S.%fZ")

mc_indexed = mc_table.loc[mc_table["period"].eq("full 1990–2023")].set_index("region")
declustered_indexed = declustering_table.set_index("region")
normalized_raw = normalized_rate_summary.loc[normalized_rate_summary["catalog"].eq("raw")].set_index("region")

completed_findings = f"""# Completed California–Asia-Pacific comparison findings

## Completeness and common threshold

Maximum-curvature Mc is {mc_indexed.loc['California region', 'mc_maximum_curvature']:.1f} for California and {mc_indexed.loc['Asia-Pacific', 'mc_maximum_curvature']:.1f} for Asia-Pacific. The common comparison threshold remains M≥{common_analysis_threshold:.1f}, which is not lower than either full-period estimate.

## b-values

Raw and Gardner–Knopoff background b-values, Shi–Bolt standard errors and approximate 95% intervals are exported in `tables/b_values.csv`. Magnitude types remain mixed, so the estimates describe the selected catalog rather than a homogenized moment-magnitude process.

## Declustering

At M≥{common_analysis_threshold:.1f}, Gardner–Knopoff retains {int(declustered_indexed.loc['California region', 'background_events_at_common_threshold']):,} of {int(declustered_indexed.loc['California region', 'raw_events_at_common_threshold']):,} California events and {int(declustered_indexed.loc['Asia-Pacific', 'background_events_at_common_threshold']):,} of {int(declustered_indexed.loc['Asia-Pacific', 'raw_events_at_common_threshold']):,} Asia-Pacific events. The method is a sensitivity analysis, not a definitive separation of tectonic background and triggered events.

## Area and population normalization

The California coordinate rectangle has a spherical surface area of {area_table.set_index('region').loc['California region', 'bounding_box_surface_area_km2']/1e6:.2f} million km² and the Asia-Pacific rectangle {area_table.set_index('region').loc['Asia-Pacific', 'bounding_box_surface_area_km2']/1e6:.2f} million km². Raw mean annual rates are {normalized_raw.loc['California region', 'mean_events_per_10000_km2_per_year']:.3f} and {normalized_raw.loc['Asia-Pacific', 'mean_events_per_10000_km2_per_year']:.3f} events per 10,000 km², and {normalized_raw.loc['California region', 'mean_events_per_million_people_per_year']:.3f} and {normalized_raw.loc['Asia-Pacific', 'mean_events_per_million_people_per_year']:.3f} events per million people. The population denominator is an area-weighted proxy and the area includes ocean.

## Interpretation boundary

These results compare recorded catalog events under declared filters. They do not predict earthquakes or rank regional hazard, casualties or economic risk.
"""
(EXT_RESULTS / "findings.md").write_text(completed_findings, encoding="utf-8")

extension_payload_path = EXT_RESULTS / "analysis_results.json"
extension_payload = json.loads(extension_payload_path.read_text(encoding="utf-8"))
extension_payload.update({
    "magnitude_completeness": mc_table.to_dict("records"),
    "common_analysis_threshold": common_analysis_threshold,
    "b_values": b_value_table.to_dict("records"),
    "b_value_differences": b_difference_table.to_dict("records"),
    "declustering_summary": declustering_table.to_dict("records"),
    "region_areas": area_table.to_dict("records"),
    "normalized_rate_summary": normalized_rate_summary.to_dict("records"),
    "methodology_completion_updated_at_utc": datetime.now(timezone.utc).isoformat(),
})
extension_payload_path.write_text(
    json.dumps(extension_payload, ensure_ascii=False, indent=2, allow_nan=False), encoding="utf-8"
)

import base64
report_figures = []
for path in sorted(EXT_FIGURES.glob("*.png")):
    encoded = base64.b64encode(path.read_bytes()).decode("ascii")
    report_figures.append(
        f'<figure><img alt="{html.escape(path.stem)}" src="data:image/png;base64,{encoded}">'
        f'<figcaption>{html.escape(path.stem.replace("_", " "))}</figcaption></figure>'
    )
report_html = f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>California and Asia-Pacific Earthquake Catalog Comparison</title>
<style>body{{margin:0;background:#eef3f5;color:#19384d;font:16px/1.65 system-ui,sans-serif}}
main{{max-width:1120px;margin:auto;background:white;padding:44px 30px}}h1{{line-height:1.25}}h2{{margin-top:32px}}
figure{{margin:28px 0}}img{{width:100%;height:auto}}figcaption{{text-align:center;color:#697d89;font-size:14px}}
table{{border-collapse:collapse;width:100%;font-size:13px;display:block;overflow:auto}}th,td{{padding:8px;border-bottom:1px solid #d9e3e8;text-align:right}}th{{background:#19384d;color:white}}</style>
<main><h1>California and Asia-Pacific Earthquake Catalog Comparison</h1>
<p>1990–2023 · USGS ComCat · completeness, b-values, declustering and normalized rates</p>
{''.join('<h2>'+html.escape(line[3:])+'</h2>' if line.startswith('## ') else '<p>'+html.escape(line)+'</p>' for line in completed_findings.splitlines() if line and not line.startswith('# '))}
<h2>Figures</h2>{''.join(report_figures)}
<h2>Magnitude of completeness</h2>{mc_table.to_html(index=False, border=0, float_format=lambda value: f'{value:.3f}')}
<h2>b-values</h2>{b_value_table.to_html(index=False, border=0, float_format=lambda value: f'{value:.4f}')}
<h2>Declustering</h2>{declustering_table.to_html(index=False, border=0, float_format=lambda value: f'{value:.4f}')}
<h2>Normalized rates</h2>{normalized_rate_summary.to_html(index=False, border=0, float_format=lambda value: f'{value:.5f}')}
<h2>Sources and limitations</h2><p>Earthquakes: USGS ComCat. Population: World Bank WDI and FRED CAPOP (U.S. Census Bureau). Boundaries: Natural Earth 1:110m. Query URLs and hashes are stored in data/manifests. Rates are descriptive and are not hazard or risk estimates.</p>
</main></html>"""
(EXT_RESULTS / "analysis_report.html").write_text(report_html, encoding="utf-8")
display(Markdown(completed_findings))
print("Completed proposal report:", EXT_RESULTS / "analysis_report.html")
'''),
    ]

    notebook["cells"][limitation_index:limitation_index] = new_cells
    new_limitations = r'''
## 13. Limitations and further work

- Spatial scope: both study areas are rectangular coordinate selections, not administrative or tectonic polygons; the area denominator includes land and ocean.
- Catalog completeness: maximum curvature is a sample-based estimator and remains sensitive to mixed magnitude types, rounding and catalog changes. Period-specific estimates are shown rather than assumed constant.
- Event dependence: raw and Gardner–Knopoff results are reported together. The classic windows were developed for Southern California and their application to the Asia-Pacific region is a sensitivity analysis.
- Magnitude scales: preferred `magType` values are mixed and have not been homogenized to moment magnitude; b-values describe this selected catalog.
- Population proxy: California uses annual CAPOP state population, while Asia-Pacific uses national World Bank populations weighted by Natural Earth land-area overlap. This assumes uniform within-country population and is not a gridded headcount near earthquakes.
- Exposure and hazard: normalized catalog rates do not measure shaking intensity, infrastructure vulnerability, casualties, loss, hazard or risk.
- Reproducibility: query URLs, counts and hashes are retained in `data/manifests`; future live-catalog revisions may change event solutions.
'''
    notebook["cells"][limitation_index + len(new_cells)]["source"] = [
        line + "\n" for line in new_limitations.rstrip().splitlines()
    ]

    NOTEBOOK.write_text(json.dumps(notebook, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Updated {NOTEBOOK}")


if __name__ == "__main__":
    main()
