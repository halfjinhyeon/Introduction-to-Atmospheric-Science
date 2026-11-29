# -*- coding: utf-8 -*-
"""
02_analysis.py — 2025년 기말발표의 주장을 하나씩 다시 계산해 data/processed/stats.json 에 저장하고 요약을 출력한다.

발표의 순서를 따른다.
  A. 자료 비교          관측소, ERA5, NCEP/NCAR R1 이 같은 날 같은 방향으로 움직이는가
  B. 사례 비교          2015년(엘니뇨) 대 2020년(라니냐)의 기온·상대습도·강수
  C. 다년 합성          엘니뇨 해 대 라니냐 해의 순별 차이
  D. SOI–상대습도       전체 연도, 달마다의 상관과 11월의 부호 반전
  E. 순환               ENSO 와 벵골만의 기압·북동풍·트로프
  F. 두 경로            북동풍과 트로프가 해안 날씨에 주는 효과, 트로프를 고정한 ENSO 의 효과
  G. IOD                SOI 회귀 잔차와 DMI
"""
from __future__ import annotations

import json

import numpy as np

import lib
from lib import BASE, EXCLUDED_2025, corr_ci, period

FULL = (lib.Y0, lib.Y1)
OUT = {}


def rnd(o, n=3):
    if isinstance(o, dict):
        return {k: rnd(v, n) for k, v in o.items()}
    if isinstance(o, (list, tuple, np.ndarray)):
        return [rnd(v, n) for v in o]
    if isinstance(o, (float, np.floating)):
        return round(float(o), n)
    if isinstance(o, np.integer):
        return int(o)
    return o


def main() -> None:
    D = lib.load()
    d, yr, sea, mon, dek = D.d, D.yr, D.sea, D.mon, D.dek
    base_d = d[(d.year >= BASE[0]) & (d.year <= BASE[1])]

    # ---------------- A. 자료 비교 ----------------
    A = {}
    for v in ("t", "rh"):
        c = base_d[[f"{v}_stn_a", f"{v}_era5_a", f"{v}_r1_a"]].corr()
        A[v] = dict(stn_era5=c.iloc[0, 1], stn_r1=c.iloc[0, 2], era5_r1=c.iloc[1, 2])
        s = d[d.year >= 2009][[f"{v}_stn_a", f"{v}_south_a"]].dropna()
        A[v]["core_south_2009"] = np.corrcoef(s.iloc[:, 0], s.iloc[:, 1])[0, 1]
    A["mean_1991_2020"] = base_d[["t_stn", "t_era5", "t_r1", "rh_stn", "rh_era5", "rh_r1", "rain_cpc"]].mean().to_dict()
    OUT["A_sources"] = A

    # ---------------- B. 사례 비교 ----------------
    s = sea.set_index("year")
    sb = s.loc[BASE[0]:BASE[1]]
    B = {}
    for c in ("t_stn", "t_era5", "t_r1", "rh_stn", "rh_era5", "rh_r1", "rain_cpc", "trough", "slp_bay", "ne_bay"):
        rank = sb[c].rank(ascending=False)
        B[c] = dict(y2015=s.loc[2015, c], y2020=s.loc[2020, c], diff=s.loc[2015, c] - s.loc[2020, c], sd=sb[c].std(),
                    clim=sb[c].mean(), rank2015=int(rank[2015]), rank2020=int(rank[2020]))
    dk = dek.set_index(["year", "dekad"])
    B["dekad_diff"] = {c: (dk.loc[2015, c] - dk.loc[2020, c]).tolist() for c in ("t_stn", "rh_stn", "rain_cpc")}
    mo = mon.set_index(["year", "month"])
    B["nov_rain"] = dict(y2015=mo.loc[(2015, 11), "rain_cpc"], y2020=mo.loc[(2020, 11), "rain_cpc"],
                         clim=period(mon, BASE)[lambda x: x.month == 11].rain_cpc.mean())
    OUT["B_case"] = B

    # ---------------- C. 다년 합성 ----------------
    C = {}
    for per in (BASE, FULL):
        key = f"{per[0]}_{per[1]}"
        C[key] = {v: lib.dekad_diff(dek, yr, v, per) for v in ("t_stn_ad", "rh_stn_a", "rh_era5_a", "rain_cpc_a",
                                                               "ne_bay_a", "trough_a")}
        el, la = lib.phase_years(yr, per)
        C[key]["years"] = dict(el=el.tolist(), la=la.tolist())
        ss = period(sea, per).set_index("year")
        C[key]["season"] = {v: dict(el=ss.loc[ss.index.intersection(el), v].mean(), la=ss.loc[ss.index.intersection(la), v].mean(),
                                    neutral=ss.loc[~ss.index.isin(np.concatenate([el, la])), v].mean())
                            for v in ("t_stn_ad", "rh_stn_a", "rh_era5_a", "rain_cpc_a")}
    OUT["C_composite"] = C

    # ---------------- D. SOI–상대습도 ----------------
    Dd = {}
    for per in (BASE, FULL):
        key = f"{per[0]}_{per[1]}"
        Dd[key] = {f"{idx}:{v}": lib.month_corr(mon, v, idx, per) for idx in ("soi", "oni")
                   for v in ("rh_stn_a", "rh_era5_a", "rh_r1_a", "rain_cpc_a", "t_stn_ad")}
    # 발표의 계산을 새로 받은 자료로 재현: R1 격자 2개의 월평균 상대습도(편차 아님)와 SOI, 1991–2019
    m = period(mon, (1991, 2019))
    keep = ~m.year.isin(EXCLUDED_2025)
    Dd["reproduce_2025"] = dict(all=np.corrcoef(m.soi, m.rh_r1)[0, 1], n_all=len(m),
                                without_9_years=np.corrcoef(m.soi[keep], m.rh_r1[keep])[0, 1], n_kept=int(keep.sum()))
    for c in ("rh_stn", "rh_era5"):
        Dd["reproduce_2025"][c] = dict(all=np.corrcoef(m.soi, m[c])[0, 1], without_9_years=np.corrcoef(m.soi[keep], m[c][keep])[0, 1])
    OUT["D_soi"] = Dd

    # ---------------- E. 순환 ----------------
    E = {}
    for per in (BASE, FULL):
        key = f"{per[0]}_{per[1]}"
        ss = period(sea, per)
        E[key] = {v: corr_ci(ss.oni_ond, ss[v]) for v in ("trough_a", "slp_bay_a", "ne_bay_a", "rain_cpc_a", "rh_stn_a",
                                                         "rh_era5_a", "t_stn_ad", "t_stn_a")}
        E[key]["soi:trough_a"] = corr_ci(ss.soi_ond, ss.trough_a)
        E[key]["ne_trough"] = float(np.corrcoef(ss.ne_bay_a, ss.trough_a)[0, 1])
        E[key]["rh_rain"] = corr_ci(ss.rh_stn_a, ss.rain_cpc_a)
        E[key]["t_rain"] = corr_ci(ss.t_stn_ad, ss.rain_cpc_a)
    ss = period(sea, (1979, 2024))
    E["t_trend_per_decade"] = float(np.polyfit(ss.year, ss.t_stn_a, 1)[0] * 10)
    OUT["E_circulation"] = E

    # ---------------- F. 두 경로 ----------------
    F = {}
    for per in (BASE, FULL):
        key = f"{per[0]}_{per[1]}"
        F[key] = {"two_path": {y: lib.two_path(dek, y, per) for y in ("rain_cpc_a", "rh_stn_a", "rh_era5_a", "t_stn_ad")},
                  "partial_dekad": {y: lib.partial_enso(dek, y, "trough_a", per) for y in ("rain_cpc_a", "rh_stn_a", "rh_era5_a")},
                  "partial_month": {y: lib.partial_enso(mon, y, "trough_a", per, x="oni") for y in ("rain_cpc_a", "rh_stn_a", "rh_era5_a")}}
    dd = base_d[["rain_cpc_a", "rh_stn_a", "t_stn_a", "trough_a", "ne_bay_a"]].dropna()
    F["daily_corr"] = dict(rain_trough=np.corrcoef(dd.rain_cpc_a, dd.trough_a)[0, 1], rh_rain=np.corrcoef(dd.rh_stn_a, dd.rain_cpc_a)[0, 1],
                           t_rain=np.corrcoef(dd.t_stn_a, dd.rain_cpc_a)[0, 1])
    OUT["F_pathways"] = F

    # ---------------- G. IOD ----------------
    G = {}
    for per in (BASE, FULL):
        key = f"{per[0]}_{per[1]}"
        G[key] = {y: lib.iod_resid(mon, y, per) for y in ("rh_stn_a", "rh_era5_a", "rh_r1_a", "rain_cpc_a")}
    OUT["G_iod"] = G

    (lib.PROC / "stats.json").write_text(json.dumps(rnd(OUT), ensure_ascii=False, indent=1), encoding="utf-8")

    # ---------------- 요약 ----------------
    k = "1991_2020"
    f2 = lambda x: f"{x['r']:+.2f} [{x['lo']:+.2f}, {x['hi']:+.2f}]"  # noqa: E731
    print("A. 일별 편차의 상관 (1991–2020): 기온  관측소–ERA5 %.2f, 관측소–R1 %.2f | 상대습도 %.2f, %.2f"
          % (A["t"]["stn_era5"], A["t"]["stn_r1"], A["rh"]["stn_era5"], A["rh"]["stn_r1"]))
    print("B. 2015 − 2020 (10–12월 평균)")
    for c, u in (("t_stn", "°C"), ("t_era5", "°C"), ("t_r1", "°C"), ("rh_stn", "%p"), ("rh_era5", "%p"), ("rh_r1", "%p"), ("rain_cpc", "mm/일")):
        b = B[c]
        print(f"   {c:8s} {b['y2015']:7.2f} − {b['y2020']:7.2f} = {b['diff']:+.2f} {u} (연간 표준편차 {b['sd']:.2f}; 순위 {b['rank2015']}, {b['rank2020']}/30)")
    print("C. 엘니뇨 해 − 라니냐 해, 순별 (1991–2020; 엘 %d, 라 %d)" % (C[k]["rain_cpc_a"]["n_el"], C[k]["rain_cpc_a"]["n_la"]))
    for v in ("t_stn_ad", "rh_stn_a", "rain_cpc_a"):
        x = C[k][v]
        print(f"   {v:11s}", " ".join(f"{a:+.1f}{'*' if lo > 0 or hi < 0 else ' '}" for a, lo, hi in zip(x["diff"], x["lo"], x["hi"])))
    print("D. SOI–상대습도 (월별 편차, 1991–2020)")
    for v in ("rh_stn_a", "rh_era5_a", "rh_r1_a"):
        x = Dd[k][f"soi:{v}"]
        print(f"   {v:10s} 10월 {f2(x['oct'])} | 11월 {f2(x['nov'])} | 12월 {f2(x['dec'])} | 합 {f2(x['pooled'])} | 11월−(10,12월) {f2(x['contrast'])}")
    r = Dd["reproduce_2025"]
    print(f"   발표 재현 (R1 원값, 1991–2019): 전체 r = {r['all']:+.3f} (n={r['n_all']}), 9개 연도 제외 r = {r['without_9_years']:+.3f} (n={r['n_kept']})")
    print("E. ONI 와의 계절 상관 (1991–2020 | 1979–2025)")
    for v in ("trough_a", "slp_bay_a", "ne_bay_a", "rain_cpc_a", "rh_stn_a", "rh_era5_a", "t_stn_ad"):
        print(f"   {v:11s} {f2(E[k][v])} p={E[k][v]['p']:.3f} | {f2(E['1979_2025'][v])} p={E['1979_2025'][v]['p']:.3f}")
    print(f"   관측소 기온 추세 {E['t_trend_per_decade']:+.2f} °C/10년")
    print("F. 순 단위 회귀 y ~ 북동풍 + 트로프 (1991–2020)")
    for y, x in F[k]["two_path"].items():
        print(f"   {y:11s} 북동풍 {x['b_ne']:+.2f} {x['b_ne_ci']}, 트로프 {x['b_trough']:+.2f} {x['b_trough_ci']}, R²={x['r2']:.2f} (단순상관 {x['r_ne']:+.2f}, {x['r_trough']:+.2f})")
    for y, x in F[k]["partial_month"].items():
        print(f"   r(ONI, {y}) 월 = {x['r']:+.2f} {x['r_ci']} → 트로프 고정 {x['partial']:+.2f} {x['partial_ci']}")
    print("G. IOD: SOI 회귀 잔차와 DMI (월별 편차)")
    for per in (k, "1979_2025"):
        for y, x in G[per].items():
            print(f"   {per} {y:10s} 잔차 {f2(x['resid'])} | DMI|SOI {f2(x['dmi_given_soi'])} | SOI|DMI {f2(x['soi_given_dmi'])}")


if __name__ == "__main__":
    main()
