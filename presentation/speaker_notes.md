# Speaking notes

Target slot: ten minutes. The main talk is planned for 9:35; backup frames are untimed. Published results are attributed to Sepp; only the fixed-time GBM section is independently replicated.

## Frame 1 — Title

**Duration:** 0:15 · **Cumulative target:** 0:15

My choice of this paper was actually inspired by last week’s coding assignment, where we compared neural hedging with conventional Black–Scholes delta hedging for a short European call. One question that came up was it created a delta-neutral, short-gamma position, which was why hedging becomes more difficult near maturity if you did the volatility timing experiment. Negative gamma exposure can lead to significant hedging errors when stock prices move sharply.

I did a bit more research after that, and today I will discuss the main insights of Sepp's 2013 paper on delta hedging under transaction costs.

## Frame 2 — The economic question: how often should we hedge?

**Duration:** 0:45 · **Cumulative target:** 1:00

$\Pi = -C + \Delta_C S$

Sepp's objective is not simply to **eliminate directional exposure** through delta hedging, but to maximize the **risk-adjusted profitability of a volatility trade under discrete hedging and transaction costs.** 

The economic motivation is the difference between implied volatility, which determines the option premium, and statistical volatility, which governs the underlying price dynamics. By selling an option when implied volatility exceeds expected realized volatility, the trader seeks to capture this volatility premium while neutralizing first-order directional exposure.

However, more frequent hedging reduces discretization risk **at the expense of higher transaction costs**. Sepp develops an analytical framework to determine the optimal hedging frequency, the preferred rebalancing rule, and the volatility premium required to achieve a target Sharpe ratio.

## Frame 3 — Delta hedging leaves gamma-weighted variance exposure

**Duration:** 0:55 · **Cumulative target:** 1:55

Mathematically, after cancelling the first-order price exposure, gross P&L of a delta-hedged short call consists of positive theta income minus the gamma-weighted squared price movement. Because the short option benefits from time decay. However, because the call's delta increases when the underlying price rises and decreases when it falls, maintaining a delta-neutral position requires buying high and selling low. This adverse rebalancing effect represents the negative gamma exposure, even in the absence of transaction costs. Then using the Black–Scholes PDE, we can express theta in terms of implied variance and cash gamma, yielding the continuous-time P&L dynamics shown here.

Then applying a second-order Taylor approximation over discrete hedging intervals and summing across them gives Sepp's gross P&L equation, which is the difference between implied variance accrued over each interval and the realized squared return, weighted by cash gamma.

Essentially, the profitability of the volatility trade depends on whether theta income sufficiently compensates for gamma losses, before accounting for transaction costs.

## Frame 4 — One analytical framework, four statistical models

**Duration:** 0:55 · **Cumulative target:** 2:50

Starting from the gross P&L equation, Sepp develops three analytical approximations that characterize the profitability, cost and risk of a delta-hedged position. To understand where these relationships come from, consider a simplified diffusion setting with constant cash gamma $G_t$. I'm not going into detailed math derivations here but I tried follow Sepp's paper and most of them are quite

First, expected gross profit is independent of hedging frequency because the expected squared return over each interval is proportional to its length. Summing over all intervals leaves the expected profit determined by the variance premium over the entire maturity.

Second, the implicit transaction costs are proportional to the absolute change in the hedge position. Although individual adjustments become smaller as we hedge more frequently, the increasing number of trades causes total expected costs to grow with the square root of N.

Third, the variance of squared returns is proportional to the squared interval length. This leads to the inverse-N relationship for discretization risk.

In Sepp's paper he then generalizes these approximations by incorporating additional jump-related costs and irreducible risk arising from path-dependent gamma, jumps and stochastic volatility. Combining expected net profit with P&L volatility gives the annualized Sharpe ratio, which we maximize over hedging frequency.

*adaptive hedging determines when to trade based on market movements, rather than specifying the number of trades in advance. the actual number of adjustments, N, becomes a random variable dependent on the realized price path.*

## Frame 5 — Optimal hedging depends on profit, cost and risk

**Duration:** 0:50 · **Cumulative target:** 3:40

I omitted the detailed math here, but to determine the optimal hedging frequency, we need to differentiate the Sharpe ratio with respect to N and set the derivative equal to zero. Define x equals to the square root of N, the stationary condition reduces to a cubic polynomial. Its unique positive root gives the continuous optimal frequency, with N equal to x squared.

So holding other coefficients fixed, Sepp's optimum rises with available profit u and falls with trading costs or irreducible risk. In the simplified case with no residual variance f, we obtain a closed-form solution, where half of the available expected profit is spent on rebalancing. To illustrate these relationships across different underlying dynamics, Sepp considers two hypothetical market settings. Case I represents a lower-volatility market with a tighter bid–ask spread, while Case II represents a higher-volatility market with a wider spread. Their relative implied-volatility premiums are ten and twenty percent, respectively.

## Frame 6 — Equal expected variance does not imply equal Sharpe

**Duration:** 1:05 · **Cumulative target:** 4:45

Sepp introduces four different statistical dynamics to examine how the underlying sources of risk affect the optimal hedging frequency and attainable Sharpe ratio.

Starting with constant-volatility diffusion as the benchmark, jump diffusion introduces sudden price discontinuities that cannot be eliminated through more frequent delta hedging. Stochastic volatility introduces uncertainty in realized variance itself, while the combined model incorporates both sources of risk.

Sepp keeps the expected quadratic variance identical across the four models within each market setting. This allows us to assess the effect of different risk dynamics rather than simply different expected variance levels.

From the table we can see that as we introduce jumps and stochastic volatility, irreducible risk increases, making additional hedge adjustments less effective. Consequently, both the optimal hedging frequency and attainable Sharpe ratio generally decline.

The key takeaway is that knowing the expected realized variance alone is insufficient to determine the optimal hedging policy. How that variance is generated also matters.

## Frame 7 — From a fixed-time optimum to adaptive hedging bands

**Duration:** 0:55 · **Cumulative target:** 5:40

So far, the optimization assumes fixed-time hedging, where adjustments occur at predetermined intervals regardless of market movements. Sepp introduces price-based and delta-based hedging to examine whether adapting the timing of trades to market conditions can improve risk-adjusted profitability.

The price-based strategy rebalances when the underlying price moves beyond a specified threshold, while the delta-based strategy rebalances when the required hedge differs sufficiently from the current position. The latter therefore accounts for option gamma and hedge sensitivity.

Using the expected first-exit time under diffusion, Sepp converts the optimal time-based frequency into a corresponding price band, and then uses representative gamma to approximate the delta band.

To evaluate these strategies, Sepp simulates 2,000 diffusion paths for each market setting, monitoring the adaptive triggers at 10,000 observation points per year.

The results show that both adaptive strategies outperform the fixed-time reference in the two cases.

The key takeaway is that optimizing when to trade, rather than simply how often to trade, can further improve risk-adjusted profitability.

## Frame 8 — The framework also informs trade selection and maturity

**Duration:** 0:50 · **Cumulative target:** 6:30

We can also use the objective in reverse. Beyond determining how often to hedge, Sepp's framework also addresses whether a volatility trade is worth entering in the first place. By rearranging the Sharpe objective, we can estimate the implied-volatility premium required to compensate for transaction costs and achieve a target Sharpe ratio.

The left figure shows that under Case II, optimal Sharpe peaks at short maturities, around one to two months, before gradually declining. The right figure shows that optimal rehedging intervals generally increase with maturity, particularly under stochastic volatility.

Therefore, the framework helps us determine which option maturity to trade, what volatility premium justifies the trade, and how frequently to hedge it.

## Frame 9 — Independent numerical illustration: fixed-time diffusion

**Duration:** 0:40 · **Cumulative target:** 7:10

To independently examine Sepp's analytical framework, we simulate constant-volatility GBM under both market settings and apply fixed-time Black–Scholes delta hedging, *isolating the fundamental trade-off without introducing jumps or stochastic volatility* 

*Trade notional Q: The two market settings have different implied volatilities and therefore different option gamma exposures. Trading the same number of options in both cases would result in different initial gamma risk. The purpose is to ensure comparable initial gamma exposure across both market settings and consistency with Sepp's published numerical results.*

You should be familiar with the Gross PnL equation here, which is the loss we studied in our last week coding assginment, before accounting for transaction cost.

We simulate 20,000 exact GBM paths per case, and compare eight hedging frequencies using common underlying paths. Rather than imposing Sepp's approximations, we calculate the realized portfolio P&L and transaction costs directly.

Since the underlying is a martingale and the hedge is predictable, expected stock-trading gains are zero. Therefore, expected gross profit is exactly the difference between the implied-volatility and statistical-volatility option prices, regardless of hedging frequency. This provides an exact theoretical benchmark against which we can evaluate our simulation results.

## Frame 10 — Numerical evidence for the profit--cost--risk framework

**Duration:** 1:00 · **Cumulative target:** 8:10

*Monte Carlo simulation generates 20,000 possible underlying price paths for each market setting. Along each path, we execute the delta-hedging strategy, record the trading gains and transaction costs, and calculate the terminal P&L. Take mean of gross pnl, TC and net. $\widehat{\mathcal S}(N)=\frac{\widehat{\mathbb E}[\Pi_T^n]} {\widehat{\operatorname{SD}}(\Pi_T^n)\sqrt T}.$*

Before examining the optimal Sharpe ratio, we first examine the three analytical relationships introduced earlier.

First, expected gross profit remains relatively stable across frequencies and close to its exact theoretical benchmark of 4.95 in Case I and 30.05 in Case II. 

Second, increasing the number of hedge intervals from 60 to 240 nearly doubles rebalancing costs in both cases, consistent with Sepp's square-root cost approximation.

Third, gross P&L volatility decreases with hedging frequency, supporting the predicted reduction in discretization risk, although the precise variance approximation is not exact.

Notice that at 1,920 intervals, transaction costs consume the entire gross profit in both cases, resulting in negative expected net P&L.

The numerical results therefore illustrate why neither very infrequent nor excessively frequent hedging is necessarily desirable: more frequent hedging reduces risk but progressively consumes the available profit.

## Frame 11 — The competing effects generate an intermediate Sharpe maximum

**Duration:** 0:45 · **Cumulative target:** 8:55

*Reconstructed analytical: The theoretical Sharpe ratio curve calculated using Sepp's published coefficients u,c,p,f*
*Published Monte Carlo: Sepp's original simulated Sharpe ratios, obtained from 2,000 diffusion paths*
*Replicated Monte Carlo: simulated Sharpe ratios, calculated from 20,000 GBM paths per market setting using the same model parameters and hedging frequencies as Sepp.*
*Best replicated tested N: The frequency that produces the highest empirical Sharpe ratio among the eight standard grid frequencies.*

Combining expected net profit and net P&L volatility gives the Sharpe ratio curves shown here. The green curve reconstructs Sepp's analytical approximation, the grey markers represent his published Monte Carlo results, and the blue curve represents our independent simulation.

Both simulations exhibit the same pattern: Sharpe initially increases as hedging risk declines, but eventually falls as transaction costs dominate.

In Case I, the best grid frequency differs between the two simulations. However, our Sharpe estimates at 240 and 480 intervals are nearly identical, reflecting a relatively flat objective near the maximum. In Case II, both simulations identify 240 as the best grid frequency.

The numerical experiment therefore reproduces the overall Sharpe profile and supports Sepp's central economic mechanism. Sepp's framework successfully identifies a useful intermediate frequency region for balancing risk and profitability.

## Frame 12 — Key takeaways: how should we hedge?

**Duration:** 0:40 · **Cumulative target:** 9:35

In conclusion, Sepp's framework tells us to hedge more when available expected profit supports extra trading, but less when costs or irreducible risk are higher. Under his calibrations, jumps and stochastic volatility reduce the preferred frequency and attainable Sharpe. 

Adaptive rules can improve on the fixed-time reference; the framework also informs entry premiums and maturity. 

Our independent GBM experiment supports the underlying mechanism: stable expected gross profit, square-root cost growth and declining hedging risk produce an intermediate Sharpe maximum.

Ultimately, there is no universally optimal hedging frequency or rebalancing rule. The preferred policy depends on the underlying dynamics, available volatility premium and transaction costs.

## Backup A | Gross expectation and optimal frequency

The exact accounting identity and martingale property remove expected trading gains. Separately, the cubic is obtained by differentiating Sepp's approximate Sharpe objective after substituting x = square root of N; integer feasibility must be checked.

## Backup B | Published and replicated benchmarks

Use this table to distinguish the continuous analytical maximizer, published Monte Carlo grid maximum and replicated grid maximum.

## Backup C | Expected profit and costs

The exact theoretical gross expectation is 30.0532; the simulated gross mean remains close. Rebalancing costs increase roughly as square root of frequency. Total costs include entry.

## Backup D | Why analytical risk can differ from net risk

At high hedge frequency Sepp's variance approximation ignores random costs. The reported analytical standard deviation in Case II is 9.95, similar to our gross standard deviation, but the net standard deviation is much lower. The exact variance decomposition quantifies the difference: the positive covariance offsets more than the cost variance itself. This is consistent with profitable paths also incurring high trading costs. The result helps explain the discrepancy in both Sepp's and our simulations; it does not identify every error in the analytical approximation. At this frequency, expected net profit is negative, so smaller net variance does not imply an attractive trade.
