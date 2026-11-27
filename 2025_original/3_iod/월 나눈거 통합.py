import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy.stats import pearsonr

# 한글 폰트 설정 (윈도우 기준)
plt.rcParams['font.family'] = 'Malgun Gothic'
plt.rcParams['axes.unicode_minus'] = False

# 1. 데이터 불러오기
rhum_df = pd.read_csv(r"C:\Users\aquae\Downloads\rhum_oct_nov_dec_avg_1991_2019.csv")
soi_df = pd.read_csv(r"C:\Users\aquae\Downloads\monthly_anomaly_by_year.csv", index_col=0)
dmi_df_raw = pd.read_excel(r"C:\Users\aquae\Downloads\DMI_1991_2020_OND_transposed (1).xlsx", index_col=0)

# 2. SOI 데이터 전처리
month_str_to_int = {'Jan': 1, 'Feb': 2, 'Mar': 3, 'Apr': 4, 'May': 5, 'Jun': 6,
                    'Jul': 7, 'Aug': 8, 'Sep': 9, 'Oct': 10, 'Nov': 11, 'Dec': 12}
soi_long = soi_df.reset_index().melt(id_vars='index', var_name='month', value_name='soi')
soi_long.rename(columns={'index': 'year'}, inplace=True)
soi_long['month'] = soi_long['month'].map(month_str_to_int)
soi_long['year'] = soi_long['year'].astype(int)

# 3. OND만 추출
rhum_ond = rhum_df[rhum_df['month'].isin([10, 11, 12])]
soi_ond = soi_long[soi_long['month'].isin([10, 11, 12])]

# 4. DMI를 long형으로 변환 + 월 숫자화
dmi_df_raw['year'] = dmi_df_raw.index
dmi_long = dmi_df_raw.reset_index().melt(id_vars='year', var_name='month', value_name='dmi')
dmi_long['month'] = dmi_long['month'].map({'October': 10, 'November': 11, 'December': 12})

# 5. 병합
merged = pd.merge(pd.merge(rhum_ond, soi_ond, on=['year', 'month']), dmi_long, on=['year', 'month'])

# 6. ENSO–RHUM 회귀선 기준 잔차 계산
slope, intercept = np.polyfit(merged['soi'], merged['avg_rhum'], 1)
merged['residual'] = merged['avg_rhum'] - (slope * merged['soi'] + intercept)

# 7. R값과 p값 계산 (DMI vs 잔차)
r_val, p_val = pearsonr(merged['dmi'], merged['residual'])

# 8. 시각화: 하나의 그래프에 월별 색상 구분
plt.figure(figsize=(10, 7))
sns.scatterplot(data=merged,
                x='dmi', y='residual',
                hue='month',
                palette={10: 'orange', 11: 'green', 12: 'blue'},
                s=100, edgecolor='black')

# 전체 데이터 기준 회귀선
sns.regplot(data=merged,
            x='dmi', y='residual',
            scatter=False, color='black', line_kws={'linewidth': 2}, ci=95)

# 범례 월 이름으로 수정
handles, labels = plt.gca().get_legend_handles_labels()
month_labels = {'10': 'October', '11': 'November', '12': 'December'}
labels = [month_labels.get(label, label) for label in labels]
plt.legend(handles, labels, title='월')

# R값과 p값 텍스트로 삽입
plt.text(0.05, 0.95,
         f"상관계수 r = {r_val:.3f}\np = {p_val:.4f}",
         transform=plt.gca().transAxes,
         fontsize=12,
         bbox=dict(facecolor='white', edgecolor='black'))

# 레이아웃 정리
plt.axhline(0, color='gray', linestyle='--')
plt.xlabel("DMI (IOD 지수)")
plt.ylabel("SOI–상대습도 회귀선 잔차")
plt.title("IOD가 ENSO–몬순 관계에 미치는 영향 (월별 구분)")
plt.grid(True)
plt.tight_layout()
plt.savefig("iod_effect_combined.png", dpi=300)
plt.show()
