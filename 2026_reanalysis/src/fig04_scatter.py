# -*- coding: utf-8 -*-
"""Fig. 4 — ENSO와 계절 강수의 관계: 남서몬순(전인도) vs 북동몬순(타밀나두, 스리랑카)."""
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D

import common as cm
from common import BASE, C, W2

cm.set_style()
df = cm.load_all()


def pct(col):
    return 100 * (df[col] / df.loc[BASE[0]:BASE[1], col].mean() - 1)


PANELS = [
    ("a", "All-India, Jun–Sep", "n34_jjas", pct("ismr"), "Niño3.4, JJAS (°C)", [1972, 1987, 2002, 2009, 2015, 1988, 1997]),
    ("b", "Tamil Nadu, Oct–Dec", "n34_ond", pct("nemr_tn"), "Niño3.4, OND (°C)", [1997, 2015, 2016, 2005, 2021, 2020, 1988, 1982]),
    ("c", "Sri Lanka, Oct–Dec", "n34_ond", pct("sri_lanka"), "Niño3.4, OND (°C)", [1997, 2015, 2016, 2023, 1963, 2020]),
]

fig, axs = plt.subplots(1, 3, figsize=(W2, 2.55), gridspec_kw=dict(wspace=0.3, left=0.065, right=0.99, top=0.88, bottom=0.17))
for ax, (letter, title, xcol, y, xlabel, years) in zip(axs, PANELS):
    x = df[xcol]
    col = np.where(x >= cm.ENSO_THR, C["el"], np.where(x <= -cm.ENSO_THR, C["la"], C["neu"]))
    xg = np.linspace(x.min() - 0.1, x.max() + 0.1, 60)
    yg, lo, hi, slope, _ = cm.ols_band(x, y, xg)
    ax.fill_between(xg, lo, hi, color=C["neu"], alpha=0.22, lw=0, zorder=1)
    ax.plot(xg, yg, color=C["ink"], lw=1.2, zorder=2)
    ax.scatter(x, y, s=15, c=col, edgecolor="white", lw=0.4, zorder=3)
    ax.axhline(0, color=C["axis"], lw=0.5, zorder=0)
    ax.axvline(0, color=C["axis"], lw=0.5, zorder=0)
    t = cm.corr_test(x, y)
    ci = cm.boot_ci(x, y)
    sp = cm.corr_test(x, y, "spearman")
    # 점이 없는 구석에 통계 문구를 둔다: (a) 왼쪽 아래, (b) 오른쪽 아래, (c) 왼쪽 위
    tx, ty, ha, va = {"a": (0.03, 0.03, "left", "bottom"), "b": (0.98, 0.03, "right", "bottom"),
                      "c": (0.03, 0.97, "left", "top")}[letter]
    ax.text(tx, ty, f"r = {t['r']:+.2f} [{ci[0]:+.2f}, {ci[1]:+.2f}]\n{cm.fmt_p(t['p'])}, n = {t['n']}",
            transform=ax.transAxes, va=va, ha=ha, fontsize=6.6, zorder=6)
    for yy in years:
        if yy in df.index:
            ax.annotate(str(yy), (x[yy], y[yy]), xytext=(3, 3), textcoords="offset points", fontsize=5.8,
                        color=C["ink2"], zorder=5)
    ax.set_xlabel(xlabel)
    ax.set_ylabel("Rainfall anomaly (%)" if letter == "a" else "")
    cm.panel_label(ax, letter, title)
    print(f"{title}: r={t['r']:+.3f} CI=[{ci[0]:+.3f},{ci[1]:+.3f}] p={t['p']:.4f} neff={t['neff']:.1f}; "
          f"spearman={sp['r']:+.3f} (p={sp['p']:.4f}); slope={slope:+.1f} %/degC")

h = [Line2D([], [], marker="o", ls="", color=C["el"], ms=4.5, label="El Niño (≥ +0.5 °C)"),
     Line2D([], [], marker="o", ls="", color=C["neu"], ms=4.5, label="Neutral"),
     Line2D([], [], marker="o", ls="", color=C["la"], ms=4.5, label="La Niña (≤ −0.5 °C)")]
axs[0].legend(handles=h, loc="upper right", bbox_to_anchor=(1.0, 1.0), handletextpad=0.1, borderpad=0.2)
cm.savefig(fig, "Fig04_scatter")
