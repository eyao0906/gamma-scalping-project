# Phase 2 Writing Handoff

## Report

**Title:** Optimal Delta-Hedging Frequency under Transaction Costs: A Monte Carlo Replication of Sepp (2013)

**Structure:** Abstract; 1. Introduction; 2. Delta hedging and volatility exposure; 3. Optimal hedging frequency; 4. Numerical methodology; 5. Numerical results; 6. Discussion and limitations; 7. Conclusion; References.

The final PDF is 10 pages. The editable source is `paper/report.qmd`; rendered outputs are `paper/report.pdf` and `paper/report.tex`.

## Reproduction

From the repository root, with Quarto and LuaLaTeX installed:

```powershell
quarto render paper/report.qmd --to pdf
```

Rendering uses existing CSV outputs and figures and does not execute the Phase 1 simulation.

## Editorial and technical changes

- Added the cited Black and Scholes (1973) BibTeX entry; preserved the Sepp (2013) key. The rendered references use the default Pandoc author–date style; citations and cross-references resolve.
- Updated Case II's risk comparison to the audited values 10.8705 gross and 4.4536 net standard deviation at N=1920. Case I's N=240 and N=480 Sharpe estimates are stated as 0.9033803 and 0.9020045, respectively, and treated as a near tie.
- Described coefficient rounding as a plausible, unconfirmed explanation for the reconstructed Case I analytical optimum of 246.54 versus the published 239.
- Clarified the analytical variance approximation's omission of random transaction costs and retained the exact simulated net-variance covariance explanation.
- Tightened repetitive prose to meet the 10-page ceiling. Adjusted the report figure presentation for legible labels and a non-overlapping shared risk legend; figures were regenerated from saved CSV data only.

## Verification and Review

Quarto rendered successfully with LuaLaTeX. The PDF has 10 pages; the title, equations, tables, figures, and references were visually inspected. Generated LaTeX contains no unresolved citation or cross-reference markers. The comparison table continues across pages with a repeated header.

No model parameters, random seeds, algorithms, numerical result CSVs, pathwise outputs, or baseline estimates were changed. No simulation was rerun.

Student review remains necessary to confirm the narrative reflects their understanding and is presented in their own words, as required by the course. No unresolved technical rendering issues remain.