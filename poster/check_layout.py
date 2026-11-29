# -*- coding: utf-8 -*-
"""
check_layout.py — 포스터의 각 단이 바닥 띠를 넘지 않는지 헤드리스 Chrome 으로 잰다.

    python poster/check_layout.py        # 두 장 모두
    python poster/check_layout.py 1

단마다 남은 높이(px)를 출력한다. 음수면 내용이 넘친 것이다.
"""
from __future__ import annotations

import html
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from render import HERE, POSTERS, find_browser

SCRIPT = """
<script>
window.addEventListener('load', async () => {
  await document.fonts.ready;
  const foot = document.querySelector('footer').getBoundingClientRect();
  const cols = [...document.querySelectorAll('.col')].map((c, i) => {
    const kids = [...c.children];
    const last = kids[kids.length - 1].getBoundingClientRect();
    return {col: i + 1, spare: Math.round(foot.top - 20 - last.bottom),
            blocks: kids.map(k => Math.round(k.getBoundingClientRect().height))};
  });
  const wide = [...document.querySelectorAll('.stat, h1, .subtitle, .en')].filter(e => e.scrollWidth > e.clientWidth + 1)
    .map(e => e.className || e.tagName);
  const pre = document.createElement('pre');
  pre.id = '__layout';
  pre.textContent = JSON.stringify({cols, wide, font: getComputedStyle(document.body).fontFamily,
    pretendard: document.fonts.check('16px Pretendard'), broken: [...document.images].filter(i => !i.naturalWidth).map(i => i.src)});
  document.body.appendChild(pre);
});
</script>
"""


def check(browser: str, stem: str) -> None:
    src = (HERE / f"{stem}.html").read_text(encoding="utf-8")
    tmp_html = HERE / f"_layout_{stem}.html"
    tmp_html.write_text(src.replace("</body>", SCRIPT + "</body>"), encoding="utf-8")
    try:
        with tempfile.TemporaryDirectory() as tmp:
            out = subprocess.run([browser, "--headless=new", "--disable-gpu", "--no-first-run", "--allow-file-access-from-files",
                                  f"--user-data-dir={Path(tmp) / 'profile'}", "--window-size=2400,1800",
                                  "--virtual-time-budget=6000", "--dump-dom", tmp_html.as_uri()],
                                 capture_output=True, check=True).stdout.decode("utf-8", "replace")
    finally:
        tmp_html.unlink(missing_ok=True)
    m = re.search(r'<pre id="__layout">(.*?)</pre>', out, flags=re.S)
    if not m:
        sys.exit(f"{stem}: 측정 결과를 읽지 못했습니다.")
    r = json.loads(html.unescape(m.group(1)))
    print(f"{stem}: Pretendard {'있음' if r['pretendard'] else '없음'}; 깨진 그림 {len(r['broken'])}; 넘친 글줄 {r['wide']}")
    for c in r["cols"]:
        print(f"  {c['col']}단: 남은 높이 {c['spare']:+5d} px  블록 {c['blocks']}")


def main() -> None:
    browser = find_browser()
    for key in [a for a in sys.argv[1:] if a in POSTERS] or list(POSTERS):
        check(browser, POSTERS[key])


if __name__ == "__main__":
    main()
