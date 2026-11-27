import xarray as xr
import numpy as np
import matplotlib.pyplot as plt
import cartopy.crs as ccrs
from matplotlib.animation import FuncAnimation, PillowWriter

plt.rcParams['font.family'] = 'Malgun Gothic'

# 데이터 불러오기
ds_rhum = xr.open_dataset(r"C:\Users\aquae\Downloads\rhum.sig995.2015 (1).nc")
ds_uwnd = xr.open_dataset(r"C:\Users\aquae\Downloads\uwnd.sig995.2015.nc")
ds_vwnd = xr.open_dataset(r"C:\Users\aquae\Downloads\vwnd.sig995.2015.nc")

rhum = ds_rhum['rhum']      # 실제 변수명에 맞게 수정
uwnd = ds_uwnd['uwnd']        # 실제 변수명에 맞게 수정
vwnd = ds_vwnd['vwnd']        # 실제 변수명에 맞게 수정

# 북동몬순 기간 데이터 추출 (10~12월)
nem_rhum = rhum.sel(time=slice('2015-10-01', '2015-12-31'))
nem_uwnd = uwnd.sel(time=slice('2015-10-01', '2015-12-31'))
nem_vwnd = vwnd.sel(time=slice('2015-10-01', '2015-12-31'))

nem_rhum_amp = nem_rhum.copy()
lon = nem_rhum.lon.values
lat = nem_rhum.lat.values


# 벡터 표시 간격 (격자에 맞게)
skip = 1
Lon, Lat = np.meshgrid(lon, lat)

extent = [75, 90, 5, 25]  # 경도 75°E~90°E, 위도 5°N~25°N
vmin = float(nem_rhum_amp.min())
vmax = float(nem_rhum_amp.max())
n_frames = nem_rhum_amp.time.size

# Figure, 지도+게이지바 2행으로 분할
fig = plt.figure(figsize=(10, 7))
gs = fig.add_gridspec(2, 1, height_ratios=[20, 1])
ax = fig.add_subplot(gs[0], projection=ccrs.PlateCarree())
ax_bar = fig.add_subplot(gs[1])

# 지도
ax.set_extent(extent, crs=ccrs.PlateCarree())
ax.coastlines()
mesh = ax.pcolormesh(lon, lat, nem_rhum_amp.isel(time=0), cmap='Blues', vmin=vmin, vmax=vmax,
                     transform=ccrs.PlateCarree(), shading='auto')
#컬러바
plt.colorbar(mesh, ax=ax, orientation='horizontal', pad=0.05, label='Relative Humidity (%)')
title = ax.set_title(f'북동몬순기 상대습도, 바람 (2015) {str(nem_rhum_amp.time.values[0])[:10]}')
#화살표
quiver = ax.quiver(
    Lon[::skip, ::skip], Lat[::skip, ::skip],
    nem_uwnd.isel(time=0).values[::skip, ::skip],
    nem_vwnd.isel(time=0).values[::skip, ::skip],
    scale=150, width=0.005, headwidth=3, headlength=5,
    transform=ccrs.PlateCarree(), color='red'
)

# 게이지바
ax_bar.set_xlim(0, n_frames - 1)
ax_bar.set_ylim(0, 1)
bar = ax_bar.barh(0.5, 0, height=0.3, color='green', align='center')
ax_bar.axis('off')
date_text = ax_bar.text(n_frames // 2, 0.8, str(nem_rhum_amp.time.values[0])[:10],
                        ha='center', va='center', fontsize=14, fontweight='bold')

def update(frame):
    mesh.set_array(nem_rhum_amp.isel(time=frame).values.ravel())
    title.set_text(f'북동몬순기 상대습도 및 바람 (2015) {str(nem_rhum_amp.time.values[frame])[:10]}')
    quiver.set_UVC(
        nem_uwnd.isel(time=frame).values[::skip, ::skip],
        nem_vwnd.isel(time=frame).values[::skip, ::skip]
    )
    # 게이지바 업데이트
    bar[0].set_width(frame)
    date_text.set_text(str(nem_rhum_amp.time.values[frame])[:10])
    return mesh, quiver, title, bar[0], date_text

ani = FuncAnimation(fig, update, frames=n_frames, interval=130, blit=False)
ani.save('relative_humidity_wind_nem_gauge.gif', writer=PillowWriter(fps=10))
plt.show()
