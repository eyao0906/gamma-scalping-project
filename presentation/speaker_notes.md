# Speaking notes

Target slot: ten minutes. The main talk is planned for 9:35; backup frames are untimed. Published results are attributed to Sepp; only the fixed-time GBM section is independently replicated.

## Frame 1 — Title

**Duration:** 0:15 · **Cumulative target:** 0:15

Today I will discuss the main insights of Sepp's 2013 paper on delta hedging under transaction costs, then use our diffusion-based benchmark to examine the profit, cost and risk relationships behind its Sharpe optimization.

## Frame 2 — The economic question: how often should we hedge?

**Duration:** 0:45 · **Cumulative target:** 1:00

Sepp starts from a distinction between replication precision and trading profitability. If transactions were free, finer hedging would reduce discretization error. In practice each adjustment costs money. The paper asks how to estimate expected profit, cost and risk under different price dynamics, what implied volatility justifies the trade, and which rebalancing rule gives the best Sharpe. I will explain the full framework first, then use our fixed-time GBM experiment as a benchmark, not as a substitute for the broader results.

## Frame 3 — Delta hedging leaves gamma-weighted variance exposure

**Duration:** 0:55 · **Cumulative target:** 1:55

The delta hedge removes the first-order exposure to spot movements. Using the pricing PDE, time decay and negative gamma combine into the difference between implied variance and actual instantaneous variance. The discrete analogue is a Taylor approximation weighted by cash gamma. Large squared returns can create losses even when expected variance is below implied variance. The pricing and statistical models play different roles. Using a different volatility to compute delta from the one used to mark the option can introduce extra directional exposure. The paper fixes implied volatility and holds to maturity, so changing vega exposure is outside its main model.

## Frame 4 — One analytical framework, four statistical models

**Duration:** 0:55 · **Cumulative target:** 2:50

The contribution is not a separate optimization for every model. Sepp approximates all four through the same functional form. In diffusion, the mean is approximated by the variance spread times midpoint expected cash gamma. The expected rebalancing cost grows with square root of N because the typical size of each trade decreases as one over square root of N, but there are N trades. Squared-return fluctuations generate the inverse-N term; residual risk remains even with very fine hedging. The Sharpe objective combines these effects after fixed costs. Sepp neglects random transaction-cost effects in the variance approximation; the backup illustrates this limitation.

## Frame 5 — Optimal hedging depends on profit, cost and risk

**Duration:** 0:50 · **Cumulative target:** 3:40

Sepp's optimum rises with available profit and falls with trading costs or irreducible risk, holding the other coefficients fixed. In the limiting case with no residual variance, the optimal number of intervals is the square of available profit divided by twice the cost coefficient; half of available profit goes to rebalancing. For the published results that follow, Sepp uses two hypothetical market settings. Case I has lower volatility and a tighter spread; Case II has higher volatility and a wider spread. Their relative volatility premiums are ten and twenty percent. Several parameters change together, so the cases are not an isolated cost sensitivity test.

## Frame 6 — Equal expected variance does not imply equal Sharpe

**Duration:** 1:05 · **Cumulative target:** 4:45

Within each of the two market settings just introduced, Sepp matches expected quadratic variance across the four statistical models. Jumps cannot be hedged away by trading more frequently between jumps, and require additional trades after a discontinuity. Stochastic variance itself remains random and affects the relation between cash gamma and realized variance. Sepp finds that the autocovariance correction can raise mean short-option profit, because high realized variance can be associated with lower gamma, but the increase in P&L volatility dominates. The combined model incorporates both effects. The table reports Sepp's published analytical results: even at matched expected quadratic variance the preferred frequency and attainable Sharpe decline materially under his calibrations. These are not results of our simulation.

## Frame 7 — From a fixed-time optimum to adaptive hedging bands

**Duration:** 0:55 · **Cumulative target:** 5:40

The time-based optimum is also a convenient input for constructing adaptive rules. The price trigger uses the absolute proportional move since the previous hedge. The expected Brownian first exit time motivates the price band. The delta band multiplies by a representative spot-scaled gamma, so hedge sensitivity informs the threshold. The non-diffusion extension substitutes the square root of expected quadratic variance as a heuristic. The original Monte Carlo results for the diffusion model show higher Sharpes for the mapped bands than for the time-based reference. But the actual numbers of trades are random and not equal across strategies, and delta bands can trigger frequent trading near the strike. The table is published evidence, not an independent band simulation.

## Frame 8 — The framework also informs trade selection and maturity

**Duration:** 0:50 · **Cumulative target:** 6:30

One can use the objective in reverse: how large must the implied-volatility premium be to cover costs and meet a target Sharpe? The coefficients may themselves change with implied volatility. Sepp also varies maturity under the Case II settings: optimal Sharpe peaks around one or two months. Optimal rehedging intervals tend to lengthen with maturity, especially under stochastic volatility, from about three days to seven or eight days; diffusion implies shorter intervals. Total number of intervals is not frequency per year. Finally, the paper finds skewness particularly sensitive to models and strategies; stochastic volatility can produce negative skew. Sharpe is a useful trade-level measure, not a complete description of tail risk.

## Frame 9 — Independent numerical illustration: fixed-time diffusion

**Duration:** 0:40 · **Cumulative target:** 7:10

We now examine both previously introduced cases under constant-volatility GBM and fixed-time hedging. Twenty thousand exact paths per case are shared across eight standard frequencies; the published analytical frequencies are evaluated separately. We use exact portfolio accounting and reconstruct the analytical curves from published coefficients, rather than fitting them to simulation. Because the stock is a martingale and the hedge is bounded and predictable, expected stock-trading gains vanish. The gross mean equals the difference between the two option premiums, scaled by the trade notional for the results.

## Frame 10 — Numerical evidence for the profit--cost--risk framework

**Duration:** 1:00 · **Cumulative target:** 8:10

The independent results support the same economic mechanism in both settings. First, gross mean remains close to its exact theoretical value of 4.95 in Case I and 30.05 in Case II. Second, increasing the number of hedge intervals from 60 to 240 nearly doubles subsequent rebalancing costs in both cases: the multipliers are 1.975 and 1.968, close to the theoretical two. Third, gross P&L volatility decreases as hedging becomes more frequent, consistent with lower discretization risk; this does not establish the exact variance functional form. Net standard deviation is the risk measure used for simulated Sharpe. At the highest frequency, both cases have negative expected net profit. These are the competing effects that determine the optimal frequency.

## Frame 11 — The competing effects generate an intermediate Sharpe maximum

**Duration:** 0:45 · **Cumulative target:** 8:55

Combining expected net profit with P&L volatility produces these Sharpe ratio curves.

At low frequencies, the additional risk reduction from more frequent hedging outweighs the additional costs. At high frequencies, trading costs dominate, and Sharpe declines.

The independent Monte Carlo results closely reproduce Sepp's published findings in both market settings. The analytical approximation identifies a useful intermediate frequency region, although its optimum does not necessarily coincide with the best simulated grid point. Case I's estimates at 240 and 480 are nearly tied.

The numerical experiment therefore supports the central economic mechanism of Sepp's framework.

## Frame 12 — Key takeaways: how should we hedge?

**Duration:** 0:40 · **Cumulative target:** 9:35

Sepp's framework tells us to hedge more when available expected profit supports extra trading, but less when costs or irreducible risk are higher. Under his calibrations, jumps and stochastic volatility reduce the preferred frequency and attainable Sharpe. Adaptive rules can improve on the fixed-time reference; the framework also informs entry premiums and maturity. Our own fixed-time GBM results support stable gross means, square-root cost scaling and declining gross risk. Case I's 240 and 480 intervals are nearly tied; Case II peaks at 240 on our grid. These are conditional results, not universal trading prescriptions.

## Backup A | Gross expectation and optimal frequency

The exact accounting identity and martingale property remove expected trading gains. Separately, the cubic is obtained by differentiating Sepp's approximate Sharpe objective after substituting x = square root of N; integer feasibility must be checked.

## Backup B | Published and replicated benchmarks

Use this table to distinguish the continuous analytical maximizer, published Monte Carlo grid maximum and replicated grid maximum.

## Backup C | Expected profit and costs

The exact theoretical gross expectation is 30.0532; the simulated gross mean remains close. Rebalancing costs increase roughly as square root of frequency. Total costs include entry.

## Backup D | Why analytical risk can differ from net risk

At high hedge frequency Sepp's variance approximation ignores random costs. The reported analytical standard deviation in Case II is 9.95, similar to our gross standard deviation, but the net standard deviation is much lower. The exact variance decomposition quantifies the difference: the positive covariance offsets more than the cost variance itself. This is consistent with profitable paths also incurring high trading costs. The result helps explain the discrepancy in both Sepp's and our simulations; it does not identify every error in the analytical approximation. At this frequency, expected net profit is negative, so smaller net variance does not imply an attractive trade.
