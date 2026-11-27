import xarray as xr
import numpy as np
import matplotlib.pyplot as plt
plt.rcParams['font.family'] = 'Malgun Gothic'
# 파일 경로
path_2015 = r"C:\Users\aquae\Downloads\tmp.0-10cm.gauss.2015.nc"
path_2020 = r"C:\Users\aquae\Downloads\tmp.0-10cm.gauss.2020.nc"

# 데이터 불러오기
ds_2015 = xr.open_dataset(path_2015, decode_times=False)
ds_2020 = xr.open_dataset(path_2020, decode_times=False)
ds_2015['time'] = np.arange(365)
ds_2020['time'] = np.arange(366)

# 10~12월 자료 선택 (92일)
tmp_2015 = ds_2015['tmp'].isel(time=slice(273, 365))
tmp_2020 = ds_2020['tmp'].isel(time=slice(273, 365))

# 지역 제한 (첸나이~나가파티남 인근)
lat_range = slice(14, 10)  # 위도는 남쪽으로 갈수록 작으므로 이렇게
lon_range = slice(78, 81)

tmp_2015 = tmp_2015.sel(lat=lat_range, lon=lon_range)
tmp_2020 = tmp_2020.sel(lat=lat_range, lon=lon_range)

# 공통 위경도로 정렬
common_lats = np.intersect1d(tmp_2015.lat.values, tmp_2020.lat.values)
common_lons = np.intersect1d(tmp_2015.lon.values, tmp_2020.lon.values)
tmp_2015 = tmp_2015.sel(lat=common_lats, lon=common_lons).sortby(['lat', 'lon'])
tmp_2020 = tmp_2020.sel(lat=common_lats, lon=common_lons).sortby(['lat', 'lon'])

# 차원 정렬 및 좌표 맞춤
tmp_2020 = tmp_2020.transpose(*tmp_2015.dims)
tmp_2020 = tmp_2020.assign_coords({
    'lat': tmp_2015.lat.values,
    'lon': tmp_2015.lon.values,
})

# 지역 평균 먼저 계산
mean_2015 = tmp_2015.mean(dim=['lat', 'lon'])
mean_2020 = tmp_2020.mean(dim=['lat', 'lon'])

# 10일 단위로 평균내기 (예: 0~9, 10~19, ..., 90~91까지 총 10개 구간)
def ten_day_avg(data_array):
    return np.array([data_array[i:i+10].mean().item() for i in range(0, len(data_array), 10)])

block_avg_2015 = ten_day_avg(mean_2015)
block_avg_2020 = ten_day_avg(mean_2020)
labels = [f'Day {i+1}-{i+10}' if i+10 <= 92 else f'Day {i+1}-92' for i in range(0, 92, 10)]

# 시각화
x = np.arange(len(block_avg_2015))

plt.figure(figsize=(10, 5))
plt.plot(x, block_avg_2015, marker='o', label='2015년 (엘니뇨)', color='red')
plt.plot(x, block_avg_2020, marker='o', label='2020년 (라니냐)', color='blue')
plt.xticks(x, labels, rotation=45)
plt.xlabel('북동몬순기 기간 (10일 단위)')
plt.ylabel('평균 지표면 온도 (K)')
plt.title('첸나이~나가파티남 지역 10일 평균 지표면 온도 비교')
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.savefig("block_avg_temp_chennai_nagapattinam.png", dpi=300)
plt.show()
