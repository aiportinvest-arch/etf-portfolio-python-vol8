"""Chapter 12: reread the withdrawal test results (96 historical paths, 5,000 resampled paths).

Reads (under the book's test folder): results/v2/withdraw_v2_hist.csv, results/v2/boot_v2_out.csv
CREV = all-weather + cash 15 (plan C), C50 = static 50% stocks. W fixed real, GR guardrail, BKG bucket guardrail.
Needs the environment variable ETF_BOOK.
"""
import os, sys
from pathlib import Path
import pandas as pd

if "ETF_BOOK" not in os.environ:
    print("ETF_BOOK is not set. Without the book's test folder, read the saved output in ch12/out/.")
    sys.exit(2)
RES = Path(os.environ["ETF_BOOK"]) / "results/v2"
NAME = {"CREV": "All-weather", "C50": "Stocks 50%", "W": "Fixed real", "GR": "Guardrail", "BKG": "Bucket guard."}

h = pd.read_csv(RES / "withdraw_v2_hist.csv")
h = h[h.set == "main"]
print("== 1. Historical paths: start month", h.start.min(), "to", h.start.max(), f"({h.start.nunique()}), start 100, real")
print(f"{'mix':<12}{'rule':<14}{'rate':>4}{'ruin':>7}{'low(worst)':>11}{'end med':>8}{'end min':>8}{'min-yr spend':>13}{'years':>9}")
for (al, rule, rate), g in h.groupby(["alloc", "rule", "rate"]):
    if (al, rule) in (("C50", "GR"), ("C50", "BKG")) or (rule != "W" and rate != 0.04):
        continue
    print(f"{NAME[al]:<12}{NAME[rule]:<14}{rate:>4.0%}{f'{g.ruined.sum()}/{len(g)}':>7}{g.min_real_w.min():>10.0f}"
          f"{g.end_real_w.median():>8.0f}{g.end_real_w.min():>8.0f}{g.min_y.min():>12.2f}"
          f"{g.years.min():>5.1f}~{g.years.max():.1f}")

print("\n== 2. The start month decides the result (4% fixed real)")
for al in ("C50", "CREV"):
    g = h[(h.alloc == al) & (h.rule == "W") & (h.rate == 0.04)].set_index("start")
    for s in ("2007-11", "2009-03"):
        print(f"{NAME[al]:<12} start {s}: real low {g.loc[s, 'min_real_w']:.1f}, real end {g.loc[s, 'end_real_w']:.0f}")
    worst, best = g.end_real_w.idxmin(), g.end_real_w.idxmax()
    print(f"{'':<12} smallest end from {worst} ({g.end_real_w.min():.0f}),"
          f" largest from {best} ({g.end_real_w.max():.0f})")

b = pd.read_csv(RES / "boot_v2_out.csv")
m = b[b.set == "main"]
print("\n== 3. Resampled 30 years (5,000 paths, start 100, real)")
print(f"{'mix':<12}{'rule':<14}{'rate':>4}{'ruin30':>7}{'low p5':>7}{'end med':>8}{'end p5':>7}{'yr p5':>6}{'spend med':>10}")
for _, r in m.sort_values(["alloc", "rate", "rule"], ascending=[False, True, False]).iterrows():
    print(f"{NAME[r.alloc]:<12}{NAME[r.rule]:<14}{r.rate:>4.0%}{r.ruin30:>9.2%}{r.min_w_p05:>10.0f}"
          f"{r.end_w_med:>8.0f}{r.end_w_p05:>9.0f}{r.min_y_p05:>12.2f}{r.spend_med:>10.0f}")
c4 = m[(m.alloc == "CREV") & (m.rate == 0.04)].set_index("rule")
print(f"All-weather 4% fixed real, ruined paths: {c4.loc['W', 'ruin30'] * 5000:.0f} / 5000")
print(f"Price of the bucket: end p5 {c4.loc['W', 'end_w_p05']:.0f} -> {c4.loc['BKG', 'end_w_p05']:.0f},"
      f" median total spent {c4.loc['W', 'spend_med']:.0f} -> {c4.loc['BKG', 'spend_med']:.0f},"
      f" lean-year p5 {c4.loc['W', 'min_y_p05']:.2f} -> {c4.loc['BKG', 'min_y_p05']:.2f}")

print("\n== 4. Covered-call payouts only vs all-weather + bucket 4% (data from 2013-07)")
s = pd.read_csv(RES / "withdraw_v2_hist_summary.csv").set_index("alloc")
cc = b[b.set == "cc_2013span"].set_index("alloc")
for k, lab in (("XYLD_DIST", "Covered-call payouts only"), ("CREV_BKG4", "All-weather + bucket 4%")):
    print(f"{lab:<26} history ({s.loc[k, 'n']} starts): end med {s.loc[k, 'end_w_med']:.0f}, spent med {s.loc[k, 'spend_med']:.0f}"
          f" | resampled: end med {cc.loc[k, 'end_w_med']:.0f}, end p5 {cc.loc[k, 'end_w_p05']:.0f},"
          f" spent med {cc.loc[k, 'spend_med']:.0f}, low p5 {cc.loc[k, 'min_w_p05']:.0f}")
