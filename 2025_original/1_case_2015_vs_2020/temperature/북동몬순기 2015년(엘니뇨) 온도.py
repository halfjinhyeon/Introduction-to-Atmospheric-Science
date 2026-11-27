import xarray as xr
import numpy as np
import matplotlib.pyplot as plt
import cartopy.crs as ccrs
from matplotlib.animation import FuncAnimation, PillowWriter
import pandas as pd

plt.rcParams['font.family'] = 'Malgun Gothic'

# 데이터 경로
path_tmp = r"C:\Users\aquae\Downloads\tmp.0-10cm.gauss.2015.nc"
path_uwnd = r"C:\Users\aquae\Downloads\uwnd.sig995.2015.nc"
path_vwnd = r"C:\Users\aquae\Downloads\vwnd.sig995.2015.nc"

# 1. 지표면 온도 데이터 처리
ds_tmp = xr.open_dataset(path_tmp, decode_times=False)
time_index = pd.date_range(start='2015-01-01', periods=365, freq='D')
ds_tmp['time'] = time_index
tmp = ds_tmp['tmp']  # 지표면 온도 (K)

# 2. 바람 데이터 처리
ds_uwnd = xr.open_dataset(path_uwnd)
ds_vwnd = xr.open_dataset(path_vwnd)
uwnd = ds_uwnd['uwnd']
vwnd = ds_vwnd['vwnd']

# 북동몬순 기간 추출 (2015년 10~12월)
nem_tmp = tmp.sel(time=slice('2015-10-01', '2015-12-31'))
nem_uwnd = uwnd.sel(time=slice('2015-10-01', '2015-12-31'))
nem_vwnd = vwnd.sel(time=slice('2015-10-01', '2015-12-31'))

# 그리드 크기 확인
print(f"온도 데이터 그리드: {nem_tmp.lat.size}x{nem_tmp.lon.size}")
print(f"바람 데이터 그리드: {nem_uwnd.lat.size}x{nem_uwnd.lon.size}")

# 3. 그리드 재구성: 바람 데이터를 온도 데이터 그리드에 맞춤
def regrid_wind_to_temp(wind_data, temp_grid):
    return wind_data.interp(
        lat=temp_grid.lat,
        lon=temp_grid.lon,
        method='nearest'
    )

nem_uwnd_regridded = regrid_wind_to_temp(nem_uwnd, nem_tmp)
nem_vwnd_regridded = regrid_wind_to_temp(nem_vwnd, nem_tmp)

# 위경도 설정 (온도 데이터 기준)
lon = nem_tmp.lon.values
lat = nem_tmp.lat.values
Lon, Lat = np.meshgrid(lon, lat)

# 시각화 범위 (동해안 집중)
extent = [75, 90, 5, 25]  # 경도 75°E~90°E, 위도 5°N~25°N

# 프레임 수
n_frames = nem_tmp.time.size

# Figure 설정
fig = plt.figure(figsize=(10, 7))
gs = fig.add_gridspec(2, 1, height_ratios=[20, 1])
ax = fig.add_subplot(gs[0], projection=ccrs.PlateCarree())
ax_bar = fig.add_subplot(gs[1])

# 지도 설정
ax.set_extent(extent, crs=ccrs.PlateCarree())
ax.coastlines()

# 온도 색상 범위 설정
vmin = float(nem_tmp.min().values)
vmax = float(nem_tmp.max().values)

# 지표면 온도 음영도
mesh = ax.pcolormesh(lon, lat, nem_tmp.isel(time=0), 
                     cmap='coolwarm', vmin=vmin, vmax=vmax,
                     transform=ccrs.PlateCarree(), shading='auto')
cbar = plt.colorbar(mesh, ax=ax, orientation='horizontal', pad=0.05)
cbar.set_label('지표면 0~10cm 온도 (K)')
title = ax.set_title(f'북동몬순기 지표면 온도 및 바람 (2015) {str(nem_tmp.time.values[0])[:10]}')


# 게이지바 설정
ax_bar.set_xlim(0, n_frames - 1)
ax_bar.set_ylim(0, 1)
bar = ax_bar.barh(0.5, 0, height=0.3, color='green', align='center')
ax_bar.axis('off')
date_text = ax_bar.text(n_frames // 2, 0.8, str(nem_tmp.time.values[0])[:10],
                        ha='center', va='center', fontsize=14, fontweight='bold')

# 애니메이션 업데이트 함수
def update(frame):
    # 지표면 온도 업데이트
    mesh.set_array(nem_tmp.isel(time=frame).values.ravel())
    
    # 바람 벡터 업데이트 (재구성된 그리드 사용)
    quiver.set_UVC(
        nem_uwnd_regridded.isel(time=frame).values[::skip, ::skip],
        nem_vwnd_regridded.isel(time=frame).values[::skip, ::skip]
    )
    
    # 제목 및 날짜 업데이트
    title.set_text(f'북동몬순기 지표면 온도 및 바람 (2015) {str(nem_tmp.time.values[frame])[:10]}')
    date_text.set_text(str(nem_tmp.time.values[frame])[:10])
    
    # 게이지바 업데이트
    bar[0].set_width(frame)
    
    return mesh, quiver, title, bar[0], date_text

# 애니메이션 생성 및 저장
output_path = "surface_temperature_wind_nem_2015_fixed.gif"
ani = FuncAnimation(fig, update, frames=n_frames, interval=130, blit=False)
ani.save(output_path, writer=PillowWriter(fps=10))
plt.show()
plt.close()

print(f"애니메이션 저장 완료: {output_path}")
