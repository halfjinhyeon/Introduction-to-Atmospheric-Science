import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from scipy import stats

# 한글 깨짐 방지용 (로컬 환경에서는 'Malgun Gothic' 사용 권장)
plt.rcParams['font.family'] = 'Malgun Gothic'

# 1. 데이터 불러오기
rhum_df = pd.read_csv(r"C:\Users\aquae\Downloads\rhum_oct_nov_dec_avg_1991_2019.csv")
soi_df = pd.read_csv(r"C:\Users\aquae\Downloads\monthly_anomaly_by_year.csv", index_col=0)

# 2. SOI 데이터 정리 (월 이름 -> 숫자)
month_str_to_int = {'Jan': 1, 'Feb': 2, 'Mar': 3, 'Apr': 4,
                    'May': 5, 'Jun': 6, 'Jul': 7, 'Aug': 8,
                    'Sep': 9, 'Oct': 10, 'Nov': 11, 'Dec': 12}
soi_long = soi_df.reset_index().melt(id_vars='index', var_name='month', value_name='soi')
soi_long.rename(columns={'index': 'year'}, inplace=True)
soi_long['month'] = soi_long['month'].map(month_str_to_int)
soi_long['year'] = soi_long['year'].astype(int)

# 3. 병합
merged = pd.merge(rhum_df, soi_long, on=['year', 'month'])

# 4. ENSO 상태 분류
def classify_enso(soi):
    if soi >= 0.8:
        return '라니냐'
    elif soi <= -0.8:
        return '엘니뇨'
    else:
        return '중립'

merged['ENSO'] = merged['soi'].apply(classify_enso)

# 5. 월별 마커 설정
month_markers = {10: 'o', 11: 'X', 12: 's'}
merged['marker'] = merged['month'].map(month_markers)

# 6. 회귀선 계산
slope, intercept, r_value, p_value, std_err = stats.linregress(merged['soi'], merged['avg_rhum'])

# 7. 시각화
plt.figure(figsize=(14, 8))
sns.set(style="whitegrid", font="Malgun Gothic", font_scale=1.1)

# 월별 점 그리기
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

# 추세선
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

# 라벨 및 제목
plt.title("북동몬순기 SOI vs 상대습도 (첸나이~나가파티남, 1991–2020)", fontsize=16)
plt.xlabel("SOI (남방진동지수)")
plt.ylabel("평균 상대습도 (%)")
plt.legend(title="ENSO 상태 / Month", loc='best', frameon=True)
plt.tight_layout()
plt.savefig("soi_vs_rhum_by_month_and_enso.png", dpi=300)
plt.show()
