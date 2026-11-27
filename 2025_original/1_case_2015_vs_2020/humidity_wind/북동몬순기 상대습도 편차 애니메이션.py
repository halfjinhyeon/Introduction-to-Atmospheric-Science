# 재실행: 파일 경로 재정의 및 코드 다시 불러오기
import xarray as xr
import numpy as np
import matplotlib.pyplot as plt
import cartopy.crs as ccrs
from matplotlib.animation import FuncAnimation, PillowWriter

# 한글 폰트 설정 (로컬 한글 글꼴)
plt.rcParams['font.family'] = 'Malgun Gothic'
plt.rcParams['axes.unicode_minus'] = False  # 마이너스 기호 깨짐 방지


file_2020 = r"C:\Users\aquae\Downloads\rhum.sig995.2020.nc"
file_2015 = r"C:\Users\aquae\Downloads\rhum.sig995.2015 (1).nc"

# 북동몬순기 기간 (10월~12월: 일수 기준 273~365)
months = slice(273, 365)

# 파일 열기
ds_2020 = xr.open_dataset(file_2020, decode_times=False)
ds_2015 = xr.open_dataset(file_2015, decode_times=False)

# time 좌표 강제 지정
ds_2020['time'] = np.arange(366)
ds_2015['time'] = np.arange(365)

# 북동몬순기 추출
rhum_2020 = ds_2020['rhum'].isel(time=months)
rhum_2015 = ds_2015['rhum'].isel(time=months)

# 공통 위경도 추출 및 정렬
common_lats = np.intersect1d(rhum_2020.lat.values, rhum_2015.lat.values)
common_lons = np.intersect1d(rhum_2020.lon.values, rhum_2015.lon.values)

rhum_2020 = rhum_2020.sel(lat=common_lats, lon=common_lons).sortby(['lat', 'lon'])
rhum_2015 = rhum_2015.sel(lat=common_lats, lon=common_lons).sortby(['lat', 'lon'])
rhum_2015 = rhum_2015.transpose(*rhum_2020.dims)
rhum_2015 = rhum_2015.assign_coords(lat=rhum_2020.lat.values, lon=rhum_2020.lon.values)

# 편차 계산
rhum_diff = rhum_2020 - rhum_2015

# 시각화
lon = rhum_diff.lon.values
lat = rhum_diff.lat.values
n_frames = rhum_diff.time.size
extent = [75, 90, 5, 25]

v = np.nanmax(np.abs(rhum_diff.values))
vmin, vmax = -v, v

fig = plt.figure(figsize=(10, 7))
gs = fig.add_gridspec(2, 1, height_ratios=[20, 1])
ax = fig.add_subplot(gs[0], projection=ccrs.PlateCarree())
ax_bar = fig.add_subplot(gs[1])
ax.set_extent(extent)
ax.coastlines()

mesh = ax.pcolormesh(lon, lat, rhum_diff.isel(time=0),
                     cmap='BrBG', vmin=vmin, vmax=vmax,
                     transform=ccrs.PlateCarree(), shading='auto')

cbar = plt.colorbar(mesh, ax=ax, orientation='horizontal', pad=0.05)
cbar.set_label("상대습도차 (2020 - 2015, %)")

title = ax.set_title(f"북동몬순기 상대습도 차이 (2020 - 2015)\nDay 0")
ax_bar.set_xlim(0, n_frames - 1)
ax_bar.set_ylim(0, 1)
bar = ax_bar.barh(0.5, 0, height=0.3, color='green', align='center')
ax_bar.axis('off')
date_text = ax_bar.text(n_frames // 2, 0.8, f"Day 0",
                        ha='center', va='center', fontsize=14, fontweight='bold')

def update(frame):
    mesh.set_array(rhum_diff.isel(time=frame).values.ravel())
    title.set_text(f"북동몬순기 상대습도 차이 (2020 - 2015)\nDay {frame + 1}")
    date_text.set_text(f"Day {frame + 1}")
    bar[0].set_width(frame)
    return mesh, title, bar[0], date_text

ani = FuncAnimation(fig, update, frames=n_frames, interval=130, blit=False)
ani.save(r"C:\Users\aquae\Desktop\대입문 기말발표\상대습도애니메이션.gif", writer=PillowWriter(fps=10))
plt.show()
plt.close()

"/mnt/data/rhum_diff_2020_minus_2015.gif 저장 완료!"
