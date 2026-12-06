# Phase 3 Presentation Handoff

## Presentation

**Title:** Optimal Delta-Hedging Frequency under Transaction Costs  
**Subtitle:** A Monte Carlo Replication of Sepp (2013)  
**Presenter:** Ethan Yao  
**Course:** ACTSC 972 · University of Waterloo · Fall 2026

The deck contains nine timed main frames, including the automatic title frame, followed by two untimed technical backups. The rendered PDF has exactly 11 frames. The main script contains 1,096 spoken words and targets 9:25, leaving 35 seconds for transitions and pacing.

| Frame | Duration | Cumulative target |
|---|---:|---:|
| 1. Title | 0:20 | 0:20 |
| 2. Research question | 1:00 | 1:20 |
| 3. Volatility exposure | 1:15 | 2:35 |
| 4. Cost–risk trade-off | 1:15 | 3:50 |
| 5. Numerical design | 0:55 | 4:45 |
| 6. Profit and costs | 1:05 | 5:50 |
| 7. Sharpe results | 1:35 | 7:25 |
| 8. Analytical risk limitation | 1:15 | 8:40 |
| 9. Conclusions | 0:45 | 9:25 |

## Files and reproduction

- `presentation/Presentation.qmd`: authoritative Beamer source.
- `presentation/Presentation.pdf`: rendered 16:9 presentation.
- `presentation/Presentation.tex`: retained LaTeX source.
- `presentation/speaker_notes.md`: complete timed narrative and backup notes.
- `presentation/generate_figures.py`: presentation-only figure generator.
- `presentation/assets/pnl_case_ii.pdf`: Case II P&L/cost chart.
- `presentation/assets/sharpe_comparison.pdf`: analytical, published, and replicated Sharpe comparison.

Run from the repository root:

```powershell
py -3.14 presentation/generate_figures.py
quarto render presentation/Presentation.qmd --to beamer
```

The chart generator reads the existing Phase 1 CSVs and checks the Case II endpoints. Rendering does not execute a financial simulation.

## Verification

The rendered PDF was inspected frame by frame at presentation scale. All 11 frames have no clipping or overlapping content; equations, tables, charts, and legends remain legible. The two-panel Sharpe chart uses five evenly spaced axis labels for legibility while plotting all eight standard frequencies in both panels. Speaker notes, including the title narration, are hidden from the projected PDF. Quarto/LuaLaTeX rendering succeeds and the PDF contains exactly 11 pages.

## Deviations and remaining review

The optional risk-comparison graphic was not added; Frame 8 uses the requested compact comparison table. No separate references or thank-you frame was added. The referenced STAT 906 QMD's cream/charcoal/blue palette, circular bullets, numbered footline, hidden navigation, Beamer columns, and notes convention were followed without reusing its subject matter.

No experiment settings, seeds, simulation algorithms, numerical result files, or Phase 1 report content were changed. The two presentation charts are generated solely from saved CSV results. No unresolved technical issues remain. The presenter should rehearse the planned pacing and confirm the spoken narrative reflects their own understanding before delivery.