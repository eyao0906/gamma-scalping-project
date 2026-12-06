# Gamma-Scalping Numerical Replication

This repository contains the diffusion-only numerical replication of Sepp (2013) for the ACTSC 972 project. The original manuscript supplied in the workspace is `OptimalHedgingFrequency4.pdf`; benchmark tables are separately transcribed under `references/benchmarks/`.

## Reproduce

From the repository root, using Python 3.14.7:

```powershell
py -3.14 -m pip install -r requirements.txt
py -3.14 scripts/run_replication.py
py -3.14 scripts/validate_replication.py
```

The run uses no external financial data or network access. The master seed is 972. Each case has a common 1,920-step GBM path set for all eight standard frequencies; 2,000-path outputs are the first 2,000 paths of the 20,000-path outputs. N=239 and N=129 are separate, reproducibly seeded evaluations at the published analytical optima, not Monte Carlo-optimized frequencies.

## Outputs

- `results/replication_2000.csv` and `results/replication_20000.csv`: summary metrics in cash-gamma-normalized and per-option-unit terms.
- `results/pathwise_results.npz`: per-option pathwise terminal prices, gross P&L, opening costs, rebalancing costs, and net P&L; frequency and path ordering are stored alongside arrays.
- `results/analytical_results.csv`, `results/benchmark_comparison.csv`, and `results/optimal_frequencies.csv`: reconstructed analytical curves and published-versus-replicated comparisons.
- `results/run_metadata.json` and `results/validation_summary.json`: seeds, versions, configuration, and validation evidence.
- `figures/`: the three required vector PDF figures.
- `docs/source_notes.md`, `docs/numerical_methodology.md`, and `docs/replication_summary.md`: source record and human audit handoff.

All P&L and costs in the unsuffixed summary columns are multiplied by the unrounded cash-gamma notional. Columns ending in `_option_unit` are unscaled. Sharpe ratios are scale invariant. Published Table 3/5 “Costs” exclude opening cost; the generated summaries report opening, rebalancing, and total costs separately.

## Scope

Only the lognormal diffusion model, short European calls, time-based delta hedging, and the specified published frequency grid are included. `paper/` and `presentation/` are reserved for later course-project phases.

## Render Report

With Quarto and LuaLaTeX installed, render the report from the repository root:

```powershell
quarto render paper/report.qmd --to pdf
```

The report uses the saved numerical results and figures; rendering does not run the simulation. Quarto writes `paper/report.pdf` and the retained `paper/report.tex` source.

## Render Presentation

From the repository root, regenerate the presentation charts and render the Beamer deck:

```powershell
py -3.14 presentation/generate_figures.py
quarto render presentation/Presentation.qmd --to beamer
```

The chart script reads the frozen Phase 1 CSV outputs only; it does not rerun the simulation. Quarto writes `presentation/Presentation.pdf` and the retained `presentation/Presentation.tex` source.