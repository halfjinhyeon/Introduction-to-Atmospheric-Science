# -*- coding: utf-8 -*-
"""
00_download.py — 2025년 기말발표를 다시 계산하는 데 쓰는 공개 자료를 data/raw 에 내려받는다.

    python src/00_download.py            # 전부 (약 20분)
    python src/00_download.py gsod r1    # 일부만

자료 (1979–2025년, 10–12월)
  indices  NOAA CPC 의 SOI, ONI, DMI 표
  gsod     NOAA NCEI Global Summary of the Day: 첸나이~나가파티남 해안 관측소의 일별 기온·이슬점·바람
  era5     ERA5 재분석의 관측소 위치 일평균 (Open-Meteo 아카이브 API)
  r1       NCEP/NCAR 재분석 1 일평균: 기온·상대습도·바람(sigma 0.995), 해면기압, 850 hPa 바람
  cpc      CPC 전지구 우량계 분석 일강수
r1 과 cpc 는 NOAA PSL 의 OPeNDAP 서버에서 필요한 영역(5S–40N, 40–110E)만 잘라 받는다.
"""
from __future__ import annotations

import io
import json
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
import xarray as xr

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(ROOT.parent / "2026_reanalysis" / "src"))
from common import save_nc  # noqa: E402  (한글 경로에서도 저장되는 NetCDF3 쓰기)

Y0, Y1 = 1979, 2025
UA = {"User-Agent": "python-urllib"}
DODS = "https://psl.noaa.gov/thredds/dodsC/Datasets"

# 첸나이~나가파티남 해안의 관측소 (USAF 번호, 이름, 위도, 경도). ERA5 는 앞의 4곳 위치에서 받는다.
# 1979년부터 기록이 이어지는 곳은 첸나이 공항과 쿠달로르뿐이고, 2025년 9월 이후 자료는 아직 없다.
STATIONS = [
    ("43279099999", "Chennai Intl", 12.994, 80.181),
    ("43278099999", "Nungambakkam", 13.067, 80.200),
    ("43329099999", "Cuddalore", 11.767, 79.767),
    ("43347099999", "Nagappattinam", 10.767, 79.850),
    ("43346099999", "Karaikal", 10.917, 79.833),
    ("43331099999", "Puducherry", 11.967, 79.817),
]

# (저장 이름, PSL 경로, 변수, 기압면)
R1_FIELDS = [
    ("air", "ncep.reanalysis.dailyavgs/surface/air.sig995.{y}.nc", "air", None),
    ("rhum", "ncep.reanalysis.dailyavgs/surface/rhum.sig995.{y}.nc", "rhum", None),
    ("uwnd", "ncep.reanalysis.dailyavgs/surface/uwnd.sig995.{y}.nc", "uwnd", None),
    ("vwnd", "ncep.reanalysis.dailyavgs/surface/vwnd.sig995.{y}.nc", "vwnd", None),
    ("slp", "ncep.reanalysis.dailyavgs/surface/slp.{y}.nc", "slp", None),
    ("u850", "ncep.reanalysis.dailyavgs/pressure/uwnd.{y}.nc", "uwnd", 850),
    ("v850", "ncep.reanalysis.dailyavgs/pressure/vwnd.{y}.nc", "vwnd", 850),
]
R1_BOX = dict(lat=(-10, 40), lon=(40, 110))      # 발표 준비 메모의 "전지역 분석" 범위를 포함
CPC_BOX = dict(lat=(4, 22), lon=(72, 92))


def http_get(url: str, tries: int = 4, timeout: int = 120) -> bytes | None:
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            err = e
        except Exception as e:  # noqa: BLE001
            err = e
        time.sleep(3 * (k + 1))
    print(f"  [FAIL] {url}: {err}", flush=True)
    return None


# ----------------------------------------------------------------------------
def get_indices() -> None:
    cpc = "https://www.cpc.ncep.noaa.gov"
    for name, url in (
        ("soi.cpc.txt", f"{cpc}/data/indices/soi"),
        ("oni.ascii.txt", f"{cpc}/data/indices/oni.ascii.txt"),
        ("dmi.cpc.txt", f"{cpc}/products/international/ocean_monitoring/IODMI/mnth.ersstv6.clim19912020.dmi_current.txt"),
    ):
        b = http_get(url)
        if b:
            (RAW / name).write_bytes(b)
            print(f"  [ok] {name} ({len(b) / 1e3:.0f} kB)", flush=True)


def get_gsod() -> None:
    out = RAW / "gsod"
    out.mkdir(exist_ok=True)
    base = "https://www.ncei.noaa.gov/data/global-summary-of-the-day/access"

    def one(job):
        sid, yr = job
        b = http_get(f"{base}/{yr}/{sid}.csv")
        return sid, yr, b

    for sid, name, *_ in STATIONS:
        dest = out / f"{sid}.csv"
        if dest.exists():
            print(f"  [skip] {name}", flush=True)
            continue
        with ThreadPoolExecutor(8) as ex:
            res = list(ex.map(one, [(sid, y) for y in range(Y0, Y1 + 1)]))
        frames = [pd.read_csv(io.BytesIO(b), dtype=str) for _, _, b in res if b]
        if not frames:
            print(f"  [none] {name}", flush=True)
            continue
        df = pd.concat(frames, ignore_index=True)
        df.to_csv(dest, index=False)
        print(f"  [ok] {name}: {len(frames)} years, {len(df)} days", flush=True)


def get_era5() -> None:
    dest = RAW / "era5_points.csv"
    if dest.exists():
        print("  [skip] era5_points.csv", flush=True)
        return
    pts = STATIONS[:4]
    daily = ("temperature_2m_mean,relative_humidity_2m_mean,dew_point_2m_mean,precipitation_sum,"
             "wind_speed_10m_mean,wind_direction_10m_dominant,pressure_msl_mean")
    rows = []
    for yr in range(Y0, Y1 + 1):
        url = ("https://archive-api.open-meteo.com/v1/archive?"
               f"latitude={','.join(str(p[2]) for p in pts)}&longitude={','.join(str(p[3]) for p in pts)}"
               f"&start_date={yr}-10-01&end_date={yr}-12-31&daily={daily}&models=era5&timezone=GMT")
        b = http_get(url)
        if b is None:
            raise SystemExit(f"ERA5 {yr} failed")
        for p, obj in zip(pts, json.loads(b)):
            d = pd.DataFrame(obj["daily"])
            d.insert(0, "station", p[0])
            d["grid_lat"], d["grid_lon"] = obj["latitude"], obj["longitude"]
            rows.append(d)
        time.sleep(1.2)
        if yr % 10 == 0:
            print(f"  era5 {yr}", flush=True)
    pd.concat(rows, ignore_index=True).to_csv(dest, index=False)
    print(f"  [ok] era5_points.csv ({dest.stat().st_size / 1e6:.1f} MB)", flush=True)


def _open_subset(url: str, var: str, yr: int, box: dict, level=None) -> xr.DataArray:
    for k in range(5):
        try:
            ds = xr.open_dataset(url, engine="netcdf4", drop_variables=["time_bnds", "lat_bnds", "lon_bnds"])
            da = ds[var].sel(time=slice(f"{yr}-10-01", f"{yr}-12-31"))
            la = slice(box["lat"][1], box["lat"][0]) if da.lat[0] > da.lat[-1] else slice(*box["lat"])
            da = da.sel(lat=la, lon=slice(*box["lon"]))
            if level is not None:
                da = da.sel(level=level, drop=True)
            da = da.load()
            ds.close()
            if da.sizes["time"] != 92:
                raise IOError(f"{yr}: {da.sizes['time']} days")
            return da
        except Exception as e:  # noqa: BLE001
            print(f"  [retry {k + 1}] {url.split('/')[-1]}: {type(e).__name__}: {str(e)[:100]}", flush=True)
            time.sleep(5 * (k + 1))
    raise SystemExit(f"OPeNDAP failed: {url}")


def get_r1(only: set[str] | None = None) -> None:
    for name, path, var, lev in R1_FIELDS:
        if only and name not in only:
            continue
        dest = RAW / f"r1_{name}_ond.nc"
        if dest.exists():
            print(f"  [skip] {dest.name}", flush=True)
            continue
        t0 = time.time()
        parts = [_open_subset(f"{DODS}/{path.format(y=y)}", var, y, R1_BOX, lev) for y in range(Y0, Y1 + 1)]
        da = xr.concat(parts, dim="time").rename(name)
        da.attrs = {"units": parts[0].attrs.get("units", ""), "source": "NCEP/NCAR Reanalysis 1 daily averages (NOAA PSL)"}
        save_nc(da, dest)
        print(f"  [ok] {dest.name} {tuple(da.shape)} ({dest.stat().st_size / 1e6:.1f} MB, {time.time() - t0:.0f} s)", flush=True)


def get_cpc() -> None:
    dest = RAW / "cpc_ond.nc"
    if dest.exists():
        print("  [skip] cpc_ond.nc", flush=True)
        return
    t0 = time.time()
    parts = []
    for y in range(Y0, Y1 + 1):
        parts.append(_open_subset(f"{DODS}/cpc_global_precip/precip.{y}.nc", "precip", y, CPC_BOX))
        if y % 10 == 0:
            print(f"  cpc {y} ({time.time() - t0:.0f} s)", flush=True)
    da = xr.concat(parts, dim="time").rename("precip")
    da = da.where(da >= 0)
    da.attrs = {"units": "mm/day", "source": "CPC Global Unified Gauge-Based Analysis of Daily Precipitation (NOAA PSL)"}
    save_nc(da, dest)
    print(f"  [ok] cpc_ond.nc {tuple(da.shape)} ({dest.stat().st_size / 1e6:.1f} MB)", flush=True)


def main() -> None:
    args = [a for a in sys.argv[1:]]
    what = [a for a in args if a in ("indices", "gsod", "era5", "r1", "cpc")] or ["indices", "gsod", "era5", "r1", "cpc"]
    r1_only = {a for a in args if a in {f[0] for f in R1_FIELDS}} or None
    for w in what:
        print(f"[{w}]", flush=True)
        if w == "r1":
            get_r1(r1_only)
        else:
            {"indices": get_indices, "gsod": get_gsod, "era5": get_era5, "cpc": get_cpc}[w]()
    print("DONE", flush=True)


if __name__ == "__main__":
    main()
