import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

# 한글 폰트 설정 (윈도우 기준)
plt.rcParams['font.family'] = 'Malgun Gothic'
plt.rcParams['axes.unicode_minus'] = False

# 데이터 불러오기
rhum_df = pd.read_csv(r"C:\Users\aquae\Downloads\rhum_oct_nov_dec_avg_1991_2019.csv")
soi_df = pd.read_csv(r"C:\Users\aquae\Downloads\monthly_anomaly_by_year.csv", index_col=0)
dmi_df_raw = pd.read_excel(r"C:\Users\aquae\Downloads\DMI_1991_2020_OND_transposed (1).xlsx", index_col=0)

# SOI 전처리 (월 → 숫자)
month_str_to_int = {'Jan': 1, 'Feb': 2, 'Mar': 3, 'Apr': 4, 'May': 5, 'Jun': 6,
                    'Jul': 7, 'Aug': 8, 'Sep': 9, 'Oct': 10, 'Nov': 11, 'Dec': 12}
soi_long = soi_df.reset_index().melt(id_vars='index', var_name='month', value_name='soi')
soi_long.rename(columns={'index': 'year'}, inplace=True)
soi_long['month'] = soi_long['month'].map(month_str_to_int)
soi_long['year'] = soi_long['year'].astype(int)

# RHUM 및 SOI에서 OND만 선택
rhum_ond = rhum_df[rhum_df['month'].isin([10, 11, 12])]
soi_ond = soi_long[soi_long['month'].isin([10, 11, 12])]

# DMI 월별 → long형 변환 + month 이름 → 숫자
dmi_df_raw['year'] = dmi_df_raw.index
dmi_long = dmi_df_raw.reset_index().melt(id_vars='year', var_name='month', value_name='dmi')
dmi_long['month'] = dmi_long['month'].map({'October': 10, 'November': 11, 'December': 12})

# 병합
merged_monthly = pd.merge(pd.merge(rhum_ond, soi_ond, on=['year', 'month']), dmi_long, on=['year', 'month'])

# 잔차 계산 (SOI → avg_rhum 회귀선 기준)
slope, intercept = np.polyfit(merged_monthly['soi'], merged_monthly['avg_rhum'], 1)
merged_monthly['residual'] = merged_monthly['avg_rhum'] - (slope * merged_monthly['soi'] + intercept)

# 시각화 (월별 개별 plot)
g = sns.lmplot(data=merged_monthly, x='dmi', y='residual',
               col='month', col_order=[10, 11, 12],
               height=5, aspect=1,
               scatter_kws={'s': 80, 'edgecolor': 'black'},
               line_kws={'color': 'black'},
               ci=95)

month_labels = {10: 'October', 11: 'November', 12: 'December'}
for ax, month in zip(g.axes.flat, [10, 11, 12]):
    ax.set_title(month_labels[month])

g.set_axis_labels("DMI (IOD 지수)", "SOI–상대습도 회귀선 잔차")
plt.tight_layout()
plt.show()
