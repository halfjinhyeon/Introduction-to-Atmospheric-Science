# -*- coding: utf-8 -*-
"""Fig. 3 — 타밀나두 북동몬순 강수와 ENSO·IOD 지수의 시계열 (1951–)."""
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

import common as cm
from common import BASE, C, PHASE_COLOR, PHASE_ORDER, W2

cm.set_style()
df = cm.load_all()
base = df.loc[BASE[0]:BASE[1], "nemr_tn"].mean()
pct = 100 * (df.nemr_tn / base - 1)

fig, (a1, a2) = plt.subplots(2, 1, figsize=(W2, 3.9), sharex=True,
                             gridspec_kw=dict(height_ratios=[1.45, 1], hspace=0.2, left=0.07, right=0.99, top=0.93, bottom=0.09))

# --- (a) 강수 편차 -----------------------------------------------------------
a1.bar(df.index, pct, width=0.78, color=[PHASE_COLOR[p] for p in df.enso], zorder=3)
a1.axhline(0, color=C["ink2"], lw=0.6, zorder=4)
for mk, sub, off in (("^", df.iod == "pIOD", 7), ("v", df.iod == "nIOD", 7)):
    yy = np.where(pct[sub] >= 0, pct[sub] + off, pct[sub] - off)
    a1.scatter(df.index[sub], yy, marker=mk, s=11, color=C["ink"], lw=0, zorder=5)
for y in (1997, 2005, 2015, 2016, 2020, 2021):
    if y in df.index:
        up = pct[y] >= 0 or abs(pct[y]) < 8          # 막대가 아주 짧으면 라벨을 위쪽에 둔다
        shift = 14 if (df.iod[y] != "neutral" and abs(pct[y]) >= 8) else 5
        ytxt = (max(pct[y], 0) + shift) if up else (pct[y] - shift)
        a1.text(y, ytxt, str(y), ha="center", va="bottom" if up else "top", fontsize=6.2)
a1.set_ylabel(f"OND rainfall anomaly\n(% of {BASE[0]}–{BASE[1]} mean)")
a1.set_ylim(-98, 118)
a1.yaxis.grid(True, zorder=0)
h = [Patch(color=PHASE_COLOR[p], label=p) for p in PHASE_ORDER]
h += [Line2D([], [], marker="^", ls="", color=C["ink"], ms=4, label="positive IOD"),
      Line2D([], [], marker="v", ls="", color=C["ink"], ms=4, label="negative IOD")]
a1.legend(handles=h, ncol=5, loc="upper left", bbox_to_anchor=(0.0, 1.0), columnspacing=1.2, handlelength=1.0)
cm.panel_label(a1, "a", "Tamil Nadu northeast-monsoon rainfall (GPCC)")

# --- (b) 지수 ---------------------------------------------------------------
x = df.index.values
a2.fill_between(x, 0.5, df.n34_ond, where=df.n34_ond >= 0.5, color=C["el"], alpha=0.35, lw=0, interpolate=True)
a2.fill_between(x, -0.5, df.n34_ond, where=df.n34_ond <= -0.5, color=C["la"], alpha=0.35, lw=0, interpolate=True)
a2.plot(x, df.n34_ond, color=C["ink"], lw=1.2, label="Niño3.4 (OND)")
a2.plot(x, df.dmi_son, color=C["aqua"], lw=1.2, ls=(0, (4, 1.5)), label="Dipole Mode Index (SON)")
for v in (-0.5, 0.5):
    a2.axhline(v, color=C["muted"], lw=0.5, ls=":")
a2.axhline(0, color=C["ink2"], lw=0.5)
a2.set_ylabel("SST anomaly (°C)")
a2.set_xlim(x.min() - 1, x.max() + 1)
a2.set_ylim(-2.4, 3.0)
a2.legend(ncol=2, loc="upper left", bbox_to_anchor=(0.0, 1.0))
a2.set_xlabel("Year")
cm.panel_label(a2, "b", "ENSO and IOD indices (ERSSTv5)")

print(f"base mean {base:.0f} mm; sd {df.nemr_tn.std():.0f} mm; CV {df.nemr_tn.std()/df.nemr_tn.mean():.2f}")
print(pct.sort_values().round(0).head(5).to_dict(), pct.sort_values().round(0).tail(5).to_dict())
cm.savefig(fig, "Fig03_timeseries")
