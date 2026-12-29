# Código de *Carteras de ETF: dimensione solo hasta donde llega la evidencia* (Python, 7)

Autor: Jason Lee. Los scripts de experimentos y su salida guardada, una carpeta por capítulo.

| Carpeta | Capítulo | Scripts |
|---|---|---|
| `ch01/` | Capítulo 1  La pregunta de este libro: no cuánto puede ganar, sino cuánto puede perder | ch01_book_budget.py, ch01_episodes_synth.py, ch01_site_drawdowns.py |
| `ch02/` | Capítulo 2  El mapa del universo de ETF: qué probar entre 1,190 | ch02_liquidity_check.py, ch02_loader_rules_synth.py, ch02_universe_map.py |
| `ch03/` | Capítulo 3  Medir la pérdida: profundidad, duración, días malos y el precio del seguro | ch03_measures_synth.py, ch03_tail_node.py, ch03_window_metrics_book.py |
| `ch04/` | Capítulo 4  Papeles de las clases de activo: qué crece y qué protege | ch04_corr_rates.py, ch04_fx_cushion.py, ch04_fxhedge.py |
| `ch05/` | Capítulo 5  Construir el núcleo: igual costo, igual rebalanceo, una sola fila | ch05_frontier.py, ch05_rebalance.py, ch05_static_core.py |
| `ch06/` | Capítulo 6  Presupuesto de riesgo: una superposición es un seguro | ch06_month_end_overlay.py, ch06_overlay_receipt.py, ch06_voltarget.py |
| `ch07/` | Capítulo 7  Satélites y momentum: sumar más solo mientras el mercado sube | ch07_regime.py, ch07_satellite_synth.py, ch07_scores.py |
| `ch08/` | Capítulo 8  Costos, impuestos y tipo de cambio: compare solo lo que le queda | ch08_after_tax.py, ch08_fx_cushion.py, ch08_screen_calc.py |
| `ch09/` | Capítulo 9  Rebalancear, ahorrar y retirar: máquinas que conservan, forman y pagan una mezcla | ch09_dca_site.py, ch09_rebalance_site.py, ch09_withdraw.py |
| `ch10/` | Capítulo 10  Receta A: de 20 a 39 años, núcleo 80 más un satélite de régimen 20 | ch10_badge.py, ch10_book_results.py, ch10_regime.py, ch10_site_portfolio.py |
| `ch11/` | Capítulo 11  Receta B: de 40 a 59 años, crecimiento 60 con un Nasdaq de régimen 15 y bonos y oro 25 | ch11_book_results.py, ch11_glidepath.py, ch11_site_rebalance.py |
| `ch12/` | Capítulo 12  Receta C: una persona de sesenta y tantos cerca del retiro, que retira mientras conserva | ch12_book_scores.py, ch12_sequence.py, ch12_withdraw_input.py, ch12_withdraw_results.py |
| `ch13/` | Capítulo 13  Receta D: el ahorrador DC/IRP de largo plazo, dentro del tope de 70% | ch13_badge.py, ch13_episodes.py, ch13_scores.py |
| `ch14/` | Capítulo 14  El calendario de operación y la lista de control: meses para mirar y meses para operar | ch14_calendar.py, ch14_quarter_node.py, ch14_regime_log.py |
| `ch15/` | Capítulo 15  El registro en vivo: un libro sellado y la muestra que aún no llega | ch15_ledger.py, ch15_prereg.py, ch15_yearly.py |
| `ch16/` | Capítulo 16  Límites y cierre: lo que este libro no ha probado | ch16_holm_node.py, ch16_limits.py, ch16_regime_tests.py |
| `ch17/` | Capítulo 17  Una cartera todo clima con ETF: siete casillas y su función | ch17_riskshare.py, ch17_slots.py, ch17_virtual.py |
| `ch18/` | Capítulo 18  Probar el diseño todo clima: mismos datos, mismos periodos, mismos costos | ch18_recompute.py, ch18_scores.py, ch18_window.py |
| `ch19/` | Capítulo 19  Todo clima A: 20 y 30 años, inclinado al crecimiento | ch19_contrib.py, ch19_fill.py, ch19_years.py |
| `ch20/` | Capítulo 20  Todo clima B: 40 y 50 años, crecimiento y defensa en equilibrio | ch20_buffer.py, ch20_bvariant.py, ch20_capture.py |
| `ch21/` | Capítulo 21  Receta C todo clima: los 60 años, cómo ir sacando el dinero | ch21_guardrail_toy.py, ch21_hist_start.py, ch21_withdraw_boot.py |
| `ch22/` | Capítulo 22  Receta D todo clima: dentro del tope de 70% de las cuentas DC e IRP | ch22_d_scores.py, ch22_mix_share.py, ch22_risk_contrib.py |
| `ch23/` | Capítulo 23  Operar un portafolio todo clima: meter el dinero y sacarlo | ch23_dca_monthly.py, ch23_ts_replay.py, ch23_withdraw_table.py |
| `ch24/` | Capítulo 24  Límites de la Parte 2 y cierre del libro | ch24_haircut.py, ch24_proxy_mdd.py, ch24_site_windows.py |

Ejecución: `python -B chNN/<script>.py` (Python 3.10+). La salida guardada está en `chNN/out/`. El código fuente de los sitios no se incluye; los scripts que lo necesitan lo indican.

MIT License · © 2026 Jason Lee
