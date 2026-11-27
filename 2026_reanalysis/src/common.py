# -*- coding: utf-8 -*-
"""
common.py — 경로, 그림 양식, 통계 함수, 영역 마스크 등 모든 스크립트가 공유하는 도구.
"""
from __future__ import annotations

import functools
import warnings
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import xarray as xr
from scipy import stats

warnings.filterwarnings("ignore", category=RuntimeWarning)

# ----------------------------------------------------------------------------
# 경로와 분석 설정
# ----------------------------------------------------------------------------
ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROC = ROOT / "data" / "processed"
FIG = ROOT / "figures"
for _d in (PROC, FIG):
    _d.mkdir(parents=True, exist_ok=True)

BASE = (1991, 2020)          # 기후값 기준 기간
Y0 = 1951                    # 주 분석 시작 연도 (ONI·재분석 자료가 모두 있는 기간)
ENSO_THR = 0.5               # ONI 임계값 (degC)
IOD_THR = 0.4                # DMI 임계값 (degC)
OND = (10, 11, 12)
JJAS = (6, 7, 8, 9)
SON = (9, 10, 11)

# 원 연구(1학년 기말발표)가 쓴 "첸나이~나가파티남" 영역
ORIG_BOX = dict(lat=(10.0, 14.0), lon=(78.0, 81.0))

# 인도 밖 비교 영역 (GPCC 육지 격자만 평균). 열 이름 -> (표시 이름, 상자)
REGION_BOXES = {
    "e_africa": ("East Africa", dict(lat=(-5, 5), lon=(35, 46))),
    "malay": ("Malay Peninsula", dict(lat=(1, 7), lon=(99.5, 104.5))),
    "c_vietnam": ("Central Vietnam", dict(lat=(11, 18), lon=(105.5, 109.5))),
    "philippines": ("Philippines", dict(lat=(5, 19), lon=(119.5, 127))),
    "indonesia": ("Indonesia", dict(lat=(-9, 5), lon=(95, 125))),
    "n_australia": ("N. Australia", dict(lat=(-20, -11), lon=(125, 145))),
}

# ----------------------------------------------------------------------------
# 그림 양식 (학술지 2단 폭 183 mm 기준)
# ----------------------------------------------------------------------------
MM = 1 / 25.4
W1, W15, W2 = 89 * MM, 120 * MM, 183 * MM

# 범주 색은 색각 이상 구분 검증(validate_palette.js, all-pairs)을 통과한 조합만 사용
C = dict(
    el="#eb6834",      # El Nino  (따뜻한 색)
    la="#2a78d6",      # La Nina  (차가운 색)
    neu="#898781",     # 중립
    aqua="#1baf7a",    # 세 번째 계열
    ink="#0b0b0b", ink2="#52514e", muted="#898781", grid="#e1e0d9", axis="#c3c2b7",
)
PHASE_COLOR = {"El Niño": C["el"], "La Niña": C["la"], "Neutral": C["neu"]}
PHASE_ORDER = ["El Niño", "Neutral", "La Niña"]
IOD_MARKER = {"pIOD": "^", "nIOD": "v", "neutral": "o"}


def set_style() -> None:
    mpl.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
        "font.size": 7.5,
        "axes.titlesize": 8, "axes.labelsize": 7.5,
        "xtick.labelsize": 6.8, "ytick.labelsize": 6.8, "legend.fontsize": 6.8,
        "axes.linewidth": 0.6, "axes.edgecolor": C["ink2"], "axes.labelcolor": C["ink"],
        "xtick.color": C["ink2"], "ytick.color": C["ink2"],
        "xtick.major.width": 0.6, "ytick.major.width": 0.6,
        "xtick.major.size": 2.5, "ytick.major.size": 2.5,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.titlelocation": "left", "axes.titlepad": 4,
        "lines.linewidth": 1.2, "lines.markersize": 4,
        "legend.frameon": False, "legend.handlelength": 1.4, "legend.borderaxespad": 0.2,
        "grid.color": C["grid"], "grid.linewidth": 0.5,
        "figure.dpi": 150, "savefig.dpi": 400, "savefig.bbox": "tight", "savefig.pad_inches": 0.03,
        "pdf.fonttype": 42, "ps.fonttype": 42, "svg.fonttype": "none",
        "mathtext.default": "regular", "hatch.linewidth": 0.3,
    })


def panel_label(ax, letter: str, title: str = "", x: float = 0.0, y: float = 1.02, **kw) -> None:
    """패널 왼쪽 위에 굵은 (a) 와 설명을 붙인다."""
    txt = ax.text(x, y, f"({letter})", transform=ax.transAxes, fontweight="bold", fontsize=8.5,
                  va="bottom", ha="left", color=C["ink"], **kw)
    if title:
        ax.annotate("  " + title, xy=(1, 0), xycoords=txt, va="bottom", ha="left", fontsize=8, color=C["ink"])


def savefig(fig, name: str) -> None:
    for ext in ("png", "pdf"):
        fig.savefig(FIG / f"{name}.{ext}")
    plt.close(fig)
    print(f"saved figures/{name}.png|pdf")


# ----------------------------------------------------------------------------
# 자료 읽기
# ----------------------------------------------------------------------------
def open_nc(path) -> xr.Dataset:
    """
    netCDF 파일 열기. Windows 의 netCDF-C 는 한글 등 비ASCII 경로를 열지 못하므로
    (OSError: Invalid argument) 그런 경우 파일을 메모리로 읽어 연다.
    NetCDF3(이 프로젝트가 저장한 가공 자료)은 scipy 엔진으로 연다.
    """
    path = Path(path)
    drop = ["time_bnds", "lat_bnds", "lon_bnds", "climatology_bounds"]   # 일부 파일의 경계 변수는 해석 오류를 낸다
    with open(path, "rb") as f:
        magic = f.read(3)
    if magic == b"CDF":
        return xr.open_dataset(path, engine="scipy", drop_variables=drop)
    if str(path).isascii():
        return xr.open_dataset(path, drop_variables=drop)
    import netCDF4

    nc = netCDF4.Dataset(path.name, mode="r", memory=path.read_bytes())
    return xr.open_dataset(xr.backends.NetCDF4DataStore(nc), drop_variables=drop)


def save_nc(obj, path) -> None:
    """NetCDF3 로 저장 (scipy 엔진은 한글 경로에서도 동작)."""
    ds = obj.to_dataset() if isinstance(obj, xr.DataArray) else obj.copy()
    for v in list(ds.variables):
        if ds[v].dtype == np.float64 and v in ds.data_vars:
            ds[v] = ds[v].astype("float32")
        # 원본 파일에서 따라온 압축·결측 설정은 버린다 (_FillValue/missing_value 충돌 방지)
        ds[v].encoding = {k: val for k, val in ds[v].encoding.items() if k in ("units", "calendar")}
        ds[v].attrs.pop("missing_value", None)
    ds.to_netcdf(Path(path), engine="scipy")


def open_raw(name: str) -> xr.Dataset:
    return open_nc(RAW / name)


def load_raw(name: str, var: str, months=None, lat=None, levels=None, t0: str | None = None) -> xr.DataArray:
    """큰 원자료에서 필요한 부분만 메모리에 올리고 파일은 닫는다."""
    ds = open_raw(name)
    da = ds[var]
    if t0:
        da = da.sel(time=slice(t0, None))
    if months is not None:
        da = da.sel(time=da.time.dt.month.isin(list(months)))
    if lat is not None:
        da = sel_box(da, lat, (float(da.lon.min()), float(da.lon.max())))
    if levels is not None:
        da = da.sel(level=list(levels))
    da = da.load()
    ds.close()
    return da


def to_180(da: xr.DataArray) -> xr.DataArray:
    """경도 0..360 -> -180..180 (정렬 포함)."""
    lon = ((da.lon + 180) % 360) - 180
    return da.assign_coords(lon=lon).sortby("lon")


def sel_box(da: xr.DataArray, lat: tuple[float, float], lon: tuple[float, float]) -> xr.DataArray:
    """위도 정렬 방향과 무관하게 상자 영역을 고른다 (경도는 자료의 체계 그대로)."""
    la = slice(*lat) if da.lat[0] < da.lat[-1] else slice(lat[1], lat[0])
    return da.sel(lat=la, lon=slice(*lon))


def wmean(da: xr.DataArray, dims=("lat", "lon")) -> xr.DataArray:
    """cos(위도) 가중 영역 평균 (결측 무시)."""
    w = np.cos(np.deg2rad(da.lat))
    return da.weighted(w).mean(dims)


def season(da: xr.DataArray, months, how: str = "mean", min_count: int | None = None) -> xr.DataArray:
    """같은 달력 연도 안의 계절 통계를 'year' 좌표로 돌려준다."""
    sub = da.sel(time=da.time.dt.month.isin(list(months)))
    g = sub.groupby("time.year")
    n = min_count or len(months)
    out = g.sum(min_count=n) if how == "sum" else g.mean()
    cnt = sub.notnull().groupby("time.year").sum()
    return out.where(cnt >= n)


def anomaly(da: xr.DataArray, base=BASE) -> xr.DataArray:
    clim = da.sel(time=slice(f"{base[0]}-01-01", f"{base[1]}-12-31")).groupby("time.month").mean("time")
    return (da.groupby("time.month") - clim).drop_vars("month")


# ----------------------------------------------------------------------------
# 통계
# ----------------------------------------------------------------------------
def _clean(*arrs):
    a = [np.asarray(v, float) for v in arrs]
    ok = np.all([np.isfinite(v) for v in a], axis=0)
    return [v[ok] for v in a]


def lag1(x) -> float:
    x = np.asarray(x, float)
    x = x - x.mean()
    d = (x * x).sum()
    return float((x[:-1] * x[1:]).sum() / d) if d > 0 else 0.0


def n_eff(x, y) -> float:
    """Bretherton et al. (1999) 유효 표본수: n (1 - r1x r1y) / (1 + r1x r1y)."""
    n = len(x)
    rr = lag1(x) * lag1(y)
    return float(np.clip(n * (1 - rr) / (1 + rr), 3, n))


def corr_test(x, y, method: str = "pearson") -> dict:
    """상관계수와 유효 표본수 기반 양측 p값."""
    x, y = _clean(x, y)
    n = len(x)
    if method == "spearman":
        r = stats.spearmanr(x, y)[0]
    else:
        r = np.corrcoef(x, y)[0, 1]
    ne = n_eff(x, y)
    t = r * np.sqrt((ne - 2) / max(1e-12, 1 - r * r))
    p = 2 * stats.t.sf(abs(t), ne - 2)
    return dict(r=float(r), n=n, neff=ne, p=float(p))


def boot_ci(x, y, func=None, B: int = 10000, seed: int = 1, alpha: float = 0.05):
    """연도 쌍을 재추출하는 부트스트랩 신뢰구간 (기본: Pearson r)."""
    x, y = _clean(x, y)
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(x), size=(B, len(x)))
    if func is None:
        xs, ys = x[idx], y[idx]
        xs = xs - xs.mean(1, keepdims=True)
        ys = ys - ys.mean(1, keepdims=True)
        vals = (xs * ys).sum(1) / np.sqrt((xs ** 2).sum(1) * (ys ** 2).sum(1))
    else:
        vals = np.array([func(x[i], y[i]) for i in idx])
    return tuple(np.nanpercentile(vals, [100 * alpha / 2, 100 * (1 - alpha / 2)]))


def partial_corr(x, y, z) -> dict:
    """z 의 선형 효과를 제거한 x-y 편상관."""
    x, y, z = _clean(x, y, z)
    rxy, rxz, ryz = np.corrcoef(x, y)[0, 1], np.corrcoef(x, z)[0, 1], np.corrcoef(y, z)[0, 1]
    r = (rxy - rxz * ryz) / np.sqrt((1 - rxz ** 2) * (1 - ryz ** 2))
    ne = n_eff(x, y)
    df = max(1.0, ne - 3)
    t = r * np.sqrt(df / max(1e-12, 1 - r * r))
    return dict(r=float(r), n=len(x), neff=ne, p=float(2 * stats.t.sf(abs(t), df)))


def ols_band(x, y, xg, alpha: float = 0.05):
    """단순 회귀선과 평균 반응의 (1-alpha) 신뢰대."""
    x, y = _clean(x, y)
    n = len(x)
    b, a = np.polyfit(x, y, 1)
    res = y - (a + b * x)
    s = np.sqrt((res ** 2).sum() / (n - 2))
    sxx = ((x - x.mean()) ** 2).sum()
    se = s * np.sqrt(1 / n + (xg - x.mean()) ** 2 / sxx)
    tc = stats.t.ppf(1 - alpha / 2, n - 2)
    yg = a + b * xg
    return yg, yg - tc * se, yg + tc * se, b, a


def detrend(y, x=None):
    y = np.asarray(y, float)
    x = np.arange(len(y), dtype=float) if x is None else np.asarray(x, float)
    ok = np.isfinite(y)
    b, a = np.polyfit(x[ok], y[ok], 1)
    return y - (a + b * x) + np.nanmean(y)


def detrend_da(da: xr.DataArray, dim: str = "year") -> xr.DataArray:
    """격자별 선형 추세 제거 (평균은 유지)."""
    x = da[dim].astype(float)
    xm = x - x.mean()
    slope = (da * xm).sum(dim, skipna=True) / (xm ** 2).sum()
    return da - slope * xm


def zscore(y):
    y = np.asarray(y, float)
    return (y - np.nanmean(y)) / np.nanstd(y, ddof=1)


def fdr_mask(p: np.ndarray, alpha: float = 0.10) -> np.ndarray:
    """Benjamini-Hochberg 거짓 발견율 제어 (Wilks 2016). True = 유의."""
    pf = p[np.isfinite(p)]
    if pf.size == 0:
        return np.zeros_like(p, bool)
    ps = np.sort(pf)
    k = np.arange(1, ps.size + 1)
    below = ps <= alpha * k / ps.size
    thr = ps[below].max() if below.any() else -1.0
    return np.isfinite(p) & (p <= thr)


def sig_mask(p: xr.DataArray, alpha: float = 0.10, fdr: bool = True) -> xr.DataArray:
    """p값 지도 -> 유의 격자(True) 지도. fdr=True 면 거짓 발견율 alpha 로 제어."""
    m = fdr_mask(p.values, alpha) if fdr else (p.values < alpha)
    return xr.DataArray(m, coords=p.coords, dims=p.dims)


def _lag1_field(a: np.ndarray) -> np.ndarray:
    a = a - np.nanmean(a, 0)
    num = np.nansum(a[:-1] * a[1:], 0)
    den = np.nansum(a * a, 0)
    return np.where(den > 0, num / den, 0.0)


def corr_map(index, field: xr.DataArray, control=None):
    """
    index(연도) 와 field(year, lat, lon) 의 격자별 상관. control 을 주면 편상관.
    반환: r, p (유효 표본수 보정), 둘 다 field 의 공간 좌표를 가진 DataArray.
    """
    x = np.asarray(index, float)
    f = field.values.astype(float)
    n = f.shape[0]
    if control is not None:
        z = np.asarray(control, float)
        zc = z - z.mean()
        x = x - (np.dot(x - x.mean(), zc) / np.dot(zc, zc)) * zc
        fm = f - np.nanmean(f, 0)
        beta = np.tensordot(zc, fm, axes=(0, 0)) / np.dot(zc, zc)
        f = fm - zc[:, None, None] * beta[None]
    xa = x - x.mean()
    fa = f - np.nanmean(f, 0)
    r = np.tensordot(xa, fa, axes=(0, 0)) / np.sqrt(np.dot(xa, xa) * np.nansum(fa * fa, 0))
    rr = lag1(xa) * _lag1_field(fa)
    ne = np.clip(n * (1 - rr) / (1 + rr), 3, n)
    df = ne - (3 if control is not None else 2)
    df = np.maximum(df, 1)
    t = r * np.sqrt(df / np.maximum(1e-12, 1 - r * r))
    p = 2 * stats.t.sf(np.abs(t), df)
    bad = ~np.isfinite(field.values).all(0)
    r[bad] = np.nan
    p[bad] = np.nan
    coords = {k: field[k] for k in field.dims[1:]}
    return (xr.DataArray(r, coords=coords, dims=field.dims[1:]),
            xr.DataArray(p, coords=coords, dims=field.dims[1:]))


def composite_diff(field: xr.DataArray, years_a, years_b):
    """합성 차이(A - B)와 Welch t 검정 p값."""
    a = field.sel(year=[y for y in years_a if y in field.year]).values
    b = field.sel(year=[y for y in years_b if y in field.year]).values
    t, p = stats.ttest_ind(a, b, axis=0, equal_var=False, nan_policy="omit")
    coords = {k: field[k] for k in field.dims[1:]}
    d = np.nanmean(a, 0) - np.nanmean(b, 0)
    return (xr.DataArray(d, coords=coords, dims=field.dims[1:]),
            xr.DataArray(np.asarray(p), coords=coords, dims=field.dims[1:]))


def fmt_p(p: float) -> str:
    return "p < 0.001" if p < 0.001 else f"p = {p:.3f}" if p < 0.1 else f"p = {p:.2f}"


# ----------------------------------------------------------------------------
# 영역 마스크 (Natural Earth 경계)
# ----------------------------------------------------------------------------
@functools.lru_cache(maxsize=None)
def ne_geometry(kind: str, name: str):
    """kind='state' -> 인도 주(州), kind='country' -> 국가 다각형."""
    import cartopy.io.shapereader as shp
    from shapely.ops import unary_union

    if kind == "state":
        rdr = shp.Reader(shp.natural_earth("10m", "cultural", "admin_1_states_provinces"))
        geoms = [r.geometry for r in rdr.records()
                 if r.attributes.get("admin") == "India" and r.attributes.get("name") in name.split("+")]
    else:
        rdr = shp.Reader(shp.natural_earth("50m", "cultural", "admin_0_countries"))
        geoms = [r.geometry for r in rdr.records() if r.attributes.get("NAME") in name.split("+")]
    if not geoms:
        raise KeyError(f"Natural Earth: {kind} {name!r} not found")
    return unary_union(geoms)


def geom_mask(da: xr.DataArray, geom) -> xr.DataArray:
    """격자 중심이 다각형 안에 있으면 True (경도는 자료 체계에 맞춰 변환)."""
    import shapely

    lon = da.lon.values
    lon180 = ((lon + 180) % 360) - 180
    X, Y = np.meshgrid(lon180, da.lat.values)
    m = shapely.contains_xy(geom, X, Y)
    return xr.DataArray(m, coords=dict(lat=da.lat, lon=da.lon), dims=("lat", "lon"))


def region_mean(da: xr.DataArray, geom=None, box=None) -> xr.DataArray:
    """다각형 또는 상자 영역의 면적 가중 평균 시계열."""
    if geom is not None:
        minx, miny, maxx, maxy = geom.bounds
        sub = sel_box(da, (miny - 1, maxy + 1), ((minx - 1) % 360 if da.lon.max() > 180 else minx - 1,
                                                (maxx + 1) % 360 if da.lon.max() > 180 else maxx + 1))
        return wmean(sub.where(geom_mask(sub, geom)))
    return wmean(sel_box(da, box["lat"], box["lon"]))


# ----------------------------------------------------------------------------
# 지수 표 읽기
# ----------------------------------------------------------------------------
def load_indices() -> pd.DataFrame:
    return pd.read_csv(PROC / "indices_seasonal.csv", index_col="year")


def load_rain() -> pd.DataFrame:
    return pd.read_csv(PROC / "rain_indices.csv", index_col="year")


def load_all(y0: int = Y0, y1: int | None = None) -> pd.DataFrame:
    df = load_indices().join(load_rain(), how="inner")
    y1 = y1 or int(df.index.max())
    return df.loc[y0:y1]


# ----------------------------------------------------------------------------
# 지도 도우미
# ----------------------------------------------------------------------------
def map_axes(ax, extent, dx=20, dy=10, labels=("left", "bottom"), coast_lw=0.5, land=False):
    import cartopy.crs as ccrs
    import cartopy.feature as cfeature
    from cartopy.mpl.ticker import LatitudeFormatter, LongitudeFormatter

    pc = ccrs.PlateCarree()
    ax.set_extent(extent, crs=pc)
    if land:
        ax.add_feature(cfeature.LAND.with_scale("50m"), facecolor="#f0efec", zorder=0)
    ax.coastlines("50m", linewidth=coast_lw, color=C["ink2"], zorder=5)
    x0 = np.ceil(extent[0] / dx) * dx
    y0 = np.ceil(extent[2] / dy) * dy
    ax.set_xticks(np.arange(x0, extent[1] + 1e-6, dx), crs=pc)
    ax.set_yticks(np.arange(y0, extent[3] + 1e-6, dy), crs=pc)
    ax.xaxis.set_major_formatter(LongitudeFormatter(zero_direction_label=True, degree_symbol="°"))
    ax.yaxis.set_major_formatter(LatitudeFormatter(degree_symbol="°"))
    ax.tick_params(labelleft="left" in labels, labelbottom="bottom" in labels, length=2)
    for s in ax.spines.values():
        s.set_visible(True)
        s.set_linewidth(0.6)
    return pc


def stipple(ax, sig: xr.DataArray, pc, step: int = 1, size: float = 0.6, color="k"):
    """유의한 격자에 점을 찍는다."""
    s = sig.values[::step, ::step]
    X, Y = np.meshgrid(sig.lon.values[::step], sig.lat.values[::step])
    ax.scatter(X[s], Y[s], s=size, c=color, marker=".", linewidths=0, transform=pc, zorder=4, rasterized=True)


def draw_box(ax, box, pc, **kw):
    la, lo = box["lat"], box["lon"]
    kw = dict(dict(color=C["ink"], lw=0.8, zorder=6), **kw)
    ax.plot([lo[0], lo[1], lo[1], lo[0], lo[0]], [la[0], la[0], la[1], la[1], la[0]], transform=pc, **kw)
