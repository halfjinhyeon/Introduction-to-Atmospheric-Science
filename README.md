<div align="center">

<h1><code>Introduction to Atmospheric Science</code></h1>

연세대학교 「대기과학입문」(2025년 1학기) 기말발표 자료와, 그 발표를 2026년에 다시 분석한 결과입니다.

<a href="poster/poster.png"><img src="poster/poster_web.png" alt="학술 포스터: 엘니뇨는 남인도의 북동몬순을 바꾸는가?" width="100%"></a>

<sub>포스터를 누르면 원본 크기(4800 × 3600 px)로 열립니다 · <a href="poster/poster.pdf">PDF</a></sub>

</div>

## 요약

2025년 기말발표는 "라니냐 해에 다습해져 남인도 북동몬순이 강화된다"고 결론지었습니다.
1901–2025년 강수 자료와 재분석 자료로 다시 확인한 결과는 다음과 같습니다.

| 질문 | 결과 |
|---|---|
| ENSO와 타밀나두 10–12월 강수는 관련 있는가 | r = +0.14, p = 0.24 (1951–2025). 유의하지 않음 |
| 같은 방법으로 다른 지역은 | 스리랑카 10–12월 r = +0.46, 인도 전체 6–9월 r = −0.58 |
| 관계는 시기에 따라 달라지는가 | 1901–1950년 r = +0.40 → 1989–2025년 r = +0.04 |
| IOD를 더하면 | ENSO와 IOD를 함께 넣어도 R² = 0.02 |
| 2025년 발표의 r = 0.44는 | 29년 중 9년을 뺀 값. 전체 자료로는 0.04 |

ENSO는 인도양–서태평양의 10–12월 강수를 크게 재배치하지만, 타밀나두는 습윤 편차와 건조 편차의 경계에 있어 순 효과가 0에 가깝습니다.
자세한 내용은 [재분석 보고서](2026_reanalysis)에 있습니다.

## 구성

```
├── poster/            학술 포스터 (PNG, PDF, 만드는 코드)
├── 2025_original/     2025년 기말발표 원본: 코드, 그림, 애니메이션, 발표 자료
└── 2026_reanalysis/   재분석: 보고서(README), 코드, 그림 11장, 가공 자료
```

| 폴더 | 내용 |
|---|---|
| [`poster/`](poster) | `poster.html`을 헤드리스 Chrome으로 렌더링한 포스터. 그림은 `make_figures.py`가 그립니다. |
| [`2025_original/`](2025_original) | 2025년 6월에 만든 발표 자료를 그대로 보존했습니다. 재분석에서 찾은 문제도 정리했습니다. |
| [`2026_reanalysis/`](2026_reanalysis) | 실제 강수(GPCC, GPCP, CPC)와 해수면 온도(ERSSTv5), 재분석(NCEP/NCAR) 자료로 처음부터 다시 분석했습니다. |

## 실행

```
pip install -r 2026_reanalysis/requirements.txt
python 2026_reanalysis/run_all.py    # 자료 내려받기(약 2 GB) → 전처리 → 그림 11장
python poster/make_figures.py        # 포스터용 그림
python poster/render.py              # 포스터 PNG·PDF (Chrome 또는 Edge 필요)
```

포스터 글꼴은 [Pretendard](https://github.com/orioncactus/pretendard)입니다. 설치되어 있지 않으면 다른 한글 글꼴로 대체됩니다.

## 자료

| 자료 | 제공 | 용도 |
|---|---|---|
| GPCC Full Data Monthly v2025 (0.5°) | DWD / NOAA PSL | 육지 강수 |
| GPCP v2.3 | NOAA PSL | 해양 포함 강수 |
| CPC Unified Gauge-Based Daily | NOAA PSL | 일강수 |
| ERSSTv5 | NOAA PSL | Niño3.4, DMI |
| NCEP/NCAR Reanalysis 1 | NOAA PSL | 바람, 연직 속도, 수증기, 기압 |
| ONI, SOI | NOAA CPC | ENSO 위상 검증 |
| Natural Earth | naturalearthdata.com | 행정 경계 |

모든 자료는 공개 배포본이며 `2026_reanalysis/src/00_download.py`가 내려받습니다.
