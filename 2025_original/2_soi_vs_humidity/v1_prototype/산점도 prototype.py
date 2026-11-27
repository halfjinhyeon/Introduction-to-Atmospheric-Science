import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats

# 한글 폰트 설정
plt.rcParams['font.family'] = 'Malgun Gothic'

# 1. SOI 데이터 파싱
soi_data = """
1991   1.0   0.4  -1.1  -1.0  -1.7  -0.2   0.0  -0.7  -2.5  -1.7  -1.1  -2.9
1992  -4.7  -1.5  -3.3  -1.7   0.4  -1.0  -1.0   0.6   0.1  -2.3  -1.1  -0.9
1993  -1.5  -1.2  -0.8  -1.9  -0.6  -1.4  -1.3  -1.6  -1.2  -1.8  -0.1   0.3
1994  -0.2   0.4  -1.1  -2.1  -1.1  -0.7  -2.2  -2.0  -2.6  -1.9  -0.9  -2.0
1995  -0.7  -0.2   1.2  -1.1  -0.6   0.2   0.7   0.5   0.4   0.0   0.1  -0.8
1996   1.6   0.4   1.9   1.3   0.5   1.9   1.1   1.2   1.0   1.0  -0.1   1.5
1997   0.8   2.9  -0.7  -1.0  -2.2  -2.3  -1.2  -2.4  -2.4  -2.4  -2.0  -1.6
1998  -4.4  -3.4  -4.0  -2.4   0.4   1.6   2.0   1.9   1.7   1.8   1.7   2.3
1999   3.0   1.6   2.1   2.3   0.4   0.4   0.9   0.6  -0.1   1.6   1.7   2.4
2000   1.1   2.7   2.2   2.0   0.6  -0.3  -0.3   1.2   1.4   1.8   3.0   1.3
2001   1.6   2.8   1.5   0.3  -0.8   0.5  -0.3  -0.7   0.3  -0.1   1.1  -1.4
2002   0.7   1.8  -0.4  -0.1  -1.4  -0.4  -0.8  -1.6  -1.0  -0.6  -0.7  -1.8
2003  -0.3  -1.1  -0.5  -0.2  -0.5  -1.0   0.5   0.2  -0.2   0.0  -0.5   1.8
2004  -2.2   2.0   0.7  -1.5   1.7  -1.4  -0.8  -0.5  -0.6  -0.1  -1.1  -1.3
2005   0.6  -5.2   0.5  -1.0  -1.3   0.7   0.3  -0.6   0.6   2.0  -0.3  -0.0
2006   2.7   0.2   2.9   1.8  -0.8  -0.4  -1.0  -1.7  -1.0  -2.1   0.1  -0.5
2007  -1.3  -0.1   0.3  -0.2  -0.2   0.9  -0.5   0.7   0.3   1.2   1.4   2.7
2008   2.9   4.4   2.4   1.1  -0.1   1.0   0.5   1.7   2.0   2.1   2.2   2.4
2009   1.8   3.1   0.7   1.3  -0.2   0.2   0.4  -0.3   0.5  -2.0  -1.0  -1.2
2010  -1.8  -2.4  -1.1   2.0   1.5   0.6   3.0   3.0   3.7   2.9   2.1   4.8
2011   3.8   4.5   4.2   3.1   0.6   0.4   1.6   0.7   1.7   1.2   1.8   4.1
2012   1.8   0.8   1.2  -0.4   0.1  -0.7  -0.1  -0.3   0.4   0.5   0.4  -1.0
2013  -0.1  -0.4   2.5   0.4   1.3   2.0   1.3   0.3   0.5  -0.1   1.2   0.1
2014   2.4   0.1  -1.5   1.3   0.9   0.3  -0.3  -1.2  -1.2  -1.0  -1.5  -0.9
2015  -1.4   0.4  -1.2  -0.1  -1.2  -0.9  -1.9  -2.4  -2.7  -2.8  -0.8  -0.9
2016  -3.6  -3.2  -0.1  -2.0   0.7   1.1   0.7   1.2   2.0  -0.4  -0.2   0.5
2017   0.3  -0.1   1.5  -0.3   0.4  -0.7   1.3   0.9   1.0   1.5   1.5  -0.2
2018   1.8  -0.8   2.4   0.8   0.6  -0.2   0.4  -0.5  -1.5   0.6  -0.1   1.7
2019  -0.1  -2.3  -0.5   0.2  -0.7  -0.7  -0.6  -0.2  -1.9  -0.6  -1.4  -0.9
2020   0.3  -0.1  -0.2   0.3   0.7  -0.6   0.7   1.8   1.5   0.8   1.1   3.0
"""

# SOI 딕셔너리로 파싱
soi_dict = {}
for line in soi_data.strip().split('\n'):
    parts = line.split()
    year = int(parts[0])
    soi_dict[year] = [float(x) for x in parts[1:]]

# 2. 상대습도 데이터 불러오기
rh_df = pd.read_csv(r"C:\Users\aquae\Downloads\rhum_oct_nov_dec_avg_1991_2019.csv")

# 날짜 정보 생성
rh_df['year'] = rh_df['year'].astype(int)
rh_df['month'] = rh_df['month'].astype(int)
rh_df['date'] = pd.to_datetime(rh_df[['year', 'month']].assign(day=15))

# SOI 추가
rh_df['soi'] = rh_df.apply(lambda row: soi_dict.get(row['year'], [np.nan]*12)[row['month']-1], axis=1)

# 3. 산점도 시각화
plt.figure(figsize=(12, 8))
sns.scatterplot(data=rh_df, x='soi', y='avg_rhum', hue='month', palette='viridis', s=100, alpha=0.7)

# 회귀선 및 통계 정보 계산
slope, intercept, r_value, p_value, std_err = stats.linregress(rh_df['soi'], rh_df['avg_rhum'])
x_vals = np.linspace(rh_df['soi'].min(), rh_df['soi'].max(), 100)
plt.plot(x_vals, slope * x_vals + intercept, color='red', linewidth=2)

# 그래프 제목과 라벨
plt.title('SOI vs 상대습도 (월별, 1991–2019)', fontsize=16)
plt.xlabel('SOI (남방진동지수)', fontsize=12)
plt.ylabel('월별 평균 상대습도 (%)', fontsize=12)
plt.grid(True, linestyle='--', alpha=0.7)

# 상관계수 및 회귀 정보 표시
textstr = '\n'.join((
    f'상관계수 (r) = {r_value:.3f}',
    f'p-value = {p_value:.4f}',
    f'회귀식: RH = {slope:.3f} × SOI + {intercept:.3f}'))
plt.text(0.05, 0.95, textstr, transform=plt.gca().transAxes,
         fontsize=12, verticalalignment='top',
         bbox=dict(boxstyle='round', facecolor='white', alpha=0.8))

plt.legend(title='월', loc='lower right')
plt.tight_layout()
plt.savefig('soi_vs_rhum_monthly_scatter.png', dpi=300)
plt.show()
