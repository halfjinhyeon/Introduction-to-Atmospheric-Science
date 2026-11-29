# -*- coding: utf-8 -*-
"""
make_figures_presentation.py — 포스터 1부(2025년 기말발표를 다시 계산)의 그림을 poster/assets/p1_*.png 로 만든다.

양식(글꼴, 색, 그림 크기 단위)은 style.py 에 있다.
자료는 ../2025_revisited/data/processed 에서 읽는다 (먼저 2025_revisited/run_all.py 를 실행해 둘 것).
"""
from __future__ import annotations

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import BoundaryNorm, LinearSegmentedColormap
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
from scipy import stats

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "2025_revisited" / "src"))
import lib  # noqa: E402
from lib import BASE, BOX, TROUGH, cm, period  # noqa: E402
from style import AXIS, BAND, EL, INK, INK2, LA, NEU, PX, TN, TN_TEXT, figure, map_frame, pc, save  # noqa: E402

D = lib.load()
FM = cm.open_nc(lib.PROC / "fields_monthly.nc").load()
FULL = (lib.Y0, lib.Y1)
X9 = np.arange(1, 10)
MONTH_TICKS = dict(ticks=[2, 5, 8], labels=["10월", "11월", "12월"])


def dekad_axis(ax, labels=True):
    ax.set_xlim(0.45, 9.55)
    ax.set_xticks(X9)
    ax.set_xticklabels(["상", "중", "하"] * 3 if labels else [])
    for x in (3.5, 6.5):
        ax.axvline(x, color=AXIS, lw=0.7, zorder=0)
    ax.tick_params(axis="x", length=0, pad=3)


def month_labels(ax, y=-0.2):
    for x, s in zip((2, 5, 8), ("10월", "11월", "12월")):
        ax.text(x, y, s, transform=ax.get_xaxis_transform(), ha="center", va="top", fontsize=14 * PX, color=INK2)


def draw_box(ax, box, **kw):
    la, lo = box["lat"], box["lon"]
    ax.add_patch(Rectangle((lo[0], la[0]), lo[1] - lo[0], la[1] - la[0], transform=pc, fill=False, zorder=8, **kw))


def ond(var: str, years) -> np.ndarray:
    return FM[var].sel(year=list(years)).mean("month").values


# ----------------------------------------------------------------------------
# F1. 연구 영역: 북동몬순기의 상대습도와 바람, 관측소, 순별 강수
# ----------------------------------------------------------------------------
def fig_area():
    yrs = range(BASE[0], BASE[1] + 1)
    rh, u, v = (ond(k, yrs).mean(0) for k in ("rhum", "uwnd", "vwnd"))
    lat, lon = FM.lat.values, FM.lon.values
    fig = figure(384)
    ax = fig.add_axes([0.072, 0.19, 0.6, 0.75], projection=pc)
    map_frame(ax, [68, 96, 2, 24.5], 10, 10)
    cmap = LinearSegmentedColormap.from_list("rh", ["#ffffff", "#e3eefb", "#b9d3f2", "#7fb0e6", "#3d83cf", "#1a56a3"])
    lev = np.arange(50, 91, 5)
    im = ax.contourf(lon, lat, rh, levels=lev, cmap=cmap, norm=BoundaryNorm(lev, cmap.N, extend="both"), extend="both",
                     transform=pc)
    q = ax.quiver(lon, lat, u, v, transform=pc, scale=70, width=0.006, color=INK, zorder=6)
    ax.quiverkey(q, 0.86, 1.055, 5, "5 m/s", labelpos="W", fontproperties={"size": 12 * PX, "family": "Pretendard"})
    draw_box(ax, BOX, edgecolor=INK, linewidth=1.5)
    draw_box(ax, TROUGH, edgecolor=TN_TEXT, linewidth=1.3, linestyle=(0, (3, 2)))
    for name, (la, lo) in lib.STATIONS.items():
        core = name in ("Chennai", "Cuddalore")
        ax.plot(lo, la, "o", ms=5 if core else 3.5, mfc="white" if core else INK2, mec=INK, mew=1.0, transform=pc, zorder=9)
    for la in (10.0, 12.5):
        ax.plot(80.0, la, "x", ms=5, mec="#b3261e", mew=1.4, transform=pc, zorder=9)
    box = dict(fc="white", ec="none", alpha=0.85, pad=1.0)
    tr = pc._as_mpl_transform(ax)
    ax.annotate("첸나이", xy=(80.18, 12.99), xytext=(84.2, 15.2), xycoords=tr, textcoords=tr, fontsize=12.5 * PX, bbox=box,
                arrowprops=dict(arrowstyle="-", lw=0.7), zorder=10)
    ax.annotate("쿠달로르", xy=(79.77, 11.77), xytext=(84.2, 12.4), xycoords=tr, textcoords=tr, fontsize=12.5 * PX, bbox=box,
                arrowprops=dict(arrowstyle="-", lw=0.7), zorder=10)
    ax.text(69.0, 16.2, "분석 영역", transform=pc, fontsize=12.5 * PX, fontweight="bold", bbox=box, zorder=10)
    ax.plot([75.6, 78.0], [15.9, 14.0], color=INK, lw=0.7, transform=pc, zorder=10)
    ax.text(85.6, 3.2, "트로프 지수", transform=pc, fontsize=12.5 * PX, color=TN_TEXT, fontweight="bold", bbox=box, zorder=10)
    cax = fig.add_axes([0.072, 0.105, 0.6, 0.028])
    cb = fig.colorbar(im, cax=cax, orientation="horizontal", ticks=lev[::2])
    cb.ax.tick_params(labelsize=12 * PX, length=2)
    cb.set_label("상대습도 (%)와 지표 바람, 10–12월 평균", fontsize=13 * PX, labelpad=2)

    dk = period(D.dek, BASE).groupby("dekad").rain_cpc.mean()
    ax = fig.add_axes([0.775, 0.19, 0.215, 0.69])
    ax.bar(X9, dk.values, 0.72, color="#7fb0e6", zorder=2)
    dekad_axis(ax, labels=False)
    month_labels(ax, -0.03)
    ax.set_ylim(0, 11)
    ax.set_yticks([0, 5, 10])
    ax.yaxis.grid(True, zorder=0)
    ax.set_axisbelow(True)
    ax.set_title("순별 강수 (mm/일)", fontsize=13.5 * PX, loc="left", pad=5)
    save(fig, "p1_area")


# ----------------------------------------------------------------------------
# F2. 사례 비교: 2015년(엘니뇨) 대 2020년(라니냐)의 순평균 기온·상대습도·강수
# ----------------------------------------------------------------------------
def fig_case():
    dk = D.dek
    base = period(dk, BASE)
    fig = figure(462)
    panels = [("t_stn", "기온 (°C)", (24.4, 29.6), [25, 26, 27, 28, 29]),
              ("rh_stn", "상대습도 (%)", (66, 95), [70, 80, 90]),
              ("rain_cpc", "강수 (mm/일)", (0, 37), [0, 10, 20, 30])]
    h, gap, bottom = 0.258, 0.036, 0.094
    for i, (var, label, ylim, yt) in enumerate(panels):
        ax = fig.add_axes([0.105, bottom + (2 - i) * (h + gap), 0.765, h])
        w = base.pivot(index="year", columns="dekad", values=var)
        ax.axvspan(3.5, 5.5, color="#fdf1ea", lw=0, zorder=0)
        ax.fill_between(X9, w.quantile(0.1), w.quantile(0.9), color=BAND, lw=0, zorder=1)
        ax.plot(X9, w.mean(), color=INK2, lw=1.2, ls=(0, (4, 1.6)), zorder=2)
        for y, color in ((2020, LA), (2015, EL)):
            s = dk[dk.year == y].set_index("dekad")[var]
            ax.plot(X9, s.values, "-o", color=color, lw=2.4, ms=5.5, mec="white", mew=0.8, zorder=4)
            if i == 0:
                ax.text(9.72, s.iloc[-1] + (0.22 if y == 2015 else -0.22), f"{y}\n{'엘니뇨' if y == 2015 else '라니냐'}", color=color,
                        fontsize=13.5 * PX, fontweight="bold", va="center", linespacing=1.05)
        dekad_axis(ax, labels=i == 2)
        ax.set_ylim(*ylim)
        ax.set_yticks(yt)
        ax.set_ylabel(label, labelpad=3)
        ax.yaxis.grid(True, zorder=0)
        ax.set_axisbelow(True)
        if i == 2:
            month_labels(ax, -0.22)
            ax.text(4.5, 35.3, "2015년 11월\n첸나이 대홍수", ha="center", va="top", fontsize=12.5 * PX, color="#a8430f",
                    linespacing=1.1)
    h_ = [Rectangle((0, 0), 1, 1, fc=BAND, ec="none", label="1991–2020년의 10–90%"),
          Line2D([], [], color=INK2, lw=1.2, ls=(0, (4, 1.6)), label="평균")]
    fig.legend(handles=h_, loc="upper left", bbox_to_anchor=(0.1, 1.003), ncol=2, columnspacing=1.2, handletextpad=0.5,
               fontsize=12.5 * PX)
    save(fig, "p1_case")


# ----------------------------------------------------------------------------
# F3. 상대습도·바람 차이 지도: 두 해의 차이와 여러 해의 합성
# ----------------------------------------------------------------------------
def fig_maps():
    el, la = lib.phase_years(D.yr, BASE)
    lat, lon = FM.lat.values, FM.lon.values
    ext = [58, 104, -6, 31]
    lev = np.array([-12, -8, -4, -2, -1, 1, 2, 4, 8, 12])
    cmap = plt.get_cmap("BrBG")
    norm = BoundaryNorm(lev, cmap.N, extend="both")
    fig = figure(292)
    specs = [("2015년 − 2020년", [2015], [2020], False), ("엘니뇨 해 − 라니냐 해", el, la, True)]
    for i, (title, a, b, test) in enumerate(specs):
        ax = fig.add_axes([0.072 + i * 0.47, 0.27, 0.445, 0.62], projection=pc)
        map_frame(ax, ext, 20, 10, left=i == 0)
        d = {k: ond(k, a).mean(0) - ond(k, b).mean(0) for k in ("rhum", "uwnd", "vwnd")}
        im = ax.contourf(lon, lat, d["rhum"], levels=lev, cmap=cmap, norm=norm, extend="both", transform=pc)
        u, v = d["uwnd"].copy(), d["vwnd"].copy()
        if test:
            p = {k: stats.ttest_ind(ond(k, a), ond(k, b), axis=0, equal_var=False).pvalue for k in ("rhum", "uwnd", "vwnd")}
            sig = p["rhum"] < 0.05
            X, Y = np.meshgrid(lon, lat)
            ax.scatter(X[sig], Y[sig], s=2.2, c=INK, marker="o", linewidths=0, transform=pc, zorder=5)
            keep = (p["uwnd"] < 0.05) | (p["vwnd"] < 0.05)
            u[~keep] = np.nan
            v[~keep] = np.nan
        q = ax.quiver(lon, lat, u, v, transform=pc, scale=38 if i == 0 else 19, width=0.0055, color=INK, zorder=6)
        ax.quiverkey(q, 0.9, 1.05, 2 if i == 0 else 1, f"{2 if i == 0 else 1} m/s", labelpos="W",
                     fontproperties={"size": 12 * PX, "family": "Pretendard"})
        draw_box(ax, BOX, edgecolor=INK, linewidth=1.3)
        ax.set_title(title, fontsize=13.5 * PX, loc="left", pad=5, fontweight="bold")
    cax = fig.add_axes([0.2, 0.14, 0.6, 0.037])
    cb = fig.colorbar(im, cax=cax, orientation="horizontal", ticks=[-12, -4, -1, 1, 4, 12])
    cb.ax.tick_params(labelsize=12 * PX, length=2)
    cb.set_label("상대습도 차이 (%p)와 지표 바람 차이, 10–12월 평균", fontsize=13 * PX, labelpad=2)
    save(fig, "p1_maps")
    b = lib.BOX
    sel = dict(lat=slice(*b["lat"]), lon=slice(*b["lon"]))
    print(f"   box RH diff (R1): 2015-2020 {float((FM.rhum.sel(year=2015) - FM.rhum.sel(year=2020)).mean('month').sel(**sel).mean()):+.2f}, "
          f"El-La {float((FM.rhum.sel(year=list(el)).mean(('year', 'month')) - FM.rhum.sel(year=list(la)).mean(('year', 'month'))).sel(**sel).mean()):+.2f}")


# ----------------------------------------------------------------------------
# F4. 엘니뇨 해 − 라니냐 해: 순별 차이와 95% 신뢰구간
# ----------------------------------------------------------------------------
def fig_composite():
    panels = [("t_stn_ad", "기온 (°C)", (-1.3, 1.3), [-1, 0, 1]),
              ("rh_stn_a", "상대습도 (%p)", (-9.5, 9.5), [-8, -4, 0, 4, 8]),
              ("rain_cpc_a", "강수 (mm/일)", (-15, 15), [-10, 0, 10])]
    fig = figure(422)
    h, gap, bottom = 0.252, 0.038, 0.097
    for i, (var, label, ylim, yt) in enumerate(panels):
        ax = fig.add_axes([0.125, bottom + (2 - i) * (h + gap), 0.855, h])
        c = lib.dekad_diff(D.dek, D.yr, var, BASE)
        sig = (c["lo"] > 0) | (c["hi"] < 0)
        ax.axhline(0, color=INK2, lw=0.9, zorder=2)
        ax.bar(X9, c["diff"], 0.66, color=[INK2 if s else "#cfcec8" for s in sig], zorder=3)
        ax.vlines(X9, c["lo"], c["hi"], color=INK, lw=1.1, zorder=4)
        dekad_axis(ax, labels=i == 2)
        ax.set_ylim(*ylim)
        ax.set_yticks(yt)
        ax.set_ylabel(label, labelpad=2)
        ax.yaxis.grid(True, zorder=0)
        ax.set_axisbelow(True)
        if i == 0:
            ax.text(0.55, ylim[1] * 0.93, "↑ 엘니뇨 해가 높음", fontsize=12.5 * PX, color=EL, va="top", fontweight="bold")
            ax.text(0.55, ylim[0] * 0.93, "↓ 라니냐 해가 높음", fontsize=12.5 * PX, color=LA, va="bottom", fontweight="bold")
        if i == 2:
            month_labels(ax, -0.23)
    h_ = [Rectangle((0, 0), 1, 1, fc=INK2, ec="none", label="신뢰구간이 0을 벗어남"),
          Rectangle((0, 0), 1, 1, fc="#cfcec8", ec="none", label="0을 포함"),
          Line2D([], [], color=INK, lw=1.1, label="95% 신뢰구간")]
    fig.legend(handles=h_, loc="upper left", bbox_to_anchor=(0.115, 1.004), ncol=3, columnspacing=1.0, handletextpad=0.4,
               fontsize=12.5 * PX, handlelength=1.0)
    save(fig, "p1_composite")


# ----------------------------------------------------------------------------
# F5. SOI–상대습도: 발표의 산점도를 전체 연도로, 달마다 따로
# ----------------------------------------------------------------------------
def fig_soi():
    m = period(D.mon, BASE)
    res = {k: lib.month_corr(D.mon, k, "soi", BASE) for k in ("rh_stn_a", "rh_era5_a", "rh_r1_a")}
    fig = figure(306)
    ax = fig.add_axes([0.105, 0.17, 0.455, 0.7])
    xg = np.linspace(-3.2, 3.2, 20)
    od = m[m.month != 11]
    nv = m[m.month == 11]
    ax.axhline(0, color=AXIS, lw=0.7, zorder=1)
    ax.axvline(0, color=AXIS, lw=0.7, zorder=1)
    ax.scatter(od.soi, od.rh_stn_a, s=20, facecolor="none", edgecolor=INK2, lw=1.0, zorder=3)
    ax.scatter(nv.soi, nv.rh_stn_a, s=24, color=TN, edgecolor="white", lw=0.5, zorder=4)
    ax.plot(xg, np.polyval(np.polyfit(od.soi, od.rh_stn_a, 1), xg), color=INK2, lw=1.5, ls=(0, (4, 1.6)), zorder=2)
    ax.plot(xg, np.polyval(np.polyfit(nv.soi, nv.rh_stn_a, 1), xg), color=TN, lw=2.2, zorder=2)
    ax.set_xlim(-3.3, 3.3)
    ax.set_ylim(-13, 13)
    ax.set_xlabel("SOI (월별)", labelpad=2)
    ax.set_ylabel("상대습도 편차 (%p)", labelpad=1)
    ax.text(-3.15, -12.3, "엘니뇨 ←", fontsize=12 * PX, color=EL, va="bottom", fontweight="bold")
    ax.text(3.15, -12.3, "→ 라니냐", fontsize=12 * PX, color=LA, va="bottom", ha="right", fontweight="bold")
    h = [Line2D([], [], marker="o", ls="-", color=TN, mec="white", ms=6, lw=2.2, label="11월"),
         Line2D([], [], marker="o", ls=(0, (4, 1.6)), color=INK2, mfc="none", ms=5.5, lw=1.5, label="10·12월")]
    ax.legend(handles=h, loc="upper left", bbox_to_anchor=(-0.02, 1.2), ncol=2, columnspacing=1.0, handletextpad=0.4,
              handlelength=1.8)

    ax = fig.add_axes([0.715, 0.17, 0.275, 0.7])
    rows = [("oct", "10월"), ("nov", "11월"), ("dec", "12월"), ("pooled", "세 달\n합침")]
    sty = {"rh_stn_a": dict(marker="o", ms=7.5, dy=-0.25, fill=True), "rh_era5_a": dict(marker="D", ms=5.5, dy=0.0, fill=False),
           "rh_r1_a": dict(marker="s", ms=5.5, dy=0.25, fill=False)}
    ax.axvline(0, color=INK2, lw=0.9, zorder=1)
    ax.axhspan(0.5, 1.5, color="#eef8f3", lw=0, zorder=0)
    for j, (key, _) in enumerate(rows):
        for var, st in sty.items():
            r = res[var][key]
            color = TN if key == "nov" else INK2
            y = j + st["dy"]
            ax.plot([r["lo"], r["hi"]], [y, y], color=color, lw=1.6 if st["fill"] else 1.0, solid_capstyle="round", zorder=2)
            ax.plot(r["r"], y, st["marker"], ms=st["ms"], mfc=color if st["fill"] else "white", mec=color, mew=1.3, zorder=3)
    ax.plot(0.44, 3 - 0.25, "x", ms=7.5, mec=EL, mew=2.0, zorder=4)
    ax.text(0.44, 3.38, "발표값\n0.44", fontsize=11.5 * PX, color="#a8430f", ha="center", va="top", linespacing=1.0)
    ax.set_yticks(range(4), [r[1] for r in rows], linespacing=1.05)
    ax.get_yticklabels()[1].set_color(TN_TEXT)
    ax.get_yticklabels()[1].set_fontweight("bold")
    ax.tick_params(axis="y", length=0, pad=4)
    ax.set_ylim(3.75, -0.55)
    ax.set_xlim(-0.8, 0.8)
    ax.set_xticks([-0.5, 0, 0.5])
    ax.set_xlabel("상관계수 r", labelpad=2)
    ax.spines["left"].set_visible(False)
    h = [Line2D([], [], marker="o", ls="", mfc=INK2, mec=INK2, ms=6.5, label="관측소"),
         Line2D([], [], marker="D", ls="", mfc="white", mec=INK2, mew=1.3, ms=5.5, label="ERA5"),
         Line2D([], [], marker="s", ls="", mfc="white", mec=INK2, mew=1.3, ms=5.5, label="R1")]
    ax.legend(handles=h, loc="upper left", bbox_to_anchor=(-0.42, 1.2), ncol=3, columnspacing=0.5, handletextpad=0.0,
              fontsize=12.5 * PX)
    save(fig, "p1_soi")
    for k, v in res.items():
        print("  ", k, {a: round(b["r"], 2) for a, b in v.items() if isinstance(b, dict)})


# ----------------------------------------------------------------------------
# F6. 트로프: 비 오는 날의 850 hPa 순환과, ENSO 에 따른 트로프 세기
# ----------------------------------------------------------------------------
def fig_trough():
    rm = cm.open_nc(lib.PROC / "rain_maps.nc").load()
    lat, lon = rm.lat.values, rm.lon.values
    fig = figure(260)
    ax = fig.add_axes([0.075, 0.275, 0.44, 0.625], projection=pc)
    map_frame(ax, [66, 98, -1, 25], 10, 10)
    lev = np.array([-0.4, -0.3, -0.2, -0.1, 0.1, 0.2, 0.3, 0.4])
    cmap = plt.get_cmap("PuOr")
    im = ax.contourf(lon, lat, rm.corr_vort.values, levels=lev, cmap=cmap, norm=BoundaryNorm(lev, cmap.N, extend="both"),
                     extend="both", transform=pc)
    q = ax.quiver(lon, lat, rm.reg_u.values, rm.reg_v.values, transform=pc, scale=16, width=0.0065, color=INK, zorder=6)
    ax.quiverkey(q, 0.86, 1.05, 1, "1 m/s", labelpos="W", fontproperties={"size": 12 * PX, "family": "Pretendard"})
    draw_box(ax, BOX, edgecolor=INK, linewidth=1.5)
    draw_box(ax, TROUGH, edgecolor=TN_TEXT, linewidth=1.3, linestyle=(0, (3, 2)))
    cax = fig.add_axes([0.075, 0.148, 0.44, 0.037])
    cb = fig.colorbar(im, cax=cax, orientation="horizontal", ticks=[-0.4, -0.2, 0.2, 0.4])
    cb.ax.tick_params(labelsize=12 * PX, length=2)
    cb.set_label("영역 일강수와 소용돌이도의 상관", fontsize=13 * PX, labelpad=2)

    ax = fig.add_axes([0.665, 0.275, 0.32, 0.625])
    s = period(D.sea, BASE)
    colors = s.enso.map({"El Niño": EL, "La Niña": LA, "Neutral": NEU})
    ax.axhline(0, color=AXIS, lw=0.7, zorder=1)
    ax.axvline(0, color=AXIS, lw=0.7, zorder=1)
    ax.scatter(s.oni_ond, s.trough_a, s=26, c=colors, edgecolor="white", lw=0.6, zorder=3)
    xg = np.linspace(-2, 2.8, 10)
    ax.plot(xg, np.polyval(np.polyfit(s.oni_ond, s.trough_a, 1), xg), color=INK, lw=1.4, zorder=2)
    for y, dx, dy, ha in ((2015, 0.0, 0.1, "center"), (2020, 0.0, 0.1, "center")):
        r = s[s.year == y].iloc[0]
        ax.text(r.oni_ond + dx, r.trough_a + dy, str(y), fontsize=12 * PX, ha=ha, va="center", color=INK)
    c = lib.corr_ci(s.oni_ond, s.trough_a)
    ax.text(0.97, 0.97, f"r = {c['r']:+.2f}".replace("-", "−"), transform=ax.transAxes, ha="right", va="top", fontsize=14 * PX,
            fontweight="bold")
    ax.set_xlim(-2.1, 2.9)
    ax.set_ylim(-0.75, 0.75)
    ax.set_yticks([-0.5, 0, 0.5])
    ax.set_xlabel("ONI (10–12월)", labelpad=2)
    ax.set_ylabel("트로프 세기 편차 (10⁻⁵ s⁻¹)", labelpad=1)
    ax.text(-2.0, -0.71, "라니냐", fontsize=12 * PX, color=LA, va="bottom", fontweight="bold")
    ax.text(2.8, -0.71, "엘니뇨", fontsize=12 * PX, color=EL, va="bottom", ha="right", fontweight="bold")
    save(fig, "p1_trough")
    print(f"   ONI-trough 1991-2020: r={c['r']:+.2f} [{c['lo']:+.2f},{c['hi']:+.2f}] n={c['n']}")


# ----------------------------------------------------------------------------
# F7. IOD: 발표의 잔차 분석을 전체 연도로
# ----------------------------------------------------------------------------
def fig_iod():
    m = period(D.mon, BASE)[["year", "soi", "dmi", "rh_stn_a"]].dropna()
    res = m.rh_stn_a - np.polyval(np.polyfit(m.soi, m.rh_stn_a, 1), m.soi)
    fig = figure(204)
    ax = fig.add_axes([0.105, 0.245, 0.42, 0.715])
    xg = np.linspace(-1.5, 2.2, 40)
    yg, lo, hi, *_ = cm.ols_band(m.dmi.values, res.values, xg)
    ax.axhline(0, color=AXIS, lw=0.7, zorder=1)
    ax.fill_between(xg, lo, hi, color=BAND, lw=0, zorder=1)
    ax.plot(xg, yg, color=INK, lw=1.5, zorder=2)
    ax.scatter(m.dmi, res, s=18, color=INK2, edgecolor="white", lw=0.5, zorder=3)
    ax.set_xlim(-1.5, 2.2)
    ax.set_ylim(-13, 13)
    ax.set_xlabel("DMI (월별, °C)", labelpad=2)
    ax.set_ylabel("SOI 회귀선의 잔차 (%p)", labelpad=1)
    r = np.corrcoef(m.dmi, res)[0, 1]
    ax.text(0.04, 0.96, f"r = {r:+.2f}", transform=ax.transAxes, va="top", fontsize=14 * PX, fontweight="bold")

    ax = fig.add_axes([0.72, 0.245, 0.265, 0.5])
    rows = [("rh_stn_a", "관측소"), ("rh_era5_a", "ERA5"), ("rh_r1_a", "R1")]
    ax.axvline(0, color=INK2, lw=0.9, zorder=1)
    for j, (var, name) in enumerate(rows):
        for per, dy, fill in ((BASE, -0.17, True), (FULL, 0.17, False)):
            x = lib.iod_resid(D.mon, var, per)["resid"]
            y = j + dy
            ax.plot([x["lo"], x["hi"]], [y, y], color=INK2, lw=1.8 if fill else 1.1, solid_capstyle="round", zorder=2)
            ax.plot(x["r"], y, "o", ms=7 if fill else 6, mfc=INK2 if fill else "white", mec=INK2, mew=1.4, zorder=3)
            print(f"   IOD resid {var} {per}: {x['r']:+.2f} [{x['lo']:+.2f},{x['hi']:+.2f}]")
    ax.set_yticks(range(3), [r[1] for r in rows])
    ax.tick_params(axis="y", length=0, pad=4)
    ax.set_ylim(2.6, -0.6)
    ax.set_xlim(-0.2, 0.6)
    ax.set_xticks([0, 0.2, 0.4])
    ax.set_xlabel("잔차와 DMI의 r", labelpad=2)
    ax.spines["left"].set_visible(False)
    h = [Line2D([], [], marker="o", ls="-", color=INK2, ms=6.5, lw=1.8, label="1991–2020"),
         Line2D([], [], marker="o", ls="-", color=INK2, mfc="white", mew=1.4, ms=6, lw=1.1, label="1979–2025")]
    ax.legend(handles=h, loc="lower left", bbox_to_anchor=(-0.42, 1.03), ncol=1, handletextpad=0.4, fontsize=12.5 * PX,
              labelspacing=0.25)
    save(fig, "p1_iod")


if __name__ == "__main__":
    fig_area()
    fig_case()
    fig_maps()
    fig_composite()
    fig_soi()
    fig_trough()
    fig_iod()
