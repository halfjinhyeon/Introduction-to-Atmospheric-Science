# -*- coding: utf-8 -*-
"""
01_preprocess.py — 내려받은 원자료에서 분석용 표와 지도용 자료를 만든다.

산출물 (data/processed)
  indices_monthly.csv   10·11·12월의 SOI, ONI, DMI 와 연도별 ENSO 위상
  stations.csv          관측소 목록과 10–12월 자료 확보율
  box_daily.csv         첸나이~나가파티남 영역의 일별 기온·상대습도·바람·강수·트로프 지수 (관측소, 재분석 2종, 우량계)
  fields_monthly.nc     지도용 월평균장 (기온, 상대습도, 바람, 해면기압, 850 hPa 소용돌이도)
  rain_maps.nc          영역 일강수와 850 hPa 소용돌이도·바람의 관계 지도 (트로프 지수 영역을 정한 근거)

편차는 모두 1991–2020년 같은 날짜의 평균(11일 이동평균으로 다듬음)에 대한 값이다.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROC = ROOT / "data" / "processed"
PROC.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(ROOT.parent / "2026_reanalysis" / "src"))
import common as cm  # noqa: E402

Y0, Y1 = 1979, 2025
BASE = (1991, 2020)
BOX = dict(lat=(10.0, 14.0), lon=(78.0, 81.0))          # 2025년 발표의 "첸나이~나가파티남" 영역
BAY = dict(lat=(7.5, 15.0), lon=(77.5, 87.5))           # 북동풍·해면기압 지수: 타밀나두 해안~벵골만 남서부
TROUGH = dict(lat=(5.0, 12.5), lon=(75.0, 85.0))        # 트로프 지수: 영역 강수와 함께 변하는 850 hPa 소용돌이도의 중심
# 1979년부터 기록이 이어지는 관측소는 첸나이 공항과 쿠달로르 두 곳뿐이다 (카라이칼 2005–, 나가파티남 2009–).
# 기간 내내 같은 관측소로 평균해야 하므로 이 둘을 영역 대표로 쓰고, 나머지는 2009년 이후의 검증에만 쓴다.
CORE = ["43279099999", "43329099999"]
SOUTH = ["43346099999", "43347099999"]
NAMES = {"43279099999": "Chennai Intl", "43278099999": "Nungambakkam", "43329099999": "Cuddalore",
         "43347099999": "Nagappattinam", "43346099999": "Karaikal", "43331099999": "Puducherry"}
A_EARTH = 6.371e6


def season_index(dates: pd.DatetimeIndex) -> pd.DataFrame:
    """날짜 -> 연도, 10월 1일부터의 일수(0..91), 월, 순(旬, 1..9)."""
    dos = (dates - pd.to_datetime(dates.year.astype(str) + "-10-01")).days
    dek = (dates.month - 10) * 3 + np.minimum((dates.day - 1) // 10, 2) + 1
    return pd.DataFrame({"year": dates.year, "dos": dos, "month": dates.month, "dekad": dek}, index=dates)


def daily_clim(wide: pd.DataFrame) -> pd.Series:
    """(dos x year) 표 -> 1991–2020년 평균을 11일 이동평균으로 다듬은 일별 기후값."""
    c = wide.loc[:, BASE[0]:BASE[1]].mean(axis=1)
    return c.rolling(11, center=True, min_periods=4).mean()


def to_wide(s: pd.Series) -> pd.DataFrame:
    idx = season_index(pd.DatetimeIndex(s.index))
    return pd.DataFrame({"v": s.values, "year": idx.year.values, "dos": idx.dos.values}).pivot(
        index="dos", columns="year", values="v").reindex(index=range(92), columns=range(Y0, Y1 + 1))


def wide_to_series(wide: pd.DataFrame) -> pd.Series:
    out = {}
    for y in wide.columns:
        d = pd.Timestamp(f"{y}-10-01") + pd.to_timedelta(wide.index.values, unit="D")
        out.update(dict(zip(d, wide[y].values)))
    return pd.Series(out).sort_index()


# ----------------------------------------------------------------------------
# 1. 지수
# ----------------------------------------------------------------------------
def indices() -> pd.DataFrame:
    # SOI: 파일 뒤쪽의 표준화 표. 값이 붙어 적힌 줄이 있어 고정 폭으로 읽는다.
    txt = (RAW / "soi.cpc.txt").read_text(errors="ignore").split("STANDARDIZED")[-1]
    soi = {}
    for line in txt.splitlines():
        if re.match(r"^\d{4}", line) and len(line) >= 76:
            vals = [float(line[4 + 6 * i:10 + 6 * i]) for i in range(12)]
            soi[int(line[:4])] = [np.nan if v < -99 else v for v in vals]
    soi = pd.DataFrame(soi, index=range(1, 13)).T

    oni = pd.read_csv(RAW / "oni.ascii.txt", sep=r"\s+")
    oni_s = oni.pivot(index="YR", columns="SEAS", values="ANOM")

    rows = [ln.split() for ln in (RAW / "dmi.cpc.txt").read_text(errors="ignore").splitlines()
            if re.match(r"^\s*\d{4}\s+\d{1,2}\s", ln)]
    dmi = pd.DataFrame(rows, columns=["y", "m", "wtio", "setio", "dmi"]).astype(float)
    dmi = dmi.pivot(index="y", columns="m", values="dmi")

    rec = []
    center = {10: "SON", 11: "OND", 12: "NDJ"}             # 그 달이 가운데인 3개월 ONI
    for y in range(Y0, Y1 + 1):
        for m in (10, 11, 12):
            rec.append(dict(year=y, month=m, soi=soi.loc[y, m], oni=oni_s.loc[y, center[m]], dmi=dmi.loc[y, m],
                            oni_ond=oni_s.loc[y, "OND"]))
    df = pd.DataFrame(rec)
    df["enso"] = np.select([df.oni_ond >= 0.5, df.oni_ond <= -0.5], ["El Niño", "La Niña"], "Neutral")
    df.round(3).to_csv(PROC / "indices_monthly.csv", index=False)
    yr = df.drop_duplicates("year").set_index("year")
    print(f"  ENSO (ONI OND, {Y0}-{Y1}): El Niño {sum(yr.enso == 'El Niño')}, La Niña {sum(yr.enso == 'La Niña')}, "
          f"Neutral {sum(yr.enso == 'Neutral')}")
    return df


# ----------------------------------------------------------------------------
# 2. 관측소 (GSOD)
# ----------------------------------------------------------------------------
def magnus(t):
    return 6.112 * np.exp(17.62 * t / (243.12 + t))


def read_gsod(sid: str) -> pd.DataFrame:
    df = pd.read_csv(RAW / "gsod" / f"{sid}.csv", dtype=str)
    out = pd.DataFrame(index=pd.to_datetime(df["DATE"]))
    num = lambda c: pd.to_numeric(df[c].str.strip(), errors="coerce").values  # noqa: E731
    t, td = num("TEMP"), num("DEWP")
    nt, nd = num("TEMP_ATTRIBUTES"), num("DEWP_ATTRIBUTES")
    t = np.where((t < 9000) & (nt >= 4), (t - 32) / 1.8, np.nan)
    td = np.where((td < 9000) & (nd >= 4), (td - 32) / 1.8, np.nan)
    t = np.where((t > 15) & (t < 42), t, np.nan)                 # 이 지역 10–12월 일평균으로 불가능한 값 제거
    td = np.where((td > 5) & (td <= t + 0.5), td, np.nan)
    out["t"] = t
    out["td"] = td
    out["rh"] = np.clip(100 * magnus(td) / magnus(t), 0, 100)
    w = num("WDSP")
    out["wspd"] = np.where(w < 900, w * 0.5144, np.nan)          # knot -> m/s
    out = out[~out.index.duplicated()]
    return out[out.index.month.isin([10, 11, 12]) & (out.index.year >= Y0) & (out.index.year <= Y1)]


def stations() -> pd.DataFrame:
    """
    관측소별로 자기 기후값(1991–2020, 자료가 있는 해)에 대한 편차를 구해 평균한다.
    *_stn   : 핵심 관측소 2곳(첸나이 공항, 쿠달로르)의 평균. 절대값은 두 관측소의 평균 기후값 + 평균 편차.
    *_south : 남쪽 끝 관측소(카라이칼, 나가파티남)의 평균 편차. 2009년 이후 검증용.
    """
    VARS = ("t", "td", "rh", "wspd")
    meta, anoms, clims = [], {}, {}
    for sid, name in NAMES.items():
        f = RAW / "gsod" / f"{sid}.csv"
        if not f.exists():
            continue
        d = read_gsod(sid)
        ok = d.t.notna() & d.rh.notna()
        per_year = ok.groupby(d.index.year).sum()
        full = per_year[per_year >= 80]
        base = d[(d.index.year >= BASE[0]) & (d.index.year <= BASE[1])]
        meta.append(dict(id=sid[:5], name=name, role="core" if sid in CORE else "check" if sid in SOUTH else "",
                         first_full_year=int(full.index.min()) if len(full) else "", last_full_year=int(full.index.max()) if len(full) else "",
                         full_seasons=len(full), t_mean_base=round(base.t.mean(), 2), rh_mean_base=round(base.rh.mean(), 1)))
        for v in VARS:
            w = to_wide(d[v])
            c = daily_clim(w)
            anoms[(sid, v)] = w.sub(c, axis=0)
            clims[(sid, v)] = c
    pd.DataFrame(meta).to_csv(PROC / "stations.csv", index=False)
    print(pd.DataFrame(meta).to_string(index=False))

    out = {}
    for v in VARS:
        stack = np.stack([anoms[(s, v)].values for s in CORE])    # (station, dos, year)
        n = np.isfinite(stack).sum(0)
        mean_a = np.where(n >= 1, np.nanmean(stack, 0), np.nan)
        clim = np.nanmean(np.stack([clims[(s, v)].values for s in CORE]), 0)
        wide_a = pd.DataFrame(mean_a, index=range(92), columns=range(Y0, Y1 + 1))
        out[f"{v}_stn_a"] = wide_to_series(wide_a)
        out[f"{v}_stn"] = wide_to_series(wide_a.add(clim, axis=0))
        if v == "t":
            out["n_stn"] = wide_to_series(pd.DataFrame(n, index=range(92), columns=range(Y0, Y1 + 1)))
        if v in ("t", "rh"):
            south = np.stack([anoms[(s, v)].values for s in SOUTH])
            out[f"{v}_south_a"] = wide_to_series(pd.DataFrame(np.nanmean(south, 0), index=range(92), columns=range(Y0, Y1 + 1)))
    return pd.DataFrame(out)


# ----------------------------------------------------------------------------
# 3. 재분석과 우량계
# ----------------------------------------------------------------------------
def r1(name: str) -> xr.DataArray:
    da = cm.open_nc(RAW / f"r1_{name}_ond.nc")[name].load()
    return da.sortby("lat")


def box_mean(da: xr.DataArray, box: dict) -> pd.Series:
    s = cm.wmean(da.sel(lat=slice(*box["lat"]), lon=slice(*box["lon"]))).to_series()
    s.index = pd.to_datetime(s.index).normalize()
    return s


def vorticity(u: xr.DataArray, v: xr.DataArray) -> xr.DataArray:
    lat = np.deg2rad(u.lat.values)
    lon = np.deg2rad(u.lon.values)
    cosl = np.cos(lat)[None, :, None]
    dvdx = np.gradient(v.values, lon, axis=2) / (A_EARTH * cosl)
    dudy = np.gradient(u.values * cosl, lat, axis=1) / (A_EARTH * cosl)
    return xr.DataArray((dvdx - dudy) * 1e5, coords=u.coords, dims=u.dims, name="vort850",
                        attrs={"units": "1e-5 s-1"})


def reanalysis() -> tuple[pd.DataFrame, dict]:
    air, rh, u, v, slp = r1("air") - 273.15, r1("rhum"), r1("uwnd"), r1("vwnd"), r1("slp") / 100.0
    u850, v850 = r1("u850"), r1("v850")
    vort = vorticity(u850, v850)
    pts = air.sel(lat=slice(*BOX["lat"]), lon=slice(*BOX["lon"]))
    print(f"  R1 box grid points: lat {pts.lat.values.tolist()}, lon {pts.lon.values.tolist()}")
    df = pd.DataFrame({
        "t_r1": box_mean(air, BOX), "rh_r1": box_mean(rh, BOX), "u_r1": box_mean(u, BOX), "v_r1": box_mean(v, BOX),
        "slp_bay": box_mean(slp, BAY), "trough": box_mean(vort, TROUGH),
        "u_bay": box_mean(u, BAY), "v_bay": box_mean(v, BAY),
    })
    df["ne_bay"] = -(df.u_bay + df.v_bay) / np.sqrt(2)           # 북동풍 성분 (북동에서 불어오면 +)
    df = df.drop(columns=["u_bay", "v_bay"])
    fields = dict(air=air, rhum=rh, uwnd=u, vwnd=v, slp=slp, vort850=vort, u850=u850, v850=v850)
    return df, fields


def era5() -> pd.DataFrame:
    d = pd.read_csv(RAW / "era5_points.csv", parse_dates=["time"])
    d["cell"] = d.grid_lat.round(2).astype(str) + "N " + d.grid_lon.round(2).astype(str) + "E"
    print("  ERA5 grid cells:", sorted(d.cell.unique()))
    d = d.drop_duplicates(["time", "cell"])                       # 같은 격자에 든 관측소는 한 번만 센다
    g = d.groupby("time").mean(numeric_only=True)
    return pd.DataFrame({"t_era5": g.temperature_2m_mean, "rh_era5": g.relative_humidity_2m_mean,
                         "td_era5": g.dew_point_2m_mean, "rain_era5": g.precipitation_sum,
                         "wspd_era5": g.wind_speed_10m_mean / 3.6})


def cpc() -> pd.DataFrame:
    p = cm.open_nc(RAW / "cpc_ond.nc")["precip"].load().sortby("lat")
    return pd.DataFrame({"rain_cpc": box_mean(p, BOX)})


# ----------------------------------------------------------------------------
def monthly_fields(fields: dict) -> None:
    """(year, month, lat, lon) 월평균장. month 는 10, 11, 12."""
    years = np.arange(Y0, Y1 + 1)
    out = xr.Dataset()
    for k, da in fields.items():
        yy, mm = da.time.dt.year.values, da.time.dt.month.values
        arr = np.stack([np.stack([da.values[(yy == y) & (mm == m)].mean(0) for m in (10, 11, 12)]) for y in years])
        out[k] = (("year", "month", "lat", "lon"), arr.astype("float32"))
    out = out.assign_coords(year=years, month=[10, 11, 12], lat=da.lat.values, lon=da.lon.values)
    cm.save_nc(out, PROC / "fields_monthly.nc")


def field_anomaly(da: xr.DataArray) -> np.ndarray:
    """일별 장에서 1991–2020년 같은 날짜 평균(11일 이동평균)을 뺀다. 반환: (연도*92, lat, lon)."""
    ny = Y1 - Y0 + 1
    arr = da.values.reshape(ny, 92, *da.shape[1:])
    clim = arr[BASE[0] - Y0:BASE[1] - Y0 + 1].mean(0)
    pad = np.concatenate([clim[:5][::-1], clim, clim[-5:][::-1]])
    smooth = np.stack([pad[i:i + 11].mean(0) for i in range(92)])
    return (arr - smooth).reshape(da.shape)


def rain_maps(fields: dict, rain_a: pd.Series) -> None:
    """
    영역 일강수 편차(1991–2020)와 850 hPa 소용돌이도·바람 편차의 관계 지도.
    corr_vort: 격자별 상관계수, reg_u·reg_v: 강수 1 표준편차당 바람 변화 (m/s).
    """
    t = pd.DatetimeIndex(fields["vort850"].time.values)
    r = rain_a.reindex(t).values
    m = (t.year >= BASE[0]) & (t.year <= BASE[1]) & np.isfinite(r)
    rz = (r[m] - r[m].mean()) / r[m].std()
    out = xr.Dataset()
    for key, name, kind in (("vort850", "corr_vort", "corr"), ("u850", "reg_u", "reg"), ("v850", "reg_v", "reg")):
        f = field_anomaly(fields[key])[m]
        f = f - f.mean(0)
        cov = (rz[:, None, None] * f).mean(0)
        out[name] = (("lat", "lon"), (cov / f.std(0) if kind == "corr" else cov).astype("float32"))
    out = out.assign_coords(lat=fields["vort850"].lat.values, lon=fields["vort850"].lon.values)
    out.attrs["n_days"] = int(m.sum())
    cm.save_nc(out, PROC / "rain_maps.nc")


def main() -> None:
    print("[1] indices")
    indices()
    print("[2] stations (GSOD)")
    stn = stations()
    print("[3] reanalysis, ERA5, CPC")
    rean, fields = reanalysis()
    df = stn.join(rean, how="outer").join(era5(), how="outer").join(cpc(), how="outer")
    df = df[(df.index.month >= 10) & (df.index.year >= Y0) & (df.index.year <= Y1)]
    for col in [c for c in df.columns if not c.endswith("_a") and not c.endswith("_stn")]:
        w = to_wide(df[col])
        df[f"{col}_a"] = wide_to_series(w.sub(daily_clim(w), axis=0)).reindex(df.index)
    idx = season_index(pd.DatetimeIndex(df.index))
    df = pd.concat([idx, df], axis=1)
    df.index.name = "date"
    df.round(3).to_csv(PROC / "box_daily.csv")
    print(f"  box_daily.csv: {df.shape}, station days with >=2 stations: {df.t_stn.notna().mean():.3f}")
    print("[4] fields")
    monthly_fields(fields)
    rain_maps(fields, df.rain_cpc_a)
    print("DONE")


if __name__ == "__main__":
    main()
