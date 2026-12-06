"""Create presentation-scale charts from the frozen replication CSV files."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.lines import Line2D


ROOT = Path(__file__).resolve().parents[1]
ASSET_DIR = ROOT / "presentation" / "assets"
STANDARD_FREQUENCIES = [15, 30, 60, 120, 240, 480, 960, 1920]
SHARPE_AXIS_TICKS = [15, 60, 240, 960, 1920]
COLORS = {
    "background": "#FDF6E3",
    "text": "#2B2B2B",
    "accent": "#2E6F95",
    "cost": "#C17B2D",
    "net": "#39785B",
    "published": "#777777",
    "best": "#9B4A48",
}


def _style_axes(ax: plt.Axes) -> None:
    ax.set_facecolor(COLORS["background"])
    ax.tick_params(axis="both", labelsize=14, colors=COLORS["text"], length=3)
    ax.xaxis.label.set_color(COLORS["text"])
    ax.yaxis.label.set_color(COLORS["text"])
    ax.title.set_color(COLORS["accent"])
    for spine in ax.spines.values():
        spine.set_color("#777777")
        spine.set_linewidth(0.7)
    ax.grid(axis="y", color="#B9B2A3", linewidth=0.55, alpha=0.55)


def make_pnl_figure(summary: pd.DataFrame) -> None:
    rows = summary[
        (summary["case"] == "case_ii")
        & (summary["n_paths"] == 20000)
        & (summary["frequency_role"] == "standard_grid")
    ].sort_values("frequency")
    if rows["frequency"].tolist() != STANDARD_FREQUENCIES:
        raise ValueError("Expected the eight audited Case II standard frequencies")
    if not np.isclose(rows.iloc[0]["mean_total_cost"], 5.331696882154316, atol=1e-10):
        raise ValueError("Case II endpoint does not match the frozen Phase 1 result")
    if not np.isclose(rows.iloc[-1]["mean_net_pnl"], -9.886608422526052, atol=1e-10):
        raise ValueError("Case II terminal net P&L does not match the frozen Phase 1 result")

    fig, ax = plt.subplots(figsize=(8.5, 3.2), facecolor=COLORS["background"])
    _style_axes(ax)
    ax.plot(rows.frequency, rows.mean_gross_pnl, marker="o", linewidth=2.2, markersize=6, color=COLORS["accent"], label="Mean gross P&L")
    ax.plot(rows.frequency, rows.mean_total_cost, marker="s", linewidth=2.2, markersize=6, color=COLORS["cost"], label="Mean total costs")
    ax.plot(rows.frequency, rows.mean_net_pnl, marker="^", linewidth=2.2, markersize=6, color=COLORS["net"], label="Mean net P&L")
    ax.axhline(30.0532, color=COLORS["accent"], linestyle="--", linewidth=1.5, label="Exact expected gross P&L")
    ax.set_xscale("log", base=2)
    ax.set_xticks(STANDARD_FREQUENCIES, labels=[str(value) for value in STANDARD_FREQUENCIES])
    ax.set_xlabel("Hedge intervals per year", fontsize=15)
    ax.set_ylabel("P&L / cost (normalized units)", fontsize=15)
    ax.set_title("Case II", fontsize=16, loc="left", pad=7)
    handles, labels = ax.get_legend_handles_labels()
    fig.legend(handles, labels, frameon=False, fontsize=12.5, loc="upper center", ncol=2, bbox_to_anchor=(0.55, 1.02))
    fig.subplots_adjust(left=0.12, right=0.985, bottom=0.22, top=0.77)
    fig.savefig(ASSET_DIR / "pnl_case_ii.pdf", bbox_inches="tight", facecolor=COLORS["background"])
    plt.close(fig)


def make_sharpe_figure(summary: pd.DataFrame, analytical: pd.DataFrame, benchmarks: pd.DataFrame) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(9.5, 3.4), facecolor=COLORS["background"], sharex=True)
    for ax, case, title in zip(axes, ("case_i", "case_ii"), ("Case I", "Case II")):
        _style_axes(ax)
        curve = analytical[
            (analytical["case"] == case) & (analytical["frequency_role"] == "fine_curve")
        ].sort_values("frequency")
        replicated = summary[
            (summary["case"] == case)
            & (summary["n_paths"] == 20000)
            & (summary["frequency_role"] == "standard_grid")
        ].sort_values("frequency")
        published = benchmarks[
            (benchmarks["case"] == case)
            & (benchmarks["metric"] == "sharpe")
            & (benchmarks["frequency"].isin(STANDARD_FREQUENCIES))
        ].sort_values("frequency")
        best = replicated.loc[replicated["sharpe_ratio"].idxmax()]

        ax.plot(curve.frequency, curve.sharpe_ratio, color=COLORS["net"], linewidth=2.4)
        ax.plot(replicated.frequency, replicated.sharpe_ratio, color=COLORS["accent"], marker="o", linewidth=2.2, markersize=6)
        ax.scatter(published.frequency, published.published_mc, color=COLORS["published"], marker="x", s=54, linewidth=1.8, zorder=4)
        ax.scatter([best.frequency], [best.sharpe_ratio], color=COLORS["best"], marker="*", s=150, edgecolors=COLORS["background"], linewidths=0.6, zorder=5)
        ax.set_xscale("log", base=2)
        ax.set_xticks(SHARPE_AXIS_TICKS, labels=[str(value) for value in SHARPE_AXIS_TICKS])
        ax.set_xlabel("Hedge intervals per year", fontsize=14)
        ax.set_ylabel("Annualized Sharpe ratio", fontsize=14)
        ax.set_title(title, fontsize=16, loc="left", pad=6)

    legend_handles = [
        Line2D([0], [0], color=COLORS["net"], linewidth=2.4, label="Reconstructed analytical"),
        Line2D([0], [0], color=COLORS["published"], marker="x", linestyle="none", markersize=7, markeredgewidth=1.8, label="Published Monte Carlo"),
        Line2D([0], [0], color=COLORS["accent"], marker="o", linewidth=2.2, markersize=6, label="Replicated Monte Carlo (20,000)"),
        Line2D([0], [0], color=COLORS["best"], marker="*", linestyle="none", markersize=12, label="Best replicated tested N"),
    ]
    fig.legend(handles=legend_handles, frameon=False, fontsize=12, loc="upper center", ncol=2, bbox_to_anchor=(0.53, 1.02))
    fig.subplots_adjust(left=0.08, right=0.99, bottom=0.19, top=0.78, wspace=0.28)
    fig.savefig(ASSET_DIR / "sharpe_comparison.pdf", bbox_inches="tight", facecolor=COLORS["background"])
    plt.close(fig)


def main() -> None:
    ASSET_DIR.mkdir(parents=True, exist_ok=True)
    summary = pd.read_csv(ROOT / "results" / "replication_20000.csv")
    analytical = pd.read_csv(ROOT / "results" / "analytical_results.csv")
    benchmarks = pd.read_csv(ROOT / "results" / "benchmark_comparison.csv")
    make_pnl_figure(summary)
    make_sharpe_figure(summary, analytical, benchmarks)
    print(f"Wrote presentation figures to {ASSET_DIR.relative_to(ROOT)}")


if __name__ == "__main__":
    main()