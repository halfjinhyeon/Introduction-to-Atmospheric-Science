# -*- coding: utf-8 -*-
"""
make_figures.py — 포스터 전용 그림 8장을 poster/assets 에 만든다.

그림 크기는 포스터 HTML 의 CSS 픽셀 단위(1 in = 96 px)로 정했고, 2배 해상도(192 dpi)로 저장한다.
따라서 그림 속 글자 크기(pt)는 포스터 위에서 px x 0.75 와 같다.
자료는 ../2026_reanalysis/data 에서 읽는다 (먼저 2026_reanalysis/run_all.py 를 실행해 둘 것).
"""
from __future__ import annotations

import sys
from pathlib import Path

import cartopy.crs as ccrs
import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import BoundaryNorm, LinearSegmentedColormap
from matplotlib.lines import Line2D
from scipy import stats

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "2026_reanalysis" / "src"))
import common as cm  # noqa: E402

OUT = HERE / "assets"
OUT.mkdir(exist_ok=True)
PROC = cm.PROC
BASE = cm.BASE
pc = ccrs.PlateCarree()

# ----------------------------------------------------------------------------
# 포스터 양식
# ----------------------------------------------------------------------------
COLW = 556                      # 포스터 한 칸의 폭 (CSS px)
DPI = 192                       # 2배 해상도
PX = 0.75                       # 1 css px = 0.75 pt

NAVY = "#003378"
EL, LA, TN, NEU, INK, INK2, MUTED, GRID, AXIS = (
    "#eb6834", "#2a78d6", "#1baf7a", "#898781", "#0b0b0b", "#52514e", "#898781", "#e6e5df", "#c3c2b7")
TN_TEXT = "#0f6b4a"             # 흰 바탕에서 읽히는 진한 청록 (글자용)

mpl.rcParams.update({
    "font.family": "Pretendard", "font.size": 15 * PX,
    "axes.titlesize": 15 * PX, "axes.labelsize": 15 * PX,
    "xtick.labelsize": 14 * PX, "ytick.labelsize": 14 * PX, "legend.fontsize": 14 * PX,
    "axes.linewidth": 0.8, "axes.edgecolor": INK2, "axes.labelcolor": INK,
    "xtick.color": INK2, "ytick.color": INK2, "xtick.major.size": 3.5, "ytick.major.size": 3.5,
    "xtick.major.width": 0.8, "ytick.major.width": 0.8,
    "axes.spines.top": False, "axes.spines.right": False,
    "legend.frameon": False, "legend.handlelength": 1.3, "legend.borderaxespad": 0.2,
    "grid.color": GRID, "grid.linewidth": 0.7, "axes.unicode_minus": True,
    "savefig.dpi": DPI, "figure.dpi": DPI, "hatch.linewidth": 0.4,
})


def figure(h_px: float, w_px: float = COLW):
    return plt.figure(figsize=(w_px / 96, h_px / 96))


def save(fig, name: str) -> None:
    fig.savefig(OUT / f"{name}.png", dpi=DPI, facecolor="white")
    plt.close(fig)
    print(f"saved assets/{name}.png")


def pct(series: pd.Series, df: pd.DataFrame | None = None) -> pd.Series:
    ref = series.loc[BASE[0]:BASE[1]].mean()
    return 100 * (series / ref - 1)


def map_frame(ax, extent, dx, dy, labels=True):
    from cartopy.mpl.ticker import LatitudeFormatter, LongitudeFormatter

    ax.set_extent(extent, crs=pc)
    ax.coastlines("50m", linewidth=0.7, color=INK2, zorder=5)
    ax.set_xticks(np.arange(np.ceil(extent[0] / dx) * dx, extent[1] + 1e-6, dx), crs=pc)
    ax.set_yticks(np.arange(np.ceil(extent[2] / dy) * dy, extent[3] + 1e-6, dy), crs=pc)
    ax.xaxis.set_major_formatter(LongitudeFormatter(degree_symbol="°"))
    ax.yaxis.set_major_formatter(LatitudeFormatter(degree_symbol="°"))
    ax.tick_params(labelbottom=labels, labelleft=labels, length=2.5, labelsize=12.5 * PX)
    for s in ax.spines.values():
        s.set_visible(True)
        s.set_linewidth(0.8)


df = cm.load_all()                 # 1951–2025
full = cm.load_all(1901)           # 1901–2025
tn_geom = cm.ne_geometry("state", "Tamil Nadu+Puducherry")


# ----------------------------------------------------------------------------
# F1. 북동몬순의 비중: 지도 + 월별 강수
# ----------------------------------------------------------------------------
def fig_climatology():
    ltm = cm.sel_box(cm.open_raw("gpcc.ltm.0.25.v2020.nc")["precip"], (2, 28), (64, 94)).load()
    share = 100 * ltm.isel(time=[9, 10, 11]).sum("time") / ltm.sum("time").where(ltm.sum("time") > 0)
    clim = pd.read_csv(PROC / "clim_monthly.csv", index_col="month")

    fig = figure(318)
    ax = fig.add_axes([0.075, 0.27, 0.43, 0.71], projection=pc)
    map_frame(ax, [68, 90, 5, 24], 10, 10)
    cmap = LinearSegmentedColormap.from_list("t", ["#ffffff", "#dff4ea", "#9fdfc4", "#45c393", "#1a9467", "#0b5e40"])
    lev = np.arange(0, 71, 10)
    im = ax.pcolormesh(share.lon, share.lat, share, cmap=cmap, norm=BoundaryNorm(lev, cmap.N, extend="max"),
                       transform=pc, rasterized=True)
    ax.add_geometries([tn_geom], pc, facecolor="none", edgecolor=INK, linewidth=1.3, zorder=7)
    ax.plot(80.27, 13.08, "o", ms=4, mfc="white", mec=INK, mew=0.9, transform=pc, zorder=8)
    ax.text(81.0, 13.6, "첸나이", transform=pc, fontsize=12.5 * PX, zorder=8)
    ax.text(83.3, 7.9, "스리랑카", transform=pc, fontsize=12.5 * PX, zorder=8)
    ax.annotate("타밀나두", xy=(78.3, 10.6), xytext=(69.0, 8.3), xycoords=pc._as_mpl_transform(ax),
                textcoords=pc._as_mpl_transform(ax), fontsize=13 * PX, fontweight="bold", color=INK,
                arrowprops=dict(arrowstyle="-", lw=0.8, color=INK), zorder=9)
    cax = fig.add_axes([0.075, 0.155, 0.43, 0.033])
    cb = fig.colorbar(im, cax=cax, orientation="horizontal", ticks=lev[::2])
    cb.ax.tick_params(labelsize=12 * PX, length=2)
    cb.set_label("연강수량 중 10–12월 비중 (%)", fontsize=13 * PX, labelpad=2)

    ax = fig.add_axes([0.64, 0.27, 0.35, 0.68])
    m = np.arange(1, 13)
    w = 0.4
    ax.axvspan(9.5, 12.5, color="#e7f6ef", lw=0, zorder=0)
    ax.bar(m - w / 2, clim.all_india, w, color=NEU, label="인도 전체", zorder=2)
    ax.bar(m + w / 2, clim.tamil_nadu, w, color=TN, label="타밀나두", zorder=2)
    ax.set_xticks([1, 3, 6, 9, 12], ["1", "3", "6", "9", "12"])
    ax.set_xlim(0.4, 12.6)
    ax.set_ylim(0, 330)
    ax.set_xlabel("월", labelpad=2)
    ax.set_ylabel("강수량 (mm/월)", labelpad=2)
    ax.yaxis.grid(True, zorder=0)
    ax.set_axisbelow(True)
    ax.text(11, 322, "북동\n몬순", ha="center", va="top", fontsize=12.5 * PX, color=TN_TEXT, fontweight="bold",
            linespacing=1.1)
    ax.legend(loc="upper left", bbox_to_anchor=(-0.02, 1.02), handlelength=0.9, handletextpad=0.4)
    save(fig, "p_climatology")


# ----------------------------------------------------------------------------
# F2. 2025년 발표의 r = 0.44 재검증
# ----------------------------------------------------------------------------
def fig_original():
    excl = [1997, 1998, 2000, 2003, 2007, 2008, 2011, 2012, 2016]
    orig = cm.ROOT / "data" / "original"
    rh = pd.read_csv(orig / "rhum_oct_nov_dec_avg_1991_2019.csv")
    soi = pd.read_csv(orig / "monthly_anomaly_by_year.csv", index_col=0)
    m2i = {k: i + 1 for i, k in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split())}
    sl = soi.reset_index().melt(id_vars="index", var_name="month", value_name="soi").rename(columns={"index": "year"})
    sl["month"] = sl["month"].map(m2i)
    d = rh.merge(sl.astype({"year": int}), on=["year", "month"])
    keep = ~d.year.isin(excl)
    r_all = np.corrcoef(d.soi, d.avg_rhum)[0, 1]
    r_sub = np.corrcoef(d.soi[keep], d.avg_rhum[keep])[0, 1]
    rng = np.random.default_rng(0)
    yrs = np.array(sorted(d.year.unique()))
    null = np.array([np.corrcoef(*d.loc[~d.year.isin(rng.choice(yrs, 9, replace=False)), ["soi", "avg_rhum"]].values.T)[0, 1]
                     for _ in range(20000)])

    fig = figure(250)
    ax = fig.add_axes([0.105, 0.2, 0.37, 0.72])
    ax.scatter(d.soi[keep], d.avg_rhum[keep], s=12, color=INK2, lw=0, zorder=3, label="남긴 20년")
    ax.scatter(d.soi[~keep], d.avg_rhum[~keep], s=13, facecolor="none", edgecolor=EL, lw=1.0, marker="D", zorder=3,
               label="뺀 9년")
    xg = np.linspace(-3, 5, 20)
    ax.plot(xg, np.polyval(np.polyfit(d.soi, d.avg_rhum, 1), xg), color=INK, lw=1.4)
    ax.plot(xg, np.polyval(np.polyfit(d.soi[keep], d.avg_rhum[keep], 1), xg), color=INK, lw=1.2, ls=(0, (4, 2)))
    ax.set_xlabel("SOI (10–12월, 월별)", labelpad=2)
    ax.set_ylabel("상대습도 (%)", labelpad=2)
    ax.set_ylim(58, 95)
    ax.legend(loc="upper left", bbox_to_anchor=(-0.02, 1.04), ncol=2, columnspacing=0.6, handletextpad=0.1,
              fontsize=12.5 * PX)

    ax = fig.add_axes([0.6, 0.2, 0.38, 0.72])
    ax.hist(null, bins=40, color="#d6d5cf", lw=0)
    ax.axvline(r_all, color=INK, lw=1.4)
    ax.axvline(r_sub, color=EL, lw=2.0)
    top = ax.get_ylim()[1]
    ax.set_ylim(0, top * 1.12)
    ax.text(r_all + 0.015, top * 1.06, f"전체 {r_all:.2f}", fontsize=13 * PX, va="top")
    ax.text(r_sub - 0.015, top * 1.06, f"발표값\n{r_sub:.2f}", fontsize=13 * PX, va="top", ha="right", color=EL,
            fontweight="bold", linespacing=1.1)
    ax.text(0.39, top * 0.35, f"무작위\n최댓값\n{null.max():.2f}", fontsize=12 * PX, ha="right", color=INK2,
            linespacing=1.1)
    ax.set_xlabel("무작위로 9년을 뺀 뒤의 r", labelpad=2)
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.set_xlim(-0.3, 0.5)
    save(fig, "p_original")


# ----------------------------------------------------------------------------
# F3. 상관계수 포레스트 플롯: 비교 지역 + 타밀나두 민감도 시험
# ----------------------------------------------------------------------------
def boot_spearman(x, y, B=4000, seed=2):
    x, y = np.asarray(x, float), np.asarray(y, float)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(x), (B, len(x)))
    vals = [stats.spearmanr(x[i], y[i])[0] for i in idx]
    return tuple(np.percentile(vals, [2.5, 97.5]))


def fig_forest():
    def row(label, x, y, color, method="pearson", bold=False):
        dd = pd.concat([pd.Series(np.asarray(x), index=x.index), pd.Series(np.asarray(y), index=y.index)],
                       axis=1).dropna()
        t = cm.corr_test(dd.iloc[:, 0], dd.iloc[:, 1], method)
        ci = boot_spearman(dd.iloc[:, 0], dd.iloc[:, 1]) if method == "spearman" else cm.boot_ci(dd.iloc[:, 0], dd.iloc[:, 1])
        return dict(label=label, r=t["r"], lo=ci[0], hi=ci[1], p=t["p"], n=t["n"], color=color, bold=bold)

    dt = pd.DataFrame({"x": cm.detrend(df.n34_ond.values), "y": cm.detrend(df.nemr_tn.values)}, index=df.index)
    ex = df.drop(index=[2005, 2016])
    e1, e2 = full.loc[1901:1950], full.loc[1989:2025]
    rows = [
        row("인도 전체 · 6–9월", df.n34_jjas, df.ismr, NEU, bold=True),
        row("스리랑카 · 10–12월", df.n34_ond, df.sri_lanka, INK, bold=True),
        row("타밀나두 · 10–12월", df.n34_ond, df.nemr_tn, TN, bold=True),
        row("순위상관 (Spearman)", df.n34_ond, df.nemr_tn, TN, "spearman"),
        row("공식 ONI 사용", df.oni_ond, df.nemr_tn, TN),
        row("−SOI 사용", -df.soi_ond, df.nemr_tn, TN),
        row("선형 추세 제거", dt.x, dt.y, TN),
        row("2025년 발표의 영역", df.n34_ond, df.nemr_box, TN),
        row("남인도 3개 주", df.n34_ond, df.nemr_sp, TN),
        row("GPCP 자료 (1979–)", df.n34_ond, df.nemr_gpcp, TN),
        row("CPC 자료 (1991–2020)", df.n34_ond, df.nemr_cpc, TN),
        row("2005·2016년 제외", ex.n34_ond, ex.nemr_tn, TN),
        row("1901–1950년", e1.n34_ond, e1.nemr_tn, TN),
        row("1989–2025년", e2.n34_ond, e2.nemr_tn, TN),
    ]
    fig = figure(520)
    ax = fig.add_axes([0.355, 0.085, 0.5, 0.86])
    n = len(rows)
    ax.axvspan(-0.227, 0.227, color="#f2f1ec", lw=0, zorder=0)
    ax.axvline(0, color=INK2, lw=0.9, zorder=1)
    for i, rw in enumerate(rows):
        y = i
        ax.plot([rw["lo"], rw["hi"]], [y, y], color=rw["color"], lw=2.2 if rw["bold"] else 1.6,
                solid_capstyle="round", zorder=2)
        sig = rw["p"] < 0.05
        ax.plot(rw["r"], y, "o", ms=8 if rw["bold"] else 6.5, mfc=rw["color"] if sig else "white",
                mec=rw["color"], mew=1.6, zorder=3)
        ax.text(1.04, y, f"{rw['r']:+.2f}", transform=ax.get_yaxis_transform(), va="center", ha="left",
                fontsize=14 * PX, fontweight="bold" if rw["bold"] else "normal",
                color=TN_TEXT if rw["color"] == TN else INK)
    ax.text(1.04, -1.05, "r", transform=ax.get_yaxis_transform(), va="center", ha="left", fontsize=14 * PX,
            style="italic", color=INK2)
    ax.set_yticks(range(n), [r["label"] for r in rows])
    for lab, rw in zip(ax.get_yticklabels(), rows):
        lab.set_fontweight("bold" if rw["bold"] else "normal")
        lab.set_color(INK if rw["bold"] else INK2)
        lab.set_fontsize(14 * PX if rw["bold"] else 13.5 * PX)
    ax.tick_params(axis="y", length=0, pad=6)
    ax.set_ylim(n - 0.4, -1.6)
    ax.axhline(2.5, color=AXIS, lw=0.8, ls=(0, (2, 2)))
    ax.text(-0.98, 3.0, "타밀나두 민감도 시험", fontsize=12.5 * PX, color=TN_TEXT, va="center", fontweight="bold")
    ax.set_xlim(-1.0, 1.0)
    ax.set_xticks([-0.8, -0.4, 0, 0.4, 0.8])
    ax.set_xlabel("Niño3.4와의 상관계수 (95% 신뢰구간)", labelpad=3)
    ax.spines["left"].set_visible(False)
    ax.text(0, -1.25, "유의하지 않은 범위", ha="center", va="center", fontsize=12 * PX, color=INK2)
    h = [Line2D([], [], marker="o", ls="", mfc=INK2, mec=INK2, ms=6.5, label="p < 0.05"),
         Line2D([], [], marker="o", ls="", mfc="white", mec=INK2, mew=1.6, ms=6.5, label="유의하지 않음")]
    fig.legend(handles=h, loc="lower left", bbox_to_anchor=(0.0, 0.0), ncol=1, handletextpad=0.2,
               fontsize=12.5 * PX, labelspacing=0.3)
    save(fig, "p_forest")
    for rw in rows:
        print(f"  {rw['label']:22s} r={rw['r']:+.2f} [{rw['lo']:+.2f},{rw['hi']:+.2f}] p={rw['p']:.3f} n={rw['n']}")


# ----------------------------------------------------------------------------
# F4. 21년 이동 상관
# ----------------------------------------------------------------------------
def fig_sliding():
    win = 21
    tcrit = stats.t.ppf(0.975, win - 2)
    rc = tcrit / np.sqrt(tcrit ** 2 + win - 2)

    def sliding(x, y):
        idx, r = [], []
        for i in range(len(x) - win + 1):
            idx.append(int(x.index[i + win // 2]))
            r.append(np.corrcoef(x.iloc[i:i + win], y.iloc[i:i + win])[0, 1])
        return pd.Series(r, index=idx)

    s_tn = sliding(full.n34_ond, full.nemr_tn)
    s_sl = sliding(full.n34_ond, full.sri_lanka)
    s_in = sliding(full.n34_jjas, full.ismr)
    fig = figure(330)
    ax = fig.add_axes([0.115, 0.145, 0.72, 0.81])
    ax.axhspan(-rc, rc, color="#f2f1ec", lw=0, zorder=0)
    ax.axhline(0, color=INK2, lw=0.7)
    ax.plot(s_in.index, s_in, color=NEU, lw=1.6, ls=(0, (4, 1.6)))
    ax.plot(s_sl.index, s_sl, color=INK, lw=1.6)
    ax.plot(s_tn.index, s_tn, color=TN, lw=3.0)
    end = s_tn.index[-1] + 2
    ax.text(end, s_sl.iloc[-1], "스리랑카", va="center", fontsize=13.5 * PX)
    ax.text(end, s_tn.iloc[-1], "타밀나두", va="center", fontsize=13.5 * PX, color=TN_TEXT, fontweight="bold")
    ax.text(end, s_in.iloc[-1], "인도 전체\n(6–9월)", va="center", fontsize=13 * PX, color=INK2, linespacing=1.1)
    ax.text(1912, -rc + 0.04, "유의하지 않은 범위 (p > 0.05)", fontsize=12 * PX, color=INK2, va="bottom")
    ax.set_xlim(1909, 2016)
    ax.set_ylim(-0.95, 0.95)
    ax.set_xticks([1920, 1940, 1960, 1980, 2000])
    ax.set_xlabel("21년 이동 창의 중심 연도", labelpad=2)
    ax.set_ylabel("Niño3.4와의 상관", labelpad=2)
    save(fig, "p_sliding")
    print(f"  TN last {s_tn.iloc[-1]:+.2f} @ {s_tn.index[-1]}; rc={rc:.3f}")


# ----------------------------------------------------------------------------
# F5. 엘니뇨 − 라니냐 강수·바람 합성 지도
# ----------------------------------------------------------------------------
def fig_composite():
    el = df.index[df.enso == "El Niño"].tolist()
    la = df.index[df.enso == "La Niña"].tolist()
    gp = cm.open_nc(PROC / "gpcp_ond.nc")["precip"].load()
    r1 = cm.open_nc(PROC / "r1_ond.nc").load()
    el_g = [y for y in el if y in gp.year]
    la_g = [y for y in la if y in gp.year]
    d, p = cm.composite_diff(gp, el_g, la_g)
    du, pu = cm.composite_diff(r1["u850"], el, la)
    dv, pv = cm.composite_diff(r1["v850"], el, la)

    fig = figure(268)
    ext = [32, 178, -20, 30]
    ax = fig.add_axes([0.07, 0.3, 0.9, 0.67], projection=pc)
    map_frame(ax, ext, 30, 20)
    lev = np.array([-4, -3, -2, -1, -0.5, 0.5, 1, 2, 3, 4])
    cmap = plt.get_cmap("BrBG")
    im = ax.contourf(d.lon, d.lat, d, levels=lev, cmap=cmap, norm=BoundaryNorm(lev, cmap.N, extend="both"),
                     extend="both", transform=pc)
    sig = (pu < 0.05) | (pv < 0.05)
    sk = (slice(None, None, 2), slice(None, None, 3))
    q = ax.quiver(du.lon.values[sk[1]], du.lat.values[sk[0]], du.where(sig).values[sk], dv.where(sig).values[sk],
                  transform=pc, scale=65, width=0.0028, color=INK, zorder=6)
    ax.quiverkey(q, 0.9, 1.045, 3, "3 m/s", labelpos="W", fontproperties={"size": 12 * PX, "family": "Pretendard"})
    ax.add_geometries([tn_geom], pc, facecolor="none", edgecolor=INK, linewidth=1.2, zorder=7)
    box = dict(fc="white", ec="none", alpha=0.85, pad=1.2)
    ax.annotate("타밀나두", xy=(78.5, 11), xytext=(62, 22), xycoords=pc._as_mpl_transform(ax),
                textcoords=pc._as_mpl_transform(ax), fontsize=12.5 * PX, fontweight="bold",
                arrowprops=dict(arrowstyle="-", lw=0.8), bbox=box, zorder=9)
    ax.text(45, -14, "동아프리카 ↑", transform=pc, fontsize=12.5 * PX, bbox=box, zorder=9, ha="center")
    ax.text(117, -16.5, "해양대륙 ↓", transform=pc, fontsize=12.5 * PX, bbox=box, zorder=9, ha="center")
    ax.text(160, 21, "중앙태평양 ↑", transform=pc, fontsize=12.5 * PX, bbox=box, zorder=9, ha="center")
    cax = fig.add_axes([0.2, 0.175, 0.6, 0.038])
    cb = fig.colorbar(im, cax=cax, orientation="horizontal", ticks=[-4, -2, -1, 1, 2, 4])
    cb.ax.tick_params(labelsize=12 * PX, length=2)
    cb.set_label("강수 차이 (mm/일), 엘니뇨 해 − 라니냐 해", fontsize=13 * PX, labelpad=2)
    save(fig, "p_composite")


# ----------------------------------------------------------------------------
# F6. 영역별 강수: 엘니뇨 해 vs 라니냐 해
# ----------------------------------------------------------------------------
REG_KO = {"nemr_tn": "타밀나두", "sri_lanka": "스리랑카", "e_africa": "동아프리카", "malay": "말레이반도",
          "c_vietnam": "베트남 중부", "philippines": "필리핀", "indonesia": "인도네시아", "n_australia": "호주 북부"}


def fig_regions():
    el = df.index[df.enso == "El Niño"]
    la = df.index[df.enso == "La Niña"]
    rng = np.random.default_rng(3)
    regs = list(REG_KO)
    fig = figure(300)
    ax = fig.add_axes([0.2, 0.15, 0.77, 0.73])
    ax.axvline(0, color=INK2, lw=0.8)
    for j, col in enumerate(regs):
        v_all = pct(df[col])
        for yrs, color, dy in ((el, EL, -0.17), (la, LA, 0.17)):
            v = v_all.loc[yrs].values
            bs = rng.choice(v, (5000, len(v))).mean(1)
            lo, hi = np.percentile(bs, [2.5, 97.5])
            ax.plot([lo, hi], [j + dy] * 2, color=color, lw=2.0, solid_capstyle="round")
            ax.plot(v.mean(), j + dy, "o", ms=6.5, color=color, mec="white", mew=0.7)
    ax.set_yticks(range(len(regs)), [REG_KO[r] for r in regs])
    for lab, r in zip(ax.get_yticklabels(), regs):
        if r == "nemr_tn":
            lab.set_fontweight("bold")
            lab.set_color(TN_TEXT)
    ax.axhspan(-0.5, 0.5, color="#eef8f3", lw=0, zorder=0)
    ax.set_ylim(len(regs) - 0.5, -0.5)
    ax.set_xlim(-45, 55)
    ax.tick_params(axis="y", length=0)
    ax.xaxis.grid(True)
    ax.set_axisbelow(True)
    ax.set_xlabel("10–12월 강수 편차 (%, 평균과 95% 신뢰구간)", labelpad=2)
    h = [Line2D([], [], marker="o", ls="-", color=EL, ms=6.5, lw=2, label="엘니뇨 해 (26년)"),
         Line2D([], [], marker="o", ls="-", color=LA, ms=6.5, lw=2, label="라니냐 해 (24년)")]
    fig.legend(handles=h, loc="upper left", bbox_to_anchor=(0.19, 1.0), ncol=2, columnspacing=1.2, handletextpad=0.4)
    save(fig, "p_regions")


# ----------------------------------------------------------------------------
# F7. ENSO와 IOD를 함께 넣은 회귀
# ----------------------------------------------------------------------------
def fig_iod():
    regs = ["nemr_tn", "sri_lanka", "e_africa", "philippines", "indonesia"]
    X = np.column_stack([cm.zscore(df.n34_ond), cm.zscore(df.dmi_son)])
    rng = np.random.default_rng(7)
    idx = rng.integers(0, len(df), (5000, len(df)))

    def fit(Xm, y):
        A = np.column_stack([np.ones(len(y)), Xm])
        coef, *_ = np.linalg.lstsq(A, y, rcond=None)
        res = y - A @ coef
        return coef[1:], 1 - res.var() / y.var()

    fig = figure(268)
    ax = fig.add_axes([0.2, 0.17, 0.66, 0.7])
    ax.axvline(0, color=INK2, lw=0.8)
    for j, col in enumerate(regs):
        y = cm.zscore(df[col])
        b, r2 = fit(X, y)
        bs = np.array([fit(X[i], y[i])[0] for i in idx])
        for k, (color, dy, mk, ms) in enumerate(((INK, -0.16, "o", 6.5), (TN, 0.16, "D", 6))):
            lo, hi = np.percentile(bs[:, k], [2.5, 97.5])
            ax.plot([lo, hi], [j + dy] * 2, color=color, lw=2.0, solid_capstyle="round")
            ax.plot(b[k], j + dy, mk, ms=ms, color=color, mec="white", mew=0.7)
        ax.text(1.04, j, f"{r2:.2f}", transform=ax.get_yaxis_transform(), va="center", fontsize=14 * PX,
                fontweight="bold" if col == "nemr_tn" else "normal", color=TN_TEXT if col == "nemr_tn" else INK)
        print(f"  {REG_KO[col]}: b_n34={b[0]:+.2f} b_dmi={b[1]:+.2f} R2={r2:.2f}")
    ax.text(1.04, -0.85, "R²", transform=ax.get_yaxis_transform(), va="center", fontsize=14 * PX, color=INK2)
    ax.set_yticks(range(len(regs)), [REG_KO[r] for r in regs])
    ax.get_yticklabels()[0].set_fontweight("bold")
    ax.get_yticklabels()[0].set_color(TN_TEXT)
    ax.axhspan(-0.5, 0.5, color="#eef8f3", lw=0, zorder=0)
    ax.set_ylim(len(regs) - 0.5, -0.5)
    ax.set_xlim(-1, 1)
    ax.set_xticks([-1, -0.5, 0, 0.5, 1])
    ax.tick_params(axis="y", length=0)
    ax.xaxis.grid(True)
    ax.set_axisbelow(True)
    ax.set_xlabel("표준화 회귀계수 (95% 신뢰구간)", labelpad=2)
    h = [Line2D([], [], marker="o", ls="-", color=INK, ms=6.5, lw=2, label="ENSO (Niño3.4)"),
         Line2D([], [], marker="D", ls="-", color=TN, ms=6, lw=2, label="IOD (DMI)")]
    fig.legend(handles=h, loc="upper left", bbox_to_anchor=(0.19, 1.0), ncol=2, columnspacing=1.2, handletextpad=0.4)
    save(fig, "p_iod")


# ----------------------------------------------------------------------------
# F8. 사례 연도: 누적 일강수
# ----------------------------------------------------------------------------
def fig_cases():
    cpc = pd.read_csv(PROC / "cpc_tn_daily.csv", index_col="doy")
    cpc.columns = cpc.columns.astype(int)
    cum = cpc.loc[:91].cumsum()
    x = cum.index.values
    fig = figure(330)
    ax = fig.add_axes([0.12, 0.125, 0.68, 0.83])
    ax.fill_between(x, cum.quantile(0.1, axis=1), cum.quantile(0.9, axis=1), color="#e4e3dd", lw=0,
                    label="1991–2020년의 10–90%")
    ax.plot(x, cum.median(axis=1), color=INK2, lw=1.3, ls=(0, (4, 1.6)), label="중앙값")
    ax.plot(x, cum[2016], color=INK, lw=1.3)
    ax.plot(x, cum[2020], color=LA, lw=2.6)
    ax.plot(x, cum[2015], color=EL, lw=2.6)
    ax.text(93, cum[2015].iloc[-1], "2015\n엘니뇨", color=EL, fontsize=13.5 * PX, va="center", fontweight="bold",
            linespacing=1.05)
    ax.text(93, cum[2020].iloc[-1] - 8, "2020\n라니냐", color=LA, fontsize=13.5 * PX, va="center", fontweight="bold",
            linespacing=1.05)
    ax.text(93, cum[2016].iloc[-1], "2016\n중립", color=INK, fontsize=13 * PX, va="center", linespacing=1.05)
    ax.set_xticks([0, 31, 61, 91], ["10/1", "11/1", "12/1", "12/31"])
    ax.set_xlim(0, 91)
    ax.set_ylim(0, 760)
    ax.set_ylabel("10월 1일부터 누적 강수 (mm)", labelpad=2)
    ax.legend(loc="upper left", bbox_to_anchor=(-0.01, 1.02), handlelength=1.4)
    ax.yaxis.grid(True)
    ax.set_axisbelow(True)
    save(fig, "p_cases")


if __name__ == "__main__":
    fig_climatology()
    fig_original()
    fig_forest()
    fig_sliding()
    fig_composite()
    fig_regions()
    fig_iod()
    fig_cases()
