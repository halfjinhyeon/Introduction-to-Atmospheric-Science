# -*- coding: utf-8 -*-
"""Fig. 6 — 인도양~서태평양 OND 강수와 ENSO·IOD의 상관/편상관 지도 (GPCP, 1979–)."""
import cartopy.crs as ccrs
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import BoundaryNorm

import common as cm
from common import C, PROC, W2

cm.set_style()
pc = ccrs.PlateCarree()
EXT = [30, 170, -25, 35]

pr = cm.open_nc(PROC / "gpcp_ond.nc")["precip"].load()
df = cm.load_indices()
years = [y for y in pr.year.values if y in df.index]
pr = cm.detrend_da(cm.sel_box(pr.sel(year=years), (-30, 40), (25, 175)))
n34 = df.loc[years, "n34_ond"].values
dmi = df.loc[years, "dmi_son"].values

maps = [
    ("a", "r (rainfall, Niño3.4)", cm.corr_map(n34, pr)),
    ("b", "r (rainfall, DMI)", cm.corr_map(dmi, pr)),
    ("c", "partial r (Niño3.4 | DMI)", cm.corr_map(n34, pr, control=dmi)),
    ("d", "partial r (DMI | Niño3.4)", cm.corr_map(dmi, pr, control=n34)),
]

half = np.round(np.arange(0.1, 0.81, 0.1), 1)
bounds = np.concatenate([-half[::-1], half])          # -0.1 ~ +0.1 은 중립색 한 칸
cmap = plt.get_cmap("BrBG")
norm = BoundaryNorm(bounds, cmap.N, extend="both")

fig = plt.figure(figsize=(W2, 4.15))
gs = fig.add_gridspec(2, 2, wspace=0.06, hspace=0.16, left=0.05, right=0.99, top=0.95, bottom=0.2)
tn = cm.ne_geometry("state", "Tamil Nadu+Puducherry")
for i, (letter, title, (r, p)) in enumerate(maps):
    ax = fig.add_subplot(gs[i // 2, i % 2], projection=pc)
    cm.map_axes(ax, EXT, dx=30, dy=15, labels=(("left",) if i % 2 == 0 else ()) + (("bottom",) if i // 2 == 1 else ()))
    im = ax.contourf(r.lon, r.lat, r, levels=bounds, cmap=cmap, norm=norm, extend="both", transform=pc)
    cm.stipple(ax, cm.sig_mask(p, 0.10), pc, size=3.2)
    ax.add_geometries([tn], pc, facecolor="none", edgecolor=C["ink"], linewidth=0.7, zorder=7)
    if letter == "a":
        for k, (key, (name, box)) in enumerate(cm.REGION_BOXES.items(), start=1):
            cm.draw_box(ax, box, pc, lw=0.7)
            low = key == "indonesia"                      # 말레이반도 상자와 겹치지 않게 아래쪽에 표기
            ax.text(box["lon"][0] + 0.8, box["lat"][0] + 0.8 if low else box["lat"][1] - 0.8, str(k), transform=pc,
                    fontsize=6, va="bottom" if low else "top", fontweight="bold", zorder=8,
                    bbox=dict(fc="white", ec="none", pad=0.6, alpha=0.85))
        ax.annotate("TN", xy=(78.6, 10.8), xytext=(70, 20), xycoords=pc._as_mpl_transform(ax),
                    textcoords=pc._as_mpl_transform(ax), fontsize=6, fontweight="bold",
                    arrowprops=dict(arrowstyle="-", lw=0.6), zorder=9,
                    bbox=dict(fc="white", ec="none", pad=0.6, alpha=0.85))
    cm.panel_label(ax, letter, title)
    frac = float(cm.fdr_mask(p.values, 0.10).sum()) / np.isfinite(p.values).sum()
    tnv = float(r.sel(lat=11.25, lon=78.75, method="nearest"))
    print(f"({letter}) {title}: FDR-significant area {100*frac:.0f}%; grid cell over Tamil Nadu r = {tnv:+.2f}")

cax = fig.add_axes([0.27, 0.125, 0.5, 0.018])
cb = fig.colorbar(im, cax=cax, orientation="horizontal", ticks=[-0.8, -0.6, -0.4, -0.2, 0.2, 0.4, 0.6, 0.8])
cb.set_label(f"Correlation coefficient (OND, {years[0]}–{years[-1]}, n = {len(years)}); dots: significant at 10% FDR",
             fontsize=7)
cb.ax.tick_params(labelsize=6.5, length=2)
names = "; ".join(f"{k} {v[0]}" for k, v in enumerate(cm.REGION_BOXES.values(), start=1))
fig.text(0.05, 0.012, "Boxes in (a): " + names, fontsize=6.3, color=C["ink2"])
cm.savefig(fig, "Fig06_corr_maps")
