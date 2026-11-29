# 포스터와 그 틀

포스터 두 장과, 같은 양식으로 새 포스터를 만들 때 쓰는 틀입니다.
HTML과 CSS로 조판하고 헤드리스 Chrome으로 PNG와 PDF를 만듭니다. 파워포인트 없이 코드만으로 다시 만들 수 있고, 숫자가 바뀌면 그림과 포스터를 다시 뽑으면 됩니다.

| | 1부 · 발표 내용 다시 계산 | 2부 · 강수로 다시 분석 |
|---|---|---|
| 원본 (4800 × 3600 px) | [poster1_presentation.png](poster1_presentation.png) | [poster2_reanalysis.png](poster2_reanalysis.png) |
| PDF | [poster1_presentation.pdf](poster1_presentation.pdf) | [poster2_reanalysis.pdf](poster2_reanalysis.pdf) |
| 조판 | [poster1_presentation.html](poster1_presentation.html) | [poster2_reanalysis.html](poster2_reanalysis.html) |
| 그림 코드 | [make_figures_presentation.py](make_figures_presentation.py) | [make_figures_reanalysis.py](make_figures_reanalysis.py) |

## 파일

| 파일 | 역할 |
|---|---|
| `poster.css` | 두 장이 함께 쓰는 양식: 머리띠, 핵심 수치, 4단 본문, 결론 상자, 표 |
| `style.py` | 그림 양식: 글꼴, 색, 크기 단위, 지도 틀 |
| `make_figures_*.py` | 포스터용 그림을 `assets/`에 만듭니다 |
| `render.py` | HTML을 PNG(2배 해상도와 README용)와 PDF로 만듭니다 |
| `check_layout.py` | 각 단이 바닥을 넘는지, 글꼴과 그림이 제대로 읽혔는지 잽니다 |

## 규격

- 포스터는 2400 × 1800 px(4:3, 인쇄하면 48 × 36인치)입니다. 본문은 폭 556 px인 단 네 개입니다.
- 그림은 단의 폭에 맞춰 556 px로 그리고 2배 해상도로 저장합니다. `style.figure(높이)`가 이 크기를 잡아 줍니다.
- 그림 안의 글자 크기는 `숫자 * PX`로 적습니다. 그러면 포스터 위에서 그 숫자만큼의 px로 보입니다. 본문 18.5 px에 맞춰 그림의 글자는 12–15 px로 했습니다.
- 색의 뜻은 두 장에서 같습니다. 주황은 엘니뇨, 파랑은 라니냐, 청록은 강조하는 대상입니다.

## 새 포스터를 만드는 순서

1. `poster1_presentation.html`을 복사해 제목, 저자, 핵심 수치 네 개를 바꿉니다.
2. 절마다 주장 하나와 그림 하나를 둡니다. 본문은 그림이 보여 주는 것을 숫자와 함께 서너 문장으로 적습니다.
3. `make_figures_presentation.py`를 본떠 그림을 그립니다. 그림마다 높이를 px로 정합니다.
4. 렌더링하고 단의 높이를 잽니다.

   ```
   python poster/render.py 1
   python poster/check_layout.py 1
   ```

   `check_layout.py`는 단마다 남은 높이를 px로 알려 줍니다. 음수면 넘친 것이니 글을 줄이거나 그림 높이를 낮추고, 한 단만 많이 남으면 그 단의 그림을 키웁니다.
5. PNG를 확대해 글자 겹침, 잘린 범례, 축 이름을 눈으로 확인합니다. 레이아웃 검사는 그림 안쪽의 문제를 잡지 못합니다.

## 내용을 짤 때의 규칙

- 머리의 핵심 수치는 포스터를 3초 본 사람이 가져갈 숫자 네 개입니다. 숫자마다 무엇의 값인지 한두 줄로 적습니다.
- 결론은 주장마다 맞음·일부·아님을 적은 표로 끝냅니다(1부의 9절).
- 한계를 적습니다.
- 그림 설명에는 자료, 기간, 기호의 뜻을 적습니다.

## 준비물

- Python 패키지는 [`../2026_reanalysis/requirements.txt`](../2026_reanalysis/requirements.txt)에 있습니다.
- 글꼴은 [Pretendard](https://github.com/orioncactus/pretendard)입니다. 설치되어 있지 않으면 다른 한글 글꼴로 바뀌어 줄바꿈이 달라집니다.
- Chrome이나 Edge가 필요합니다.
- `assets/yonsei_logo.svg`는 연세대학교의 상징입니다. 다른 소속이라면 자기 기관의 로고로 바꾸고, 그 기관의 사용 규정을 확인하세요.
