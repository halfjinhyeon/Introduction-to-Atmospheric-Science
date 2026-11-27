# -*- coding: utf-8 -*-
"""Fig. 5 — ENSO–강수 상관의 시기별 변화(21년 이동 상관)와 월별 차이."""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

import common as cm
from common import C, PROC, W2

cm.set_style()
WIN = 21
df = cm.load_all(1901)


def sliding(x, y, win=WIN):
    yrs, r = [], []
    for i in range(len(x) - win + 1):
        xs, ys = x.iloc[i:i + win], y.iloc[i:i + win]
        yrs.append(int(xs.index[win // 2]))
        r.append(np.corrcoef(xs, ys)[0, 1])
    return pd.Series(r, index=yrs)


def sliding_band(x, y, win=WIN, B=1000):
    lo, hi = [], []
    for i in range(len(x) - win + 1):
        a, b = cm.boot_ci(x.iloc[i:i + win].values, y.iloc[i:i + win].values, B=B, seed=i, alpha=0.10)
        lo.append(a)
        hi.append(b)
    return np.array(lo), np.array(hi)


tcrit = stats.t.ppf(0.975, WIN - 2)
rcrit = tcrit / np.sqrt(tcrit ** 2 + WIN - 2)

s_tn = sliding(df.n34_ond, df.nemr_tn)
s_sl = sliding(df.n34_ond, df.sri_lanka)
s_in = sliding(df.n34_jjas, df.ismr)
lo, hi = sliding_band(df.n34_ond, df.nemr_tn)

fig, (a1, a2) = plt.subplots(1, 2, figsize=(W2, 2.6), gridspec_kw=dict(width_ratios=[2.15, 1], wspace=0.24, left=0.065,
                                                                       right=0.99, top=0.88, bottom=0.16))
# --- (a) 이동 상관 -----------------------------------------------------------
a1.axhspan(-rcrit, rcrit, color="#f4f3f0", lw=0, zorder=0)
a1.axhline(0, color=C["ink2"], lw=0.5)
a1.fill_between(s_tn.index, lo, hi, color=C["aqua"], alpha=0.18, lw=0, zorder=1)
a1.plot(s_in.index, s_in, color=C["neu"], lw=1.2, ls=(0, (4, 1.5)), label="All-India JJAS")
a1.plot(s_sl.index, s_sl, color=C["ink"], lw=1.2, label="Sri Lanka OND")
a1.plot(s_tn.index, s_tn, color=C["aqua"], lw=1.9, label="Tamil Nadu OND")
a1.text(s_tn.index[-1] + 1, s_tn.iloc[-1], "Tamil Nadu", color="#0f6b4a", fontsize=6.5, va="center")
a1.text(s_sl.index[-1] + 1, s_sl.iloc[-1], "Sri Lanka", color=C["ink"], fontsize=6.5, va="center")
a1.text(s_in.index[-1] + 1, s_in.iloc[-1], "All-India\n(JJAS)", color=C["ink2"], fontsize=6.5, va="center")
a1.text(1911, -rcrit + 0.025, "shaded: not significant (p > 0.05)", fontsize=6.2, color=C["ink2"], va="bottom")
a1.set_xlim(1909, 2031)
a1.set_ylim(-0.95, 0.95)
a1.set_xlabel(f"Centre year of {WIN}-yr window")
a1.set_ylabel("Correlation with Niño3.4")
cm.panel_label(a1, "a", f"{WIN}-yr sliding correlation, 1901–{df.index.max()}")

# --- (b) 월별 상관 (1951-) ----------------------------------------------------
mon = pd.read_csv(PROC / "rain_monthly.csv", index_col="date", parse_dates=True)
d51 = cm.load_all()
rows = []
for j, (lab, months) in enumerate((("Oct", [10]), ("Nov", [11]), ("Dec", [12]), ("OND", [10, 11, 12]))):
    for reg, color, dx in (("tamil_nadu", C["aqua"], -0.13), ("sri_lanka", C["ink"], 0.13)):
        s = mon[reg][mon.index.month.isin(months)]
        s = s.groupby(s.index.year).sum().reindex(d51.index)
        t = cm.corr_test(d51.n34_ond, s)
        ci = cm.boot_ci(d51.n34_ond, s)
        a2.plot([j + dx] * 2, ci, color=color, lw=1.2, solid_capstyle="round")
        a2.plot(j + dx, t["r"], "o", ms=5, color=color, mec="white", mew=0.6)
        rows.append((lab, reg, t["r"], ci[0], ci[1], t["p"]))
a2.axhline(0, color=C["ink2"], lw=0.5)
a2.axvline(2.5, color=C["axis"], lw=0.5, ls=":")
a2.set_xticks(range(4), ["Oct", "Nov", "Dec", "OND"])
a2.set_xlim(-0.5, 3.5)
a2.set_ylim(-0.45, 0.75)
a2.set_ylabel("Correlation with Niño3.4 (OND)")
a2.plot([], [], "o", color=C["aqua"], ms=5, label="Tamil Nadu")
a2.plot([], [], "o", color=C["ink"], ms=5, label="Sri Lanka")
a2.legend(loc="lower left", bbox_to_anchor=(0.0, 0.0), handletextpad=0.1)
cm.panel_label(a2, "b", f"By month, {d51.index.min()}–{d51.index.max()}")

print(f"r_crit(n={WIN}) = {rcrit:.3f}")
for name, s in (("TN", s_tn), ("SL", s_sl), ("ISMR", s_in)):
    print(f"{name}: max {s.max():+.2f} @ {s.idxmax()}, min {s.min():+.2f} @ {s.idxmin()}, last {s.iloc[-1]:+.2f} @ {s.index[-1]}; "
          f"windows significant: {(s.abs() > rcrit).mean()*100:.0f}%")
print("TN significant centre years:", [int(y) for y in s_tn.index[s_tn > rcrit]])
for r in rows:
    print("  %s %-10s r=%+.2f [%+.2f,%+.2f] p=%.3f" % r)
cm.savefig(fig, "Fig05_nonstationarity")
