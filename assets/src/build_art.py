#!/usr/bin/env python3
"""Build the uav-traffic-detection README + site art (light + dark pairs).

    python3 assets/src/build_art.py [--fonts DIR] [--check]

Fonts (SIL OFL 1.1, not committed; put them in assets/src/fonts/):
    BarlowCondensed-ExtraBold.ttf / -Bold.ttf / -SemiBold.ttf   display
    Barlow-Medium.ttf / -SemiBold.ttf / -Bold.ttf               labels
    JetBrainsMono-VF.ttf                                        numbers and code
    NotoSansSC-sub-VF.ttf   subset (U+0020-007E + 启动按停止服务) for the two
                            Chinese file names and the Ctrl+C line
"""
from __future__ import annotations

import argparse
import hashlib
import sys
from pathlib import Path

from fontTools.ttLib import TTFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from artlib import DARK, LIGHT, Outliner  # noqa: E402
import logo  # noqa: E402
import scenes  # noqa: E402

FONT_FILES = {
    "display": ("BarlowCondensed-ExtraBold.ttf", None),
    "display_b": ("BarlowCondensed-Bold.ttf", None),
    "display_sb": ("BarlowCondensed-SemiBold.ttf", None),
    "text": ("Barlow-SemiBold.ttf", None),
    "text_m": ("Barlow-Medium.ttf", None),
    "text_b": ("Barlow-Bold.ttf", None),
    "mono": ("JetBrainsMono-VF.ttf", 700),
    "mono_m": ("JetBrainsMono-VF.ttf", 500),
    "cjk": ("NotoSansSC-sub-VF.ttf", 700),
    "cjk_m": ("NotoSansSC-sub-VF.ttf", 500),
}

# output file stem -> scene builder (assets/editorial/)
SCENES = {
    "hero": scenes.hero,
    "pipeline": scenes.pipeline,
    "index": scenes.index,
    "start": scenes.start,
    "scene": scenes.scene,
}

# output file stem -> brand mark builder (assets/logo/); value = (builder, themes)
MARKS = {
    "uav-mark": (logo.mark_svg, ("light", "dark")),
    "uav-icon": (logo.icon_svg, ("light",)),
    "uav-wordmark": (logo.wordmark_svg, ("light", "dark")),
}


def load_fonts(font_dir: Path) -> dict:
    fonts = {}
    for key, (fname, wght) in FONT_FILES.items():
        path = font_dir / fname
        if not path.exists():
            raise SystemExit(f"Missing font: {path}")
        fonts[key] = Outliner(path, wght, ntos=lambda v: str(int(round(v))))
    return fonts


def check_subset(font_dir: Path) -> None:
    """Fail early if the CJK subset lacks a glyph the scenes ask for."""
    path = font_dir / "NotoSansSC-sub-VF.ttf"
    if not path.exists():
        return
    cmap = TTFont(str(path)).getBestCmap()
    needed = "启动按停止服务"
    missing = [c for c in needed if ord(c) not in cmap]
    if missing:
        raise SystemExit(f"NotoSansSC-sub-VF.ttf is missing {''.join(missing)} — re-run pyftsubset")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--fonts", default=str(HERE / "fonts"))
    ap.add_argument("--out", default=str(HERE.parent / "editorial"))
    ap.add_argument("--marks", default=str(HERE.parent / "logo"))
    ap.add_argument("--check", action="store_true", help="verify outputs match a rebuild, write nothing")
    args = ap.parse_args()

    check_subset(Path(args.fonts))
    fonts = load_fonts(Path(args.fonts))
    scenes.FONTS.clear()
    scenes.FONTS.update(fonts)
    logo.FONTS.clear()
    logo.FONTS.update(fonts)

    report = []
    jobs = [(Path(args.out), SCENES, (("light", LIGHT), ("dark", DARK))),
            (Path(args.marks), MARKS, None)]
    for out, builders, themes in jobs:
        out.mkdir(parents=True, exist_ok=True)
        for stem, spec in builders.items():
            if themes is None:
                build, theme_names = spec
                theme_iter = ((t, LIGHT if t == "light" else DARK) for t in theme_names)
            else:
                build, theme_iter = spec, themes
            for theme_name, palette in theme_iter:
                svg = build(palette)
                fname = f"{stem}.svg" if theme_name == "light" else f"{stem}-dark.svg"
                target = out / fname
                digest = hashlib.md5(svg.encode("utf-8")).hexdigest()[:10]
                size_kb = len(svg.encode("utf-8")) / 1024
                if args.check:
                    if not target.exists() or target.read_text(encoding="utf-8") != svg:
                        print(f"DRIFT  {fname}")
                        return 1
                else:
                    target.write_text(svg, encoding="utf-8")
                report.append((fname, size_kb, digest))

    for fname, size_kb, digest in report:
        print(f"{fname:20s} {size_kb:6.1f} KB  md5 {digest}")
    if args.check:
        print("ART CHECK OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
