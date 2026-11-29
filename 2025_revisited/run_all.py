# -*- coding: utf-8 -*-
"""
run_all.py — 2025년 기말발표를 다시 계산하는 전 과정을 순서대로 실행한다.

    python 2025_revisited/run_all.py                  # 내려받기(약 20분, 110 MB) → 전처리 → 통계
    python 2025_revisited/run_all.py --skip-download  # 이미 받은 자료로 전처리와 통계만

포스터 그림은 그 뒤에 poster/make_figures_presentation.py 로 만든다.
"""
from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path

SRC = Path(__file__).resolve().parent / "src"
STEPS = ["00_download.py", "01_preprocess.py", "02_analysis.py"]


def main() -> None:
    steps = STEPS[1:] if "--skip-download" in sys.argv else STEPS
    for s in steps:
        t0 = time.time()
        print(f"\n=== {s} ===", flush=True)
        r = subprocess.run([sys.executable, str(SRC / s)], cwd=SRC)
        if r.returncode != 0:
            sys.exit(f"{s} 가 실패했습니다 (종료 코드 {r.returncode}).")
        print(f"--- {s}: {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__":
    main()
