# Source Notes

## Bibliographic source

Artur Sepp (2013), “When You Hedge Discretely: Optimization of Sharpe Ratio for Delta-Hedging Strategy under Discrete Hedging and Transaction Costs,” *Journal of Investment Strategies*, 3(1), 19–59. DOI: [10.21314/JOIS.2013.023](https://doi.org/10.21314/JOIS.2013.023).

The local source used for verification is `OptimalHedgingFrequency4.pdf`, a 37-page manuscript bearing the published journal citation. Supplementary sources: [ResearchGate manuscript](https://www.researchgate.net/publication/304557095_When_you_hedge_discretely_optimization_of_the_Sharpe_ratio_for_the_Delta-hedging_strategy_under_discrete_hedging_and_transaction_costs) and [author's exposition](https://artursepp.com/2017/05/01/how-to-optimize-volatility-trading-and-delta-hedging-strategies-under-the-discrete-hedging-with-transaction-costs/). The local manuscript was accessible; ResearchGate returned HTTP 403 and the DOI webpage redirected to metadata rather than full text.

## Source locations and conventions

- Section 2, Eq. (2.4): cash gamma is $\Gamma=\tfrac12 S^2\Gamma_{BS}$.
- Section 3.2, Eqs. (3.11)–(3.14): $V(N)=p/N+f$ and $S(N)=(u-c\sqrt{N})/\sqrt{T(p/N+f)}$; the source gives a unique continuous optimum and rounds it to an integer.
- Section 4.1, Eqs. (4.1)–(4.5): zero-drift lognormal diffusion, approximate expected P&L, cost coefficient, and variance coefficients.
- Section 5.1, Eq. (5.1), printed page 16: initial entry cost is charged at $t_0$; each subsequent hedge adjustment is charged at its observation price; at maturity the call settlement delta is one ITM and zero OTM. The source does not specify the probability-zero ATM tie; this implementation uses zero.
- Section 5.1: original Monte Carlo uses 2,000 paths. It describes 10,000 within-year price observations for band strategies; the present fixed-time replication instead follows the requested 1,920-interval standard frequency grid.
- Table 1: diffusion inputs are $\sigma_i=16.50\%$, $\sigma_r=15\%$, $k=0.001$ (Case I), and $\sigma_i=30\%$, $\sigma_r=25\%$, $k=0.004$ (Case II). The study assumes zero rates and dividends for this experiment.
- Table 2: diffusion coefficients and optimal-frequency summary are preserved in `references/benchmarks/sepp_table2_diffusion.csv`.
- Tables 3 and 5: time-based diffusion results for Cases I and II are preserved in their respective benchmark CSVs, including published analytical and Monte Carlo columns and displayed precision.

## Normalization, units, and cost treatment

The manuscript states the simulation notional as $Q=1000/\Gamma(0,T,S;\sigma_i)$, rounded there to 830 and 1521. This replication computes the unrounded values, 830.0071478866589 and 1520.9922370814916, from the stated cash-gamma formula. P&L and costs are reported both per option unit and multiplied by this fixed positive $Q$; Sharpe is scale invariant.

The Table 2 coefficients are printed in percent. The reconstruction converts each displayed coefficient to a fraction by dividing by 100, then scales means by $Q$ and variance-derived standard deviations by $Q$. Table 2's displayed precision is limited, so reconstructed results need not equal Table 3/5 beyond their rounding.

Equation (5.1) includes the opening hedge-entry fee and every subsequent delta adjustment, including the maturity settlement adjustment. Tables 3 and 5's “Costs” values correspond to subsequent rebalancing costs only; the opening cost is included in their P&L through the source's adjusted $u$. This is confirmed by Section 4.1's definition of $u_{df}$ and by the table values $C(N)=c\sqrt{N}$. Generated summaries retain opening, subsequent, and total costs separately; the benchmark comparison uses the source's “Costs” meaning.

## Ambiguities and limits

The manuscript's Table 3/5 P&L and volatility values are rounded to two decimals, and Table 2 coefficients are rounded to four decimal places (two for Sharpe). The source's handoff between normalized coefficients and table-level trade notional is not stated as a separate unit equation; the stated notional and reproduced row magnitudes support multiplying mean/variance coefficients in fractional units by $Q$/$Q^2$. No values are inferred from the supplementary blog. Benchmark CSVs are transcription of the local manuscript, not simulation outputs.