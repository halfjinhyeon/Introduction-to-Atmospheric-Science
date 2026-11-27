# -*- coding: utf-8 -*-
"""
02_sensitivity.py — 분석 선택(지수, 영역, 자료, 기간, 추세 제거, 상관 방법)을 바꿔도
타밀나두 북동몬순–ENSO 관계의 결론이 유지되는지 점검한다. 결과는 data/processed/sensitivity.csv.
"""
import numpy as np
import pandas as pd

import common as cm
from common import PROC

rows = []


def add(label, x, y, method="pearson"):
    d = pd.concat([x, y], axis=1).dropna()
    t = cm.corr_test(d.iloc[:, 0], d.iloc[:, 1], method)
    lo, hi = cm.boot_ci(d.iloc[:, 0], d.iloc[:, 1]) if method == "pearson" else (np.nan, np.nan)
    rows.append(dict(case=label, period=f"{d.index.min()}-{d.index.max()}", n=t["n"], r=round(t["r"], 3),
                     ci_lo=round(lo, 3), ci_hi=round(hi, 3), p=round(t["p"], 4)))


full = cm.load_all(1901)
df = cm.load_all()

# 기준 설정
add("BASELINE: Tamil Nadu (GPCC) vs Nino3.4 OND", df.n34_ond, df.nemr_tn)
# 상관 방법
add("Spearman rank correlation", df.n34_ond, df.nemr_tn, "spearman")
# ENSO 지수
add("ENSO index: official CPC ONI (OND)", df.oni_ond, df.nemr_tn)
add("ENSO index: Nino3.4, fixed 1991-2020 base", df.n34_fixed_ond, df.nemr_tn)
add("ENSO index: -SOI (CPC, OND)", -df.soi_ond, df.nemr_tn)
# 추세 제거
dt = pd.DataFrame({"x": cm.detrend(df.n34_ond.values), "y": cm.detrend(df.nemr_tn.values)}, index=df.index)
add("Both series linearly detrended", dt.x, dt.y)
# 영역 정의
add("Region: original box 10-14N, 78-81E", df.n34_ond, df.nemr_box)
add("Region: TN + Kerala + Andhra Pradesh", df.n34_ond, df.nemr_sp)
# 강수 자료
add("Rainfall data: GPCP (satellite + gauge)", df.n34_ond, df.nemr_gpcp)
add("Rainfall data: CPC daily gauge", df.n34_ond, df.nemr_cpc)
# 기간
for a, b in ((1901, 1950), (1951, 1988), (1989, 2025), (1979, 2025), (1901, 2025)):
    d = full.loc[a:b]
    add(f"Period {a}-{b}", d.n34_ond, d.nemr_tn)
# 로그 변환(강수의 오른쪽 꼬리 완화)
add("log(rainfall)", df.n34_ond, np.log(df.nemr_tn))
# 극단 연도 제외
ex = df.drop(index=[2005, 2016])
add("Excluding 2005 and 2016 (extremes)", ex.n34_ond, ex.nemr_tn)
# IOD
add("IOD: DMI (SON) vs Tamil Nadu", df.dmi_son, df.nemr_tn)
add("IOD: DMI (OND) vs Tamil Nadu", df.dmi_ond, df.nemr_tn)
# 비교: 스리랑카, 전인도 여름
add("Sri Lanka OND vs Nino3.4 OND", df.n34_ond, df.sri_lanka)
add("All-India JJAS vs Nino3.4 JJAS", df.n34_jjas, df.ismr)

out = pd.DataFrame(rows)
out.to_csv(PROC / "sensitivity.csv", index=False)
with pd.option_context("display.width", 200, "display.max_colwidth", 60):
    print(out.to_string(index=False))

# 강한 엘니뇨(ONI >= 1.5)만 보면?
strong = df[df.oni_ond >= 1.5]
base = df.loc[cm.BASE[0]:cm.BASE[1], "nemr_tn"].mean()
print("\nStrong El Nino years (ONI OND >= 1.5):",
      {int(y): round(100 * (v / base - 1)) for y, v in strong.nemr_tn.items()},
      f"mean {100 * (strong.nemr_tn.mean() / base - 1):+.0f}% (n={len(strong)})")
strong_la = df[df.oni_ond <= -1.0]
print("Strong La Nina years (ONI OND <= -1.0):",
      {int(y): round(100 * (v / base - 1)) for y, v in strong_la.nemr_tn.items()},
      f"mean {100 * (strong_la.nemr_tn.mean() / base - 1):+.0f}% (n={len(strong_la)})")
# 강수량 자료 간 사례 연도 비교
print("\n2015 / 2020 OND totals (mm):",
      {c: (round(df.loc[2015, c]), round(df.loc[2020, c])) for c in ("nemr_tn", "nemr_gpcp", "nemr_cpc")})
print("1991-2020 means (mm):", {c: round(df.loc[1991:2020, c].mean()) for c in ("nemr_tn", "nemr_gpcp", "nemr_cpc")})
