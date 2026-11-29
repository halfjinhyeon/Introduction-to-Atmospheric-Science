<div align="center">

<h1><code>Introduction to Atmospheric Science</code></h1>

대기과학 과제를 AI와 함께 할 때 참고하는 예시입니다.<br>
연세대학교 「대기과학입문」(2025년 1학기) 기말발표 하나를, 2026년에 AI와 다시 계산하고 재분석한 전 과정을 담았습니다.

</div>

## 이 레포는 누구를 위한 것인가

같은 수업이나 비슷한 과제를 하는 후배, 그리고 그 후배가 쓰는 AI를 위한 것입니다.
코드를 가져다 쓰라는 레포가 아닙니다. AI에게 과제를 맡길 때 **어떤 수준을 요구하고 무엇을 확인해야 하는지**를 실제 사례로 보여 줍니다.

- **고치기 전과 고친 뒤가 함께 있습니다.** 2025년에 만든 발표 원본과, 같은 질문을 다시 계산한 결과를 나란히 두었습니다.
- **AI가 읽을 지침이 있습니다.** [`AGENTS.md`](AGENTS.md)에 기준 14개와 작업 순서, 파일 지도를 적었습니다.
- **실제로 쓴 지시문이 있습니다.** 이 레포를 만들 때 AI에게 한 말을 순서대로 실었습니다.

## AI와 함께 쓰는 법

1. **과제 설명서를 채웁니다.** 제출물, 평가 기준, AI 사용 규정, 주제를 적는 틀이 [`guide/1_workflow.md`](guide/1_workflow.md)에 있습니다.
2. **AI에게 `AGENTS.md`와 함께 줍니다.** 링크를 주거나, 파일을 첨부하거나, 레포를 복제해 코딩 에이전트로 엽니다.
3. **나눠서 지시합니다.** 기존 자료 평가 → 질문 정리 → 자료와 분석 → 그림과 발표 자료 → 점검 순서입니다.

처음에는 이렇게 시작하면 됩니다.

```
아래 레포의 AGENTS.md를 먼저 읽고 그 기준을 따라라.
https://github.com/halfjinhyeon/Introduction-to-Atmospheric-Science
이 레포는 참고용 예시다. 주제와 수치는 가져오지 말고 기준, 작업 순서, 형식만 가져와라.

[과제 설명서를 여기에 붙입니다]

먼저 내 주제를 검증할 수 있는 주장 3–5개로 바꾸고, 주장마다 필요한 자료를 표로 적어라.
분석은 내가 고른 뒤에 시작한다.
```

수업의 AI 사용 규정을 먼저 확인하고, AI를 쓴 부분은 결과물에 밝히세요.

## 안내서

| 문서 | 내용 |
|---|---|
| [1. AI와 함께 과제하기](guide/1_workflow.md) | 이 레포를 만든 실제 지시 8개와 결과, 그 지시가 통한 이유, 그대로 쓸 수 있는 지시문 |
| [2. 사례집](guide/2_lessons.md) | 2025년 원본의 문제 9가지: 무슨 일이 있었고, 어떻게 드러났고, 어떻게 고쳤나 |
| [3. 제출 전 점검표](guide/3_checklist.md) | 질문, 자료, 분석, 그림, 글, 재현, 공개 전 확인 항목. AI에게 그대로 줄 수 있습니다 |
| [4. 공개 자료와 받는 법](guide/4_data.md) | 대기과학 공개 자료 목록, 받는 코드, 자주 걸리는 함정 |
| [AI용 지침](AGENTS.md) | AI가 먼저 읽는 파일 |
| [포스터 틀](poster/README.md) | 같은 양식으로 포스터를 만드는 순서 |

## 결과물

<table>
<tr>
<td width="50%" align="center" valign="top">
<a href="poster/poster1_presentation.png"><img src="poster/poster1_presentation_web.png" alt="학술 포스터 1부: 북동몬순의 엘니뇨–라니냐 시기별 경향성 분석"></a><br>
<b>1부 · 발표 내용 다시 계산</b><br>
<sub><a href="poster/poster1_presentation.pdf">PDF</a> · <a href="2025_revisited">분석 설명과 코드</a></sub>
</td>
<td width="50%" align="center" valign="top">
<a href="poster/poster2_reanalysis.png"><img src="poster/poster2_reanalysis_web.png" alt="학술 포스터 2부: 엘니뇨는 남인도의 북동몬순을 바꾸는가?"></a><br>
<b>2부 · 강수로 다시 분석</b><br>
<sub><a href="poster/poster2_reanalysis.pdf">PDF</a> · <a href="2026_reanalysis">재분석 보고서와 코드</a></sub>
</td>
</tr>
</table>

<sub>포스터를 누르면 원본 크기(4800 × 3600 px)로 열립니다.</sub>

2025년 발표의 결론은 "엘니뇨 해에는 고온·건조해 남인도 북동몬순이 약해지고, 라니냐 해에는 저온·다습해 강해진다"였습니다.
다시 계산하면 ENSO는 북동몬순의 순환을 분명히 바꾸지만(벵골만 해면기압과의 상관 +0.80), 타밀나두 해안의 기온·습도·강수에는 계절 평균 신호가 남지 않습니다(강수와의 상관 +0.14, p = 0.24).
엘니뇨 해에는 북동풍이 강해지고 트로프는 약해져, 두 효과가 서로 맞서기 때문입니다.

## 무엇이 달라졌나

| | 2025년 원본 | 1부 · 다시 계산 | 2부 · 재분석 |
|---|---|---|---|
| 질문 | 엘니뇨·라니냐 때 북동몬순이 어떻게 다른가 | 같은 질문, 같은 변수 | 같은 질문을 강수로, 다른 지역과 비교 |
| 몬순의 척도 | 상대습도, 토양 온도 | 관측소의 기온·상대습도와 강수 | 강수 |
| 자료 | 재분석 격자점 2개 | 관측소 2곳, ERA5, 재분석, 우량계 | 강수 자료 3종, 해수면 온도, 재분석 |
| 표본 | 두 해, 그리고 29년 중 20년 | 30년 전부, 47년으로 확인 | 75년, 125년으로 확인 |
| 검정 | 상관계수 | 연도 단위 부트스트랩 신뢰구간 | 유효 표본수 보정, 부트스트랩, FDR |
| 결론 | 라니냐 때 몬순 강화 (r = 0.44) | 주장 6개 중 맞음 2, 일부 2, 아님 2 | 타밀나두 강수는 ENSO와 유의한 관계가 없음 |
| 재현 | 개인 PC의 파일을 직접 읽음 | `run_all.py` 하나로 실행 | `run_all.py` 하나로 실행 |

차이가 어떻게 생겼는지는 [사례집](guide/2_lessons.md)에 있습니다.

## 하려는 일에 따라 볼 곳

| 하려는 일 | 볼 곳 |
|---|---|
| AI에게 과제를 맡기기 시작한다 | [`guide/1_workflow.md`](guide/1_workflow.md) |
| 이미 만든 자료에 문제가 없는지 본다 | [`guide/2_lessons.md`](guide/2_lessons.md), [`guide/3_checklist.md`](guide/3_checklist.md) |
| 자료를 찾고 받는다 | [`guide/4_data.md`](guide/4_data.md), 각 폴더의 `src/00_download.py` |
| 상관, 신뢰구간, 합성 차이를 계산한다 | [`2025_revisited/src/lib.py`](2025_revisited/src/lib.py), [`2026_reanalysis/src/common.py`](2026_reanalysis/src/common.py) |
| 논문 형식의 그림을 그린다 | [`2026_reanalysis/src/`](2026_reanalysis/src)의 `fig01`–`fig11` |
| 보고서를 쓴다 | [`2026_reanalysis/README.md`](2026_reanalysis/README.md) |
| 포스터를 만든다 | [`poster/README.md`](poster/README.md) |

## 폴더 구성

```
├── AGENTS.md          AI용 지침 (CLAUDE.md는 이 파일을 가리킵니다)
├── guide/             안내서 4편
├── poster/            학술 포스터 두 장과 그 틀
├── 2025_original/     고치기 전: 2025년 기말발표의 코드, 그림, 애니메이션
├── 2025_revisited/    고친 뒤 1부: 발표의 주장을 새 자료로 다시 계산
└── 2026_reanalysis/   고친 뒤 2부: 강수로 범위를 넓힌 재분석 (보고서, 그림 11장)
```

## 실행

```
pip install -r 2026_reanalysis/requirements.txt

python 2025_revisited/run_all.py              # 1부: 자료 내려받기(약 110 MB) → 전처리 → 통계
python 2026_reanalysis/run_all.py             # 2부: 자료 내려받기(약 2 GB) → 전처리 → 그림 11장

python poster/make_figures_presentation.py    # 1부 포스터의 그림
python poster/make_figures_reanalysis.py      # 2부 포스터의 그림
python poster/render.py                       # 포스터 PNG·PDF (Chrome 또는 Edge 필요)
python poster/check_layout.py                 # 각 단이 넘치지 않는지 확인
```

1부의 가공 자료는 레포에 들어 있어 내려받기 없이 통계와 포스터 그림을 바로 만들 수 있습니다.

## 자료

| 자료 | 제공 | 쓴 곳 |
|---|---|---|
| Global Summary of the Day (GSOD) | NOAA NCEI | 1부: 관측소 기온·이슬점 |
| ERA5 | Copernicus C3S (Open-Meteo 아카이브 API) | 1부: 기온·상대습도 교차 확인 |
| NCEP/NCAR Reanalysis 1 | NOAA PSL | 1부: 일별 지표·850 hPa 장. 2부: 월별 바람, 연직 속도, 수증기 |
| CPC Unified Gauge-Based Daily | NOAA PSL | 일강수 |
| GPCC Full Data Monthly v2025, GPCP v2.3 | DWD / NOAA PSL | 2부: 월강수 |
| ERSSTv5 | NOAA PSL | 2부: Niño3.4, DMI |
| SOI, ONI, DMI | NOAA CPC | ENSO와 IOD 지수 |
| Natural Earth | naturalearthdata.com | 행정 경계 |

## 만든 방식과 사용 조건

- **2025년 원본**은 2025년 1학기 「대기과학입문」 10조의 기말발표 자료입니다. 고치지 않고 보존했습니다.
- **2026년 작업**(다시 계산, 재분석, 포스터, 안내서)은 반진현이 방향과 범위를 정하고 Claude Code(Anthropic)가 코드, 자료 수집, 통계, 그림, 글을 만들었습니다. 모든 수치는 레포의 코드로 다시 계산할 수 있습니다.
- **코드**는 [MIT 라이선스](LICENSE)입니다.
- **글, 그림, 포스터**(`guide/`, `poster/`, `2025_revisited/`, `2026_reanalysis/`와 이 문서)는 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.ko)입니다. 출처를 밝히면 고쳐 쓸 수 있습니다. `2025_original/`은 조의 발표 자료라 참고용으로만 둡니다.
- 연세대학교 로고는 연세대학교의 것이고, 자료는 각 제공 기관의 조건을 따릅니다.
