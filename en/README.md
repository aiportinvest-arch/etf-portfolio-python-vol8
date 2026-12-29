# Code for *ETF Portfolios: Size Them Only as Far as the Evidence Goes* (Python, 7)

Author: Jason Lee. The experiment scripts and their saved output, one folder per chapter.

| Folder | Chapter | Scripts |
|---|---|---|
| `ch01/` | Chapter 1  The Question of This Book: Not How Much You Can Make, but How Much You Can Lose | ch01_book_budget.py, ch01_episodes_synth.py, ch01_site_drawdowns.py |
| `ch02/` | Chapter 2  The ETF Universe Map: What to Test out of 1,190 | ch02_liquidity_check.py, ch02_loader_rules_synth.py, ch02_universe_map.py |
| `ch03/` | Chapter 3  Measuring Loss: Depth, Length, Bad Days and the Price of Insurance | ch03_measures_synth.py, ch03_tail_node.py, ch03_window_metrics_book.py |
| `ch04/` | Chapter 4  Roles of Asset Classes: What Grows and What Protects | ch04_corr_rates.py, ch04_fx_cushion.py, ch04_fxhedge.py |
| `ch05/` | Chapter 5  Building the Core: Same Cost, Same Rebalancing, One Line-Up | ch05_frontier.py, ch05_rebalance.py, ch05_static_core.py |
| `ch06/` | Chapter 6  Risk Budget: An Overlay Is Insurance | ch06_month_end_overlay.py, ch06_overlay_receipt.py, ch06_voltarget.py |
| `ch07/` | Chapter 7  Satellites and Momentum: Adding More Only While Markets Rise | ch07_regime.py, ch07_satellite_synth.py, ch07_scores.py |
| `ch08/` | Chapter 8  Costs, Taxes and Exchange Rates: Compare Only What You Keep | ch08_after_tax.py, ch08_fx_cushion.py, ch08_screen_calc.py |
| `ch09/` | Chapter 9  Rebalancing, Saving and Withdrawing: Machines That Keep, Build and Pay Out a Mix | ch09_dca_site.py, ch09_rebalance_site.py, ch09_withdraw.py |
| `ch10/` | Chapter 10  Plan A: Ages 20–39, Core 80 Plus a Regime Satellite 20 | ch10_badge.py, ch10_book_results.py, ch10_regime.py, ch10_site_portfolio.py |
| `ch11/` | Chapter 11  Plan B: Ages 40–59, Growth 60 with a Nasdaq Regime 15 and Bonds and Gold 25 | ch11_book_results.py, ch11_glidepath.py, ch11_site_rebalance.py |
| `ch12/` | Chapter 12  Plan C: A 60-Something Near Retirement, Drawing Down While Holding On | ch12_book_scores.py, ch12_sequence.py, ch12_withdraw_input.py, ch12_withdraw_results.py |
| `ch13/` | Chapter 13  Plan D: The Long-Term DC/IRP Saver, Working Inside the 70% Cap | ch13_badge.py, ch13_episodes.py, ch13_scores.py |
| `ch14/` | Chapter 14  The Operating Calendar and Checklist: Months to Look and Months to Trade | ch14_calendar.py, ch14_quarter_node.py, ch14_regime_log.py |
| `ch15/` | Chapter 15  The Live Record: A Sealed Ledger and the Sample Not Yet Here | ch15_ledger.py, ch15_prereg.py, ch15_yearly.py |
| `ch16/` | Chapter 16  Limits and Close: What This Book Has Not Proved | ch16_holm_node.py, ch16_limits.py, ch16_regime_tests.py |
| `ch17/` | Chapter 17  Building an All-Weather Portfolio from ETFs: Seven Slots and Their Jobs | ch17_riskshare.py, ch17_slots.py, ch17_virtual.py |
| `ch18/` | Chapter 18  Testing the All-Weather Design: Same Data, Same Periods, Same Costs | ch18_recompute.py, ch18_scores.py, ch18_window.py |
| `ch19/` | Chapter 19  All-Weather A: 20s and 30s, Tilted Toward Growth | ch19_contrib.py, ch19_fill.py, ch19_years.py |
| `ch20/` | Chapter 20  All-Weather B: 40s and 50s, Growth and Defense in Balance | ch20_buffer.py, ch20_bvariant.py, ch20_capture.py |
| `ch21/` | Chapter 21  All-Weather C: The 60s, Drawing It Down | ch21_guardrail_toy.py, ch21_hist_start.py, ch21_withdraw_boot.py |
| `ch22/` | Chapter 22  All-Weather D: An All-Weather Inside the 70% Cap for DC and IRP Accounts | ch22_d_scores.py, ch22_mix_share.py, ch22_risk_contrib.py |
| `ch23/` | Chapter 23  Running an All-Weather Portfolio: Putting Money In and Taking It Out | ch23_dca_monthly.py, ch23_ts_replay.py, ch23_withdraw_table.py |
| `ch24/` | Chapter 24  Limits of Part 2 and Closing the Book | ch24_haircut.py, ch24_proxy_mdd.py, ch24_site_windows.py |

Run: `python -B chNN/<script>.py` (Python 3.10+). Saved output is in `chNN/out/`. The sites' own source code is not included; scripts that need it say so.

MIT License · © 2026 Jason Lee
