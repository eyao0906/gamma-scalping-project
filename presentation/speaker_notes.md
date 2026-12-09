# Speaking notes

Target slot: ten minutes. The main talk is planned for 9:35; backup frames are untimed. Published results are attributed to Sepp; only the fixed-time GBM section is independently replicated.

## Frame 1 — Title

**Duration:** 0:15 · **Cumulative target:** 0:15

Today I will discuss the main insights of Sepp's 2013 paper on delta hedging under transaction costs, then use our diffusion-based benchmark to examine the accuracy of its analytical approximation.

## Frame 2 — The economic question: how often should we hedge?

**Duration:** 0:45 · **Cumulative target:** 1:00

Sepp starts from a distinction between replication precision and trading profitability. If transactions were free, finer hedging would reduce discretization error. In practice each adjustment costs money. The paper asks how to estimate expected profit, cost and risk under different price dynamics, what implied volatility justifies the trade, and which rebalancing rule gives the best Sharpe. I will explain the full framework first, then use our fixed-time GBM experiment as a benchmark, not as a substitute for the broader results.

## Frame 3 — Delta hedging leaves gamma-weighted variance exposure

**Duration:** 0:55 · **Cumulative target:** 1:55

The delta hedge removes the first-order exposure to spot movements. Using the pricing PDE, time decay and negative gamma combine into the difference between implied variance and actual instantaneous variance. The discrete analogue is a Taylor approximation weighted by cash gamma. Large squared returns can create losses even when expected variance is below implied variance. The pricing and statistical models play different roles. Using a different volatility to compute delta from the one used to mark the option can introduce extra directional exposure. The paper fixes implied volatility and holds to maturity, so changing vega exposure is outside its main model.

## Frame 4 — One analytical framework, four statistical models

**Duration:** 0:55 · **Cumulative target:** 2:50

The contribution is not a separate optimization for every model. Sepp approximates all four through the same functional form. In diffusion, the mean is approximated by the variance spread times midpoint expected cash gamma. The expected rebalancing cost grows with square root of N because the typical size of each trade decreases as one over square root of N, but there are N trades. Squared-return fluctuations generate the inverse-N term; residual risk remains even with very fine hedging. The Sharpe objective combines these effects after fixed costs. Sepp neglects random transaction-cost effects in variance, which we will examine later.

## Frame 5 — The optimal frequency is conditional on cost and risk

**Duration:** 0:55 · **Cumulative target:** 3:45

Writing x as the square root of the number of intervals gives the cubic on the slide, an equivalent version of Sepp's stationary condition. Its left side increases on the positive domain, so the continuous maximizer is unique. The economic conclusion is straightforward: increasing available profit supports finer hedging; increasing transaction costs or irreducible risk makes extra adjustments less valuable. In the simplified case with no residual variance, half of available expected profit is spent on rebalancing. That rule is illustrative, not an exact result for models with large residual risk.

## Frame 6 — Equal expected variance does not imply equal Sharpe

**Duration:** 1:05 · **Cumulative target:** 4:50

In Sepp's four models, the statistical expected quadratic variance is matched within each case. Jumps cannot be hedged away by trading more frequently between jumps, and require additional trades after a discontinuity. Stochastic variance itself remains random and affects the relation between cash gamma and realized variance. Sepp finds that the autocovariance correction can raise mean short-option profit, because high realized variance can be associated with lower gamma, but the increase in P&L volatility dominates. The combined model incorporates both effects. The table reports Sepp's published analytical results: even at matched expected quadratic variance the preferred frequency and attainable Sharpe decline materially under his calibrations. These are not results of our simulation.

## Frame 7 — From a fixed-time optimum to adaptive hedging bands

**Duration:** 0:55 · **Cumulative target:** 5:45

The time-based optimum is also a convenient input for constructing adaptive rules. The expected Brownian first exit time motivates the price band. The delta band multiplies by a representative spot-scaled gamma, so hedge sensitivity informs the threshold. The non-diffusion extension substitutes the square root of expected quadratic variance as a heuristic. The original Monte Carlo results for the diffusion model show higher Sharpes for the mapped bands than for the time-based reference. But the actual numbers of trades are random and not equal across strategies, and delta bands can trigger frequent trading near the strike. The table is published evidence, not an independent band simulation.

## Frame 8 — The framework also informs trade selection and maturity

**Duration:** 0:50 · **Cumulative target:** 6:35

One can use the objective in reverse: how large must the implied-volatility premium be to cover costs and meet a target Sharpe? The coefficients may themselves change with implied volatility. Sepp also varies maturity under the Case II settings: optimal Sharpe peaks around one or two months, while the optimal time between hedge adjustments rises from around three trading days to seven or eight days at long maturities. Total number of intervals is not frequency per year. Finally, the paper finds skewness particularly sensitive to models and strategies; stochastic volatility can produce negative skew. Sharpe is a useful trade-level measure, not a complete description of tail risk.

## Frame 9 — Independent numerical illustration: fixed-time diffusion

**Duration:** 0:50 · **Cumulative target:** 7:25

The independent experiment examines Sepp's expected profit, transaction cost and P&L variance approximations, and the resulting Sharpe-maximizing hedging frequency. We use the original two one-year at-the-money call settings, with initial cash gamma scaled to one thousand. Twenty thousand exact GBM paths are shared across the eight standard frequencies; the published analytical frequencies are evaluated separately. Net P&L deducts opening and subsequent trading costs. Under our zero-drift GBM model, predictable stock-trading gains have zero expectation, so the exact expected gross profit is the difference between the two Black–Scholes premiums. The independent implementation is restricted to fixed-time diffusion in Tables 3 and 5.

## Frame 10 — Numerical evidence for the profit--cost--risk framework

**Duration:** 1:00 · **Cumulative target:** 8:25

Before comparing Sharpe ratios, consider the individual quantities that determine them.

First, expected gross profit remains close to thirty across all hedging frequencies, consistent with our exact theoretical expectation of 30.05.

Second, transaction costs increase substantially. Subsequent rebalancing cost divided by the square root of frequency approaches 0.871, close to Sepp's analytical coefficient of 0.869.

Third, gross P&L volatility decreases as the hedge is adjusted more frequently. This supports the general reduction in discretization risk predicted by the framework, although the precise variance approximation is not exact.

We therefore observe the two competing effects: increasing frequency reduces risk but also reduces expected net profitability. These are the ingredients of the Sharpe ratio optimization.

## Frame 11 — The competing effects generate an intermediate Sharpe maximum

**Duration:** 0:45 · **Cumulative target:** 9:10

Combining expected net profit with P&L volatility produces these Sharpe ratio curves.

At low frequencies, the additional risk reduction from more frequent hedging outweighs the additional costs. At high frequencies, trading costs dominate, and Sharpe declines.

The independent Monte Carlo results closely reproduce Sepp's published findings in both market settings. The analytical approximation identifies a useful intermediate frequency region, although its optimum does not necessarily coincide with the best simulated grid point. Case I's estimates at 240 and 480 are nearly tied.

The numerical experiment therefore supports the central economic mechanism of Sepp's framework.

## Frame 12 — Conclusions

**Duration:** 0:25 · **Cumulative target:** 9:35

Sepp provides a common analytical framework balancing expected volatility-trading profit, costs and residual risk. Price dynamics, rebalancing rules and maturity influence the preferred policy, and the framework informs the required implied-volatility premium. Our fixed-time GBM replication supports the individual relationships and reproduces the intermediate Sharpe-maximizing region. Approximation limitations are supplementary.

## Backup A | Exact GBM expectation

The exact accounting identity and martingale property remove expected trading gains. This does not replace Sepp's variance or cost framework.

## Backup B | Published and replicated benchmarks

Use this table to distinguish the continuous analytical maximizer, published Monte Carlo grid maximum and replicated grid maximum.

## Backup C | Expected profit and costs

The exact theoretical gross expectation is 30.0532; the simulated gross mean remains close. Rebalancing costs increase roughly as square root of frequency. Total costs include entry.

## Backup D | Why analytical risk can differ from net risk

At high hedge frequency Sepp's variance approximation ignores random costs. The reported analytical standard deviation in Case II is 9.95, similar to our gross standard deviation, but the net standard deviation is much lower. The exact variance decomposition quantifies the difference: the positive covariance offsets more than the cost variance itself. This is consistent with profitable paths also incurring high trading costs. The result helps explain the discrepancy in both Sepp's and our simulations; it does not identify every error in the analytical approximation. At this frequency, expected net profit is negative, so smaller net variance does not imply an attractive trade.
