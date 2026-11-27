# -*- coding: utf-8 -*-
"""Fig. 10 — IOD의 역할: ENSO와의 공선성, 다중회귀로 분리한 기여, ENSO×IOD 조합별 타밀나두 강수."""
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import BoundaryNorm

import common as cm
from common import BASE, C, PHASE_COLOR, W2

cm.set_style()
df = cm.load_all()
pct = 100 * (df.nemr_tn / df.loc[BASE[0]:BASE[1], "nemr_tn"].mean() - 1)

fig, axs = plt.subplots(1, 3, figsize=(W2, 2.95), gridspec_kw=dict(width_ratios=[1, 1.05, 1.05], wspace=0.5, left=0.06,
                                                                  right=0.99, top=0.88, bottom=0.24))

# --- (a) Nino3.4 vs DMI, 색 = 타밀나두 강수 편차 -------------------------------
ax = axs[0]
lev = np.array([-60, -40, -20, -10, 10, 20, 40, 60])
cmap = plt.get_cmap("BrBG")
sc = ax.scatter(df.n34_ond, df.dmi_son, c=pct, cmap=cmap, norm=BoundaryNorm(lev, cmap.N, extend="both"), s=20,
                edgecolor=C["ink2"], lw=0.4, zorder=3)
ax.axhline(0, color=C["axis"], lw=0.5)
ax.axvline(0, color=C["axis"], lw=0.5)
t = cm.corr_test(df.n34_ond, df.dmi_son)
ci = cm.boot_ci(df.n34_ond, df.dmi_son)
ax.text(0.97, 0.04, f"r = {t['r']:+.2f} [{ci[0]:+.2f}, {ci[1]:+.2f}]", transform=ax.transAxes, va="bottom", ha="right",
        fontsize=6.6)
for y, off in ((1997, (3, 3)), (2019, (3, 3)), (2015, (3, 3)), (2016, (-2, -9)), (1961, (3, 3)), (1994, (3, 3)),
               (2023, (3, 3))):
    ax.annotate(str(y), (df.n34_ond[y], df.dmi_son[y]), xytext=off, textcoords="offset points", fontsize=5.8,
                color=C["ink2"])
ax.set_ylim(-1.2, 1.75)
ax.set_xlabel("Niño3.4, OND (°C)")
ax.set_ylabel("Dipole Mode Index, SON (°C)")
cax = ax.inset_axes([0.0, -0.36, 1.0, 0.04])
cb = fig.colorbar(sc, cax=cax, orientation="horizontal", ticks=lev)
cb.ax.tick_params(labelsize=5.8, length=2)
cb.set_label("Tamil Nadu OND rainfall anomaly (%)", fontsize=6.6, labelpad=1)
cm.panel_label(ax, "a", "ENSO and IOD co-vary")

# --- (b) 표준화 다중회귀 계수 ---------------------------------------------------
ax = axs[1]
regions = [("nemr_tn", "Tamil Nadu"), ("sri_lanka", "Sri Lanka")] + [(k, v[0]) for k, v in cm.REGION_BOXES.items()]
X = np.column_stack([cm.zscore(df.n34_ond), cm.zscore(df.dmi_son)])
rng = np.random.default_rng(7)
idx = rng.integers(0, len(df), size=(5000, len(df)))


def betas(Xm, y):
    A = np.column_stack([np.ones(len(y)), Xm])
    coef, *_ = np.linalg.lstsq(A, y, rcond=None)
    res = y - A @ coef
    return coef[1:], 1 - res.var() / y.var()


rows = []
for j, (col, name) in enumerate(regions):
    y = cm.zscore(df[col])
    b, r2 = betas(X, y)
    bs = np.array([betas(X[i], y[i])[0] for i in idx])
    for k, (color, dy) in enumerate(((C["ink"], -0.16), (C["aqua"], 0.16))):
        lo, hi = np.percentile(bs[:, k], [2.5, 97.5])
        ax.plot([lo, hi], [j + dy] * 2, color=color, lw=1.3, solid_capstyle="round")
        ax.plot(b[k], j + dy, "o" if k == 0 else "D", ms=4.6 if k == 0 else 4, color=color, mec="white", mew=0.5)
        rows.append((name, "Nino3.4" if k == 0 else "DMI", b[k], lo, hi, r2))
    ax.text(1.02, j, f"{r2:.2f}", transform=ax.get_yaxis_transform(), va="center", fontsize=6.2, color=C["ink2"])
ax.text(1.02, -0.9, "R²", transform=ax.get_yaxis_transform(), va="center", fontsize=6.4, color=C["ink2"])
ax.axvline(0, color=C["ink2"], lw=0.6)
ax.axhline(1.5, color=C["axis"], lw=0.5, ls=":")
ax.set_yticks(range(len(regions)), [n for _, n in regions])
ax.set_ylim(len(regions) - 0.5, -0.5)
ax.set_xlim(-1.05, 1.05)
ax.set_xlabel("Standardised regression coefficient")
ax.plot([], [], "o", color=C["ink"], ms=4.6, label="Niño3.4")
ax.plot([], [], "D", color=C["aqua"], ms=4, label="DMI")
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=2, handletextpad=0.1, columnspacing=1.2)
ax.xaxis.grid(True)
ax.set_axisbelow(True)
ax.tick_params(axis="y", length=0)
cm.panel_label(ax, "b", "Two-predictor regression")

# --- (c) ENSO x IOD 조합별 -----------------------------------------------------
ax = axs[2]
groups = [("El Niño\n+ pIOD", (df.enso == "El Niño") & (df.iod == "pIOD"), "El Niño"),
          ("El Niño\nonly", (df.enso == "El Niño") & (df.iod == "neutral"), "El Niño"),
          ("Neutral", (df.enso == "Neutral"), "Neutral"),
          ("La Niña\nonly", (df.enso == "La Niña") & (df.iod == "neutral"), "La Niña"),
          ("La Niña\n+ nIOD", (df.enso == "La Niña") & (df.iod == "nIOD"), "La Niña")]
rng = np.random.default_rng(11)
for j, (name, m, ph) in enumerate(groups):
    v = pct[m].values
    ax.scatter(j + rng.uniform(-0.17, 0.17, len(v)), v, s=11, color=PHASE_COLOR[ph], alpha=0.75, lw=0, zorder=3)
    bs = rng.choice(v, (5000, len(v))).mean(1)
    lo, hi = np.percentile(bs, [2.5, 97.5])
    ax.plot([j - 0.3, j + 0.3], [v.mean()] * 2, color=C["ink"], lw=1.6, zorder=4)
    ax.plot([j, j], [lo, hi], color=C["ink"], lw=0.9, zorder=4)
    ax.text(j, -93, f"n = {len(v)}", ha="center", fontsize=6, color=C["ink2"])
    print(f"  {name!r:22s} n={len(v):2d} mean {v.mean():+6.1f}%  CI [{lo:+6.1f}, {hi:+6.1f}]")
ax.axhline(0, color=C["ink2"], lw=0.5)
ax.set_xticks(range(len(groups)), [g[0] for g in groups], fontsize=6)
ax.set_ylim(-100, 85)
ax.set_xlim(-0.6, len(groups) - 0.4)
ax.set_ylabel("Tamil Nadu OND rainfall anomaly (%)")
cm.panel_label(ax, "c", "Joint ENSO–IOD state")

for r in rows:
    print("  %-16s %-8s beta %+5.2f  CI [%+5.2f, %+5.2f]  R2=%.2f" % r)
vif = 1 / (1 - t["r"] ** 2)
print(f"r(N34, DMI) = {t['r']:.3f}; VIF = {vif:.2f}")
print("partial TN~N34|DMI:", cm.partial_corr(df.nemr_tn, df.n34_ond, df.dmi_son))
print("partial TN~DMI|N34:", cm.partial_corr(df.nemr_tn, df.dmi_son, df.n34_ond))
cm.savefig(fig, "Fig10_iod")
