# ENSO·IOD와 인도 북동몬순 강수 — 2025년 기말발표의 재분석

작성: 2026-11-27 · 분석 기간: 1901–2025 (주 분석 1951–2025) · 코드: `src/`, 그림: `figures/` · 원 연구: [`../2025_original`](../2025_original) · 발표 내용 다시 계산: [`../2025_revisited`](../2025_revisited) · 포스터: [`../poster`](../poster)

---

## 요약

2025년 1학년 기말발표("북동몬순의 엘니뇨-라니냐 시기별 경향성 분석")를 실제 강수 자료와 장기 재분석 자료로 처음부터 다시 분석했다.

1. **타밀나두의 북동몬순(10–12월) 강수는 ENSO와 거의 무관하다.** 1951–2025년 상관은 r = +0.14 (95% 신뢰구간 −0.09 ~ +0.35, p = 0.24)이다. 부호는 원 발표의 결론(라니냐 때 강화)과 반대지만, 통계적으로 0과 구별되지 않는다.
2. **이 관계는 시기에 따라 달라진다.** 20세기 전반(1901–1950)에는 r = +0.40으로 유의했고, 1989년 이후에는 r = +0.04, 2001년 이후에는 −0.11이다.
3. **같은 북동몬순 영역인 스리랑카는 ENSO 신호가 뚜렷하다** (r = +0.46). 인도 여름 몬순은 반대 부호로 강하다 (r = −0.58). 원 발표는 여름 몬순의 관계를 북동몬순에 그대로 옮겨 적용했다.
4. **타밀나두는 인도양 서쪽의 습윤 편차와 해양대륙의 건조 편차 사이 경계에 놓여 있다.** 엘니뇨 때 워커 순환이 동쪽으로 옮겨 가면서 동아프리카·스리랑카는 습해지고 필리핀·인도네시아·베트남 중부는 건조해지는데, 타밀나두 상공의 수증기 수렴은 변하지 않는다.
5. **IOD는 타밀나두 강수를 독립적으로 설명하지 못한다** (표준화 회귀계수 +0.03). 반면 동아프리카에서는 IOD가 지배적이다 (+0.70).
6. **사례 연도는 원 발표의 해석과 반대다.** 2015년(엘니뇨)은 평년보다 27–42% 많았고, 2020년(라니냐)은 평년 수준이었다.

---

## 1. 원 연구의 의도와 평가

### 1.1 의도

원 연구의 기획 메모와 대본에서 읽히는 질문은 세 가지다.

- 엘니뇨·라니냐는 인도 남동부의 북동몬순을 어떻게 바꾸는가?
- 그 관계는 30년 자료에서 통계적으로 확인되는가? (중간발표 피드백: "수학적 근거 부족", "단년 자료")
- ENSO로 설명되지 않는 부분을 IOD가 설명하는가?

이 재분석은 같은 세 질문을 유지하고, 변수·자료·방법을 바꿨다.

### 1.2 원 연구의 문제 (원자료로 재계산한 결과)

| 원 연구의 주장 | 재계산 결과 |
|---|---|
| SOI–상대습도 상관 r = 0.436 | 전체 29개 연도: r = +0.04 (p = 0.75). 9개 연도를 제외해야 0.44가 나온다 |
| 연도 단위로 보면 | OND 평균 29개: r = −0.09 |
| IOD의 "유의미한 영향" (r = 0.24, p = 0.026) | 이상치 1개 제외 시 p = 0.079, 연도 단위 p = 0.15 |
| "지역 평균" 상대습도 | 2.5° 격자점 2개(10°N·12.5°N, 80°E)의 평균 |
| "기온" | 지하 0–10 cm 토양 온도 |

![Fig. 2](figures/Fig02_original_reexamined.png)

**Fig. 2. 원 연구의 SOI–상대습도 분석 재검증.** (a) 원 연구의 산점도를 원자료로 다시 그린 것. 채운 점은 최종 분석에 남긴 20개 연도, 빈 마름모는 `산점도 3차.py`가 제외한 9개 연도의 월별 값이다. 실선은 전체, 점선은 제외 후 회귀선. (b) 29개 연도에서 무작위로 9개를 빼는 실험을 2만 번 반복했을 때의 r 분포. 가장 큰 값도 0.37로, 보고된 0.44에 미치지 못한다. (c) 같은 두 격자점의 OND 상대습도와 타밀나두 OND 강수량(1951–2025). 상대습도는 강수 변동의 22%만 설명한다.

제외된 9개 연도 중 7개는 가설과 반대 방향인 해였다. 제외 사실은 그림 제목(1991–2020)과 대본 어디에도 없다. 코드 쪽에서는 `북동몬순기 2015년(엘니뇨) 온도.py`가 정의되지 않은 변수 때문에 실행되지 않고, 윤년 처리로 2020년 자료가 하루 어긋나 있으며, 편차 영상의 색 범위가 전지구 최댓값(27 K) 기준이라 표시 영역의 신호(중앙값 1.2 K)가 보이지 않는다.

---

## 2. 자료와 방법

### 2.1 자료

| 자료 | 변수 | 해상도 | 기간 | 용도 |
|---|---|---|---|---|
| GPCC Full Data Monthly v2025 | 육지 강수(우량계) | 0.5° | 1891–2025 | 영역 평균 강수 지수, 지역 상관 지도 |
| GPCC v2020 기후값 | 육지 강수 | 0.25° | 장기 평균 | Fig. 1 지도 |
| GPCP v2.3 | 강수(위성+우량계) | 2.5° | 1979–2025 | 해양 포함 상관 지도·합성, 교차 검증 |
| CPC Unified Gauge | 일강수 | 0.5° | 1991–2020 | 사례 연도 누적 강수 |
| ERSSTv5 | 해수면 온도 | 2° | 1854– | Niño3.4, DMI, SST 합성 |
| NCEP/NCAR Reanalysis 1 | 바람, 연직 속도, 비습, 기압, 상대습도 | 2.5° | 1948– | 순환·수증기 수송 |
| CPC ONI, SOI | 지수 | – | 1950– | ENSO 위상 분류, 검증 |

모두 NOAA PSL·CPC 공개 배포본이며 `src/00_download.py`가 내려받는다(약 2.0 GB).

### 2.2 지수

- **북동몬순 강수 지수**: 타밀나두+푸두체리 행정 경계(Natural Earth) 안 GPCC 격자의 면적 가중 평균 OND 합계. 1991–2020년 평균은 483 mm (IMD 공식 평년값 443 mm).
- **ENSO**: ERSSTv5의 Niño3.4(5°S–5°N, 170°–120°W) OND 평균. 각 연도를 중심으로 한 30년 기후값에 대한 편차를 써서 온난화 추세를 제거했다(CPC ONI 방식). 공식 ONI와의 상관은 r = 0.995.
- **IOD**: DMI = 서극(50–70°E, 10°S–10°N) − 동극(90–110°E, 10°S–0°), SON 평균. NOAA DMI 표와의 상관은 r = 0.997.
- **위상 분류**: OND ONI ≥ +0.5 °C 엘니뇨(26년), ≤ −0.5 °C 라니냐(24년), 그 외 중립(25년). SON DMI ±0.4 °C로 양·음의 IOD.

### 2.3 통계

- 표본 단위는 **연도**다(n = 75). 같은 해의 10·11·12월을 독립 표본으로 합치지 않는다.
- 상관계수의 p값은 lag-1 자기상관으로 보정한 유효 표본수(Bretherton et al. 1999)로 계산하고, 신뢰구간은 연도를 재추출하는 부트스트랩(1만 회)으로 구했다.
- 지도의 유의성은 거짓 발견율 10%로 제어했다(Wilks 2016).
- 합성 차이는 Welch t 검정, ENSO와 IOD의 분리는 편상관과 표준화 다중회귀로 했다.
- 수증기 수송은 지표–300 hPa 연직 적분이며, 월평균의 곱으로 계산했으므로 월 이하 규모 요동의 기여는 빠져 있다.

---

## 3. 결과

### 3.1 북동몬순은 타밀나두 연강수량의 절반을 차지한다

![Fig. 1](figures/Fig01_climatology.png)

**Fig. 1. 연구 지역과 강수 기후값.** (a) 10–12월 강수량(GPCC 0.25°)과 850 hPa 바람(1991–2020 평균). 굵은 선은 타밀나두. (b) 연강수량 중 10–12월 비중. (c) 타밀나두와 전인도의 월별 강수량(1991–2020). 괄호 안 숫자는 해당 계절이 연강수량에서 차지하는 비중.

타밀나두는 연강수량의 49%를 10–12월에 받는다(IMD 평년값 기준 48%). 전인도 평균은 76%를 6–9월에 받는다. 두 지역은 우기가 다르므로, 여름 몬순에서 알려진 ENSO 관계를 그대로 가져올 수 없다.

### 3.2 타밀나두 강수와 ENSO: 약하고 유의하지 않은 양의 관계

![Fig. 3](figures/Fig03_timeseries.png)

**Fig. 3. 타밀나두 북동몬순 강수와 ENSO·IOD 지수.** (a) OND 강수 편차(1991–2020 평균 대비 %). 막대 색은 ENSO 위상, 삼각형은 IOD 위상. (b) Niño3.4(OND)와 DMI(SON). 점선은 ±0.5 °C.

연도 간 변동이 크다(변동계수 0.28). 가장 건조했던 2016년(−71%)은 ENSO 중립이었고, 가장 습했던 2005년(+73%)은 약한 라니냐였다.

![Fig. 4](figures/Fig04_scatter.png)

**Fig. 4. ENSO와 계절 강수의 관계 (1951–2025).** (a) 전인도 6–9월, (b) 타밀나두 10–12월, (c) 스리랑카 10–12월. 선은 회귀선, 음영은 95% 신뢰대. 대괄호는 부트스트랩 95% 신뢰구간.

| | r | 95% 신뢰구간 | p | 기울기 |
|---|---|---|---|---|
| 전인도 6–9월 | −0.58 | −0.70 ~ −0.43 | < 0.001 | −7.4 %/°C |
| 타밀나두 10–12월 | +0.14 | −0.09 ~ +0.35 | 0.24 | +3.4 %/°C |
| 스리랑카 10–12월 | +0.46 | +0.29 ~ +0.60 | < 0.001 | +10.5 %/°C |

분석 선택을 바꿔도 타밀나두의 결론은 같다(`data/processed/sensitivity.csv`).

| 바꾼 조건 (1951–2025) | r |
|---|---|
| 순위상관(Spearman) | +0.09 |
| 공식 ONI 사용 | +0.14 |
| −SOI 사용 | +0.03 |
| 선형 추세 제거 | +0.14 |
| 원 연구의 상자 영역(10–14°N, 78–81°E) | +0.12 |
| 타밀나두+케랄라+안드라프라데시 | +0.11 |
| GPCP 자료(1979–2025) | +0.18 |
| CPC 일강수 자료(1991–2020) | +0.08 |
| 2005·2016년 제외 | +0.16 |

어느 경우에도 유의하지 않다. 강한 엘니뇨 6개 연도(ONI ≥ 1.5)의 평균 편차는 +10%지만 범위가 −29% ~ +45%로 넓다.

### 3.3 관계는 시기에 따라 달라진다

![Fig. 5](figures/Fig05_nonstationarity.png)

**Fig. 5. ENSO–강수 상관의 시기별·월별 차이.** (a) 21년 이동 상관(1901–2025). 초록 음영은 타밀나두 곡선의 부트스트랩 90% 구간, 회색 띠는 유의하지 않은 범위(|r| < 0.43). (b) 1951–2025년 월별 강수와 Niño3.4(OND)의 상관. 선은 95% 신뢰구간.

| 기간 | 타밀나두 r | 스리랑카 r |
|---|---|---|
| 1901–1950 | +0.40 (p = 0.004) | – |
| 1951–1988 | +0.26 | – |
| 1977–2000 | +0.30 | +0.44 |
| 1989–2025 | +0.04 | – |
| 2001–2025 | −0.11 | +0.44 |
| 1901–2025 전체 | +0.24 (p = 0.007) | – |

타밀나두의 이동 상관이 유의한 구간은 전체 창의 14%이고 대부분 1940년 이전이다. 스리랑카는 56%, 전인도 여름 몬순은 93%의 창에서 유의하다. 선행연구와 같은 기간으로 맞추면 값이 비슷하다. 1951–2004년 이 연구 +0.27 대 Sreekala et al. (2012) +0.32, 1949–2008년 +0.22 대 Yadav (2012) +0.30. 차이는 2005년 이후 자료를 넣으면서 생긴다.

월별로는 타밀나두가 11월에만 약한 양의 관계(+0.20, p = 0.09)를 보이고 12월은 부호가 바뀐다(−0.08). 스리랑카는 10월(+0.49)이 가장 강하다.

### 3.4 공간 구조: 타밀나두는 경계에 있다

![Fig. 6](figures/Fig06_corr_maps.png)

**Fig. 6. OND 강수와 ENSO·IOD의 상관 (GPCP, 1979–2025).** (a) Niño3.4, (b) DMI, (c) DMI를 제거한 Niño3.4 편상관, (d) Niño3.4를 제거한 DMI 편상관. 점은 거짓 발견율 10%에서 유의한 격자. TN은 타밀나두, 번호 상자는 비교 영역.

엘니뇨 때 서인도양–동아프리카는 습해지고 해양대륙–필리핀–인도차이나는 건조해진다. 타밀나두는 두 영역 사이 0선 위에 있다(해당 격자 r = 0.00). ENSO와 IOD를 분리하면 역할이 나뉜다. ENSO 고유의 신호는 필리핀·서태평양에(c), IOD 고유의 신호는 동아프리카와 수마트라 남서쪽에(d) 남는다.

![Fig. 7](figures/Fig07_regional_corr.png)

**Fig. 7. 남인도·스리랑카 OND 강수와 Niño3.4의 상관 (GPCC 0.5°).** (a) 1951–2025, (b) 전반기, (c) 후반기, (d) Niño3.4를 제거한 DMI 편상관. 굵은 선은 타밀나두.

0.5° 해상도에서 보면 유의한 양의 상관은 스리랑카와 인도 최남단에만 있다. 타밀나두 내 격자의 평균 상관은 전반기 +0.20, 후반기 +0.01이고, 전체 기간에 유의한 격자는 7%다.

### 3.5 기작: 워커 순환의 이동과 수증기 수송

![Fig. 8](figures/Fig08_composites.png)

**Fig. 8. 엘니뇨 해(26년) − 라니냐 해(24년) OND 합성 차이.** (a) 해수면 온도(음영)와 해면 기압(등치선, hPa). (b) 강수(GPCP, 1979–)와 850 hPa 바람(p < 0.05인 곳만). (c) 연직 적분 수증기 수송(화살표)과 수렴(음영). (d) 영역별 육지 강수 평균 편차와 95% 신뢰구간.

![Fig. 9](figures/Fig09_walker.png)

**Fig. 9. 워커 순환의 변화 (엘니뇨 − 라니냐, OND).** (a) 5°S–5°N, (b) 5°–15°N 평균 경도–기압 단면. 음영은 상승 운동 차이(녹색이 상승), 등치선은 1991–2020 기후값, 화살표는 동서 바람과 연직 운동의 차이, 점은 유의한 격자. 초록 띠는 남인도 경도(77–82°E).

엘니뇨 때 일어나는 일은 다음과 같다.

- 중앙태평양에서 상승이 강해지고(500 hPa에서 +3.6 × 10⁻² Pa s⁻¹) 해양대륙에서 약해진다(−1.9). 서인도양에서는 다시 상승이 강해진다(+1.1).
- 적도 인도양에 동풍 편차가 생긴다. 남부 벵골만(5–15°N, 80–95°E)의 850 hPa 동서풍은 Niño3.4와 r = −0.55이고, 엘니뇨 해가 라니냐 해보다 1.5 m s⁻¹ 더 동풍이다.
- 그런데 타밀나두 상공의 수증기 수렴은 변하지 않는다(Niño3.4와 r = +0.03). 남인도 경도의 연직 운동 변화도 작다(+0.2 ~ +0.4). 동풍이 실어 온 수증기는 더 서쪽과 남쪽에서 수렴한다.

영역별 강수 합성(Fig. 8d)이 이를 뒷받침한다.

| 영역 | 엘니뇨 해 | 라니냐 해 |
|---|---|---|
| 타밀나두 | 0% | −5% |
| 스리랑카 | +16% | −10% |
| 동아프리카 | +27% | −31% |
| 말레이반도 | −2% | −1% |
| 베트남 중부 | −21% | +18% |
| 필리핀 | −21% | +21% |
| 인도네시아 | −11% | +6% |
| 호주 북부 | −26% | +20% |

타밀나두와 말레이반도만 두 위상의 신뢰구간이 겹친다. 둘 다 습윤 편차와 건조 편차의 경계에 있다.

### 3.6 IOD의 역할

![Fig. 10](figures/Fig10_iod.png)

**Fig. 10. IOD의 역할.** (a) Niño3.4와 DMI. 점의 색은 타밀나두 강수 편차. (b) 강수 = β₁·Niño3.4 + β₂·DMI의 표준화 계수와 부트스트랩 95% 신뢰구간. 오른쪽 숫자는 R². (c) ENSO–IOD 조합별 타밀나두 강수 편차. 굵은 가로선은 평균, 세로선은 95% 신뢰구간.

ENSO와 IOD는 r = +0.60으로 함께 움직인다. 원 연구처럼 한쪽의 잔차를 다른 쪽에 회귀시키면 이 겹침이 결과에 섞인다. 두 지수를 동시에 넣은 회귀에서 타밀나두의 계수는 Niño3.4 +0.12, DMI +0.03이고 R² = 0.02다. 같은 방법으로 동아프리카는 DMI +0.70(R² = 0.58), 필리핀은 Niño3.4 −0.68(R² = 0.60), 스리랑카는 Niño3.4 +0.34, DMI +0.21(R² = 0.24)이 나온다. 방법이 신호를 못 잡는 것이 아니라 타밀나두에 신호가 없는 것이다.

조합별로 보면(c) "엘니뇨+양의 IOD" 12개 연도의 평균은 −1%로 평년 수준이다. "라니냐+음의 IOD"는 +10%지만 6개 연도뿐이고 신뢰구간이 −17% ~ +42%다.

### 3.7 사례 연도 재검토: 2015년과 2020년

![Fig. 11](figures/Fig11_case_years.png)

**Fig. 11. 사례 연도.** (a) 타밀나두 누적 일강수(CPC). 음영은 1991–2020년의 10–90% 범위. (b) 원 연구가 쓴 두 격자점의 상대습도(11일 이동 평균)와 30년 평균 ± 1 표준편차. (c) 1951–2025년 ENSO 위상별 강수 편차. 가로선은 중앙값, 세로선은 사분위 범위.

| | GPCC | GPCP | CPC | IMD 발표 |
|---|---|---|---|---|
| 2015년 (엘니뇨) | 614 mm (+27%) | 649 mm (+33%) | 676 mm (+42%) | 약 +53% |
| 2020년 (라니냐) | 461 mm (−4%) | 494 mm (+1%) | 578 mm (+21%) | +6% |

자료마다 크기는 다르지만 방향은 같다. 2015년은 뚜렷하게 습했고 2020년은 평년 부근이었다. 원 연구는 "엘니뇨 때 건조, 라니냐 때 습윤"의 사례로 두 해를 골랐는데, 강수로 보면 반대다. 원 연구의 변수였던 상대습도는 두 해의 차이가 모든 날짜에서 30년 변동 폭(2 표준편차) 안에 있었다.

ENSO 위상별 분포(c)는 서로 겹친다(Kruskal–Wallis p = 0.38). 한 해씩 골라 비교하는 방식으로는 ENSO의 영향을 말할 수 없다.

---

## 4. 토의

### 4.1 원 연구의 결론과 무엇이 달라졌나

| 원 연구 | 재분석 |
|---|---|
| 라니냐 때 다습해져 북동몬순이 강화된다 | 타밀나두 강수는 ENSO와 유의한 관계가 없다. 부호는 약하게 반대다 |
| SOI–상대습도 r = 0.44 | 강수로 재면 r = +0.14, 최근 37년은 +0.04 |
| IOD가 유의미하게 조절한다 | 타밀나두에서는 독립 기여가 없다. 동아프리카·스리랑카에서는 뚜렷하다 |
| 2015년은 건조, 2020년은 습윤 | 2015년이 더 습했다 |

### 4.2 선행연구와의 관계

- 북동몬순 강수가 엘니뇨 때 늘어난다는 방향은 여러 연구가 보고했다(Ropelewski & Halpert 1987; Zubair & Ropelewski 2006; Kumar et al. 2007). 다만 인도 쪽 상관은 0.3 안팎으로 크지 않다(Sreekala et al. 2012; Yadav 2012; Sengupta & Nigam 2019).
- 1970년대 후반 이후 관계가 강해졌다는 보고(Kumar et al. 2007)와 2000년대 이후 다시 약해졌다는 보고(Rajeevan et al. 2012)가 모두 있다. 이 연구의 이동 상관(Fig. 5a)은 2025년까지 자료를 넣었을 때 약화가 이어지고 있음을 보여 준다.
- 스리랑카에서 ENSO와 IOD가 각각 기여한다는 결과는 Zubair et al. (2003)과 방향이 같다.
- Sengupta & Nigam (2019)은 엘니뇨 때 벵골만에 하층 고기압성 순환이 생겨 수증기가 유입된다고 설명한다. 이 연구에서도 동풍 편차는 확인되지만, 타밀나두 상공의 수렴 증가는 확인되지 않았다.

### 4.3 한계

- NCEP/NCAR 재분석 1은 2.5° 해상도의 오래된 자료다. 수증기 수송과 연직 운동은 ERA5로 다시 확인할 필요가 있다.
- 수증기 수송을 월평균의 곱으로 계산했다. 북동몬순 강수의 큰 부분을 차지하는 저기압·사이클론의 기여가 빠져 있다.
- 타밀나두 강수 지수는 GPCC 격자 평균이라 IMD 공식 통계와 절대값이 다르다(2015년 +27% 대 약 +53%).
- ENSO 위상을 OND 한 계절의 ONI로만 분류했다. 공식 정의는 5개 계절 연속 조건이 있다.
- 상관과 선형 회귀만 썼다. 비선형 반응이나 ENSO 유형(동태평양형·중앙태평양형) 차이는 다루지 않았다.
- 이동 상관은 창이 서로 겹치므로 유의한 창의 비율을 독립 검정처럼 해석할 수 없다.
- 관계가 최근 약해진 원인은 이 분석으로 밝히지 못했다.

---

## 5. 결론

타밀나두의 북동몬순 강수는 연도 간 변동이 크지만, 그 변동은 ENSO로도 IOD로도 설명되지 않는다(두 지수를 합친 설명력 2%). ENSO는 인도양–서태평양의 10–12월 강수를 크게 재배치하고, 타밀나두는 그 재배치의 경계에 있어 순 효과가 0에 가깝다. 원 연구가 찾으려 한 "엘니뇨·라니냐에 따른 북동몬순 경향성"은 타밀나두가 아니라 스리랑카·동아프리카·해양대륙에서 뚜렷하게 나타난다.

---

## 재현 방법

```
pip install -r requirements.txt
python run_all.py              # 내려받기(약 2 GB) → 전처리 → 그림 11장
python run_all.py --figs       # 그림만 다시 그리기 (내려받기·전처리를 한 번 마친 뒤)
python src/02_sensitivity.py   # 민감도 점검 표
```

- 실행 환경: Python 3.13, 패키지 버전은 `requirements.txt`.
- 원자료(`data/raw/`)와 큰 가공 자료(`data/processed/*.nc`)는 레포에 넣지 않았다. `run_all.py`가 NOAA에서 다시 받아 만든다. 지수 표 등 작은 CSV는 레포에 있다.
- Windows의 netCDF 라이브러리는 한글 등 비ASCII 경로의 파일을 직접 열지 못한다. `src/common.py`의 `open_nc`, `save_nc`가 이를 우회한다.
- Fig. 11(b)에 쓴 일별 상대습도(`data/processed/rh_box_daily.csv`)는 원 연구가 받아 둔 NCEP/NCAR 일자료에서 뽑았다. 그 원자료는 레포에 없으므로 이 CSV를 그대로 쓴다.

| 파일 | 내용 |
|---|---|
| `run_all.py` | 아래 스크립트를 차례로 실행 |
| `src/00_download.py` | NOAA 공개 자료 내려받기 |
| `src/01_preprocess.py` | 지수, 영역 평균 강수, 계절 평균장 계산 |
| `src/02_sensitivity.py` | 분석 선택에 대한 민감도 점검 |
| `src/common.py` | 경로, 그림 양식, 통계 함수, 영역 마스크 |
| `src/fig01–fig11_*.py` | 그림별 스크립트 |
| `data/processed/` | 가공 자료(지수 표, 영역 평균 강수, 민감도 표) |
| `data/original/` | 원 연구의 입력 CSV 사본 |
| `figures/` | PNG(400 dpi)와 벡터 PDF |

---

## 참고문헌

**북동몬순과 ENSO·IOD**

- Boyaj, A., Ashok, K., Ghosh, S., Devanand, A., & Dandu, G. (2018). The Chennai extreme rainfall event in 2015: The Bay of Bengal connection. *Climate Dynamics*, 50, 2867–2879. doi:10.1007/s00382-017-3778-7
- Kripalani, R. H., & Kumar, P. (2004). Northeast monsoon rainfall variability over south peninsular India vis-à-vis the Indian Ocean dipole mode. *Int. J. Climatol.*, 24, 1267–1282. doi:10.1002/joc.1071
- Krishna Kumar, K., Rajagopalan, B., & Cane, M. A. (1999). On the weakening relationship between the Indian monsoon and ENSO. *Science*, 284, 2156–2159. doi:10.1126/science.284.5423.2156
- Kumar, P., Rupa Kumar, K., Rajeevan, M., & Sahai, A. K. (2007). On the recent strengthening of the relationship between ENSO and northeast monsoon rainfall over South Asia. *Climate Dynamics*, 28, 649–660. doi:10.1007/s00382-006-0210-0
- Rajeevan, M., Unnikrishnan, C. K., Bhate, J., Niranjan Kumar, K., & Sreekala, P. P. (2012). Northeast monsoon over India: variability and prediction. *Meteorol. Appl.*, 19, 226–236. doi:10.1002/met.1322
- Ropelewski, C. F., & Halpert, M. S. (1987). Global and regional scale precipitation patterns associated with the El Niño/Southern Oscillation. *Mon. Wea. Rev.*, 115, 1606–1626.
- Saji, N. H., Goswami, B. N., Vinayachandran, P. N., & Yamagata, T. (1999). A dipole mode in the tropical Indian Ocean. *Nature*, 401, 360–363. doi:10.1038/43854
- Sengupta, A., & Nigam, S. (2019). The northeast winter monsoon over the Indian subcontinent and Southeast Asia: evolution, interannual variability, and model simulations. *J. Climate*, 32, 231–249. doi:10.1175/JCLI-D-18-0034.1
- Sreekala, P. P., Rao, S. V. B., & Rajeevan, M. (2012). Northeast monsoon rainfall variability over south peninsular India and its teleconnections. *Theor. Appl. Climatol.*, 108, 73–83. doi:10.1007/s00704-011-0513-x
- Yadav, R. K. (2012). Why is ENSO influencing Indian northeast monsoon in the recent decades? *Int. J. Climatol.*, 32, 2163–2180. doi:10.1002/joc.2430
- Zubair, L., Rao, S. A., & Yamagata, T. (2003). Modulation of Sri Lankan Maha rainfall by the Indian Ocean Dipole. *Geophys. Res. Lett.*, 30, 1063. doi:10.1029/2002GL015639
- Zubair, L., & Ropelewski, C. F. (2006). The strengthening relationship between ENSO and northeast monsoon rainfall over Sri Lanka and southern India. *J. Climate*, 19, 1567–1575. doi:10.1175/JCLI3670.1 (초록만 확인)

**계절 통계**

- IMD (2021). Monthly Weather Review for December 2020 (보도자료, 2021-01-07). 2020년 타밀나두 +6%.
- Raj, Y. E. A., Balachandran, S., Amudha, B., & Geetha, B. (2025). Understanding and prediction of Indian Northeast Monsoon over the years. *Mausam*, 76, 139–162. doi:10.54302/mausam.v76i1.6452. 타밀나두 평년값 443.3 mm.
- 2015년 타밀나두 "+53%"는 첸나이 지역기상센터 발표를 인용한 언론 보도(PTI, 2015-12-31)에 따른 값이다.

**자료와 방법**

- Adler, R. F., et al. (2018). The Global Precipitation Climatology Project (GPCP) Monthly Analysis (New Version 2.3) and a review of 2017 global precipitation. *Atmosphere*, 9, 138. doi:10.3390/atmos9040138
- Bretherton, C. S., Widmann, M., Dymnikov, V. P., Wallace, J. M., & Bladé, I. (1999). The effective number of spatial degrees of freedom of a time-varying field. *J. Climate*, 12, 1990–2009.
- Chen, M., et al. (2008). Assessing objective techniques for gauge-based analyses of global daily precipitation. *J. Geophys. Res.*, 113, D04110. doi:10.1029/2007JD009132
- Huang, B., et al. (2017). Extended Reconstructed Sea Surface Temperature, Version 5 (ERSSTv5): upgrades, validations, and intercomparisons. *J. Climate*, 30, 8179–8205. doi:10.1175/JCLI-D-16-0836.1
- Kalnay, E., et al. (1996). The NCEP/NCAR 40-Year Reanalysis Project. *Bull. Amer. Meteor. Soc.*, 77, 437–471.
- Schneider, U., et al. (2014). GPCC's new land surface precipitation climatology based on quality-controlled in situ data and its role in quantifying the global water cycle. *Theor. Appl. Climatol.*, 115, 15–40. doi:10.1007/s00704-013-0860-x. 사용한 파일은 NOAA PSL 배포 Full Data Monthly v2025(0.5°)이며, 해당 버전의 공식 인용 문구는 확인하지 못했다.
- Wilks, D. S. (2016). "The stippling shows statistically significant grid points": How research results are routinely overstated and overinterpreted, and what to do about it. *Bull. Amer. Meteor. Soc.*, 97, 2263–2273. doi:10.1175/BAMS-D-15-00267.1
- Xie, P., et al. (2007). A gauge-based analysis of daily precipitation over East Asia. *J. Hydrometeor.*, 8, 607–626. doi:10.1175/JHM583.1
