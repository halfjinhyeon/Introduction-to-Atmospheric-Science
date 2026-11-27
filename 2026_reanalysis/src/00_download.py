# -*- coding: utf-8 -*-
"""
00_download.py — 분석에 쓰는 공개 자료를 data/raw 에 내려받는다.

모든 자료는 NOAA(PSL, CPC)가 공개 배포하는 것이며, 이미 받은 파일은 건너뛴다.
실행:  python src/00_download.py
"""
from __future__ import annotations

import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)

PSL = "https://downloads.psl.noaa.gov/Datasets"
CPC = "https://www.cpc.ncep.noaa.gov/data/indices"

# (저장 이름, URL, 설명)
FILES = [
    ("oni.ascii.txt", f"{CPC}/oni.ascii.txt", "CPC Oceanic Nino Index (ERSSTv5)"),
    ("soi.cpc.txt", f"{CPC}/soi", "CPC Southern Oscillation Index"),
    ("gpcp.precip.mon.mean.nc", f"{PSL}/gpcp/precip.mon.mean.nc", "GPCP v2.3 monthly precipitation, 2.5 deg"),
    ("gpcc.ltm.0.25.v2020.nc", f"{PSL}/gpcc/full_v2020/precip.mon.ltm.0.25x0.25.v2020.nc",
     "GPCC Full Data v2020 long-term mean, 0.25 deg"),
    ("slp.mon.mean.nc", f"{PSL}/ncep.reanalysis.derived/surface/slp.mon.mean.nc", "NCEP/NCAR R1 sea-level pressure"),
    ("rhum.sig995.mon.mean.nc", f"{PSL}/ncep.reanalysis.derived/surface/rhum.sig995.mon.mean.nc",
     "NCEP/NCAR R1 relative humidity, sigma 0.995"),
    ("pres.sfc.mon.mean.nc", f"{PSL}/ncep.reanalysis.derived/surface/pres.sfc.mon.mean.nc",
     "NCEP/NCAR R1 surface pressure"),
    ("ersst.v5.sst.mnmean.nc", f"{PSL}/noaa.ersst.v5/sst.mnmean.nc", "NOAA ERSSTv5 monthly SST, 2 deg"),
    ("gpcc.total.0.5.v2025.nc", f"{PSL}/gpcc/full_v2025/precip.mon.total.0.50x0.50.v2025.nc",
     "GPCC Full Data Monthly v2025, 0.5 deg"),
    ("shum.mon.mean.nc", f"{PSL}/ncep.reanalysis.derived/pressure/shum.mon.mean.nc", "NCEP/NCAR R1 specific humidity"),
    ("omega.mon.mean.nc", f"{PSL}/ncep.reanalysis.derived/pressure/omega.mon.mean.nc", "NCEP/NCAR R1 vertical velocity"),
    ("uwnd.mon.mean.nc", f"{PSL}/ncep.reanalysis.derived/pressure/uwnd.mon.mean.nc", "NCEP/NCAR R1 zonal wind"),
    ("vwnd.mon.mean.nc", f"{PSL}/ncep.reanalysis.derived/pressure/vwnd.mon.mean.nc", "NCEP/NCAR R1 meridional wind"),
]

# CPC 일별 강수(연도별 60 MB)는 남인도 영역만 잘라 저장한다.
CPC_YEARS = range(1991, 2021)
CPC_BOX = dict(lat=slice(22.0, 4.0), lon=slice(72.0, 90.0))  # lat 은 내림차순
CPC_OUT = ROOT / "data" / "processed" / "cpc_daily_sindia_1991_2020.nc"


def remote_size(url: str) -> int | None:
    req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "python-urllib"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            n = r.headers.get("Content-Length")
            return int(n) if n else None
    except Exception:
        return None


def fetch(url: str, dest: Path, tries: int = 5) -> bool:
    size = remote_size(url)
    if dest.exists() and (size is None or dest.stat().st_size == size) and dest.stat().st_size > 0:
        print(f"  [skip] {dest.name} ({dest.stat().st_size/1e6:.1f} MB)", flush=True)
        return True
    tmp = dest.with_suffix(dest.suffix + ".part")
    for k in range(tries):
        try:
            t0 = time.time()
            req = urllib.request.Request(url, headers={"User-Agent": "python-urllib"})
            with urllib.request.urlopen(req, timeout=120) as r, open(tmp, "wb") as f:
                while True:
                    chunk = r.read(1 << 20)
                    if not chunk:
                        break
                    f.write(chunk)
            if size is not None and tmp.stat().st_size != size:
                raise IOError(f"size mismatch {tmp.stat().st_size} != {size}")
            tmp.replace(dest)
            print(f"  [ok]   {dest.name} ({dest.stat().st_size/1e6:.1f} MB, {time.time()-t0:.0f} s)", flush=True)
            return True
        except Exception as e:  # noqa: BLE001
            print(f"  [retry {k+1}/{tries}] {dest.name}: {type(e).__name__}: {str(e)[:120]}", flush=True)
            time.sleep(5 * (k + 1))
    print(f"  [FAIL] {dest.name}", flush=True)
    return False


def fetch_cpc_daily() -> None:
    import xarray as xr

    from common import open_nc, save_nc   # 한글 경로에서도 열리도록 만든 입출력 함수

    CPC_OUT.parent.mkdir(parents=True, exist_ok=True)
    if CPC_OUT.exists():
        print(f"  [skip] {CPC_OUT.name}", flush=True)
        return
    parts = []
    tmpdir = RAW / "_cpc_tmp"
    tmpdir.mkdir(exist_ok=True)
    for yr in CPC_YEARS:
        part = tmpdir / f"sub.{yr}.nc"
        if not part.exists():
            full = tmpdir / f"precip.{yr}.nc"
            if not fetch(f"{PSL}/cpc_global_precip/precip.{yr}.nc", full):
                raise SystemExit(f"CPC {yr} download failed")
            with open_nc(full) as ds:
                save_nc(ds["precip"].sel(**CPC_BOX).load(), part)
            full.unlink()  # 전지구 원본은 지우고 잘라낸 영역만 남긴다
        parts.append(part)
    ds = xr.concat([open_nc(p).load() for p in parts], dim="time")
    ds.attrs["source"] = "CPC Global Unified Gauge-Based Analysis of Daily Precipitation (NOAA PSL), subset 4-22N, 72-90E"
    save_nc(ds, CPC_OUT)
    for p in parts:
        p.unlink()
    try:
        tmpdir.rmdir()
    except OSError:
        pass
    print(f"  [ok]   {CPC_OUT.name} ({CPC_OUT.stat().st_size/1e6:.1f} MB)", flush=True)


def main() -> int:
    ok = True
    for name, url, desc in FILES:
        print(f"{desc}", flush=True)
        ok &= fetch(url, RAW / name)
    print("CPC daily precipitation 1991-2020 (South India subset)", flush=True)
    fetch_cpc_daily()
    print("DONE" if ok else "DONE WITH FAILURES", flush=True)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
