import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import matplotlib.font_manager as fm

# 한글 폰트 설정 (윈도우 기준)
plt.rcParams['font.family'] = 'Malgun Gothic'
plt.rcParams['axes.unicode_minus'] = False

# 1. 데이터 불러오기
rhum_df = pd.read_csv(r"C:\Users\aquae\Downloads\rhum_oct_nov_dec_avg_1991_2019.csv")  # 상대습도
soi_df = pd.read_csv(r"C:\Users\aquae\Downloads\monthly_anomaly_by_year.csv", index_col=0)  # SOI
dmi_df = pd.read_excel(r"C:\Users\aquae\Downloads\DMI_1991_2020_OND_transposed (1).xlsx", index_col=0)  # DMI

# 2. SOI 변환 및 OND 평균
month_str_to_int = {'Jan': 1, 'Feb': 2, 'Mar': 3, 'Apr': 4,
                    'May': 5, 'Jun': 6, 'Jul': 7, 'Aug': 8,
                    'Sep': 9, 'Oct': 10, 'Nov': 11, 'Dec': 12}
soi_long = soi_df.reset_index().melt(id_vars='index', var_name='month', value_name='soi')
soi_long.rename(columns={'index': 'year'}, inplace=True)
soi_long['month'] = soi_long['month'].map(month_str_to_int)
soi_long['year'] = soi_long['year'].astype(int)
soi_ond = soi_long[soi_long['month'].isin([10, 11, 12])]
soi_ond_mean = soi_ond.groupby('year')['soi'].mean().reset_index()

# 3. RHUM 평균
rhum_avg = rhum_df.groupby('year')['avg_rhum'].mean().reset_index()

# 4. DMI 평균 처리
dmi_df['year'] = dmi_df.index
dmi_df['dmi'] = dmi_df[['October', 'November', 'December']].mean(axis=1)
dmi_df = dmi_df[['year', 'dmi']]
dmi_df['year'] = dmi_df['year'].astype(int)

# 5. 병합
merged = pd.merge(pd.merge(soi_ond_mean, rhum_avg, on='year'), dmi_df, on='year')

# 6. SOI–RHUM 회귀선 계산
slope, intercept = np.polyfit(merged['soi'], merged['avg_rhum'], 1)
merged['residual'] = merged['avg_rhum'] - (slope * merged['soi'] + intercept)

# 7. 시각화: DMI vs 잔차
plt.figure(figsize=(10, 7))
sns.regplot(data=merged,
            x='dmi', y='residual',
            scatter_kws={'s': 100, 'edgecolor': 'black'},
            line_kws={'color': 'black'},
            ci=95)

plt.axhline(0, color='gray', linestyle='--')
plt.xlabel("DMI (IOD 지수)")
plt.ylabel("SOI–상대습도 회귀선에서의 잔차 (±기여량)")
plt.title("IOD가 ENSO–몬순(상대습도) 관계에 미치는 영향")
plt.grid(True)
plt.tight_layout()
plt.savefig("iod_effect_on_enso_monsoon.png", dpi=300)
plt.show()
