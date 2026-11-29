# -*- coding: utf-8 -*-
"""
render.py — 포스터 HTML 을 헤드리스 Chrome(또는 Edge)으로 PNG 와 PDF 로 만든다.

    python poster/render.py            # 두 장 모두
    python poster/render.py 1          # 1부(발표)만
    python poster/render.py 2          # 2부(재분석)만

포스터마다 만드는 파일
  <이름>.png      4800 x 3600 px (2배 해상도, 원본)
  <이름>_web.png  2400 x 1800 px (README 표시용)
  <이름>.pdf      48 x 36 in 비율의 한 쪽 PDF
"""
from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
W, H = 2400, 1800
POSTERS = {"1": "poster1_presentation", "2": "poster2_reanalysis"}
BROWSERS = [
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "google-chrome", "chromium", "chromium-browser",
]


def find_browser() -> str:
    for b in BROWSERS:
        if Path(b).exists() or shutil.which(b):
            return b
    sys.exit("Chrome/Edge 를 찾지 못했습니다.")


def render(browser: str, stem: str) -> None:
    url = (HERE / f"{stem}.html").as_uri()
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        base = [browser, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
                "--no-default-browser-check", "--allow-file-access-from-files", f"--user-data-dir={tmp / 'profile'}",
                "--virtual-time-budget=8000", "--run-all-compositor-stages-before-draw"]
        png_tmp, pdf_tmp = tmp / "poster.png", tmp / "poster.pdf"
        subprocess.run(base + ["--force-device-scale-factor=2", f"--window-size={W},{H}",
                               f"--screenshot={png_tmp}", url], check=True, capture_output=True)
        subprocess.run(base + ["--no-pdf-header-footer", f"--print-to-pdf={pdf_tmp}", url], check=True,
                       capture_output=True)
        img = Image.open(png_tmp).convert("RGB")
        img.save(HERE / f"{stem}.png", optimize=True)
        img.resize((W, H), Image.LANCZOS).save(HERE / f"{stem}_web.png", optimize=True)
        shutil.copy2(pdf_tmp, HERE / f"{stem}.pdf")
    for name in (f"{stem}.png", f"{stem}_web.png", f"{stem}.pdf"):
        f = HERE / name
        extra = f" {Image.open(f).size}" if f.suffix == ".png" else ""
        print(f"{name}: {f.stat().st_size / 1e6:.2f} MB{extra}")


def main() -> None:
    browser = find_browser()
    for key in [a for a in sys.argv[1:] if a in POSTERS] or list(POSTERS):
        render(browser, POSTERS[key])


if __name__ == "__main__":
    main()
