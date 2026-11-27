import xarray as xr
import numpy as np
import matplotlib.pyplot as plt

plt.rcParams['font.family'] = 'Malgun Gothic'


# 경로 및 변수명
path_2015 = r"C:\Users\aquae\Downloads\rhum.sig995.2015 (1).nc"
path_2020 = r"C:\Users\aquae\Downloads\rhum.sig995.2020.nc"
var_name = 'rhum'

# 파일 열기
ds_2015 = xr.open_dataset(path_2015, decode_times=False)
ds_2020 = xr.open_dataset(path_2020, decode_times=False)
ds_2015['time'] = np.arange(365)
ds_2020['time'] = np.arange(366)

# 북동몬순기 (10~12월) 선택
rh_2015 = ds_2015[var_name].isel(time=slice(273, 365))  # 총 92일
rh_2020 = ds_2020[var_name].isel(time=slice(273, 365))  # 2020년은 윤년이라 OK

# 첸나이~나가파티남 지역 위경도 범위
lat_range = slice(14, 10)
lon_range = slice(78, 81)

rh_2015 = rh_2015.sel(lat=lat_range, lon=lon_range)
rh_2020 = rh_2020.sel(lat=lat_range, lon=lon_range)

# 공통 위경도 추출
common_lats = np.intersect1d(rh_2015.lat.values, rh_2020.lat.values)
common_lons = np.intersect1d(rh_2015.lon.values, rh_2020.lon.values)

rh_2015 = rh_2015.sel(lat=common_lats, lon=common_lons).sortby(['lat', 'lon'])
rh_2020 = rh_2020.sel(lat=common_lats, lon=common_lons).sortby(['lat', 'lon'])

# 차원 일치
rh_2020 = rh_2020.transpose(*rh_2015.dims)
rh_2020 = rh_2020.assign_coords({
    'lat': rh_2015.lat.values,
    'lon': rh_2015.lon.values,
})

# 지역 평균
mean_2015 = rh_2015.mean(dim=['lat', 'lon'])
mean_2020 = rh_2020.mean(dim=['lat', 'lon'])

# 10일 평균 함수
def ten_day_avg(data_array):
    return np.array([data_array[i:i+10].mean().item() for i in range(0, len(data_array), 10)])

block_avg_2015 = ten_day_avg(mean_2015)
block_avg_2020 = ten_day_avg(mean_2020)
labels = [f'Day {i+1}-{i+10}' if i+10 <= 92 else f'Day {i+1}-92' for i in range(0, 92, 10)]

# 시각화
x = np.arange(len(block_avg_2015))

plt.figure(figsize=(10, 5))
plt.plot(x, block_avg_2015, marker='o', label='2015년 (엘니뇨)', color='orange')
plt.plot(x, block_avg_2020, marker='o', label='2020년 (라니냐)', color='green')
plt.xticks(x, labels, rotation=45)
plt.xlabel('북동몬순기 기간 (10일 단위)')
plt.ylabel('평균 상대습도 (%)')
plt.title('첸나이~나가파티남 지역 10일 평균 상대습도 비교')
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.savefig("block_avg_rhum_chennai_nagapattinam.png", dpi=300)
plt.show()
