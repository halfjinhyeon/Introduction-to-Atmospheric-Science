# -*- coding: utf-8 -*-
"""Fig. 8 — 엘니뇨 해와 라니냐 해의 OND 합성 차이: 해수면 온도·기압, 강수·하층 바람, 수증기 수송, 영역별 강수."""
import cartopy.crs as ccrs
import matplotlib.pyplot as plt
import numpy as np
from cartopy.mpl.ticker import LatitudeFormatter, LongitudeFormatter
from matplotlib.colors import BoundaryNorm

import common as cm
from common import BASE, C, PROC, W2

cm.set_style()
pc = ccrs.PlateCarree()
CLON = 155.0
proj = ccrs.PlateCarree(central_longitude=CLON)

df = cm.load_all()
el = df.index[df.enso == "El Niño"].tolist()
la = df.index[df.enso == "La Niña"].tolist()
sst = cm.open_nc(PROC / "sst_ond.nc")["sst"].load()
r1 = cm.open_nc(PROC / "r1_ond.nc").load()
gp = cm.open_nc(PROC / "gpcp_ond.nc")["precip"].load()


def shifted(da, lon_rng=(30, 281)):
    """경도 30E~80W 구간을 잘라 지도 투영의 고유 좌표(경도-155)로 바꾼다."""
    da = da.sel(lon=slice(*lon_rng))
    return da.assign_coords(lon=da.lon - CLON)


def comp(da):
    d, p = cm.composite_diff(da, el, la)
    return d, p


def wide_axes(ax, labels_bottom=True):
    ax.set_extent([30 - CLON, 280 - CLON, -30, 35], crs=proj)
    ax.coastlines("110m", linewidth=0.45, color=C["ink2"], zorder=5)
    ax.set_xticks([60, 90, 120, 150, 180, -150, -120, -90], crs=pc)
    ax.set_yticks([-30, -15, 0, 15, 30], crs=pc)
    ax.xaxis.set_major_formatter(LongitudeFormatter(degree_symbol="°"))
    ax.yaxis.set_major_formatter(LatitudeFormatter(degree_symbol="°"))
    ax.tick_params(labelbottom=labels_bottom, length=2)
    for s in ax.spines.values():
        s.set_visible(True)


fig = plt.figure(figsize=(W2, 6.6))
gs = fig.add_gridspec(3, 2, height_ratios=[1, 1, 1.12], width_ratios=[1.5, 1], hspace=0.2, wspace=0.5,
                      left=0.055, right=0.925, top=0.965, bottom=0.06)

# --- (a) SST + SLP ------------------------------------------------------------
ax = fig.add_subplot(gs[0, :], projection=proj)
wide_axes(ax, labels_bottom=False)
d, p = comp(sst)
d, p = shifted(d), shifted(p)
lev = np.array([-2.4, -1.8, -1.2, -0.8, -0.4, -0.2, 0.2, 0.4, 0.8, 1.2, 1.8, 2.4])
cmap = plt.get_cmap("RdBu_r")
im = ax.contourf(d.lon, d.lat, d, levels=lev, cmap=cmap, norm=BoundaryNorm(lev, cmap.N, extend="both"),
                 extend="both", transform=proj)
ds, _ = comp(r1["slp"])
ds = shifted(ds)
cs = ax.contour(ds.lon, ds.lat, ds, levels=[-3, -2.5, -2, -1.5, -1, -0.5, 0.5, 1, 1.5, 2, 2.5, 3], colors=C["ink"],
                linewidths=0.55, transform=proj)
ax.clabel(cs, levels=[-2, -1, 1, 2], fmt="%g", fontsize=5.5, inline_spacing=1)
cax = fig.add_axes([0.935, 0.705, 0.012, 0.25])
cb = fig.colorbar(im, cax=cax, ticks=lev[::1])
cb.ax.tick_params(labelsize=5.8, length=2)
cb.set_label("SST (°C)", fontsize=6.8)
cm.panel_label(ax, "a", f"SST (shading) and sea-level pressure (contours, hPa): El Niño ({len(el)} yr) − La Niña ({len(la)} yr)")

# --- (b) 강수 + 850 hPa 바람 ---------------------------------------------------
ax = fig.add_subplot(gs[1, :], projection=proj)
wide_axes(ax)
el_g = [y for y in el if y in gp.year]
la_g = [y for y in la if y in gp.year]
d, p = cm.composite_diff(gp, el_g, la_g)
d, p = shifted(d), shifted(p)
levp = np.array([-6, -4, -3, -2, -1, -0.5, 0.5, 1, 2, 3, 4, 6])
cmp_ = plt.get_cmap("BrBG")
im = ax.contourf(d.lon, d.lat, d, levels=levp, cmap=cmp_, norm=BoundaryNorm(levp, cmp_.N, extend="both"),
                 extend="both", transform=proj)
cm.stipple(ax, cm.sig_mask(p, 0.10), proj, size=2.2)
du, pu = comp(r1["u850"])
dv, pv = comp(r1["v850"])
sig = ((pu < 0.05) | (pv < 0.05))
du, dv, sig = shifted(du), shifted(dv), shifted(sig)
sk = (slice(None, None, 2), slice(None, None, 3))
U = du.where(sig).values[sk]
V = dv.where(sig).values[sk]
q = ax.quiver(du.lon.values[sk[1]], du.lat.values[sk[0]], U, V, transform=proj, scale=120, width=0.0018,
              color=C["ink"], zorder=6)
ax.quiverkey(q, 0.93, 1.05, 5, "5 m s$^{-1}$", labelpos="E", fontproperties={"size": 6.3})
cax = fig.add_axes([0.935, 0.405, 0.012, 0.25])
cb = fig.colorbar(im, cax=cax, ticks=levp)
cb.ax.tick_params(labelsize=5.8, length=2)
cb.set_label("Rainfall (mm day$^{-1}$)", fontsize=6.8)
cm.panel_label(ax, "b", f"Rainfall (GPCP, {el_g[0] if el_g[0] < la_g[0] else la_g[0]}–) and 850-hPa wind (p < 0.05 only)")

# --- (c) 수증기 수송과 수렴 ----------------------------------------------------
ax = fig.add_subplot(gs[2, 0], projection=pc)
cm.map_axes(ax, [40, 130, -12, 30], dx=20, dy=10)
d, p = comp(r1["mfc"])
levm = np.array([-4, -3, -2, -1.5, -1, -0.5, 0.5, 1, 1.5, 2, 3, 4])
im = ax.contourf(d.lon, d.lat, d, levels=levm, cmap=cmp_, norm=BoundaryNorm(levm, cmp_.N, extend="both"),
                 extend="both", transform=pc)
cm.stipple(ax, cm.sig_mask(cm.sel_box(p, (-14, 32), (38, 132)), 0.10), pc, size=3)
dqu, pqu = comp(r1["qu"])
dqv, pqv = comp(r1["qv"])
sigq = (pqu < 0.05) | (pqv < 0.05)
s2 = slice(None, None, 2)                                   # 경도 방향으로 한 칸씩 건너뛰어 화살표를 성기게
q = ax.quiver(dqu.lon.values[s2], dqu.lat.values, dqu.where(sigq).values[:, s2], dqv.where(sigq).values[:, s2],
              transform=pc, scale=2300, width=0.003, color=C["ink"], zorder=6)
ax.quiverkey(q, 0.86, 1.045, 100, "100 kg m$^{-1}$ s$^{-1}$", labelpos="W", fontproperties={"size": 6.3})
tn = cm.ne_geometry("state", "Tamil Nadu+Puducherry")
ax.add_geometries([tn], pc, facecolor="none", edgecolor=C["ink"], linewidth=0.9, zorder=7)
cax = ax.inset_axes([0.0, -0.17, 0.75, 0.035])
cb = fig.colorbar(im, cax=cax, orientation="horizontal", ticks=levm[::1])
cb.ax.tick_params(labelsize=5.6, length=2)
cb.set_label("Moisture-flux convergence (mm day$^{-1}$)", fontsize=6.8, labelpad=1)
cm.panel_label(ax, "c", "Column moisture flux")

# --- (d) 영역별 강수 합성 -------------------------------------------------------
ax = fig.add_subplot(gs[2, 1])
regions = [("nemr_tn", "Tamil Nadu"), ("sri_lanka", "Sri Lanka")] + [(k, v[0]) for k, v in cm.REGION_BOXES.items()]
rng = np.random.default_rng(3)
rows = []
for j, (col, name) in enumerate(regions):
    pctv = 100 * (df[col] / df.loc[BASE[0]:BASE[1], col].mean() - 1)
    for yrs, color, dy in ((el, C["el"], 0.16), (la, C["la"], -0.16)):
        v = pctv.loc[yrs].values
        bs = rng.choice(v, (5000, len(v))).mean(1)
        lo, hi = np.percentile(bs, [2.5, 97.5])
        ax.plot([lo, hi], [j + dy] * 2, color=color, lw=1.3, solid_capstyle="round")
        ax.plot(v.mean(), j + dy, "o", ms=4.6, color=color, mec="white", mew=0.5)
        rows.append((name, "El Niño" if color == C["el"] else "La Niña", v.mean(), lo, hi))
ax.axvline(0, color=C["ink2"], lw=0.6)
ax.set_yticks(range(len(regions)), [n for _, n in regions])
ax.invert_yaxis()
ax.axhline(1.5, color=C["axis"], lw=0.5, ls=":")
ax.set_xlabel("Mean OND rainfall anomaly (%)")
ax.plot([], [], "o", color=C["el"], ms=4.6, label="El Niño years")
ax.plot([], [], "o", color=C["la"], ms=4.6, label="La Niña years")
ax.legend(loc="upper right", bbox_to_anchor=(1.02, 1.0), handletextpad=0.1)
ax.xaxis.grid(True)
ax.set_axisbelow(True)
ax.tick_params(axis="y", length=0)
cm.panel_label(ax, "d", "Land rainfall by region (GPCC)")

print(f"El Nino years ({len(el)}): {el}\nLa Nina years ({len(la)}): {la}")
for r in rows:
    print("  %-16s %-8s mean %+6.1f%%  95%% CI [%+6.1f, %+6.1f]" % r)
box = dict(lat=(8, 14), lon=(77, 81))
for name, da in (("mfc", r1["mfc"]), ("u850", r1["u850"]), ("qu", r1["qu"])):
    s = cm.wmean(cm.sel_box(da, box["lat"], box["lon"])).to_series()
    print(f"  box 8-14N,77-81E {name}: El Nino {s.loc[el].mean():+.2f}, La Nina {s.loc[la].mean():+.2f}, "
          f"r with Nino3.4 = {np.corrcoef(s.loc[df.index], df.n34_ond)[0, 1]:+.2f}")
bob = cm.wmean(cm.sel_box(r1["u850"], (5, 15), (80, 95))).to_series()
print(f"  u850 over S. Bay of Bengal (5-15N, 80-95E): r with Nino3.4 = {np.corrcoef(bob.loc[df.index], df.n34_ond)[0, 1]:+.2f}, "
      f"El Nino-La Nina = {bob.loc[el].mean() - bob.loc[la].mean():+.2f} m/s")
cm.savefig(fig, "Fig08_composites")
