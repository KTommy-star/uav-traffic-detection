#!/usr/bin/env python3
"""Build the self-contained uav-traffic-detection project page.

    python3 site/src/build_site.py            # write site/index.html
    python3 site/src/build_site.py --check    # verify site/index.html matches a rebuild

Inputs
    site/src/style.css          page CSS (light / dark tokens, aerial-ops components)
    site/src/body.html          markup with {{ART:name}} placeholders
    site/src/app.js             theme cycle, motion pause, CI calculator, tabs, copy
    site/src/fonts/*.woff2      Latin subsets (Barlow Condensed XBold, JetBrains Mono)
    assets/editorial/*          inline SVG pairs (light + dark) for scene / pipeline / index / start
    assets/logo/*               mark + lockup pairs, favicon data URI

Everything is inlined: the built page makes no external requests except links.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SITE = HERE.parent
ROOT = SITE.parent

SITE_URL = "https://ktommy-star.github.io/uav-traffic-detection/"
OG_IMAGE = SITE_URL + "og-cover.png"
TITLE = "无人机车流检测系统 v2.0 — YOLOv12 + ByteTrack 航拍车流分析"
DESCRIPTION = ("基于 YOLOv12 与 ByteTrack 的无人机航拍车流分析系统：本地运行 FastAPI 面板，"
               "上传视频即可获得逐帧车辆检测与追踪、四维加权拥堵指数、TTC/PET 事故预警与自适应信号配时；支持 VisDrone 微调。"
               "Windows / macOS 双击启动，端口 8080。")

ART = {
    "scene": ("assets/editorial/scene.svg", "assets/editorial/scene-dark.svg"),
    "pipeline": ("assets/editorial/pipeline.svg", "assets/editorial/pipeline-dark.svg"),
    "index": ("assets/editorial/index.svg", "assets/editorial/index-dark.svg"),
    "start": ("assets/editorial/start.svg", "assets/editorial/start-dark.svg"),
    "mark": ("assets/logo/uav-mark.svg", "assets/logo/uav-mark-dark.svg"),
    "wordmark": ("assets/logo/uav-wordmark.svg", "assets/logo/uav-wordmark-dark.svg"),
    "tomphie": ("assets/logo/tomphie-logo.png", "assets/logo/tomphie-logo-dark.png"),
}

FONTS = {
    "__FONT_DISPLAY__": "site/src/fonts/BarlowCondensed-ExtraBold-sub.woff2",
    "__FONT_MONO__": "site/src/fonts/JetBrainsMono-var-sub.woff2",
}


def read(p: Path) -> str:
    return p.read_text(encoding="utf-8")


def strip_xml_decl(svg: str) -> str:
    return re.sub(r"^\s*<\?xml[^>]*\?>\s*", "", svg).strip()


def art_block(name: str) -> str:
    light, dark = ART[name]
    if light.endswith(".png"):
        l_b64 = base64.b64encode((ROOT / light).read_bytes()).decode("ascii")
        d_b64 = base64.b64encode((ROOT / dark).read_bytes()).decode("ascii")
        img = '<img src="data:image/png;base64,{}" alt="Tomphie" style="display:block;width:100%;height:auto">'
        return (f'<span class="art only-light">{img.format(l_b64)}</span>'
                f'<span class="art only-dark">{img.format(d_b64)}</span>')
    l_svg = strip_xml_decl(read(ROOT / light))
    d_svg = strip_xml_decl(read(ROOT / dark))
    return (f'<span class="art only-light">{l_svg}</span>'
            f'<span class="art only-dark">{d_svg}</span>')


def build() -> str:
    body = read(HERE / "body.html")
    css = read(HERE / "style.css")
    js = read(HERE / "app.js")

    for token, rel in FONTS.items():
        b64 = base64.b64encode((ROOT / rel).read_bytes()).decode("ascii")
        css = css.replace(token, b64)
    if "__FONT_" in css:
        raise SystemExit("unresolved font placeholder in style.css")

    def repl(m: re.Match) -> str:
        name = m.group(1)
        if name not in ART:
            raise SystemExit(f"unknown art placeholder: {name}")
        return art_block(name)

    body = re.sub(r"\{\{ART:([a-z]+)\}\}", repl, body)
    if "{{ART:" in body:
        raise SystemExit("unresolved art placeholder")

    favicon = base64.b64encode((ROOT / "assets/logo/uav-icon.svg").read_bytes()).decode("ascii")
    head = f"""<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{TITLE}</title>
<meta name="description" content="{DESCRIPTION}">
<link rel="canonical" href="{SITE_URL}">
<meta name="theme-color" content="#f2f5f9" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0b1522" media="(prefers-color-scheme: dark)">
<link rel="icon" type="image/svg+xml" href="data:image/svg+xml;base64,{favicon}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="UAV Traffic Detection">
<meta property="og:title" content="{TITLE}">
<meta property="og:description" content="{DESCRIPTION}">
<meta property="og:url" content="{SITE_URL}">
<meta property="og:image" content="{OG_IMAGE}">
<meta property="og:image:width" content="1280">
<meta property="og:image:height" content="640">
<meta property="og:locale" content="zh_CN">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{TITLE}">
<meta name="twitter:description" content="{DESCRIPTION}">
<meta name="twitter:image" content="{OG_IMAGE}">
<meta name="author" content="Tomphie (KTommy-star)">
<meta name="citation_title" content="UAV Traffic Detection System: YOLOv12 + ByteTrack aerial vehicle flow analytics">
<meta name="citation_author" content="KTommy-star">
<meta name="citation_publication_date" content="2026/12/21">
<meta name="citation_abstract_html_url" content="{SITE_URL}">
<meta name="citation_keywords" content="UAV; traffic detection; YOLOv12; ByteTrack; congestion index; signal control; FastAPI">
<script type="application/ld+json">
{{"@context":"https://schema.org","@type":"SoftwareApplication","name":"UAV Traffic Detection System","alternateName":"无人机车流检测系统","applicationCategory":"DeveloperApplication","operatingSystem":"Windows 10+, macOS 12+","softwareVersion":"2.0","license":"https://opensource.org/licenses/MIT","codeRepository":"https://github.com/KTommy-star/uav-traffic-detection","url":"{SITE_URL}","description":"{DESCRIPTION}","programmingLanguage":"Python","author":{{"@type":"Person","name":"Tomphie","alternateName":"KTommy-star","url":"https://github.com/KTommy-star"}}}}
</script>
<script>document.documentElement.classList.add('js');(function(){{try{{var t=localStorage.getItem('uav-theme');if(t==='light'||t==='dark')document.documentElement.setAttribute('data-theme',t);}}catch(e){{}}}})();</script>
<style>
{css}
</style>
</head>
<body>
{body}
<script>
{js}
</script>
</body>
</html>
"""
    return head


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="verify site/index.html matches a rebuild")
    args = ap.parse_args()
    out = build()
    target = SITE / "index.html"
    size_kb = len(out.encode("utf-8")) / 1024
    digest = hashlib.md5(out.encode("utf-8")).hexdigest()[:10]
    if args.check:
        if not target.exists() or target.read_text(encoding="utf-8") != out:
            print("DRIFT  site/index.html")
            return 1
        print(f"site/index.html  {size_kb:.1f} KB  md5 {digest}  SITE CHECK OK")
        return 0
    target.write_text(out, encoding="utf-8")
    print(f"site/index.html  {size_kb:.1f} KB  md5 {digest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
