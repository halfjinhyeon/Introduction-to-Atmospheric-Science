# -*- coding: utf-8 -*-
"""Fig. 2 — 원 연구(1학년 기말발표)의 SOI–상대습도 분석을 원자료로 재검증."""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import common as cm
from common import C, ROOT, W2

cm.set_style()
EXCLUDED = [1997, 1998, 2000, 2003, 2007, 2008, 2011, 2012, 2016]   # '산점도 3차.py' 가 뺀 연도

orig = ROOT / "data" / "original"
rh = pd.read_csv(orig / "rhum_oct_nov_dec_avg_1991_2019.csv")
soi = pd.read_csv(orig / "monthly_anomaly_by_year.csv", index_col=0)
m2i = {m: i + 1 for i, m in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split())}
sl = soi.reset_index().melt(id_vars="index", var_name="month", value_name="soi").rename(columns={"index": "year"})
sl["month"] = sl["month"].map(m2i)
d = rh.merge(sl.astype({"year": int}), on=["year", "month"])
keep = ~d.year.isin(EXCLUDED)

r_all = cm.corr_test(d.soi, d.avg_rhum)
r_sub = cm.corr_test(d.soi[keep], d.avg_rhum[keep])
yr = d.groupby("year")[["soi", "avg_rhum"]].mean()
r_yr = cm.corr_test(yr.soi, yr.avg_rhum)

# 무작위로 9개 연도를 제외했을 때의 r 분포
rng = np.random.default_rng(0)
years = np.array(sorted(d.year.unique()))
null = np.empty(20000)
for i in range(null.size):
    s = d[~d.year.isin(rng.choice(years, len(EXCLUDED), replace=False))]
    null[i] = np.corrcoef(s.soi, s.avg_rhum)[0, 1]

fig, axs = plt.subplots(1, 3, figsize=(W2, 2.45), gridspec_kw=dict(wspace=0.36, left=0.065, right=0.99, top=0.88, bottom=0.17))

# --- (a) 산점도: 전체 vs 9개 연도 제외 ---------------------------------------
ax = axs[0]
ax.scatter(d.soi[keep], d.avg_rhum[keep], s=13, color=C["ink2"], lw=0, label="Kept (20 yr)", zorder=3)
ax.scatter(d.soi[~keep], d.avg_rhum[~keep], s=15, facecolor="none", edgecolor=C["aqua"], lw=1.0, marker="D",
           label="Excluded (9 yr)", zorder=3)
xg = np.linspace(d.soi.min(), d.soi.max(), 50)
ax.plot(xg, np.polyval(np.polyfit(d.soi, d.avg_rhum, 1), xg), color=C["ink"], lw=1.3)
ax.plot(xg, np.polyval(np.polyfit(d.soi[keep], d.avg_rhum[keep], 1), xg), color=C["ink"], lw=1.1, ls=(0, (4, 2)))
ax.text(0.98, 0.04, f"All 29 yr (solid): r = {r_all['r']:+.2f}, {cm.fmt_p(r_all['p'])}\n"
                    f"After exclusion (dashed): r = {r_sub['r']:+.2f}", transform=ax.transAxes, fontsize=6.3,
        va="bottom", ha="right")
ax.set_xlabel("SOI (monthly, Oct–Dec)")
ax.set_ylabel("Relative humidity at σ = 0.995 (%)")
ax.legend(loc="upper left", bbox_to_anchor=(0.0, 1.02), handletextpad=0.2, ncol=2, columnspacing=0.8)
ax.set_ylim(49, 96)
cm.panel_label(ax, "a", "Original scatter, re-drawn")

# --- (b) 무작위 제외 분포 -----------------------------------------------------
ax = axs[1]
ax.hist(null, bins=40, color=C["neu"], alpha=0.85, lw=0)
ax.axvline(r_all["r"], color=C["ink"], lw=1.2, label=f"all 29 years (r = {r_all['r']:.2f})")
ax.axvline(r_sub["r"], color=C["aqua"], lw=1.6, label=f"reported (r = {r_sub['r']:.2f})")
ax.set_ylim(0, ax.get_ylim()[1] * 1.3)
ax.legend(loc="upper left", bbox_to_anchor=(0.0, 1.02), handlelength=1.1, frameon=True, facecolor="white",
          edgecolor="none", framealpha=0.92)
ax.text(0.89, 0.42, f"largest of 20,000\nrandom draws:\nr = {null.max():.2f}", transform=ax.transAxes, ha="right",
        va="bottom", fontsize=6.3, color=C["ink2"])
ax.set_xlabel("r after removing 9 random years")
ax.set_ylabel("Count")
ax.set_xlim(-0.3, 0.5)
cm.panel_label(ax, "b", "Could chance give r = 0.44?")

# --- (c) 상대습도는 강수의 대리 변수로 적절한가 ------------------------------
ax = axs[2]
df = cm.load_all()
base = df.loc[cm.BASE[0]:cm.BASE[1], "nemr_tn"].mean()
x, y = df.rh_box, df.nemr_tn
ax.scatter(x, y, s=13, color=C["ink2"], lw=0, zorder=3)
xg = np.linspace(x.min(), x.max(), 50)
yg, lo, hi, *_ = cm.ols_band(x, y, xg)
ax.fill_between(xg, lo, hi, color=C["neu"], alpha=0.25, lw=0)
ax.plot(xg, yg, color=C["ink"], lw=1.2)
t = cm.corr_test(x, y)
ci = cm.boot_ci(x, y)
ax.text(0.03, 0.97, f"r = {t['r']:+.2f} [{ci[0]:+.2f}, {ci[1]:+.2f}]\nr² = {t['r']**2:.2f}, n = {t['n']}",
        transform=ax.transAxes, va="top", fontsize=6.6)
for yy in (2016, 2015, 2005):
    if yy in df.index:
        ax.annotate(str(yy), (x[yy], y[yy]), xytext=(4, 2), textcoords="offset points", fontsize=6)
ax.set_xlabel("OND relative humidity (%)")
ax.set_ylabel("Tamil Nadu OND rainfall (mm)")
cm.panel_label(ax, "c", "Humidity as a rainfall proxy")

print(f"all: {r_all}; subset: {r_sub}; yearly OND means: {r_yr}")
print(f"null: median {np.median(null):+.3f}, 95% [{np.percentile(null, 2.5):+.3f}, {np.percentile(null, 97.5):+.3f}], "
      f"max {null.max():+.3f}, P(r>=reported) = {(null >= r_sub['r']).mean():.5f}")
print(f"RH vs TN rain 1951-: r={t['r']:.3f}, CI={ci}")
cm.savefig(fig, "Fig02_original_reexamined")
