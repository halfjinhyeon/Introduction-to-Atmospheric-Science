# -*- coding: utf-8 -*-
"""Fig. 9 — 워커 순환의 변화: 엘니뇨 − 라니냐 OND 합성의 경도–기압 단면."""
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import BoundaryNorm

import common as cm
from common import BASE, C, PROC, W2

cm.set_style()
df = cm.load_all()
el = df.index[df.enso == "El Niño"].tolist()
la = df.index[df.enso == "La Niña"].tolist()
r1 = cm.open_nc(PROC / "r1_ond.nc").load()

LON = (30, 280)
lev = np.array([-3, -2.5, -2, -1.5, -1, -0.5, 0.5, 1, 1.5, 2, 2.5, 3])
cmap = plt.get_cmap("BrBG")
norm = BoundaryNorm(lev, cmap.N, extend="both")
SCALE_W = -250.0          # 화살표용: omega(Pa/s) -> u(m/s) 와 견줄 크기로 (부호 반전: 위쪽이 상승)

fig, axs = plt.subplots(2, 1, figsize=(W2, 4.9), sharex=True,
                        gridspec_kw=dict(hspace=0.22, left=0.07, right=0.9, top=0.93, bottom=0.1))
for ax, tag, letter, band in zip(axs, ("eq", "nem"), "ab", ("5°S–5°N", "5°–15°N")):
    w = r1[f"w_{tag}"].sel(lon=slice(*LON))
    u = r1[f"u_{tag}"].sel(lon=slice(*LON))
    dw, pw = cm.composite_diff(w, el, la)
    du, _ = cm.composite_diff(u, el, la)
    up = -dw * 100.0                                    # 상승(+), 단위 10^-2 Pa/s
    im = ax.contourf(up.lon, up.level, up, levels=lev, cmap=cmap, norm=norm, extend="both")
    clim = -w.sel(year=slice(*BASE)).mean("year") * 100.0
    cs = ax.contour(clim.lon, clim.level, clim, levels=[-6, -4, -2, 2, 4, 6], colors=C["ink2"], linewidths=0.5)
    sig = cm.sig_mask(pw, 0.10)
    X, Y = np.meshgrid(sig.lon.values, sig.level.values)
    ax.scatter(X[sig.values], Y[sig.values], s=1.6, c="k", marker=".", linewidths=0, zorder=4)
    sk = slice(None, None, 4)
    q = ax.quiver(du.lon.values[sk], du.level.values, du.values[:, sk], (dw.values * SCALE_W)[:, sk],
                  scale=260, width=0.0016, color=C["ink"], zorder=5)
    ax.set_ylim(1000, 100)
    ax.set_yticks([1000, 850, 700, 500, 300, 200, 100])
    ax.set_ylabel("Pressure (hPa)")
    ax.axvspan(77, 82, color=C["aqua"], alpha=0.16, lw=0, zorder=1)
    ax.text(79.5, 88, "S. India", ha="center", va="bottom", fontsize=6, color="#0f6b4a")
    for x0, name in ((52, "W. Indian Ocean"), (120, "Maritime Continent"), (200, "Central Pacific")):
        ax.text(x0, 88, name, ha="center", va="bottom", fontsize=6, color=C["ink2"])
    cm.panel_label(ax, letter, f"{band}: El Niño − La Niña", y=1.1)
    for name, lo in (("W. Indian Ocean 45-70E", (45, 70)), ("S. India 75-85E", (75, 85)), ("Maritime Continent 100-140E", (100, 140)),
                     ("C. Pacific 180-220E", (180, 220))):
        v = float(up.sel(level=500, lon=slice(*lo)).mean())
        print(f"  {band} 500 hPa -omega diff, {name}: {v:+.2f} x10^-2 Pa/s")
axs[0].quiverkey(q, 0.955, 1.06, 10, "10 m s$^{-1}$", labelpos="N", fontproperties={"size": 6.3})
axs[1].set_xticks(np.arange(30, 281, 30), [f"{x}°E" if x < 180 else "180°" if x == 180 else f"{360 - x}°W"
                                           for x in np.arange(30, 281, 30)])
axs[1].set_xlim(*LON)
cax = fig.add_axes([0.915, 0.25, 0.013, 0.5])
cb = fig.colorbar(im, cax=cax, ticks=lev)
cb.ax.tick_params(labelsize=6, length=2)
cb.set_label("Upward motion, −ω (10$^{-2}$ Pa s$^{-1}$)", fontsize=6.8)
cm.savefig(fig, "Fig09_walker")
