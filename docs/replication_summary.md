# Replication Summary

## Main results

All values below are cash-gamma-normalized units. The Monte Carlo grid maximum is a best tested point, not a global optimum.

| Case | Best tested N, 2,000 | Sharpe, 2,000 | Best tested N, 20,000 | Sharpe, 20,000 | Published MC best grid point |
|---|---:|---:|---:|---:|---|
| I | 240 | 0.9161 | 240 | 0.9034 | N=480, 0.91 |
| II | 240 | 1.3491 | 240 | 1.4004 | N=240, 1.38 |

At N=240, Case I's 20,000-path net mean, net standard deviation, and rebalancing cost are 2.7374, 3.0302, and 1.9485. Its Sharpe ratios at N=240 and N=480 are 0.9033803 and 0.9020045, respectively. These are nearly tied; the simulation does not precisely identify one as the optimum. Case II at N=240 has net mean 14.6444, net standard deviation 10.4570, and rebalancing cost 13.5733. The 2,000-to-20,000 Sharpe change at N=240 is 0.9161 to 0.9034 for Case I and 1.3491 to 1.4004 for Case II.

## Published-optimum evaluations

| Case | Published analytical N | Published MC: P&L / SD / costs / Sharpe | Replicated 20,000: net P&L / net SD / rebalancing cost / Sharpe | Reconstructed coefficient optimum |
|---|---:|---|---|---:|
| I | 239 | 2.80 / 3.07 / 1.98 / 0.91 | 2.7815 / 3.0456 / 1.9531 / 0.9133 | N=246.54, Sharpe 0.8882 |
| II | 129 | 18.28 / 13.98 / 10.03 / 1.31 | 18.4306 / 13.7819 / 10.0232 / 1.3373 | N=129.07, Sharpe 1.2981 |

The reconstructed Case I continuous optimum is N=246.54 versus the published N=239. Rounding of Table 2's displayed coefficients is a plausible explanation for the difference, but the available precision does not establish it conclusively; no coefficient calibration was applied. The reconstructed maximum Sharpe values round to the published Table 2 values (0.89 and 1.30). The best 20,000-path standard-grid point is not required to equal the analytical optimum.

## P&L, costs, and risk

At standard frequencies, mean gross P&L is approximately frequency-independent and statistically consistent with the exact option-price-difference benchmark: 4.9515 for Case I and 30.0532 for Case II. At N=15 versus N=1920, Case I mean total costs rise from 0.7357 to 5.7013 and net P&L falls from 4.1922 to -0.7595. Case II total costs rise from 5.3317 to 39.8464 and net P&L falls from 24.3305 to -9.8866. Net P&L standard deviations decline substantially across the grid, although exact net risk need not be monotone because transaction costs are random. Sepp's analytical variance approximation omits random transaction costs; the simulated exact net P&L variance includes cost variance and its covariance with gross P&L, since $\operatorname{Var}(G-C)=\operatorname{Var}(G)+\operatorname{Var}(C)-2\operatorname{Cov}(G,C)$.

Published versus replicated MC values at the published analytical frequencies are close at the displayed table precision. For Case I N=239, published versus replicated (20,000) values are P&L 2.80 vs 2.7815, volatility 3.07 vs 3.0456, subsequent costs 1.98 vs 1.9531, and Sharpe 0.91 vs 0.9133. For Case II N=129 they are 18.28 vs 18.4306, 13.98 vs 13.7819, 10.03 vs 10.0232, and 1.31 vs 1.3373. The original Monte Carlo used 2,000 paths; remaining small differences are plausible under independent finite samples and published rounding. Case I's replicated grid Sharpe is nearly tied at N=240 and N=480, so selecting one over the other is sensitive to simulation noise.

## Validation and limitations

All nine validation checks pass: Black–Scholes/maturity/notional checks; GBM moments and positivity; independent Eq. (5.1) accounting for ITM and OTM paths; common-path terminal consistency; no-lookahead hedge inputs; gross expectation within four Monte Carlo standard errors; matched-volatility zero-cost sanity; fixed-seed reproducibility; and output/pathwise-summary integrity. No gross-P&L statistical warnings were raised. Saved summaries recompute from pathwise arrays to floating-point tolerance.

Source limits are documented in `source_notes.md`. The local original manuscript was accessible; ResearchGate returned HTTP 403, and the DOI redirected to metadata. Benchmarks were transcribed from the local PDF. The project excludes stochastic volatility, jumps, bands, and market data by design. These outputs are ready for human audit, with the Table 2 rounding discrepancy and Case I near-tie kept explicit.

## Files

- Summaries and comparisons: `results/replication_2000.csv`, `results/replication_20000.csv`, `results/benchmark_comparison.csv`, `results/analytical_results.csv`, `results/optimal_frequencies.csv`.
- Reproducibility and validation: `results/run_metadata.json`, `results/validation_summary.json`, `results/pathwise_results.npz`.
- Figures: `figures/pnl_decomposition.pdf`, `figures/hedging_risk.pdf`, `figures/sharpe_ratio.pdf`.