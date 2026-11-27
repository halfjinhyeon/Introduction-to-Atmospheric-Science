# -*- coding: utf-8 -*-
"""Fig. 11 — 사례 연도 재검토: 2015년(엘니뇨)과 2020년(라니냐)을 30년 분포 속에 놓고 본다."""
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

import common as cm
from common import BASE, C, PHASE_COLOR, PHASE_ORDER, PROC, W2

cm.set_style()
df = cm.load_all()
pct = 100 * (df.nemr_tn / df.loc[BASE[0]:BASE[1], "nemr_tn"].mean() - 1)
cpc = pd.read_csv(PROC / "cpc_tn_daily.csv", index_col="doy")
cpc.columns = cpc.columns.astype(int)
rh = pd.read_csv(PROC / "rh_box_daily.csv", index_col=0)
rh.columns = rh.columns.astype(int)
MONTH_TICKS = ([0, 31, 61, 91], ["1 Oct", "1 Nov", "1 Dec", "31 Dec"])

fig, axs = plt.subplots(1, 3, figsize=(W2, 2.6), gridspec_kw=dict(wspace=0.36, left=0.065, right=0.99, top=0.88, bottom=0.14))

# --- (a) 누적 강수 ------------------------------------------------------------
ax = axs[0]
cum = cpc.loc[:91].cumsum()
x = cum.index.values
ax.fill_between(x, cum.quantile(0.1, axis=1), cum.quantile(0.9, axis=1), color=C["neu"], alpha=0.25, lw=0,
                label="10–90% of 1991–2020")
ax.plot(x, cum.median(axis=1), color=C["ink2"], lw=1.0, ls=(0, (4, 1.5)), label="Median")
ax.plot(x, cum[2015], color=C["el"], lw=1.8)
ax.plot(x, cum[2020], color=C["la"], lw=1.8)
ax.plot(x, cum[2016], color=C["ink"], lw=0.9)
ax.text(92.5, cum[2015].iloc[-1], "2015\nEl Niño", color=C["el"], fontsize=6.3, va="center", fontweight="bold")
ax.text(92.5, cum[2020].iloc[-1], "2020\nLa Niña", color=C["la"], fontsize=6.3, va="center", fontweight="bold")
ax.text(92.5, cum[2016].iloc[-1], "2016", color=C["ink"], fontsize=6.3, va="center")
ax.set_xticks(*MONTH_TICKS)
ax.set_xlim(0, 112)
ax.set_ylim(0, 860)
ax.set_ylabel("Cumulative rainfall since 1 Oct (mm)")
ax.legend(loc="upper left", bbox_to_anchor=(0.0, 1.0))
cm.panel_label(ax, "a", "Tamil Nadu daily rain (CPC)")

# --- (b) 원 연구의 상대습도, 30년 분포와 함께 ----------------------------------
ax = axs[1]
sm = rh.loc[:91].rolling(11, center=True, min_periods=6).mean()
mu, sd = sm.mean(axis=1), sm.std(axis=1)
ax.fill_between(sm.index, mu - sd, mu + sd, color=C["neu"], alpha=0.25, lw=0, label="1991–2020 mean ± 1 s.d.")
ax.plot(sm.index, mu, color=C["ink2"], lw=1.0, ls=(0, (4, 1.5)))
ax.plot(sm.index, sm[2015], color=C["el"], lw=1.6, label="2015")
ax.plot(sm.index, sm[2020], color=C["la"], lw=1.6, label="2020")
ax.set_xticks(*MONTH_TICKS)
ax.set_xlim(0, 91)
ax.set_ylabel("Relative humidity, 11-day mean (%)")
ax.set_ylim(66, 99)
ax.legend(loc="upper left", bbox_to_anchor=(0.0, 1.0), ncol=1, labelspacing=0.25)
cm.panel_label(ax, "b", "Original humidity series")
inside = ((sm[2015] - sm[2020]).abs() < 2 * sd).mean()
d_season = rh.loc[:91].mean()
z15 = (d_season[2015] - d_season.mean()) / d_season.std()
z20 = (d_season[2020] - d_season.mean()) / d_season.std()

# --- (c) ENSO 위상별 분포 -------------------------------------------------------
ax = axs[2]
rng = np.random.default_rng(5)
for j, ph in enumerate(PHASE_ORDER):
    v = pct[df.enso == ph]
    xj = j + rng.uniform(-0.2, 0.2, len(v))
    ax.scatter(xj, v, s=12, color=PHASE_COLOR[ph], alpha=0.7, lw=0, zorder=3)
    q1, med, q3 = np.percentile(v, [25, 50, 75])
    ax.plot([j - 0.32, j + 0.32], [med] * 2, color=C["ink"], lw=1.6, zorder=4)
    ax.plot([j, j], [q1, q3], color=C["ink"], lw=0.9, zorder=4)
    for yy in (2015, 2020, 2016, 2005):
        if yy in v.index:
            k = list(v.index).index(yy)
            ax.scatter(xj[k], v[yy], s=20, facecolor="none", edgecolor=C["ink"], lw=0.9, zorder=5)
            ax.annotate(str(yy), (xj[k], v[yy]), xytext=(5, 0), textcoords="offset points", fontsize=6.2, va="center")
    print(f"  {ph}: n={len(v)}, median {med:+.1f}%, IQR [{q1:+.1f}, {q3:+.1f}], mean {v.mean():+.1f}%")
kw = stats.kruskal(*[pct[df.enso == ph] for ph in PHASE_ORDER])
mw = stats.mannwhitneyu(pct[df.enso == "El Niño"], pct[df.enso == "La Niña"])
ax.axhline(0, color=C["ink2"], lw=0.5)
ax.set_xticks(range(3), PHASE_ORDER)
ax.set_xlim(-0.6, 2.75)
ax.set_ylabel("Tamil Nadu OND rainfall anomaly (%)")
ax.set_ylim(-80, 98)
ax.text(0.03, 0.97, f"Kruskal–Wallis {cm.fmt_p(kw.pvalue)}", transform=ax.transAxes, fontsize=6.4, va="top")
cm.panel_label(ax, "c", f"All years, {df.index.min()}–{df.index.max()}")

tot = cpc.loc[:91].sum()
print(f"CPC OND totals: 2015 {tot[2015]:.0f} mm, 2020 {tot[2020]:.0f} mm, 2016 {tot[2016]:.0f} mm; "
      f"1991-2020 median {tot.median():.0f}, 10-90% [{tot.quantile(0.1):.0f}, {tot.quantile(0.9):.0f}]")
print(f"CPC rank (wettest=1) of 30: 2015 = {int(tot.rank(ascending=False)[2015])}, 2020 = {int(tot.rank(ascending=False)[2020])}")
print(f"GPCC: 2015 {pct[2015]:+.0f}%, 2020 {pct[2020]:+.0f}%; rank of {len(df)}: {int(pct.rank(ascending=False)[2015])}, {int(pct.rank(ascending=False)[2020])}")
print(f"RH season-mean z-score: 2015 {z15:+.2f}, 2020 {z20:+.2f}; |2015-2020| < 2 s.d. on {100*inside:.0f}% of days")
print(f"Kruskal-Wallis p = {kw.pvalue:.3f}; Mann-Whitney El Nino vs La Nina p = {mw.pvalue:.3f}")
c = df[["nemr_tn", "nemr_cpc", "nemr_gpcp"]].dropna()
print(f"GPCC vs CPC r = {np.corrcoef(c.nemr_tn, c.nemr_cpc)[0, 1]:.2f} (n={len(c)}); GPCC vs GPCP r = "
      f"{df[['nemr_tn', 'nemr_gpcp']].dropna().corr().iloc[0, 1]:.2f}")
cm.savefig(fig, "Fig11_case_years")
