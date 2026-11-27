import xarray as xr
import numpy as np
import matplotlib.pyplot as plt
import cartopy.crs as ccrs
from matplotlib.animation import FuncAnimation, PillowWriter

plt.rcParams['font.family'] = 'Malgun Gothic'
plt.rcParams['axes.unicode_minus'] = False  # 마이너스 기호 깨짐 방지

# ----------------------------
# 파일 경로
# ----------------------------
path_2015 = r"C:\Users\aquae\Downloads\tmp.0-10cm.gauss.2015.nc"
path_2020 = r"C:\Users\aquae\Downloads\tmp.0-10cm.gauss.2020.nc"

# ----------------------------
# 데이터 불러오기 및 시간 설정
# ----------------------------
ds_2015 = xr.open_dataset(path_2015, decode_times=False)
ds_2020 = xr.open_dataset(path_2020, decode_times=False)
ds_2015['time'] = np.arange(365)
ds_2020['time'] = np.arange(366)

# ----------------------------
# 북동몬순기 (10~12월) 추출 (일수로 슬라이스)
# ----------------------------
tmp_2015 = ds_2015['tmp'].isel(time=slice(273, 365))  # 92일
tmp_2020 = ds_2020['tmp'].isel(time=slice(273, 365))  # 92일

# ----------------------------
# 공통 위도/경도만 추출
# ----------------------------
common_lats = np.intersect1d(tmp_2015.lat.values, tmp_2020.lat.values)
common_lons = np.intersect1d(tmp_2015.lon.values, tmp_2020.lon.values)

tmp_2015_common = tmp_2015.sel(lat=common_lats, lon=common_lons).sortby(['lat', 'lon'])
tmp_2020_common = tmp_2020.sel(lat=common_lats, lon=common_lons).sortby(['lat', 'lon'])

# ----------------------------
# 차원 순서 맞추고 좌표 강제 통일 (핵심)
# ----------------------------
tmp_2020_common = tmp_2020_common.transpose(*tmp_2015_common.dims)
tmp_2020_common = tmp_2020_common.copy(deep=True).assign_coords({
    'lat': tmp_2015_common.lat.values,
    'lon': tmp_2015_common.lon.values,
})

# ----------------------------
# 온도차 계산
# ----------------------------
tmp_diff = tmp_2020_common - tmp_2015_common

# ----------------------------
# 시각화 설정
# ----------------------------
lon = tmp_diff.lon.values
lat = tmp_diff.lat.values
n_frames = tmp_diff.time.size
extent = [75, 90, 5, 25]  # 인도 동해안 중심

# 색상 범위 자동 설정 (최대 대비)
v = np.nanmax(np.abs(tmp_diff.values))
vmin, vmax = -v, v

fig = plt.figure(figsize=(10, 7))
gs = fig.add_gridspec(2, 1, height_ratios=[20, 1])
ax = fig.add_subplot(gs[0], projection=ccrs.PlateCarree())
ax_bar = fig.add_subplot(gs[1])
ax.set_extent(extent)
ax.coastlines()

mesh = ax.pcolormesh(lon, lat, tmp_diff.isel(time=0),
                     cmap='RdBu_r', vmin=vmin, vmax=vmax,
                     transform=ccrs.PlateCarree(), shading='auto')

cbar = plt.colorbar(mesh, ax=ax, orientation='horizontal', pad=0.05)
cbar.set_label("지표면 온도차 (2020 - 2015, K)")

title = ax.set_title(f"북동몬순기 지표면 온도차 (2020 - 2015)\nDay 0")
ax_bar.set_xlim(0, n_frames - 1)
ax_bar.set_ylim(0, 1)
bar = ax_bar.barh(0.5, 0, height=0.3, color='green', align='center')
ax_bar.axis('off')
date_text = ax_bar.text(n_frames // 2, 0.8, f"Day 0",
                        ha='center', va='center', fontsize=14, fontweight='bold')

# ----------------------------
# 애니메이션 함수
# ----------------------------
def update(frame):
    mesh.set_array(tmp_diff.isel(time=frame).values.ravel())
    title.set_text(f"북동몬순기 지표면 온도차 (2020 - 2015)\nDay {frame + 1}")
    date_text.set_text(f"Day {frame + 1}")
    bar[0].set_width(frame)
    return mesh, title, bar[0], date_text

# ----------------------------
# 애니메이션 저장
# ----------------------------
ani = FuncAnimation(fig, update, frames=n_frames, interval=130, blit=False)
ani.save("surface_temp_diff_2020_minus_2015.gif", writer=PillowWriter(fps=10))
plt.close()

print("🎉 애니메이션 저장 완료: surface_temp_diff_2020_minus_2015.gif")
