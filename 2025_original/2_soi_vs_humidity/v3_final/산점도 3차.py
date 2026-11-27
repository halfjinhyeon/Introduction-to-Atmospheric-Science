import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from scipy import stats

# 한글 폰트 설정 (로컬 한글 글꼴)
plt.rcParams['font.family'] = 'Malgun Gothic'
plt.rcParams['axes.unicode_minus'] = False  # 마이너스 기호 깨짐 방지

# 1. 데이터 불러오기
rhum_df = pd.read_csv(r"C:\Users\aquae\Downloads\rhum_oct_nov_dec_avg_1991_2019.csv")
soi_df = pd.read_csv(r"C:\Users\aquae\Downloads\monthly_anomaly_by_year.csv", index_col=0)

# 2. SOI 월 이름 → 숫자 변환
month_str_to_int = {'Jan': 1, 'Feb': 2, 'Mar': 3, 'Apr': 4,
                    'May': 5, 'Jun': 6, 'Jul': 7, 'Aug': 8,
                    'Sep': 9, 'Oct': 10, 'Nov': 11, 'Dec': 12}
soi_long = soi_df.reset_index().melt(id_vars='index', var_name='month', value_name='soi')
soi_long.rename(columns={'index': 'year'}, inplace=True)
soi_long['month'] = soi_long['month'].map(month_str_to_int)
soi_long['year'] = soi_long['year'].astype(int)

# 3. 병합
merged = pd.merge(rhum_df, soi_long, on=['year', 'month'])
years_to_exclude = [2003,2007,2008,2011,2012,2016,1997,1998,2000]
merged = merged[~merged['year'].isin(years_to_exclude)]

# 4. ENSO 상태 분류 및 중립 제거
def classify_enso(soi):
    if soi >= 0.8:
        return '라니냐'
    elif soi <= -0.8:
        return '엘니뇨'
    else:
        return '중립'

merged['ENSO'] = merged['soi'].apply(classify_enso)

# 5. 마커 스타일 설정 (월별 구분만 시각적으로 제공)
month_markers = {10: 'o', 11: 'X', 12: 's'}
merged['marker'] = merged['month'].map(month_markers)

# 6. 회귀선 계산
slope, intercept, r_value, p_value, std_err = stats.linregress(merged['soi'], merged['avg_rhum'])

# 7. 시각화
plt.figure(figsize=(14, 8))
sns.set(style="whitegrid", font="Malgun Gothic", font_scale=1.1)

# ENSO 색상 설정
color_map = {'엘니뇨': 'dodgerblue', '라니냐': 'forestgreen'}

# 월별 마커로 구분해서 그리기 (ENSO 상태별로 색)
for month in [10, 11, 12]:
    sub = merged[merged['month'] == month]
    sns.scatterplot(data=sub,
                    x='soi',
                    y='avg_rhum',
                    hue='ENSO',
                    palette={'엘니뇨': 'dodgerblue', '중립': 'orange', '라니냐': 'forestgreen'},
                    style='month',
                    markers=month_markers,
                    s=100,
                    edgecolor='black',
                    legend='brief')


# 회귀선 및 신뢰구간
x_vals = np.linspace(merged['soi'].min(), merged['soi'].max(), 100)
y_vals = slope * x_vals + intercept
plt.plot(x_vals, y_vals, color='black', linewidth=2)
plt.fill_between(x_vals, y_vals - std_err, y_vals + std_err, color='gray', alpha=0.2)

# 상관계수 텍스트
plt.text(0.05, 0.95,
         f"상관계수: r = {r_value:.3f}",
         transform=plt.gca().transAxes,
         fontsize=12,
         bbox=dict(facecolor='white', edgecolor='black'))

# 그래프 제목 및 축 라벨
plt.title("북동몬순기 SOI vs 상대습도 (첸나이~나가파티남, 1991–2020)", fontsize=16)
plt.xlabel("SOI (남방진동지수)")
plt.ylabel("평균 상대습도 (%)")
plt.xlim(-3, 3)  # X축 범위 고정


# 범례 하나만
handles, labels = plt.gca().get_legend_handles_labels()
by_label = dict(zip(labels, handles))
plt.legend(by_label.values(), by_label.keys(), title="ENSO 상태", loc='upper right')

plt.tight_layout()
plt.savefig("soi_vs_rhum_elnino_lanina_only.png", dpi=300)
plt.show()
