# Numerical Methodology

## Objective and source

This phase replicates only the diffusion-model, time-based delta-hedging results in Sepp (2013): Section 2's Black–Scholes volatility P&L mechanism; Section 3.2 and Eqs. (3.11)–(3.14)'s Sharpe framework; Section 4.1 and Eqs. (4.1)–(4.5)'s diffusion coefficients; Section 5.1 and Eq. (5.1)'s discrete P&L accounting; Tables 1–3 and 5. Source details and transcription caveats are in `source_notes.md`; the benchmark CSVs preserve the published displayed precision.

## Market and option model

Each case starts with $S_0=K=T=1$, zero interest and dividend rates, and a short European call. Case I uses implied volatility 0.165, realized volatility 0.15, and proportional spread 0.001. Case II uses 0.30, 0.25, and 0.004. The premium and each pre-maturity hedge delta use implied volatility; price paths use realized volatility. Exact GBM transitions are sampled as $S_{j+1}=S_j\exp(-\tfrac12\sigma_r^2\Delta t+\sigma_r\sqrt{\Delta t}Z_j)$, with independent standard normal shocks. There is no Euler step or historical data.

## Frequencies, samples, and seeds

The common grid has 1,920 intervals. Standard strategies use $N=[15,30,60,120,240,480,960,1920]$ by extracting equally spaced observations; all eight therefore share the same case-specific paths and terminal prices. The 2,000-path dataset is the first 2,000 rows of the 20,000-path dataset. Published analytical optima $N=239$ and $N=129$ are independently simulated on exact equal-time grids with separate seeds. The master seed is 972 and the generator is NumPy `Generator(PCG64)`. Case and role seeds are deterministically derived with `SeedSequence`; actual integer seeds and row ordering are recorded in `results/run_metadata.json`. Path generation is batched in float64.

## Notional and accounting

The per-option cash gamma is $G_0=\tfrac12S_0^2\Gamma_{BS}(0,S_0,K,T,\sigma_i)$. The position size is the unrounded $Q=1000/G_0$: 830.0071478866589 for Case I and 1520.9922370814916 for Case II. Pathwise arrays are stored per option unit; generated summary measures are supplied both per unit and multiplied by this fixed $Q$.

For a short call with long delta hedge, exact gross terminal P&L is initial Black–Scholes premium minus call payoff plus the held delta times each underlying price change. The opening cost is $(k/2)S_0|\Delta_0|$. At each $j=1,\ldots,N$, subsequent cost is $(k/2)S_j|\Delta_j-\Delta_{j-1}|$, including the maturity settlement delta (one ITM, zero OTM; the ATM tie is set to zero). Net P&L is gross P&L less opening and subsequent costs. Validation independently sums Eq. (5.1)'s incremental portfolio accounting on ITM and OTM hand paths and compares it with this terminal expression.

The paper's Tables 3 and 5 “Costs” are subsequent rebalancing costs only, while their P&L includes the opening cost through the adjusted $u$. Generated results retain opening, subsequent, and total costs; benchmark comparison maps “Costs” to subsequent rebalancing cost.

## Analytical reconstruction and statistics

Table 2's diffusion coefficients $u,c,p,f$ are transcribed as displayed percentages and divided by 100. The reconstruction evaluates $E[\mathrm{net}]=(u-c\sqrt{N})Q$, $\mathrm{SD}=Q\sqrt{p/N+f}$, and the annualized Sharpe ratio $E[\mathrm{net}]/(\mathrm{SD}\sqrt{T})$. This is a reconstruction from rounded published coefficients, not a fresh derivation. A bounded scalar optimizer finds the continuous maximum, and a separate integer search finds the best integer frequency; neither is confused with the best Monte Carlo point on the eight-frequency grid. Analytical variance omits random transaction-cost variance as in the source approximation.

Monte Carlo standard deviations use exact net and gross P&L with `ddof=1`. Sharpe is computed from exact net P&L; mean standard errors are sample standard deviation divided by $\sqrt{n}$. The exact expected gross-P&L benchmark is $Q[C_{BS}(\sigma_i)-C_{BS}(\sigma_r)]$. Results and figures use the 20,000-path estimates as primary; 2,000-path results are retained for comparison with the original experiment.

## Deviations

The requested replication uses the supplied $S_0=1$, exact 1,920-step common grid, 20,000 nested sample, and unrounded notionals. It does not reproduce the source's price- or delta-band strategies, jump/stochastic-volatility models, or the 10,000-observation band simulation. Table 2 rounding gives a reconstructed Case I continuous optimum near 246.54 rather than the published 239; Case II reconstructs near 129.07. These source values remain unchanged and the discrepancy is reported in the results handoff.