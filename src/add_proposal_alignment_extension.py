"""Add proposal-alignment analyses to the separate revised project notebook."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK = ROOT / "notebooks" / "CA_Earthquake_Improved.ipynb"
TAG = "proposal-alignment-extension"


def make_cell(cell_type: str, source: str) -> dict:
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
        cell for cell in notebook["cells"]
        if TAG not in cell.get("metadata", {}).get("tags", [])
    ]

    for existing in notebook["cells"]:
        source = "".join(existing.get("source", []))
        if existing.get("cell_type") == "code" and "def save_extension_figure" in source:
            old = '    extension_figure_paths[name] = EXT_FIGURES / f"{name}.png"\n    plt.show()'
            new = ('    fig.text(0.5, -0.015, "USGS ComCat | 1990–2023 | earthquake events | M≥4.5 unless noted",\n'
                   '             ha="center", va="top", fontsize=8, color=PALETTE["gray"])\n'
                   '    extension_figure_paths[name] = EXT_FIGURES / f"{name}.png"\n    plt.show()')
            if old in source and "USGS ComCat | 1990–2023" not in source:
                source = source.replace(old, new)
            footer = ('    fig.text(0.5, -0.015, "USGS ComCat | 1990–2023 | earthquake events | M≥4.5 unless noted",\n'
                      '             ha="center", va="top", fontsize=8, color=PALETTE["gray"])\n')
            png_line = '    fig.savefig(EXT_FIGURES / f"{name}.png", dpi=220, bbox_inches="tight", facecolor="white")\n'
            svg_line = '    fig.savefig(EXT_FIGURES / f"{name}.svg", bbox_inches="tight", facecolor="white")\n'
            wrong_order = png_line + svg_line + footer
            if wrong_order in source:
                source = source.replace(wrong_order, footer + png_line + svg_line)
            existing["source"] = [line + "\n" for line in source.rstrip().splitlines()]
            break

    cells = [
        make_cell("markdown", r'''
### 12.11 Reconcile the fresh and historical California catalogs (NEW)

The proposal requires the fresh USGS California extract to be reconciled with the supplied historical California package, not appended to it. Reconciliation is restricted to the common M≥4.5 sample. Event IDs establish matches; origin time, preferred magnitude, coordinates and depth identify revised values. Proximity alone never deletes a record.
'''),
        make_cell("code", r'''
historical_california = pd.read_csv(
    ROOT / "data" / "processed" / "earthquakes_clean.csv",
    dtype={"id": "string"}, low_memory=False)
historical_california["time"] = pd.to_datetime(historical_california["time"], utc=True, errors="coerce")
historical_common = historical_california.loc[
    historical_california["type"].astype("string").str.lower().eq("earthquake")
    & historical_california["mag"].ge(EXT_CONFIG["headline_min_magnitude"])
].copy()
fresh_common = regional_frames["California region"].copy()

reconciliation = historical_common.merge(
    fresh_common, on="id", how="outer", suffixes=("_historical", "_fresh"), indicator=True)
reconciliation["time_difference_seconds"] = (
    pd.to_datetime(reconciliation["time_fresh"], utc=True)
    - pd.to_datetime(reconciliation["time_historical"], utc=True)
).abs().dt.total_seconds()
for field in ("mag", "latitude", "longitude", "depth"):
    reconciliation[f"{field}_absolute_difference"] = (
        pd.to_numeric(reconciliation[f"{field}_fresh"], errors="coerce")
        - pd.to_numeric(reconciliation[f"{field}_historical"], errors="coerce")
    ).abs()

changed = (
    reconciliation["time_difference_seconds"].fillna(0).gt(0)
    | reconciliation["mag_absolute_difference"].fillna(0).gt(1e-9)
    | reconciliation["latitude_absolute_difference"].fillna(0).gt(1e-5)
    | reconciliation["longitude_absolute_difference"].fillna(0).gt(1e-5)
    | reconciliation["depth_absolute_difference"].fillna(0).gt(1e-3)
)
reconciliation["reconciliation_status"] = np.select(
    [reconciliation["_merge"].eq("left_only"), reconciliation["_merge"].eq("right_only"), changed],
    ["historical_only", "fresh_only", "matched_updated"],
    default="matched_identical")
reconciliation_summary = (reconciliation["reconciliation_status"].value_counts()
                          .reindex(["matched_identical", "matched_updated", "historical_only", "fresh_only"], fill_value=0)
                          .rename_axis("status").reset_index(name="records"))
reconciliation_fields = pd.DataFrame({
    "field": ["origin time", "magnitude", "latitude", "longitude", "depth"],
    "records_with_difference": [
        int(reconciliation["time_difference_seconds"].fillna(0).gt(0).sum()),
        int(reconciliation["mag_absolute_difference"].fillna(0).gt(1e-9).sum()),
        int(reconciliation["latitude_absolute_difference"].fillna(0).gt(1e-5).sum()),
        int(reconciliation["longitude_absolute_difference"].fillna(0).gt(1e-5).sum()),
        int(reconciliation["depth_absolute_difference"].fillna(0).gt(1e-3).sum()),
    ]})
display(reconciliation_summary)
display(reconciliation_fields)
'''),
        make_cell("markdown", r'''
The reconciliation distinguishes a live-catalog revision from a missing or additional earthquake. A changed magnitude is reported rather than silently replacing the historical snapshot. The fresh catalog remains the source for the regional comparison; the historical package remains the source for the original California analysis.
'''),
        make_cell("code", r'''
fig, axes = plt.subplots(1, 2, figsize=(12.5, 4.6), layout="constrained")
status_colors = [PALETTE["teal"], PALETTE["rust"], PALETTE["gray"], PALETTE["navy"]]
axes[0].bar(reconciliation_summary["status"], reconciliation_summary["records"], color=status_colors)
axes[0].set(title="California catalog reconciliation", ylabel="Records", xlabel="Match status")
axes[0].tick_params(axis="x", rotation=20)
for x, value in enumerate(reconciliation_summary["records"]):
    axes[0].text(x, value, f"{int(value):,}", ha="center", va="bottom", fontsize=9)
axes[1].bar(reconciliation_fields["field"], reconciliation_fields["records_with_difference"], color=PALETTE["rust"])
axes[1].set(title="Matched records with revised fields", ylabel="Records", xlabel="Compared field")
axes[1].tick_params(axis="x", rotation=20)
for x, value in enumerate(reconciliation_fields["records_with_difference"]):
    axes[1].text(x, value, f"{int(value):,}", ha="center", va="bottom", fontsize=9)
save_extension_figure(fig, "07_california_catalog_reconciliation")
'''),
        make_cell("markdown", r'''
### 12.12 Deep-event comparison (NEW)

The proposal defines deep events as reported depth greater than 70 km. The table reports the available-depth denominator, median depth and the deep-event proportion with a Wilson 95% confidence interval. These intervals summarize catalog proportions; they do not quantify uncertainty in individual depth solutions.
'''),
        make_cell("code", r'''
def wilson_interval(successes: int, total: int, z: float = 1.959963984540054):
    if total == 0:
        return np.nan, np.nan
    proportion = successes / total
    denominator = 1 + z**2 / total
    center = (proportion + z**2 / (2 * total)) / denominator
    half = z * np.sqrt(proportion * (1 - proportion) / total + z**2 / (4 * total**2)) / denominator
    return center - half, center + half

depth_rows = []
for region, frame in regional_frames.items():
    available = frame["depth"].dropna()
    deep = int(available.gt(70).sum())
    low, high = wilson_interval(deep, len(available))
    depth_rows.append({
        "region": region,
        "total_records": len(frame),
        "records_with_depth": len(available),
        "deep_events_gt_70_km": deep,
        "deep_event_share": deep / len(available),
        "deep_event_share_ci95_low": low,
        "deep_event_share_ci95_high": high,
        "median_depth_km": float(available.median()),
        "depth_iqr_km": float(available.quantile(.75) - available.quantile(.25)),
    })
deep_event_table = pd.DataFrame(depth_rows)
display(deep_event_table.assign(
    deep_event_share_pct=deep_event_table["deep_event_share"] * 100,
    ci95_low_pct=deep_event_table["deep_event_share_ci95_low"] * 100,
    ci95_high_pct=deep_event_table["deep_event_share_ci95_high"] * 100,
).round(3))
'''),
        make_cell("code", r'''
fig, axes = plt.subplots(1, 2, figsize=(12.5, 4.8), layout="constrained")
x = np.arange(len(deep_event_table))
share = deep_event_table["deep_event_share"].to_numpy() * 100
lower = (deep_event_table["deep_event_share"] - deep_event_table["deep_event_share_ci95_low"]).to_numpy() * 100
upper = (deep_event_table["deep_event_share_ci95_high"] - deep_event_table["deep_event_share"]).to_numpy() * 100
colors = [region_colors[name] for name in deep_event_table["region"]]
axes[0].bar(x, share, color=colors, yerr=np.vstack([lower, upper]), capsize=6)
axes[0].set(title="Share of events deeper than 70 km", ylabel="Events with available depth (%)",
            xticks=x, xticklabels=deep_event_table["region"])
for i, row in deep_event_table.iterrows():
    axes[0].text(i, share[i], f"{share[i]:.1f}%\nn={int(row.records_with_depth):,}", ha="center", va="bottom", fontsize=9)
axes[1].bar(x, deep_event_table["median_depth_km"], color=colors)
axes[1].set(title="Median reported depth", ylabel="Depth (km)",
            xticks=x, xticklabels=deep_event_table["region"])
for i, value in enumerate(deep_event_table["median_depth_km"]):
    axes[1].text(i, value, f"{value:.1f} km", ha="center", va="bottom", fontsize=9)
save_extension_figure(fig, "08_deep_event_comparison")
'''),
        make_cell("markdown", r'''
### 12.13 Pre-specified period comparisons (NEW)

The primary comparison uses equal 11-year windows already declared in the project configuration: 1990–2000 and 2013–2023. A secondary sensitivity split compares 1990–2005 with 2006–2023. Welch intervals use annual recorded counts as the sampling unit. They remain exploratory because earthquake sequences and catalog changes create dependence.
'''),
        make_cell("code", r'''
def welch_period_result(part: pd.DataFrame, early: tuple[int, int], recent: tuple[int, int], label: str) -> dict:
    first = part.loc[part["year"].between(*early), "count"].to_numpy(dtype=float)
    second = part.loc[part["year"].between(*recent), "count"].to_numpy(dtype=float)
    v1, v2 = first.var(ddof=1) / len(first), second.var(ddof=1) / len(second)
    standard_error = np.sqrt(v1 + v2)
    degrees = (v1 + v2)**2 / (v1**2 / (len(first) - 1) + v2**2 / (len(second) - 1))
    difference = second.mean() - first.mean()
    half = stats.t.ppf(.975, degrees) * standard_error
    test = stats.ttest_ind(second, first, equal_var=False)
    return {
        "comparison": label, "early_start": early[0], "early_end": early[1],
        "recent_start": recent[0], "recent_end": recent[1],
        "n_early_years": len(first), "n_recent_years": len(second),
        "early_mean": first.mean(), "recent_mean": second.mean(),
        "difference_recent_minus_early": difference,
        "difference_ci95_low": difference - half,
        "difference_ci95_high": difference + half,
        "welch_p_value_exploratory": test.pvalue,
    }

period_rows = []
for region, part in extension_annual.groupby("region", sort=False):
    for early, recent, label in [
        ((1990, 2000), (2013, 2023), "equal 11-year windows"),
        ((1990, 2005), (2006, 2023), "full-period split sensitivity"),
    ]:
        result = welch_period_result(part, early, recent, label)
        result["region"] = region
        period_rows.append(result)
period_comparison_table = pd.DataFrame(period_rows)
display(period_comparison_table.round(3))
'''),
        make_cell("code", r'''
fig, axes = plt.subplots(1, 3, figsize=(15, 4.8), layout="constrained")
rng_period = np.random.default_rng(config["random_seed"] + 1)
for ax, region in zip(axes[:2], EXT_CONFIG["regions"]):
    part = extension_annual.loc[extension_annual["region"].eq(region)]
    samples = [part.loc[part["year"].between(1990, 2000), "count"],
               part.loc[part["year"].between(2013, 2023), "count"]]
    ax.boxplot(samples, tick_labels=["1990–2000", "2013–2023"], patch_artist=True,
               boxprops={"facecolor": PALETTE["light"]}, medianprops={"color": PALETTE["navy"]},
               showfliers=False)
    for position, sample in enumerate(samples, 1):
        ax.scatter(position + rng_period.uniform(-.06, .06, len(sample)), sample,
                   color=region_colors[region], s=25, alpha=.8)
    ax.set(title=region, ylabel="Recorded M≥4.5 events per year")

forest = period_comparison_table.copy()
forest["label"] = forest["region"] + " — " + forest["comparison"]
positions = np.arange(len(forest))
for position, (_, row) in zip(positions, forest.iterrows()):
    color = region_colors[row["region"]]
    estimate = row["difference_recent_minus_early"]
    axes[2].errorbar(estimate, position,
                     xerr=[[estimate - row["difference_ci95_low"]], [row["difference_ci95_high"] - estimate]],
                     fmt="o", color=color, capsize=5)
axes[2].axvline(0, color=PALETTE["gray"], ls="--", lw=1)
axes[2].set(title="Recent minus early mean difference", xlabel="Recorded events per year",
            yticks=positions, yticklabels=forest["label"], ylim=(-.7, len(forest) - .3))
save_extension_figure(fig, "09_period_comparisons")
'''),
        make_cell("markdown", r'''
### 12.14 Export proposal-aligned evidence and offline report (NEW)

These exports complete the core proposal evidence chain: a catalog reconciliation, a deep-event comparison and two declared period comparisons. Advanced magnitude-of-completeness, b-value and declustering analyses remain optional stretch work.
'''),
        make_cell("code", r'''
reconciliation_export = reconciliation[[
    "id", "reconciliation_status", "time_historical", "time_fresh",
    "time_difference_seconds", "mag_historical", "mag_fresh", "mag_absolute_difference",
    "latitude_absolute_difference", "longitude_absolute_difference", "depth_absolute_difference"
]].copy()
reconciliation_export.to_csv(EXT_TABLES / "california_catalog_reconciliation.csv", index=False, encoding="utf-8-sig")
reconciliation_summary.to_csv(EXT_TABLES / "california_catalog_reconciliation_summary.csv", index=False, encoding="utf-8-sig")
reconciliation_fields.to_csv(EXT_TABLES / "california_revised_fields.csv", index=False, encoding="utf-8-sig")
deep_event_table.to_csv(EXT_TABLES / "deep_event_comparison.csv", index=False, encoding="utf-8-sig")
period_comparison_table.to_csv(EXT_TABLES / "period_comparisons.csv", index=False, encoding="utf-8-sig")

identical = int(reconciliation_summary.loc[reconciliation_summary["status"].eq("matched_identical"), "records"].iloc[0])
updated = int(reconciliation_summary.loc[reconciliation_summary["status"].eq("matched_updated"), "records"].iloc[0])
historical_only = int(reconciliation_summary.loc[reconciliation_summary["status"].eq("historical_only"), "records"].iloc[0])
fresh_only = int(reconciliation_summary.loc[reconciliation_summary["status"].eq("fresh_only"), "records"].iloc[0])
cal_depth = deep_event_table.set_index("region").loc["California region"]
ap_depth = deep_event_table.set_index("region").loc["Asia-Pacific"]

proposal_findings = (
    "# Proposal-aligned two-region findings\n\n"
    "## Catalog reconciliation\n\n"
    f"The historical and fresh California M≥4.5 selections contain the same {len(reconciliation):,} event IDs. "
    f"{identical:,} records are identical in the compared fields, {updated:,} record has a revised value, "
    f"and the historical-only and fresh-only counts are {historical_only:,} and {fresh_only:,}. "
    "The catalogs are not appended to each other.\n\n"
    "## Deep-event structure\n\n"
    f"California has {int(cal_depth.deep_events_gt_70_km):,} events deeper than 70 km "
    f"({cal_depth.deep_event_share*100:.2f}% of {int(cal_depth.records_with_depth):,} records with depth). "
    f"Asia-Pacific has {int(ap_depth.deep_events_gt_70_km):,} such events "
    f"({ap_depth.deep_event_share*100:.2f}% of {int(ap_depth.records_with_depth):,}). "
    "These catalog proportions describe the selected rectangles and do not identify a single tectonic mechanism.\n\n"
    "## Temporal comparisons\n\n"
    "Annual-count period differences and Welch 95% intervals are exported for equal 11-year windows and for a full-period split. "
    "Intervals use years as the sampling unit and remain exploratory because aftershocks and catalog changes create dependence.\n\n"
    "## Interpretation boundary\n\n"
    "The comparison concerns recorded USGS catalog events under common filters. It does not rank regional hazard or risk, "
    "and it does not normalize by area, population, infrastructure or plate-boundary length. Threshold sensitivity and magnitude-type "
    "composition must be considered before attributing an apparent difference to tectonics.\n"
)
(EXT_RESULTS / "findings.md").write_text(proposal_findings, encoding="utf-8")

extension_payload_path = EXT_RESULTS / "analysis_results.json"
extension_payload = json.loads(extension_payload_path.read_text(encoding="utf-8"))
extension_payload.update({
    "california_reconciliation": reconciliation_summary.to_dict("records"),
    "california_revised_fields": reconciliation_fields.to_dict("records"),
    "deep_event_comparison": deep_event_table.to_dict("records"),
    "period_comparisons": period_comparison_table.to_dict("records"),
    "proposal_alignment_updated_at_utc": datetime.now(timezone.utc).isoformat(),
})
extension_payload_path.write_text(json.dumps(extension_payload, ensure_ascii=False, indent=2, allow_nan=False), encoding="utf-8")

import base64
report_figures = []
for path in sorted(EXT_FIGURES.glob("*.png")):
    encoded = base64.b64encode(path.read_bytes()).decode("ascii")
    report_figures.append(
        f'<figure><img alt="{html.escape(path.stem)}" src="data:image/png;base64,{encoded}">'
        f'<figcaption>{html.escape(path.stem.replace("_", " "))}</figcaption></figure>')
report_html = f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>California and Asia-Pacific Earthquake Catalog Comparison</title>
<style>body{{margin:0;background:#eef3f5;color:#19384d;font:16px/1.65 system-ui,sans-serif}}
main{{max-width:1120px;margin:auto;background:white;padding:44px 30px}}h1{{line-height:1.25}}h2{{margin-top:32px}}
figure{{margin:28px 0}}img{{width:100%;height:auto}}figcaption{{text-align:center;color:#697d89;font-size:14px}}
table{{border-collapse:collapse;width:100%;font-size:13px;display:block;overflow:auto}}th,td{{padding:8px;border-bottom:1px solid #d9e3e8;text-align:right}}th{{background:#19384d;color:white}}</style>
<main><h1>California and Asia-Pacific Earthquake Catalog Comparison</h1>
<p>1990–2023 · USGS ComCat · common headline threshold M≥4.5 · descriptive catalog analysis</p>
{''.join('<h2>'+html.escape(line[3:])+'</h2>' if line.startswith('## ') else '<p>'+html.escape(line)+'</p>' for line in proposal_findings.splitlines() if line and not line.startswith('# '))}
<h2>Figures</h2>{''.join(report_figures)}
<h2>Deep-event comparison</h2>{deep_event_table.to_html(index=False, border=0, float_format=lambda value: f'{value:.4f}')}
<h2>Period comparisons</h2>{period_comparison_table.to_html(index=False, border=0, float_format=lambda value: f'{value:.3f}')}
<h2>Sources and limitations</h2><p>Event data: USGS FDSN Event Web Service and ComCat. Query URLs, counts and hashes are stored in data/manifests. Raw counts are not hazard or risk estimates.</p>
</main></html>"""
(EXT_RESULTS / "analysis_report.html").write_text(report_html, encoding="utf-8")
display(Markdown(proposal_findings))
print("Proposal-aligned report:", EXT_RESULTS / "analysis_report.html")
'''),
    ]

    insertion = next(
        (index for index, existing in enumerate(notebook["cells"])
         if existing.get("cell_type") == "markdown"
         and "## 13. Limitations and further work" in "".join(existing.get("source", []))),
        len(notebook["cells"]),
    )
    notebook["cells"][insertion:insertion] = cells
    NOTEBOOK.write_text(json.dumps(notebook, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"Inserted {len(cells)} proposal-alignment cells into {NOTEBOOK}")


if __name__ == "__main__":
    main()
