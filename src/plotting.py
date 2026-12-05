"""Publication-style figures for the diffusion replication."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


def create_figures(
    summary: pd.DataFrame,
    analytical: pd.DataFrame,
    benchmark_comparison: pd.DataFrame,
    expected_gross: dict[str, float],
    optimal_frequencies: pd.DataFrame,
    output_dir: Path,
) -> None:
    """Write the three required vector figures from saved numerical tables."""
    output_dir.mkdir(parents=True, exist_ok=True)
    cases = [("case_i", "Case I"), ("case_ii", "Case II")]
    colors = {"gross": "#356b8c", "cost": "#c17b2d", "net": "#39785b"}
    plt.rcParams.update({"font.family": "serif", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False})

    fig, axes = plt.subplots(1, 2, figsize=(6.5, 2.4), sharey=False, constrained_layout=True)
    for ax, (case, label) in zip(axes, cases):
        rows = summary[(summary.case == case) & (summary.n_paths == 20000) & (summary.frequency_role == "standard_grid")].sort_values("frequency")
        ax.plot(rows.frequency, rows.mean_gross_pnl, "o-", color=colors["gross"], label="Mean gross P&L")
        ax.plot(rows.frequency, rows.mean_total_cost, "s-", color=colors["cost"], label="Mean total costs")
        ax.plot(rows.frequency, rows.mean_net_pnl, "^-", color=colors["net"], label="Mean net P&L")
        ax.axhline(expected_gross[case], color=colors["gross"], linestyle="--", linewidth=1, label="Exact expected gross P&L")
        ax.set_xscale("log", base=2)
        ax.set_xticks(rows.frequency, labels=[str(n) for n in rows.frequency])
        ax.set_xlabel("Hedging frequency, N (rebalances/year)")
        ax.set_ylabel("P&L / cost (cash-gamma-normalized units)")
        ax.set_title(label)
        ax.grid(axis="y", alpha=0.25)
        ax.legend(frameon=False, fontsize=8)
    fig.savefig(output_dir / "pnl_decomposition.pdf", bbox_inches="tight")
    plt.close(fig)

    fig, axes = plt.subplots(1, 2, figsize=(6.5, 2.4), sharey=False)
    for ax, (case, label) in zip(axes, cases):
        curve = analytical[(analytical.case == case) & (analytical.frequency_role == "fine_curve")].sort_values("frequency")
        bench = benchmark_comparison[(benchmark_comparison.case == case) & (benchmark_comparison.metric == "vol")]
        standard = summary[(summary.case == case) & (summary.n_paths == 20000) & (summary.frequency_role == "standard_grid")].sort_values("frequency")
        ax.plot(curve.frequency, curve.std_net_pnl, color="#39785b", label="Analytical approx. (random costs omitted)")
        ax.plot(standard.frequency, standard.std_net_pnl, "o-", color="#356b8c", label="Replicated MC net SD")
        ax.scatter(bench.frequency, bench.published_mc, marker="x", color="#c17b2d", label="Published MC SD", zorder=3)
        ax.set_xscale("log")
        ax.set_xlabel("Hedging frequency, N")
        ax.set_ylabel("Terminal P&L SD (normalized units)")
        ax.set_title(label)
        ax.grid(alpha=0.25)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, frameon=False, fontsize=8, loc="lower center", ncol=3)
    fig.subplots_adjust(left=0.14, right=0.98, bottom=0.27, top=0.88, wspace=0.42)
    fig.savefig(output_dir / "hedging_risk.pdf", bbox_inches="tight")
    plt.close(fig)

    fig, axes = plt.subplots(1, 2, figsize=(6.5, 2.4), sharey=False, constrained_layout=True)
    for ax, (case, label) in zip(axes, cases):
        curve = analytical[(analytical.case == case) & (analytical.frequency_role == "fine_curve")].sort_values("frequency")
        bench = benchmark_comparison[(benchmark_comparison.case == case) & (benchmark_comparison.metric == "sharpe")]
        standard = summary[(summary.case == case) & (summary.n_paths == 20000) & (summary.frequency_role == "standard_grid")].sort_values("frequency")
        optimum = optimal_frequencies[optimal_frequencies.case == case].iloc[0]
        ax.plot(curve.frequency, curve.sharpe_ratio, color="#39785b", label="Reconstructed analytical")
        ax.scatter(bench.frequency, bench.published_mc, marker="x", color="#c17b2d", label="Published MC")
        ax.plot(standard.frequency, standard.sharpe_ratio, "o-", color="#356b8c", label="Replicated MC, 20,000")
        ax.axvline(optimum.published_analytical_frequency, color="#777777", linestyle=":", linewidth=1, label="Published analytical N*")
        best = standard.loc[standard.sharpe_ratio.idxmax()]
        ax.scatter([best.frequency], [best.sharpe_ratio], marker="*", s=105, color="#a54848", label="Best tested MC frequency")
        ax.set_xscale("log")
        ax.set_xlabel("Hedging frequency, N")
        ax.set_ylabel("Annualized Sharpe ratio")
        ax.set_title(label)
        ax.grid(alpha=0.25)
        ax.legend(frameon=False, fontsize=7.5)
    fig.savefig(output_dir / "sharpe_ratio.pdf", bbox_inches="tight")
    plt.close(fig)