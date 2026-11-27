import xarray as xr
import numpy as np
import matplotlib.pyplot as plt
import cartopy.crs as ccrs
from matplotlib.animation import FuncAnimation, PillowWriter
import pandas as pd

plt.rcParams['font.family'] = 'Malgun Gothic'

# ------------------------
# 데이터 불러오기
# ------------------------
path_tmp = r"C:\Users\aquae\Downloads\tmp.0-10cm.gauss.2020.nc"

# NetCDF 열기 (시간 디코딩 생략 후 수동으로 입력)
ds_tmp = xr.open_dataset(path_tmp, decode_times=False)

# 2020년은 윤년이므로 366일
time_index = pd.date_range(start='2020-01-01', end='2020-12-31', freq='D')
ds_tmp['time'] = time_index

# 온도 데이터 (K)
tmp = ds_tmp['tmp']

# ------------------------
# 북동몬순 기간 추출 (2020년 10~12월)
# ------------------------
nem_tmp = tmp.sel(time=slice('2020-10-01', '2020-12-31'))

# 위도/경도
lon = nem_tmp.lon.values
lat = nem_tmp.lat.values
Lon, Lat = np.meshgrid(lon, lat)

# ------------------------
# 시각화 설정
# ------------------------
extent = [75, 90, 5, 25]  # 인도 동남부 중심
n_frames = nem_tmp.time.size

# Figure 설정
fig = plt.figure(figsize=(10, 7))
gs = fig.add_gridspec(2, 1, height_ratios=[20, 1])
ax = fig.add_subplot(gs[0], projection=ccrs.PlateCarree())
ax_bar = fig.add_subplot(gs[1])

# 지도 설정
ax.set_extent(extent, crs=ccrs.PlateCarree())
ax.coastlines()

# 색상 범위
vmin = float(nem_tmp.min().values)
vmax = float(nem_tmp.max().values)

# 초기 프레임 온도 시각화
mesh = ax.pcolormesh(lon, lat, nem_tmp.isel(time=0).values,
                     cmap='coolwarm', vmin=vmin, vmax=vmax,
                     transform=ccrs.PlateCarree(), shading='auto')

# 컬러바
cbar = plt.colorbar(mesh, ax=ax, orientation='horizontal', pad=0.05)
cbar.set_label('지표면 0~10cm 온도 (K)')

# 제목
title = ax.set_title(f'북동몬순기 지표면 온도 (2020) {str(nem_tmp.time.values[0])[:10]}')

# 게이지바
ax_bar.set_xlim(0, n_frames - 1)
ax_bar.set_ylim(0, 1)
bar = ax_bar.barh(0.5, 0, height=0.3, color='green', align='center')
ax_bar.axis('off')
date_text = ax_bar.text(n_frames // 2, 0.8, str(nem_tmp.time.values[0])[:10],
                        ha='center', va='center', fontsize=14, fontweight='bold')

# ------------------------
# 애니메이션 프레임 업데이트
# ------------------------
def update(frame):
    # 온도 업데이트
    mesh.set_array(nem_tmp.isel(time=frame).values.ravel())

    # 제목 및 날짜 텍스트
    title.set_text(f'북동몬순기 지표면 온도 (2020) {str(nem_tmp.time.values[frame])[:10]}')
    date_text.set_text(str(nem_tmp.time.values[frame])[:10])

    # 진행 바 업데이트
    bar[0].set_width(frame)
    
    return mesh, title, bar[0], date_text

# ------------------------
# 애니메이션 생성 및 저장
# ------------------------
output_path = "surface_temperature_nem_2020.gif"
ani = FuncAnimation(fig, update, frames=n_frames, interval=130, blit=False)
ani.save(output_path, writer=PillowWriter(fps=10))
plt.show()
plt.close()

print(f"애니메이션 저장 완료: {output_path}")
