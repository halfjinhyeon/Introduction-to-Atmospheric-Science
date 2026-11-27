# -*- coding: utf-8 -*-
"""
run_all.py — 자료 내려받기부터 그림 11장까지 한 번에 실행한다.

    python run_all.py            # 전체 (처음 실행 시 약 2 GB 내려받음)
    python run_all.py --figs     # 그림만 다시 그리기

필요한 패키지: requirements.txt 참고.
"""
import subprocess
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent / "src"
STEPS = ["00_download.py", "01_preprocess.py"]
FIGS = sorted(p.name for p in SRC.glob("fig*.py"))


def run(script: str) -> None:
    print(f"\n=== {script} ===", flush=True)
    subprocess.run([sys.executable, "-W", "ignore", str(SRC / script)], check=True, cwd=str(SRC))


if __name__ == "__main__":
    for s in ([] if "--figs" in sys.argv else STEPS) + FIGS:
        run(s)
    print("\nAll done. Figures are in ./figures (PNG 400 dpi + vector PDF).")
