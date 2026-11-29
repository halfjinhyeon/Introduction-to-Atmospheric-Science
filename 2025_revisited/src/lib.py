# -*- coding: utf-8 -*-
"""
lib.py — 분석(02_analysis.py)과 포스터 그림(poster/make_figures_presentation.py)이 함께 쓰는 자료 읽기와 통계 함수.

시간 단위
  일(day)   box_daily.csv 그대로
  순(dekad) 달을 1–10일, 11–20일, 21일–말일로 나눈 9개 구간 (10월 상순 = 1 … 12월 하순 = 9)
  월, 계절(10–12월 평균)
편차는 1991–2020년 같은 날짜 평균에 대한 값이고, 신뢰구간은 연도를 통째로 다시 뽑는 부트스트랩으로 구한다
(같은 해의 순·월은 서로 독립이 아니므로 연도 단위로 뽑아야 한다).
"""
from __future__ import annotations

import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PROC = ROOT / "data" / "processed"
sys.path.insert(0, str(ROOT.parent / "2026_reanalysis" / "src"))
import common as cm  # noqa: E402

Y0, Y1 = 1979, 2025
BASE = (1991, 2020)
BOX = dict(lat=(10.0, 14.0), lon=(78.0, 81.0))
BAY = dict(lat=(7.5, 15.0), lon=(77.5, 87.5))
TROUGH = dict(lat=(5.0, 12.5), lon=(75.0, 85.0))
EXCLUDED_2025 = [1997, 1998, 2000, 2003, 2007, 2008, 2011, 2012, 2016]   # 2025년 발표의 최종 산점도에서 빠진 연도
DEKAD_LABEL = ["10월\n상순", "10월\n중순", "10월\n하순", "11월\n상순", "11월\n중순", "11월\n하순",
               "12월\n상순", "12월\n중순", "12월\n하순"]
STATIONS = {"Chennai": (12.994, 80.181), "Cuddalore": (11.767, 79.767), "Karaikal": (10.917, 79.833),
            "Nagappattinam": (10.767, 79.850)}


def zscore(a):
    a = np.asarray(a, float)
    return (a - np.nanmean(a)) / np.nanstd(a)


def pcorr(x, y, c) -> float:
    """c 의 선형 효과를 뺀 x–y 편상관."""
    rxy, rxc, ryc = np.corrcoef(x, y)[0, 1], np.corrcoef(x, c)[0, 1], np.corrcoef(y, c)[0, 1]
    return float((rxy - rxc * ryc) / np.sqrt((1 - rxc ** 2) * (1 - ryc ** 2)))


def mreg(y, X) -> np.ndarray:
    """표준화 다중회귀. 반환: [계수..., R2]."""
    y = zscore(y)
    X = np.column_stack([zscore(c) for c in np.asarray(X, float).T])
    A = np.column_stack([np.ones(len(y)), X])
    coef, *_ = np.linalg.lstsq(A, y, rcond=None)
    res = y - A @ coef
    return np.append(coef[1:], 1 - res.var() / y.var())


def detrend_by(df: pd.DataFrame, col: str, group: str | None) -> pd.Series:
    """연도에 대한 선형 추세를 (group 별로) 제거한다."""
    def one(g):
        ok = g[col].notna()
        if ok.sum() < 5:
            return g[col]
        b, a = np.polyfit(g.loc[ok, "year"], g.loc[ok, col], 1)
        return g[col] - (a + b * g["year"]) + g.loc[ok, col].mean()
    if group is None:
        return one(df)
    return df.groupby(group, group_keys=False)[[col, "year"]].apply(one)


def load() -> SimpleNamespace:
    d = pd.read_csv(PROC / "box_daily.csv", parse_dates=["date"], index_col="date")
    ix = pd.read_csv(PROC / "indices_monthly.csv")
    yr = ix.drop_duplicates("year").set_index("year")[["oni_ond", "enso"]].copy()
    yr["soi_ond"] = ix.groupby("year").soi.mean()
    yr["dmi_ond"] = ix.groupby("year").dmi.mean()
    num = [c for c in d.columns if c not in ("year", "dos", "month", "dekad")]

    sea = d.groupby("year")[num].mean().join(yr).reset_index()
    mon = d.groupby(["year", "month"])[num].mean().reset_index().merge(ix, on=["year", "month"])
    dek = d.groupby(["year", "dekad"])[num].mean().reset_index().merge(yr.reset_index(), on="year")
    # 기온은 온난화 추세(약 +0.2 도/10년)를 뺀 값도 만든다
    for name, df, grp in (("sea", sea, None), ("mon", mon, "month"), ("dek", dek, "dekad")):
        for c in ("t_stn_a", "t_era5_a", "t_r1_a"):
            df[c + "d"] = detrend_by(df, c, grp)
    return SimpleNamespace(d=d, ix=ix, yr=yr, sea=sea, mon=mon, dek=dek)


def period(df: pd.DataFrame, per) -> pd.DataFrame:
    return df[(df.year >= per[0]) & (df.year <= per[1])]


def phase_years(yr: pd.DataFrame, per) -> tuple[np.ndarray, np.ndarray]:
    y = yr.loc[per[0]:per[1]]
    return y.index[y.enso == "El Niño"].values, y.index[y.enso == "La Niña"].values


def block_boot(df: pd.DataFrame, func, B: int = 4000, seed: int = 0):
    """연도를 통째로 재추출하는 부트스트랩. func(df) -> 1차원 배열. 반환: 관측값, 2.5%, 97.5%, 표본 전체."""
    rng = np.random.default_rng(seed)
    groups = {k: v for k, v in df.groupby("year")}
    years = np.array(list(groups))
    obs = np.atleast_1d(func(df))
    bs = np.array([np.atleast_1d(func(pd.concat([groups[k] for k in rng.choice(years, len(years))])))
                   for _ in range(B)])
    lo, hi = np.nanpercentile(bs, [2.5, 97.5], axis=0)
    return obs, lo, hi, bs


def corr_ci(x, y, B: int = 10000) -> dict:
    """상관계수, 유효 표본수 보정 p, 부트스트랩 95% 신뢰구간."""
    t = cm.corr_test(x, y)
    lo, hi = cm.boot_ci(x, y, B=B)
    return dict(r=t["r"], lo=float(lo), hi=float(hi), p=t["p"], n=t["n"])


def month_corr(mon: pd.DataFrame, var: str, idx: str, per, B: int = 4000) -> dict:
    """월별(10·11·12월) 상관, 세 달을 합친 상관, 11월과 10·12월 평균의 차이."""
    m = period(mon, per).dropna(subset=[var, idx])

    def stat(s):
        r = [np.corrcoef(s[s.month == mo][idx], s[s.month == mo][var])[0, 1] for mo in (10, 11, 12)]
        return np.array(r + [np.corrcoef(s[idx], s[var])[0, 1], r[1] - (r[0] + r[2]) / 2])

    obs, lo, hi, _ = block_boot(m, stat, B)
    keys = ("oct", "nov", "dec", "pooled", "contrast")
    return {k: dict(r=float(obs[i]), lo=float(lo[i]), hi=float(hi[i])) for i, k in enumerate(keys)} | {"n_years": int(m.year.nunique())}


def dekad_diff(dek: pd.DataFrame, yr: pd.DataFrame, var: str, per, B: int = 5000, seed: int = 0) -> dict:
    """순별 엘니뇨 해 평균 − 라니냐 해 평균과 부트스트랩 95% 신뢰구간."""
    el, la = phase_years(yr, per)
    w = period(dek, per).pivot(index="year", columns="dekad", values=var).dropna()
    e, l = w.loc[w.index.intersection(el)].values, w.loc[w.index.intersection(la)].values
    rng = np.random.default_rng(seed)
    bs = np.array([e[rng.integers(0, len(e), len(e))].mean(0) - l[rng.integers(0, len(l), len(l))].mean(0)
                   for _ in range(B)])
    lo, hi = np.percentile(bs, [2.5, 97.5], axis=0)
    return dict(diff=e.mean(0) - l.mean(0), lo=lo, hi=hi, el=e.mean(0), la=l.mean(0), n_el=len(e), n_la=len(l))


def two_path(dek: pd.DataFrame, y: str, per, B: int = 3000) -> dict:
    """순 단위 편차의 표준화 회귀: y ~ 북동풍 세기 + 트로프 세기."""
    j = period(dek, per)[["year", y, "ne_bay_a", "trough_a"]].dropna()
    obs, lo, hi, _ = block_boot(j, lambda s: mreg(s[y], s[["ne_bay_a", "trough_a"]].values), B)
    return dict(b_ne=float(obs[0]), b_ne_ci=[float(lo[0]), float(hi[0])], b_trough=float(obs[1]),
                b_trough_ci=[float(lo[1]), float(hi[1])], r2=float(obs[2]), n=len(j),
                r_ne=float(np.corrcoef(j[y], j.ne_bay_a)[0, 1]), r_trough=float(np.corrcoef(j[y], j.trough_a)[0, 1]),
                r_ne_trough=float(np.corrcoef(j.ne_bay_a, j.trough_a)[0, 1]))


def partial_enso(df: pd.DataFrame, y: str, ctrl: str, per, x: str = "oni_ond", B: int = 3000) -> dict:
    """r(ENSO, y) 와, ctrl(트로프 세기 등)을 고정한 편상관."""
    j = period(df, per)[["year", y, x, ctrl]].dropna()
    f = lambda s: np.array([np.corrcoef(s[x], s[y])[0, 1], pcorr(s[x].values, s[y].values, s[ctrl].values)])  # noqa: E731
    obs, lo, hi, _ = block_boot(j, f, B)
    return dict(r=float(obs[0]), r_ci=[float(lo[0]), float(hi[0])], partial=float(obs[1]),
                partial_ci=[float(lo[1]), float(hi[1])], n=len(j))


def iod_resid(mon: pd.DataFrame, y: str, per, B: int = 4000) -> dict:
    """발표의 방법(SOI 회귀선의 잔차 대 DMI)과 편상관."""
    j = period(mon, per)[["year", "soi", "dmi", y]].dropna()

    def f(s):
        res = s[y] - np.polyval(np.polyfit(s.soi, s[y], 1), s.soi)
        return np.array([np.corrcoef(s.dmi, res)[0, 1], pcorr(s.dmi.values, s[y].values, s.soi.values),
                         pcorr(s.soi.values, s[y].values, s.dmi.values), np.corrcoef(s.soi, s.dmi)[0, 1]])

    obs, lo, hi, _ = block_boot(j, f, B)
    keys = ("resid", "dmi_given_soi", "soi_given_dmi", "soi_dmi")
    return {k: dict(r=float(obs[i]), lo=float(lo[i]), hi=float(hi[i])) for i, k in enumerate(keys)} | {"n": len(j)}
