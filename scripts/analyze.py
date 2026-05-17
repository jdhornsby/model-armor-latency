"""Produce charts from raw latency CSV. Everything computed from per-call data."""

import csv
from collections import defaultdict
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

RESULTS_DIR = Path("results")
OUT_DIR = RESULTS_DIR / "charts"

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


def load_pooled(path: Path) -> dict[str, list[float]]:
    """Load raw CSV and pool all buckets per config."""
    by_config: dict[str, list[float]] = defaultdict(list)
    with path.open() as f:
        for row in csv.DictReader(f):
            by_config[row["template_id"]].append(float(row["duration_ms"]))
    return dict(by_config)


def pct(values: list[float], q: float) -> float:
    s = sorted(values)
    return s[int(q * (len(s) - 1))]


def chart_pooled_median_vs_tail(pooled: dict[str, list[float]]) -> None:
    """Dumbbell: pooled p50 to p99 per config, n=400."""
    configs = [t for t in TEMPLATE_LABELS if t in pooled]

    p50s = [pct(pooled[t], 0.50) for t in configs]
    p99s = [pct(pooled[t], 0.99) for t in configs]
    counts_1s = [sum(1 for v in pooled[t] if v > 1000) for t in configs]
    ns = [len(pooled[t]) for t in configs]
    ratios = [p99 / p50 for p50, p99 in zip(p50s, p99s, strict=True)]
    counts_500 = [sum(1 for v in pooled[t] if v > 500) for t in configs]
    labels = [TEMPLATE_LABELS[t] for t in configs]

    # Classify tail-stable: ratio < 2.0 AND zero calls > 500ms
    stable = [ratios[i] < 2.0 and counts_500[i] == 0 for i in range(len(configs))]

    # Sort by p99 descending
    order = sorted(range(len(configs)), key=lambda i: p99s[i], reverse=True)
    labels = [labels[i] for i in order]
    p50s = [p50s[i] for i in order]
    p99s = [p99s[i] for i in order]
    counts_1s = [counts_1s[i] for i in order]
    ns = [ns[i] for i in order]
    stable = [stable[i] for i in order]

    fig, ax = plt.subplots(figsize=(11, 6))
    y = np.arange(len(labels))

    for i in range(len(labels)):
        color = "#34A853" if stable[i] else "#888888"
        ax.plot([p50s[i], p99s[i]], [y[i], y[i]], color=color, linewidth=1.5, zorder=1)

    stable_mask = [i for i in range(len(labels)) if stable[i]]
    heavy_mask = [i for i in range(len(labels)) if not stable[i]]

    ax.scatter(
        [p50s[i] for i in stable_mask],
        [y[i] for i in stable_mask],
        color="#34A853",
        s=50,
        zorder=2,
        label="Tail-stable (p50)",
    )
    ax.scatter(
        [p99s[i] for i in stable_mask],
        [y[i] for i in stable_mask],
        color="#34A853",
        s=50,
        zorder=2,
        marker="D",
    )
    ax.scatter(
        [p50s[i] for i in heavy_mask],
        [y[i] for i in heavy_mask],
        color="#4285F4",
        s=50,
        zorder=2,
        label="Heavy tail (p50)",
    )
    ax.scatter(
        [p99s[i] for i in heavy_mask],
        [y[i] for i in heavy_mask],
        color="#EA4335",
        s=50,
        zorder=2,
        label="Heavy tail (p99)",
    )

    for i in range(len(labels)):
        annotation = f"{p99s[i]:.0f}ms ({counts_1s[i]} of {ns[i]} >1s)"
        ax.annotate(
            annotation,
            (p99s[i], y[i]),
            textcoords="offset points",
            xytext=(8, 0),
            fontsize=7.5,
            va="center",
        )

    ax.set_xscale("log")
    ax.set_yticks(y)
    ax.set_yticklabels(labels)
    ax.set_xlabel("Latency, log scale (ms)")
    ax.set_title(
        "Median vs tail latency per filter config\n"
        "(pooled across all prompt lengths, n=400 per config, upper point = p99)"
    )
    ax.legend(loc="lower right", fontsize=8)
    ax.invert_yaxis()
    fig.tight_layout()
    fig.savefig(OUT_DIR / "pooled_median_vs_tail.png", dpi=150)
    plt.close(fig)


def chart_latency_bands(pooled: dict[str, list[float]], total_calls: int) -> None:
    """Stacked horizontal bar: percentage of calls in latency bands per config."""
    configs = [t for t in TEMPLATE_LABELS if t in pooled]

    bands: dict[str, list[float]] = {}
    p99s: list[float] = []
    for t in configs:
        vals = pooled[t]
        n = len(vals)
        lt200 = sum(1 for v in vals if v < 200) / n * 100
        b200_500 = sum(1 for v in vals if 200 <= v < 500) / n * 100
        b500_1000 = sum(1 for v in vals if 500 <= v < 1000) / n * 100
        gt1000 = sum(1 for v in vals if v >= 1000) / n * 100
        bands[t] = [lt200, b200_500, b500_1000, gt1000]
        p99s.append(pct(pooled[t], 0.99))

    # Sort by pooled p99 descending (matches the dumbbell chart)
    order = sorted(range(len(configs)), key=lambda i: p99s[i], reverse=True)
    configs_sorted = [configs[i] for i in order]
    labels = [TEMPLATE_LABELS[t] for t in configs_sorted]
    data = np.array([bands[t] for t in configs_sorted])

    total_gt500 = sum(1 for t in pooled for v in pooled[t] if v > 500)
    total_gt1000 = sum(1 for t in pooled for v in pooled[t] if v >= 1000)
    pct_total_500 = total_gt500 / total_calls * 100
    pct_total_1000 = total_gt1000 / total_calls * 100

    fig, ax = plt.subplots(figsize=(11, 6))
    y = np.arange(len(labels))

    colors = ["#4285F4", "#FBBC04", "#EA4335", "#880000"]
    band_labels = ["<200ms", "200-500ms", "500ms-1s", ">1s"]

    left = np.zeros(len(labels))
    for j in range(4):
        ax.barh(y, data[:, j], left=left, color=colors[j], label=band_labels[j])
        left += data[:, j]

    ax.set_yticks(y)
    ax.set_yticklabels(labels)
    ax.set_xlabel("Percentage of calls")
    ax.set_xlim(0, 100)
    ax.set_title(
        "Latency distribution by band per filter config (pooled, n=400 each)\n"
        f"Dataset-wide: {pct_total_500:.2f}% of {total_calls:,} calls >500ms; "
        f"{pct_total_1000:.2f}% >1s"
    )
    ax.legend(loc="lower right", fontsize=8)
    ax.invert_yaxis()
    fig.tight_layout()
    fig.savefig(OUT_DIR / "latency_bands.png", dpi=150)
    plt.close(fig)


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    pooled = load_pooled(RESULTS_DIR / "latency-in-region.csv")
    total_calls = sum(len(v) for v in pooled.values())

    chart_pooled_median_vs_tail(pooled)
    chart_latency_bands(pooled, total_calls)

    print(f"Charts written to {OUT_DIR}/")


if __name__ == "__main__":
    main()
