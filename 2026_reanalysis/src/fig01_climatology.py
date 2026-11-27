# -*- coding: utf-8 -*-
"""Fig. 1 — 연구 지역과 북동몬순(OND) 강수 기후값."""
import cartopy.crs as ccrs
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import BoundaryNorm, LinearSegmentedColormap

import common as cm
from common import BASE, C, PROC, W2

cm.set_style()
pc = ccrs.PlateCarree()
EXT = [62, 98, 2, 30]

# --- 자료 -------------------------------------------------------------------
ltm = cm.sel_box(cm.open_raw("gpcc.ltm.0.25.v2020.nc")["precip"], (0, 32), (60, 100)).load()
ond = ltm.isel(time=[9, 10, 11]).sum("time", min_count=3)
ann = ltm.sum("time", min_count=12)
share = 100 * ond / ann.where(ann > 0)

r1 = cm.open_nc(PROC / "r1_ond.nc")
uv = r1[["u850", "v850"]].sel(year=slice(*BASE)).mean("year")
clim = pd.read_csv(PROC / "clim_monthly.csv", index_col="month")
tn = cm.ne_geometry("state", "Tamil Nadu+Puducherry")

blues = LinearSegmentedColormap.from_list("b", ["#fcfcfb", "#cde2fb", "#86b6ef", "#3987e5", "#1c5cab", "#0d366b"])
oranges = LinearSegmentedColormap.from_list("o", ["#fcfcfb", "#fbe3d3", "#f5b08a", "#eb6834", "#b84a1f", "#7a2e10"])

fig = plt.figure(figsize=(W2, 2.75))
gs = fig.add_gridspec(1, 3, width_ratios=[1, 1, 0.88], wspace=0.27, left=0.05, right=0.99, top=0.9, bottom=0.2)

# --- (a) OND 강수량 + 850 hPa 바람 ------------------------------------------
ax = fig.add_subplot(gs[0], projection=pc)
cm.map_axes(ax, EXT, dx=10, dy=10)
lev = [0, 25, 50, 100, 200, 300, 400, 600, 800, 1200]
im = ax.pcolormesh(ond.lon, ond.lat, ond, cmap=blues, norm=BoundaryNorm(lev, blues.N, extend="max"),
                   transform=pc, rasterized=True)
q = ax.quiver(uv.lon.values, uv.lat.values, uv.u850.values, uv.v850.values, transform=pc, scale=90, width=0.004,
              color=C["ink2"], zorder=6)
ax.quiverkey(q, 0.86, -0.13, 5, "5 m s$^{-1}$", labelpos="E", fontproperties={"size": 6.5})
ax.add_geometries([tn], pc, facecolor="none", edgecolor=C["ink"], linewidth=0.9, zorder=7)
for name, la, lo, dy in (("Chennai", 13.08, 80.27, 0.6), ("Nagapattinam", 10.77, 79.84, -1.4)):
    ax.plot(lo, la, "o", ms=2.6, mfc="white", mec=C["ink"], mew=0.7, transform=pc, zorder=8)
    ax.text(lo + 0.9, la + dy, name, transform=pc, fontsize=6.2, va="center", zorder=8)
ax.text(89, 14.5, "Bay of\nBengal", transform=pc, fontsize=6.2, style="italic", ha="center", color=C["ink2"])
ax.text(66.5, 14.5, "Arabian\nSea", transform=pc, fontsize=6.2, style="italic", ha="center", color=C["ink2"])
cax = ax.inset_axes([0.0, -0.2, 0.72, 0.045])
cb = fig.colorbar(im, cax=cax, orientation="horizontal", ticks=[0, 50, 100, 200, 400, 800])
cb.ax.tick_params(labelsize=5.8, length=2)
cb.set_label("OND rainfall (mm)", fontsize=6.8, labelpad=1)
cm.panel_label(ax, "a", "Oct–Dec rainfall and 850-hPa wind")

# --- (b) 연강수량 중 OND 비중 ------------------------------------------------
ax = fig.add_subplot(gs[1], projection=pc)
cm.map_axes(ax, EXT, dx=10, dy=10, labels=("bottom",))
lev2 = np.arange(0, 81, 10)
im = ax.pcolormesh(share.lon, share.lat, share, cmap=oranges, norm=BoundaryNorm(lev2, oranges.N, extend="max"),
                   transform=pc, rasterized=True)
ax.add_geometries([tn], pc, facecolor="none", edgecolor=C["ink"], linewidth=0.9, zorder=7)
ax.annotate("Tamil Nadu", xy=(78.4, 10.6), xytext=(66.5, 6.2), xycoords=pc._as_mpl_transform(ax),
            textcoords=pc._as_mpl_transform(ax), fontsize=6.5,
            arrowprops=dict(arrowstyle="-", lw=0.6, color=C["ink"]), zorder=9)
ax.text(82.6, 6.0, "Sri Lanka", transform=pc, fontsize=6.2, zorder=9)
cax = ax.inset_axes([0.14, -0.2, 0.72, 0.045])
cb = fig.colorbar(im, cax=cax, orientation="horizontal", ticks=lev2[::2])
cb.ax.tick_params(labelsize=5.8, length=2)
cb.set_label("OND share of annual rainfall (%)", fontsize=6.8, labelpad=1)
cm.panel_label(ax, "b", "Share of annual total")

# --- (c) 월별 기후값 ---------------------------------------------------------
ax = fig.add_subplot(gs[2])
m = np.arange(1, 13)
wbar = 0.38
ax.axvspan(9.5, 12.5, color="#eef6f2", zorder=0, lw=0)
ax.axvspan(5.5, 9.5, color="#f4f3f0", zorder=0, lw=0)
ax.bar(m - wbar / 2 - 0.02, clim.all_india, wbar, color=C["neu"], label="All-India", zorder=2)
ax.bar(m + wbar / 2 + 0.02, clim.tamil_nadu, wbar, color=C["aqua"], label="Tamil Nadu", zorder=2)
ax.set_xticks(m, list("JFMAMJJASOND"))
ax.set_xlim(0.4, 12.6)
ax.set_ylabel("Rainfall (mm month$^{-1}$)")
ax.set_ylim(0, 372)
tn_share = 100 * clim.tamil_nadu.loc[10:12].sum() / clim.tamil_nadu.sum()
in_share = 100 * clim.all_india.loc[6:9].sum() / clim.all_india.sum()
# 괄호 안 숫자 = 그 계절이 연강수량에서 차지하는 비중
ax.text(7.5, 364, f"SW monsoon\n({in_share:.0f}%)", ha="center", va="top", fontsize=6.0, color=C["ink2"],
        linespacing=1.15)
ax.text(11, 364, f"NE monsoon\n({tn_share:.0f}%)", ha="center", va="top", fontsize=6.0, color="#0f6b4a",
        linespacing=1.15)
ax.legend(loc="upper left", bbox_to_anchor=(0.0, 0.8), handlelength=0.9)
ax.yaxis.grid(True, zorder=0)
ax.set_axisbelow(True)
cm.panel_label(ax, "c", "Annual cycle")
print(f"Tamil Nadu OND share = {tn_share:.1f}% (OND {clim.tamil_nadu.loc[10:12].sum():.0f} mm of {clim.tamil_nadu.sum():.0f} mm); "
      f"All-India JJAS share = {in_share:.1f}%")

cm.savefig(fig, "Fig01_climatology")
