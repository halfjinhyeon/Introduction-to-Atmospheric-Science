# -*- coding: utf-8 -*-
"""
style.py — 포스터 두 장의 그림이 함께 쓰는 양식.

그림 크기는 포스터 HTML 의 CSS 픽셀 단위(1 in = 96 px)로 정하고 2배 해상도(192 dpi)로 저장한다.
따라서 그림 속 글자 크기(pt)는 포스터 위에서 px x 0.75 와 같다.
"""
from __future__ import annotations

from pathlib import Path

import cartopy.crs as ccrs
import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).resolve().parent
OUT = HERE / "assets"
OUT.mkdir(exist_ok=True)
pc = ccrs.PlateCarree()

COLW = 556                      # 포스터 한 칸의 폭 (CSS px)
DPI = 192                       # 2배 해상도
PX = 0.75                       # 1 css px = 0.75 pt

# 범주 색은 색각 이상 구분 검증(validate_palette.js)을 통과한 조합
NAVY = "#003378"
EL, LA, TN, NEU, INK, INK2, MUTED, GRID, AXIS = (
    "#eb6834", "#2a78d6", "#1baf7a", "#898781", "#0b0b0b", "#52514e", "#898781", "#e6e5df", "#c3c2b7")
TN_TEXT = "#0f6b4a"             # 흰 바탕에서 읽히는 진한 청록 (글자용)
BAND = "#e4e3dd"                # 기후값 범위 띠
SHADE = "#f2f1ec"               # 유의하지 않은 범위 등 옅은 바탕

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


def map_frame(ax, extent, dx, dy, labels=True, left=None, bottom=None):
    from cartopy.mpl.ticker import LatitudeFormatter, LongitudeFormatter

    ax.set_extent(extent, crs=pc)
    ax.coastlines("50m", linewidth=0.7, color=INK2, zorder=5)
    ax.set_xticks(np.arange(np.ceil(extent[0] / dx) * dx, extent[1] + 1e-6, dx), crs=pc)
    ax.set_yticks(np.arange(np.ceil(extent[2] / dy) * dy, extent[3] + 1e-6, dy), crs=pc)
    ax.xaxis.set_major_formatter(LongitudeFormatter(degree_symbol="°"))
    ax.yaxis.set_major_formatter(LatitudeFormatter(degree_symbol="°"))
    ax.tick_params(labelbottom=labels if bottom is None else bottom, labelleft=labels if left is None else left,
                   length=2.5, labelsize=12.5 * PX)
    for s in ax.spines.values():
        s.set_visible(True)
        s.set_linewidth(0.8)
