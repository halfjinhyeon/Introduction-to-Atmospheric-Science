# 2025년 기말발표 원본

2025년 1학기 「대기과학입문」 10조 기말발표 **"북동몬순의 엘니뇨–라니냐 시기별 경향성 분석"**에 쓴 자료입니다.
코드와 그림은 당시 그대로 두었고, 폴더 이름만 정리했습니다.

## 구성

| 폴더 | 작성일 | 내용 |
|---|---|---|
| [`docs/`](docs) | 6.19–6.20 | 중간발표 정리와 피드백(`중간발표 분석.pdf`), 기말 주제 선정 메모(`기말발표.pdf`) |
| [`1_case_2015_vs_2020/temperature/`](1_case_2015_vs_2020/temperature) | 6.19–6.21 | 2015년(엘니뇨)과 2020년(라니냐) 10–12월 지표면 온도: 연도별 애니메이션, 두 해의 차이 애니메이션, 10일 평균 그래프 |
| [`1_case_2015_vs_2020/humidity_wind/`](1_case_2015_vs_2020/humidity_wind) | 6.20–6.21 | 같은 두 해의 상대습도와 바람: 연도별 애니메이션, 차이 애니메이션, 10일 평균 그래프 |
| [`2_soi_vs_humidity/v1_prototype/`](2_soi_vs_humidity/v1_prototype) | 6.20 | SOI–상대습도 산점도 첫 시도 |
| [`2_soi_vs_humidity/v2/`](2_soi_vs_humidity/v2) | 6.21 | ENSO 위상과 월별로 나눈 산점도 (r = 0.04) |
| [`2_soi_vs_humidity/v3_final/`](2_soi_vs_humidity/v3_final) | 6.21 | 발표에 쓴 최종 산점도 (r = 0.44) |
| [`3_iod/`](3_iod) | 6.23 | SOI–상대습도 회귀의 잔차와 IOD(DMI)의 관계, NOAA DMI 원자료 |

발표 대본(`.hwpx`)은 조원 이름이 들어 있어 올리지 않았습니다.

## 실행하려면

스크립트는 작성자 PC의 `Downloads` 폴더에 있던 자료를 절대 경로로 읽습니다. 다시 실행하려면 경로를 바꾸고 아래 자료를 받아야 합니다.

- NCEP/NCAR 재분석 1 일자료: `tmp.0-10cm.gauss.YYYY.nc`, `rhum.sig995.YYYY.nc`, `uwnd.sig995.YYYY.nc`, `vwnd.sig995.YYYY.nc` ([NOAA PSL](https://psl.noaa.gov/data/gridded/data.ncep.reanalysis.html))
- `rhum_oct_nov_dec_avg_1991_2019.csv`, `monthly_anomaly_by_year.csv`: 사본이 [`../2026_reanalysis/data/original`](../2026_reanalysis/data/original)에 있습니다.

## 재분석에서 확인한 문제

자세한 내용과 근거는 [`../2026_reanalysis`](../2026_reanalysis)의 1.2절에 있습니다.

- **핵심 상관계수.** `v3_final/산점도 3차.py`는 29개 연도 중 9개를 설명 없이 뺍니다. 전체 자료로는 r = 0.04이고, 9개 연도를 무작위로 2만 번 빼도 0.44는 나오지 않습니다.
- **변수.** 몬순을 강수가 아니라 2.5° 격자점 2개(10°N·12.5°N, 80°E)의 상대습도로 쟀습니다. "기온"으로 쓴 `tmp.0-10cm`은 지하 0–10 cm 토양 온도입니다.
- **사례 연도.** 강수로 보면 2015년(엘니뇨)이 2020년(라니냐)보다 습했습니다.
- **IOD 분석.** r = 0.04인 회귀선의 잔차를 썼고, ENSO와 IOD가 함께 움직이는 점(SOI–DMI r = −0.50)을 다루지 않았습니다.
- **코드.** `temperature/북동몬순기 2015년(엘니뇨) 온도.py`는 정의되지 않은 변수(`quiver`, `skip`) 때문에 실행되지 않습니다. 윤년인 2020년에 2015년과 같은 날짜 번호(273–364)를 써서 하루씩 어긋납니다. 차이 애니메이션의 색 범위가 전지구 최댓값 기준이라 인도 부근의 차이가 거의 보이지 않습니다.
