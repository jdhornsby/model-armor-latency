"""Produce charts from latency and efficacy results."""

import csv
from collections import defaultdict
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

RESULTS_DIR = Path("results")
OUT_DIR = RESULTS_DIR / "charts"

# Readable names for the charts, ordered by complexity
TEMPLATE_LABELS: dict[str, str] = {
    "ma-study-malicious-uri": "URI only",
    "ma-study-sdp-basic": "SDP only",
    "ma-study-rai-hate": "RAI hate",
    "ma-study-rai-harassment": "RAI harassment",
    "ma-study-rai-sexual": "RAI sexual",
    "ma-study-rai-dangerous": "RAI dangerous",
    "ma-study-pi-only": "PI only",
    "ma-study-combo-pi-sexual": "PI + sexual",
    "ma-study-combo-pi-all-rai": "PI + all RAI",
    "ma-study-combo-pi-rai-uri": "PI + RAI + URI",
    "ma-study-combo-pi-sdp-basic": "PI + SDP",
    "ma-study-combo-pi-rai-sdp-basic": "PI + RAI + SDP",
    "ma-study-combo-all": "All filters",
}

# Subset for the comparison chart (representative configs, not all 13)
KEY_TEMPLATES = [
    "ma-study-malicious-uri",
    "ma-study-sdp-basic",
    "ma-study-rai-sexual",
    "ma-study-pi-only",
    "ma-study-combo-pi-sexual",
    "ma-study-combo-pi-all-rai",
    "ma-study-combo-all",
]


def load_csv(path: Path) -> dict[str, list[float]]:
    by_template: dict[str, list[float]] = defaultdict(list)
    with path.open() as f:
        for row in csv.DictReader(f):
            by_template[row["template_id"]].append(float(row["duration_ms"]))
    return dict(by_template)


def percentile(values: list[float], q: float) -> float:
    s = sorted(values)
    return s[int(q * (len(s) - 1))]


def chart_in_region_vs_external(
    in_region: dict[str, list[float]], external: dict[str, list[float]]
) -> None:
    """Grouped bar chart: in-region vs external p50 with p5-p95 whiskers."""
    templates = KEY_TEMPLATES
    labels = [TEMPLATE_LABELS[t] for t in templates]

    ir_p50 = [percentile(in_region[t], 0.5) for t in templates]
    ir_p5 = [percentile(in_region[t], 0.05) for t in templates]
    ir_p95 = [percentile(in_region[t], 0.95) for t in templates]
    ir_err_lo = [p50 - p5 for p50, p5 in zip(ir_p50, ir_p5, strict=True)]
    ir_err_hi = [p95 - p50 for p50, p95 in zip(ir_p50, ir_p95, strict=True)]

    ex_p50 = [percentile(external[t], 0.5) for t in templates]
    ex_p5 = [percentile(external[t], 0.05) for t in templates]
    ex_p95 = [percentile(external[t], 0.95) for t in templates]
    ex_err_lo = [p50 - p5 for p50, p5 in zip(ex_p50, ex_p5, strict=True)]
    ex_err_hi = [p95 - p50 for p50, p95 in zip(ex_p50, ex_p95, strict=True)]

    fig, ax = plt.subplots(figsize=(10, 6))
    x = np.arange(len(templates))
    w = 0.35

    ax.bar(
        x - w / 2,
        ir_p50,
        w,
        yerr=[ir_err_lo, ir_err_hi],
        label="In-region (Cloud Run)",
        color="#4285F4",
        capsize=3,
    )
    ax.bar(
        x + w / 2,
        ex_p50,
        w,
        yerr=[ex_err_lo, ex_err_hi],
        label="External (laptop)",
        color="#EA4335",
        capsize=3,
    )

    ax.set_xticks(x)
    ax.set_xticklabels(labels, rotation=35, ha="right")
    ax.set_ylabel("Latency (ms)")
    ax.set_title("Model Armor latency by filter config: in-region vs external")
    ax.legend()
    fig.tight_layout()
    fig.savefig(OUT_DIR / "in-region-vs-external.png", dpi=150)
    plt.close(fig)


def chart_filter_stacking(in_region: dict[str, list[float]]) -> None:
    """Vertical bar chart of all templates ordered by p50, showing stacking cost."""
    ordered = sorted(TEMPLATE_LABELS.keys(), key=lambda t: percentile(in_region[t], 0.5))
    labels = [TEMPLATE_LABELS[t] for t in ordered]
    p50s = [percentile(in_region[t], 0.5) for t in ordered]

    fig, ax = plt.subplots(figsize=(11, 6))
    x = np.arange(len(ordered))

    colors = []
    for t in ordered:
        if "combo" in t:
            colors.append("#4285F4")
        elif "pi" in t:
            colors.append("#FBBC04")
        else:
            colors.append("#34A853")

    ax.bar(x, p50s, color=colors)
    ax.set_xticks(x)
    ax.set_xticklabels(labels, rotation=40, ha="right")
    ax.set_ylabel("p50 latency (ms)")
    ax.set_title("Filter stacking cost (in-region)")

    for i, v in enumerate(p50s):
        ax.text(i, v + 2, f"{v:.0f}", ha="center", fontsize=8)

    fig.tight_layout()
    fig.savefig(OUT_DIR / "filter-stacking.png", dpi=150)
    plt.close(fig)


def chart_distributions(in_region: dict[str, list[float]]) -> None:
    """Box plots for key configs showing full distribution shape."""
    templates = KEY_TEMPLATES
    labels = [TEMPLATE_LABELS[t] for t in templates]
    data = [in_region[t] for t in templates]

    fig, ax = plt.subplots(figsize=(10, 6))
    ax.boxplot(
        data,
        vert=True,
        tick_labels=labels,
        whis=(5, 95),
        showfliers=True,
        flierprops={"marker": ".", "markersize": 3, "alpha": 0.4},
        medianprops={"color": "#EA4335"},
    )

    ax.set_xticklabels(labels, rotation=35, ha="right")
    ax.set_ylabel("Latency (ms)")
    ax.set_ylim(0, 800)
    ax.set_title("Latency distribution by filter config (in-region, whiskers = p5-p95)")
    fig.tight_layout()
    fig.savefig(OUT_DIR / "distributions.png", dpi=150)
    plt.close(fig)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    in_region = load_csv(RESULTS_DIR / "latency-in-region.csv")
    external = load_csv(RESULTS_DIR / "latency-external.csv")

    chart_in_region_vs_external(in_region, external)
    chart_filter_stacking(in_region)
    chart_distributions(in_region)

    print(f"Charts written to {OUT_DIR}/")


if __name__ == "__main__":
    main()
