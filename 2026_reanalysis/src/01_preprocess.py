# -*- coding: utf-8 -*-
"""
01_preprocess.py — 원자료에서 지수·영역 평균·계절 평균장을 만들어 data/processed 에 저장한다.

산출물
  indices_monthly.csv    월별 Nino3.4, DMI(서·동극 포함)
  indices_seasonal.csv   연도별 계절 지수와 ENSO/IOD 위상
  rain_indices.csv       연도별 영역 평균 강수(OND, JJAS)와 원 연구 격자의 상대습도
  clim_monthly.csv       타밀나두·전인도 월별 강수 기후값
  sst_ond.nc, gpcp_ond.nc, r1_ond.nc   합성·상관 지도용 OND 평균장
  cpc_tn_daily.csv, rh_box_daily.csv   사례 연도 재검토용 일별 시계열
"""
from __future__ import annotations

import re
import shutil
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr

import common as cm
from common import BASE, JJAS, OND, PROC, RAW, ROOT, SON

G = 9.80665
A_EARTH = 6.371e6
ORIG_2025 = ROOT.parent / "2025_original"     # 2025년 원 연구 폴더 (레포 안의 위치)


# ----------------------------------------------------------------------------
# 1. 해수면 온도 지수 (ERSSTv5)
# ----------------------------------------------------------------------------
def sliding_anomaly(s: pd.Series, half: int = 15) -> pd.Series:
    """CPC ONI 방식처럼, 각 연도를 가운데 둔 30년 기후값에 대한 편차(온난화 추세 제거)."""
    out = pd.Series(np.nan, index=s.index)
    yrs_all = s.index.year
    ymin, ymax = int(yrs_all.min()), int(yrs_all.max())
    for m in range(1, 13):
        sm = s[s.index.month == m]
        yrs, v = sm.index.year.values, sm.values
        for i, y in enumerate(yrs):
            lo, hi = y - half, y + half - 1
            if hi > ymax:
                lo, hi = ymax - 2 * half + 1, ymax
            if lo < ymin:
                lo, hi = ymin, ymin + 2 * half - 1
            out[sm.index[i]] = v[i] - np.nanmean(v[(yrs >= lo) & (yrs <= hi)])
    return out


def sst_indices() -> pd.DataFrame:
    sst = cm.open_raw("ersst.v5.sst.mnmean.nc")["sst"]
    sst = sst.where(sst > -100)
    box = lambda la, lo: cm.wmean(cm.sel_box(sst, la, lo)).to_series()  # noqa: E731
    raw = pd.DataFrame({
        "nino34_sst": box((-5, 5), (190, 240)),
        "wtio_sst": box((-10, 10), (50, 70)),
        "setio_sst": box((-10, 0), (90, 110)),
    })
    raw.index = pd.to_datetime(raw.index).to_period("M").to_timestamp()
    # 마지막 연도가 12개월을 채우지 못했으면 버린다
    last = raw.index.year.max()
    if (raw.index.year == last).sum() < 12:
        raw = raw[raw.index.year < last]
    out = pd.DataFrame(index=raw.index)
    out["nino34"] = sliding_anomaly(raw["nino34_sst"])
    out["wtio"] = sliding_anomaly(raw["wtio_sst"])
    out["setio"] = sliding_anomaly(raw["setio_sst"])
    out["dmi"] = out["wtio"] - out["setio"]
    # 고정 기준기간(1991-2020) 판: NOAA 공식 DMI 와 직접 비교용
    fixed = raw.groupby(raw.index.month).transform(
        lambda g: g - g[(g.index.year >= BASE[0]) & (g.index.year <= BASE[1])].mean())
    out["nino34_fixed"] = fixed["nino34_sst"]
    out["dmi_fixed"] = fixed["wtio_sst"] - fixed["setio_sst"]
    out.index.name = "date"
    return out


def read_oni() -> pd.Series:
    df = pd.read_csv(RAW / "oni.ascii.txt", sep=r"\s+")
    ond = df[df["SEAS"] == "OND"].set_index("YR")["ANOM"]
    ond.index.name = "year"
    return ond.rename("oni_ond")


def read_soi() -> pd.Series:
    """CPC SOI 파일의 STANDARDIZED DATA 표를 읽어 OND 평균을 만든다."""
    txt = (RAW / "soi.cpc.txt").read_text(errors="ignore")
    part = txt.split("STANDARDIZED")[-1]
    rows = {}
    for line in part.splitlines():
        m = re.match(r"^\s*(\d{4})(.*)$", line)
        if not m:
            continue
        vals = re.findall(r"-?\d+\.\d", m.group(2).replace("-999.9", " nan "))
        nums = [float(v) for v in vals]
        if len(nums) == 12:
            rows[int(m.group(1))] = nums
    soi = pd.DataFrame(rows, index=range(1, 13)).T
    s = soi[[10, 11, 12]].mean(axis=1).rename("soi_ond")
    s.index.name = "year"
    return s


def seasonal_indices(mon: pd.DataFrame) -> pd.DataFrame:
    def seas(col, months):
        s = mon[col][mon.index.month.isin(months)]
        g = s.groupby(s.index.year)
        return g.mean().where(g.count() == len(months))

    df = pd.DataFrame({
        "n34_ond": seas("nino34", OND), "n34_jjas": seas("nino34", JJAS),
        "dmi_son": seas("dmi", SON), "dmi_ond": seas("dmi", OND),
        "dmi_fixed_ond": seas("dmi_fixed", OND), "n34_fixed_ond": seas("nino34_fixed", OND),
    })
    df.index.name = "year"
    df = df.join(read_oni()).join(read_soi())
    df["enso"] = np.select([df.oni_ond >= cm.ENSO_THR, df.oni_ond <= -cm.ENSO_THR], ["El Niño", "La Niña"], "Neutral")
    df.loc[df.oni_ond.isna(), "enso"] = ""
    df["iod"] = np.select([df.dmi_son >= cm.IOD_THR, df.dmi_son <= -cm.IOD_THR], ["pIOD", "nIOD"], "neutral")
    return df.dropna(subset=["n34_ond"])


# ----------------------------------------------------------------------------
# 2. 강수 지수 (GPCC, GPCP, CPC) 와 원 연구 격자의 상대습도
# ----------------------------------------------------------------------------
def rain_indices() -> tuple[pd.DataFrame, pd.DataFrame]:
    gp = cm.open_raw("gpcc.total.0.5.v2025.nc")["precip"]   # 지연 로딩: 영역별로 필요한 부분만 읽는다
    tn =cm.ne_geometry("state", "Tamil Nadu+Puducherry")
    sp = cm.ne_geometry("state", "Tamil Nadu+Puducherry+Kerala+Andhra Pradesh")
    india = cm.ne_geometry("country", "India")
    lanka = cm.ne_geometry("country", "Sri Lanka")

    tn_m = cm.region_mean(gp, geom=tn).load()
    in_m = cm.region_mean(gp, geom=india).load()
    sl_m = cm.region_mean(gp, geom=lanka).load()
    mon = pd.DataFrame({"tamil_nadu": tn_m.to_series(), "sri_lanka": sl_m.to_series(), "all_india": in_m.to_series()})
    mon.index = pd.to_datetime(mon.index).to_period("M").to_timestamp()
    mon.index.name = "date"
    mon.round(2).to_csv(PROC / "rain_monthly.csv")

    # 인도양~서태평양 육지의 OND 강수장 (0.5도) : 상관 지도용
    sub = cm.sel_box(gp, (-12, 38), (30, 150))
    sub = sub.sel(time=sub.time.dt.month.isin(list(OND))).load()
    cm.save_nc(cm.season(sub, OND, "sum").rename("precip"), PROC / "gpcc_ond.nc")
    del sub

    out = pd.DataFrame({
        "nemr_tn": cm.season(tn_m, OND, "sum").to_series(),
        "nemr_sp": cm.season(cm.region_mean(gp, geom=sp).load(), OND, "sum").to_series(),
        "nemr_box": cm.season(cm.region_mean(gp, box=cm.ORIG_BOX).load(), OND, "sum").to_series(),
        "sri_lanka": cm.season(cm.region_mean(gp, geom=lanka).load(), OND, "sum").to_series(),
        "ismr": cm.season(in_m, JJAS, "sum").to_series(),
    })
    for name, (_, box) in cm.REGION_BOXES.items():
        out[name] =cm.season(cm.region_mean(gp, box=box).load(), OND, "sum").to_series()

    # 독립 자료로 교차 검증: GPCP(위성+우량계, 1979-), CPC 일별 우량계(1991-2020)
    gpcp = cm.open_raw("gpcp.precip.mon.mean.nc")["precip"]
    days = gpcp.time.dt.days_in_month
    gbox = cm.wmean(cm.sel_box(gpcp * days, (8, 14), (76, 81.5)))
    out["nemr_gpcp"] = cm.season(gbox.load(), OND, "sum").to_series()

    # 원 연구가 쓴 격자점(10, 12.5N; 80E)의 sigma 0.995 상대습도
    rh = cm.open_raw("rhum.sig995.mon.mean.nc")["rhum"]
    rhb = cm.sel_box(rh, cm.ORIG_BOX["lat"], cm.ORIG_BOX["lon"]).mean(("lat", "lon"))
    out["rh_box"] = cm.season(rhb.load(), OND, "mean").to_series()
    out.index.name = "year"

    clim = pd.DataFrame({
        "tamil_nadu": tn_m.sel(time=slice(f"{BASE[0]}", f"{BASE[1]}")).groupby("time.month").mean().to_series(),
        "all_india": in_m.sel(time=slice(f"{BASE[0]}", f"{BASE[1]}")).groupby("time.month").mean().to_series(),
    })
    clim.index.name = "month"
    return out.dropna(subset=["nemr_tn"]), clim


def cpc_daily() -> pd.DataFrame:
    """타밀나두 평균 일강수(CPC) -> (연도 x 10/1 이후 일수) 표."""
    ds = cm.open_nc(PROC / "cpc_daily_sindia_1991_2020.nc")["precip"].load()
    ds = ds.where(ds >= 0)
    tn = cm.ne_geometry("state", "Tamil Nadu+Puducherry")
    s = cm.region_mean(ds, geom=tn).to_series()
    s = s[s.index.month.isin(OND)]
    df = pd.DataFrame({"year": s.index.year, "doy": (s.index - pd.to_datetime(s.index.year.astype(str) + "-10-01")).days,
                       "p": s.values})
    return df.pivot(index="doy", columns="year", values="p")


def rh_daily() -> pd.DataFrame | None:
    """
    원 연구가 쓴 일별 상대습도(NCEP/NCAR R1 rhum.sig995, 1991-2020)에서 원 격자 평균을 뽑는다.
    이 원자료(약 150 MB)는 레포에 올리지 않았으므로, 없으면 건너뛰고 레포에 있는 rh_box_daily.csv 를 쓴다.
    """
    rdir = ORIG_2025 / "2_soi_vs_humidity" / "rhum"
    if not rdir.exists():
        print("  (원 연구의 rhum 폴더가 없어 일별 상대습도는 건너뜀: 기존 rh_box_daily.csv 사용)")
        return None
    cols = {}
    for yr in range(1991, 2021):
        f = rdir / f"rhum.sig995.{yr}.nc"
        if not f.exists():
            continue
        with cm.open_nc(f) as d:
            b = cm.sel_box(d["rhum"], cm.ORIG_BOX["lat"], cm.ORIG_BOX["lon"]).mean(("lat", "lon")).to_series()
        b.index = pd.to_datetime(b.index)
        b = b.groupby(b.index.normalize()).mean()          # 하루 여러 번 기록된 파일은 일평균으로
        b = b[b.index.month.isin(OND)]
        cols[yr] = pd.Series(b.values, index=(b.index - pd.Timestamp(f"{yr}-10-01")).days)
    return pd.DataFrame(cols)


# ----------------------------------------------------------------------------
# 3. OND 평균장
# ----------------------------------------------------------------------------
def fields() -> None:
    sst = cm.load_raw("ersst.v5.sst.mnmean.nc", "sst", months=OND, lat=(-40, 50), t0="1948-01-01")
    sst = sst.where(sst > -100)
    cm.save_nc(cm.season(sst, OND).rename("sst"), PROC / "sst_ond.nc")

    gpcp = cm.load_raw("gpcp.precip.mon.mean.nc", "precip", months=OND, lat=(-40, 50))
    cm.save_nc(cm.season(gpcp, OND).rename("precip"), PROC / "gpcp_ond.nc")

    lat_rng = (-40, 50)
    q = cm.load_raw("shum.mon.mean.nc", "shum", months=OND, lat=lat_rng)
    w = cm.load_raw("omega.mon.mean.nc", "omega", months=OND, lat=lat_rng)
    u = cm.load_raw("uwnd.mon.mean.nc", "uwnd", months=OND, lat=lat_rng, levels=w.level.values)
    v = cm.load_raw("vwnd.mon.mean.nc", "vwnd", months=OND, lat=lat_rng,
                    levels=sorted(set(q.level.values) | {200.0}, reverse=True))
    ps = cm.load_raw("pres.sfc.mon.mean.nc", "pres", months=OND, lat=lat_rng)
    slp = cm.load_raw("slp.mon.mean.nc", "slp", months=OND, lat=lat_rng)
    print(f"    R1 levels: omega {w.level.values.astype(int).tolist()}, shum {q.level.values.astype(int).tolist()}; "
          f"shum units={q.attrs.get('units')}, ps units={ps.attrs.get('units')}")
    if float(ps.isel(time=0).max()) > 2000:      # Pa -> hPa
        ps = ps / 100.0
    qk = q * (1e-3 if float(q.max()) > 1 else 1.0)   # g/kg -> kg/kg

    out = xr.Dataset()
    for lev in (850, 200):
        out[f"u{lev}"] = cm.season(u.sel(level=lev, drop=True), OND)
        out[f"v{lev}"] = cm.season(v.sel(level=lev, drop=True), OND)
    out["w500"] = cm.season(w.sel(level=500, drop=True), OND)
    out["slp"] = cm.season(slp, OND)

    # 연직 적분 수증기 수송 (지표~300 hPa). 월평균의 곱이므로 월 이하 요동의 기여는 빠진다.
    levs = q.level.values.astype(float)                       # 1000 ... 300 hPa
    uq = (u.sel(level=levs) * qk).where(q.level <= ps, 0.0)
    vq = (v.sel(level=levs) * qk).where(q.level <= ps, 0.0)
    order = np.argsort(levs)                                  # 오름차순 적분 (hPa -> Pa: x100)
    qu = (uq.isel(level=order).integrate("level") * 100.0 / G)
    qv = (vq.isel(level=order).integrate("level") * 100.0 / G)
    out["qu"] = cm.season(qu, OND)
    out["qv"] = cm.season(qv, OND)
    # 수렴(+) = -div, 단위 mm/day
    lat = np.deg2rad(out.lat.values)
    lon = np.deg2rad(out.lon.values)
    cosl = np.cos(lat)[None, :, None]
    dqu = np.gradient(out["qu"].values, lon, axis=2)
    dqv = np.gradient(out["qv"].values * cosl, lat, axis=1)
    div = (dqu + dqv) / (A_EARTH * cosl)
    out["mfc"] = (("year", "lat", "lon"), -div * 86400.0)

    # 워커 순환 단면: 적도(5S-5N)와 북동몬순 위도대(5-15N)
    for tag, band in (("eq", (-5, 5)), ("nem", (5, 15))):
        out[f"w_{tag}"] = cm.season(cm.wmean(cm.sel_box(w, band, (0, 360)), dims="lat"), OND)
        out[f"u_{tag}"] = cm.season(cm.wmean(cm.sel_box(u.sel(level=w.level), band, (0, 360)), dims="lat"), OND)
    out.attrs["note"] = "NCEP/NCAR Reanalysis 1 monthly means, OND seasonal averages"
    cm.save_nc(out, PROC / "r1_ond.nc")


# ----------------------------------------------------------------------------
def main() -> None:
    if "--cpc-only" in sys.argv:            # CPC 일강수만 다시 처리 (나머지 산출물은 그대로 둔다)
        cpc = cpc_daily()
        cpc.round(3).to_csv(PROC / "cpc_tn_daily.csv")
        rain = pd.read_csv(PROC / "rain_indices.csv", index_col="year")
        rain["nemr_cpc"] = cpc.sum(min_count=90)
        rain.round(3).to_csv(PROC / "rain_indices.csv")
        print("CPC DONE")
        return
    print("[1] SST indices")
    mon = sst_indices()
    mon.round(4).to_csv(PROC / "indices_monthly.csv")
    seas = seasonal_indices(mon)
    seas.round(4).to_csv(PROC / "indices_seasonal.csv")

    # 검증: 공식 ONI, NOAA DMI 표(원 연구 폴더에 있던 파일)와 비교
    v = seas.dropna(subset=["oni_ond"])
    print(f"    my Nino3.4(OND) vs CPC ONI(OND): r = {np.corrcoef(v.n34_ond, v.oni_ond)[0, 1]:.4f} (n={len(v)})")
    f = ORIG_2025 / "3_iod" / "Data sources for indices.txt"
    if f.exists():
        rows = [ln.split() for ln in f.read_text(errors="ignore").splitlines()
                if re.match(r"^\s*\d{4}\s+\d{1,2}\s", ln)]
        noaa = pd.DataFrame(rows, columns=["y", "m", "wtio", "setio", "dmi"]).astype(float)
        noaa.index = pd.to_datetime(dict(year=noaa.y.astype(int), month=noaa.m.astype(int), day=1))
        j = mon.join(noaa["dmi"].rename("noaa"), how="inner").dropna()
        print(f"    my DMI(fixed base) vs NOAA DMI table: r = {np.corrcoef(j.dmi_fixed, j.noaa)[0, 1]:.4f}, "
              f"RMSD = {np.sqrt(((j.dmi_fixed - j.noaa) ** 2).mean()):.3f} degC (n={len(j)} months)")

    print("[2] Rainfall indices")
    rain, clim = rain_indices()
    if (PROC / "cpc_daily_sindia_1991_2020.nc").exists():
        cpc = cpc_daily()
        cpc.round(3).to_csv(PROC / "cpc_tn_daily.csv")
        rain["nemr_cpc"] = cpc.sum(min_count=90)
    rain.round(3).to_csv(PROC / "rain_indices.csv")
    clim.round(2).to_csv(PROC / "clim_monthly.csv")
    rhd = rh_daily()
    if rhd is not None:
        rhd.round(3).to_csv(PROC / "rh_box_daily.csv")
    print(f"    years {rain.index.min()}-{rain.index.max()}; TN OND mean {BASE}: "
          f"{rain.loc[BASE[0]:BASE[1], 'nemr_tn'].mean():.0f} mm")

    if "--skip-fields" not in sys.argv:
        print("[3] OND fields")
        fields()

    # 원 연구의 입력 CSV 를 재현용으로 복사 (있을 때만)
    orig = ROOT / "data" / "original"
    orig.mkdir(parents=True, exist_ok=True)
    for name in ("rhum_oct_nov_dec_avg_1991_2019.csv", "monthly_anomaly_by_year.csv"):
        src = Path.home() / "Downloads" / name
        if src.exists() and not (orig / name).exists():
            shutil.copy2(src, orig / name)
    print("DONE")


if __name__ == "__main__":
    main()
