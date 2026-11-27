# -*- coding: utf-8 -*-
"""Fig. 7 — 남인도·스리랑카 OND 강수와 Niño3.4의 상관 (GPCC 0.5°): 전체 기간과 전·후반기."""
import cartopy.crs as ccrs
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import BoundaryNorm

import common as cm
from common import C, PROC, W2

cm.set_style()
pc = ccrs.PlateCarree()
EXT = [71, 89, 4.5, 24]

pr_all = cm.sel_box(cm.open_nc(PROC / "gpcc_ond.nc")["precip"].load(), (2, 26), (68, 92))
df = cm.load_indices()
y1 = int(min(pr_all.year.max(), df.index.max()))
mid = (cm.Y0 + y1) // 2
PERIODS = [("a", cm.Y0, y1, "n34_ond", None), ("b", cm.Y0, mid, "n34_ond", None),
           ("c", mid + 1, y1, "n34_ond", None), ("d", cm.Y0, y1, "dmi_son", "n34_ond")]

half = np.round(np.arange(0.1, 0.71, 0.1), 1)
bounds = np.concatenate([-half[::-1], half])
cmap = plt.get_cmap("BrBG")
norm = BoundaryNorm(bounds, cmap.N, extend="both")
tn = cm.ne_geometry("state", "Tamil Nadu+Puducherry")

fig = plt.figure(figsize=(W2, 2.75))
gs = fig.add_gridspec(1, 4, wspace=0.07, left=0.05, right=0.99, top=0.9, bottom=0.2)
for i, (letter, a, b, col, ctrl) in enumerate(PERIODS):
    yrs = np.arange(a, b + 1)
    f = cm.detrend_da(pr_all.sel(year=yrs))
    r, p = cm.corr_map(df.loc[yrs, col].values, f, control=None if ctrl is None else df.loc[yrs, ctrl].values)
    ax = fig.add_subplot(gs[i], projection=pc)
    cm.map_axes(ax, EXT, dx=5, dy=5, labels=("bottom",) + (("left",) if i == 0 else ()))
    im = ax.pcolormesh(r.lon, r.lat, r, cmap=cmap, norm=norm, transform=pc, rasterized=True)
    cm.stipple(ax, cm.sig_mask(p, 0.10), pc, size=5.5)
    ax.add_geometries([tn], pc, facecolor="none", edgecolor=C["ink"], linewidth=0.9, zorder=7)
    what = "Niño3.4" if ctrl is None else "DMI | Niño3.4"
    cm.panel_label(ax, letter, f"{what}, {a}–{b}")
    m = cm.geom_mask(r, tn)
    rt = r.where(m)
    sig = cm.sig_mask(p, 0.10).where(m)
    print(f"({letter}) {what} {a}-{b} (n={len(yrs)}): Tamil Nadu cells r mean {float(rt.mean()):+.2f}, "
          f"range [{float(rt.min()):+.2f}, {float(rt.max()):+.2f}], FDR-significant {100*float(sig.mean()):.0f}% of cells")

cax = fig.add_axes([0.3, 0.085, 0.44, 0.022])
cb = fig.colorbar(im, cax=cax, orientation="horizontal", ticks=[-0.6, -0.4, -0.2, 0.2, 0.4, 0.6])
cb.set_label("Correlation of OND rainfall (GPCC, 0.5°); dots: significant at 10% FDR", fontsize=7)
cb.ax.tick_params(labelsize=6.5, length=2)
cm.savefig(fig, "Fig07_regional_corr")
