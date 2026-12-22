#!/usr/bin/env python3
"""Render site/og-cover.png (1280 x 640) with headless Chrome.

    python3 site/src/make_og.py

Composes the 1280 x 640 social card from the same tokens, fonts and inline
`scene.svg` the page uses, writes a throwaway HTML file and asks Chrome for a
screenshot.  The PNG is committed; re-run only when the art or title changes.
"""
from __future__ import annotations

import base64
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SITE = HERE.parent
ROOT = SITE.parent

CHROME_CANDIDATES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "google-chrome",
    "chromium",
]


def b64(rel: str) -> str:
    return base64.b64encode((ROOT / rel).read_bytes()).decode("ascii")


def build_html() -> str:
    scene = re.sub(r"^\s*<\?xml[^>]*\?>\s*", "", (ROOT / "assets/editorial/scene.svg").read_text(encoding="utf-8")).strip()
    mark = re.sub(r"^\s*<\?xml[^>]*\?>\s*", "", (ROOT / "assets/logo/uav-mark-dark.svg").read_text(encoding="utf-8")).strip()
    disp = b64("site/src/fonts/BarlowCondensed-ExtraBold-sub.woff2")
    mono = b64("site/src/fonts/JetBrainsMono-var-sub.woff2")
    return f"""<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<style>
@font-face {{ font-family: "Barlow Condensed"; src: url(data:font/woff2;base64,{disp}) format("woff2"); font-weight: 700 900; }}
@font-face {{ font-family: "JetBrains Mono"; src: url(data:font/woff2;base64,{mono}) format("woff2"); font-weight: 100 800; }}
* {{ box-sizing: border-box; }}
html, body {{ margin: 0; width: 1280px; height: 640px; overflow: hidden; }}
body {{
  background:
    radial-gradient(720px 420px at 88% -60px, rgba(79,195,247,.22), transparent 70%),
    radial-gradient(620px 380px at -4% 108%, rgba(21,101,192,.34), transparent 70%),
    #0b1522;
  color: #eaf2fb; font-family: -apple-system, "PingFang SC", "Microsoft YaHei", sans-serif;
}}
.wrap {{ padding: 40px 56px 0; }}
.top {{ display: flex; align-items: center; gap: 20px; }}
.mark {{ width: 76px; height: 76px; flex: 0 0 auto; }}
.mark svg {{ width: 100%; height: 100%; display: block; }}
.t1 {{ font-family: "Barlow Condensed"; font-weight: 800; font-size: 66px; line-height: .95; letter-spacing: .008em; color: #eaf2fb; }}
.t2 {{ margin-top: 7px; font-size: 22px; font-weight: 600; color: #b9cbe0; }}
.t2 b {{ color: #ffd45c; font-weight: 700; }}
.chips {{ margin-left: auto; display: flex; gap: 10px; flex-wrap: wrap; justify-content: flex-end; max-width: 330px; }}
.chip {{ font-family: "JetBrains Mono"; font-weight: 600; font-size: 15px; color: #10243a; background: #ffd45c;
  border: 2px solid #10243a; border-radius: 999px; padding: 8px 14px; box-shadow: 4px 4px 0 #1565c0; }}
.chip.alt {{ background: #c7e9fb; box-shadow: 4px 4px 0 #0d47a1; }}
.art {{ margin-top: 22px; background: #ffffff; border: 3px solid #10243a; border-radius: 26px; padding: 10px;
  box-shadow: 10px 11px 0 rgba(78,140,217,.85); }}
.art svg {{ width: 100%; height: auto; display: block; }}
.foot {{ margin-top: 14px; display: flex; justify-content: space-between; align-items: center;
  font-family: "JetBrains Mono"; font-size: 15px; color: #8ba3bc; }}
.foot b {{ color: #eaf2fb; font-weight: 600; }}
</style></head>
<body><div class="wrap">
  <div class="top">
    <div class="mark">{mark}</div>
    <div>
      <div class="t1">UAV Traffic Detection</div>
      <div class="t2">无人机车流检测系统 <b>v2.0</b> · YOLOv12 × ByteTrack · 本地 FastAPI 面板</div>
    </div>
    <div class="chips"><span class="chip">5 vehicle classes</span><span class="chip alt">4 CI levels</span><span class="chip">localhost:8080</span></div>
  </div>
  <div class="art">{scene}</div>
  <div class="foot"><span><b>github.com/KTommy-star/uav-traffic-detection</b></span><span>MIT License · 2026 · designed by Tomphie</span></div>
</div></body></html>
"""


def find_chrome() -> str | None:
    from shutil import which
    for c in CHROME_CANDIDATES:
        if c.startswith("/") and Path(c).exists():
            return c
        if not c.startswith("/") and which(c):
            return which(c)
    return None


def main() -> int:
    chrome = find_chrome()
    if not chrome:
        print("Chrome / Chromium not found — keep the committed site/og-cover.png", file=sys.stderr)
        return 2
    html = build_html()
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        src = tmp / "og.html"
        src.write_text(html, encoding="utf-8")
        out = SITE / "og-cover.png"
        cmd = [chrome, "--headless=new", "--no-sandbox", "--disable-gpu", "--disable-gpu-sandbox",
               "--hide-scrollbars", "--force-device-scale-factor=1", f"--user-data-dir={tmp / 'prof'}",
               "--window-size=1280,640", f"--screenshot={out}", src.as_uri()]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0 or not out.exists():
            print(res.stderr[-800:], file=sys.stderr)
            return 1
        print(f"site/og-cover.png  {out.stat().st_size / 1024:.1f} KB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
