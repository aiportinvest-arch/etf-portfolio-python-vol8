# ETF 포트폴리오, 증거만큼만 굴려라 — 파이썬 코드판 7권의 코드

지은이 Jason Lee. 책에 실린 실험 스크립트와 실행 결과를 장별로 모은 저장소입니다.

## 구성

| 폴더 | 장 | 스크립트 | 실행 결과 |
|---|---|---|---|
| `ch01/` | 1장 이 책의 질문: 얼마를 벌까가 아니라, 얼마까지 잃어도 되나 | ch01_book_budget.py, ch01_episodes_synth.py, ch01_site_drawdowns.py | out/ |
| `ch02/` | 2장 ETF 유니버스 지도: 1,190개 가운데 무엇을 놓고 시험하나 | ch02_liquidity_check.py, ch02_loader_rules_synth.py, ch02_universe_map.py | out/ |
| `ch03/` | 3장 잃는다는 것의 측정: 깊이, 길이, 나쁜 날, 그리고 보험값 | ch03_measures_synth.py, ch03_tail_node.py, ch03_window_metrics_book.py | out/ |
| `ch04/` | 4장 자산군의 역할: 무엇이 키우고 무엇이 지키는가 | ch04_corr_rates.py, ch04_fx_cushion.py, ch04_fxhedge.py | out/ |
| `ch05/` | 5장 코어 만들기: 같은 비용, 같은 리밸런싱으로 한 줄에 세운다 | ch05_frontier.py, ch05_rebalance.py, ch05_static_core.py | out/ |
| `ch06/` | 6장 위험 예산: 덮개는 보험이다 | ch06_month_end_overlay.py, ch06_overlay_receipt.py, ch06_voltarget.py | out/ |
| `ch07/` | 7장 위성과 모멘텀: 오르는 구간만 더 담는 법 | ch07_regime.py, ch07_satellite_synth.py, ch07_scores.py | out/ |
| `ch08/` | 8장 비용·세금·환율: 손에 남는 수익률로만 비교한다 | ch08_after_tax.py, ch08_fx_cushion.py, ch08_screen_calc.py | out/ |
| `ch09/` | 9장 리밸런싱·적립·인출: 정한 비중을 지키고, 쌓고, 꺼내는 기계 | ch09_dca_site.py, ch09_rebalance_site.py, ch09_withdraw.py | out/ |
| `ch10/` | 10장 처방 A: 20·30대, 코어 80에 국면 위성 20 | ch10_badge.py, ch10_book_results.py, ch10_regime.py, ch10_site_portfolio.py | out/ |
| `ch11/` | 11장 처방 B: 40·50대, 성장 60에 나스닥 국면 15와 채권·금 25 | ch11_book_results.py, ch11_glidepath.py, ch11_site_rebalance.py | out/ |
| `ch12/` | 12장 처방 C: 정년을 앞둔 60대, 꺼내 쓰면서 지키는 배분 | ch12_book_scores.py, ch12_sequence.py, ch12_withdraw_input.py, ch12_withdraw_results.py | out/ |
| `ch13/` | 13장 처방 D: DC·IRP 장기 투자자, 70% 한도 안에서 굴리기 | ch13_badge.py, ch13_episodes.py, ch13_scores.py | out/ |
| `ch14/` | 14장 운용 달력과 점검표: 보기만 하는 달과 거래하는 달 | ch14_calendar.py, ch14_quarter_node.py, ch14_regime_log.py | out/ |
| `ch15/` | 15장 실시간 기록: 봉인한 장부와 아직 오지 않은 표본 | ch15_ledger.py, ch15_prereg.py, ch15_yearly.py | out/ |
| `ch16/` | 16장 한계와 맺음: 이 책이 증명하지 못한 것 | ch16_holm_node.py, ch16_limits.py, ch16_regime_tests.py | out/ |
| `ch17/` | 17장 올웨더를 ETF로 짓는다: 일곱 칸과 맡은 일 | ch17_riskshare.py, ch17_slots.py, ch17_virtual.py | out/ |
| `ch18/` | 18장 올웨더 방안의 시험: 같은 자료, 같은 구간, 같은 비용 | ch18_recompute.py, ch18_scores.py, ch18_window.py | out/ |
| `ch19/` | 19장 올웨더 A: 20·30대, 성장 쪽으로 기운 올웨더 | ch19_contrib.py, ch19_fill.py, ch19_years.py | out/ |
| `ch20/` | 20장 올웨더 B: 40·50대, 성장과 방어의 균형 | ch20_buffer.py, ch20_bvariant.py, ch20_capture.py | out/ |
| `ch21/` | 21장 올웨더 C: 60대, 꺼내 쓰는 올웨더 | ch21_guardrail_toy.py, ch21_hist_start.py, ch21_withdraw_boot.py | out/ |
| `ch22/` | 22장 올웨더 D: DC·IRP, 70% 한도 안의 올웨더 | ch22_d_scores.py, ch22_mix_share.py, ch22_risk_contrib.py | out/ |
| `ch23/` | 23장 올웨더 운용법: 쌓는 법과 꺼내는 법 | ch23_dca_monthly.py, ch23_ts_replay.py, ch23_withdraw_table.py | out/ |
| `ch24/` | 24장 제2부의 한계와 책 전체의 맺음 | ch24_haircut.py, ch24_proxy_mdd.py, ch24_site_windows.py | out/ |

## 실행

환경: Python 3.10 이상(저자 환경 3.13), numpy, pandas 2.2 이상. 3·5·9·10·11·14·16·23장의 스크립트 8개는 Node.js(저자 환경 v24)도 씁니다.

```
pip install -r requirements.txt
python -B ch01/ch01_episodes_synth.py
```

- 이름에 `_synth`가 붙은 스크립트와 `ch14_calendar.py` 같은 합성 자료 스크립트는 다른 자료 없이 돕니다. 숫자는 스크립트가 만드는 합성 자료이거나 설명용 가정입니다.
- 사이트 소스를 읽는 스크립트는 환경변수 `ETF_SITE`(사이트 소스 루트: `app/`, `engine/`, `pipeline/`, `data/`를 가진 폴더)를, 책 시험 결과를 읽는 스크립트는 `ETF_BOOK`(시험 폴더: `sim/`, `results/`, `spec/`, `data/`를 가진 폴더)을 지정해야 돕니다. 이 저장소에는 사이트 소스와 시험 자료가 들어 있지 않습니다. 변수가 없으면 안내 한 줄을 찍고 종료 코드 2로 끝납니다. 이때는 `out/`의 출력을 읽으십시오.
- `out/`의 파일은 저자의 환경에서 실제로 돌려 얻은 출력입니다.
- 스크립트는 읽는 폴더에 쓰지 않습니다. `python -B`로 돌리십시오.
- 과거 자료로 계산한 연구·교육용 결과이며 투자 권유가 아닙니다.

## 라이선스

MIT (LICENSE)
