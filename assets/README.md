# Assets — illustrations, logo and generator

This folder holds the original SVG art used by `README.md` and the project site (`site/index.html`).

```text
assets/
├── editorial/     5 scene pairs (light + dark): hero · pipeline · index · start · scene
├── logo/          uav-mark{,-dark}.svg · uav-icon.svg (favicon) · uav-wordmark{,-dark}.svg
│                  tomphie-logo{,-dark}.png · tomphie-icon-512.png · tomphie-icon-1024.png (raster exports only)
└── src/           generator: artlib.py · motifs.py · scenes.py · logo.py · build_art.py
                   fonts/  (ignored — put the OFL files here locally)
```

## Rebuild

```bash
python3 assets/src/build_art.py            # write assets/editorial/ + assets/logo/
python3 assets/src/build_art.py --check    # verify outputs match a rebuild
```

Requirements: `fontTools` (with `brotli` only for woff2 subsetting) and the fonts listed in `docs/asset-provenance.md` placed in `assets/src/fonts/`. The `NotoSansSC-sub-VF.ttf` subset must contain the 7 glyphs `启动按停止服务` (the build fails early if one is missing). Output is deterministic: same input → same md5.

## Design system (summary)

- **Palette** — light and dark are two independent token sets defined in `assets/src/artlib.py`; dark is not an inversion. Bright "paper" objects (map tile, cards, vehicles, CJK signs) keep a fixed dark ink so they read on GitHub's dark theme. Congestion colours (`ci_green / ci_amber / ci_orange / ci_red`) are fixed and used only for CI levels, signal lamps and risk chips.
- **Lettering** — every glyph is converted to an outlined `<path>` (`0 <text>`, `0 font-family`); Latin fonts: Barlow Condensed (display), Barlow (labels), JetBrains Mono (numbers / code); CJK: Noto Sans SC subset.
- **Canvas** — 1200 px wide scenes (hero 400, pipeline 310, index 400, start 300, scene 420); transparent corners, no full-canvas background rect; each scene has a hard offset shadow (`shadow` token) and inner rounded cards. Logo lockup 540×96, mark 120×120, icon 64×64.
- **Drone** — a studio-style folding quadcopter drawn with gradients (`_rotor`, `_prop_blade`, `drone()` in `motifs.py`): light warm-grey shell, shaded belly, graphite motor pods, slim two-blade props with safety-yellow tips, coated glass gimbal lens, forward vision sensors, green status LED and a soft radial cast shadow. Local extents ±144 × [−56, 95].
- **Tomphie signature** — the author's brand mark is included as raster PNG exports only (`assets/logo/tomphie-logo*.png`, `tomphie-icon-*.png`); vector sources and the original generator are not part of this repository.
- **Site-only motion hooks** — elements carry classes `a-drone`, `a-led`, `a-led-glow`, `a-scan`, `a-box`, `a-tag`, `a-cursor`, `a-rec`; the site CSS animates them (`site/src/style.css`), with a pause toggle and `prefers-reduced-motion` fallback. README SVGs ignore classes.

## Sizes

| Scene | Raw | gzip -9 | Elements |
| --- | ---: | ---: | ---: |
| hero | 83.3 KB | 19.6 KB | 313 |
| pipeline | 146.7 KB | 41.1 KB | 146 |
| index | 164.1 KB | 48.2 KB | 98 |
| start | 68.2 KB | 20.8 KB | 90 |
| scene | 81.3 KB | 18.8 KB | 376 |

`svg_check.py` warns that the raw size of `pipeline` / `index` / `start` / `scene` exceeds its 60 KB "spot" guideline (0 errors otherwise); both files are gzip-compressed by GitHub (`~19–48 KB` on the wire), and the remaining weight is outlined lettering that cannot be reduced without dropping labels.

## Tomphie PNG exports

```bash
```

The Tomphie name and mark belong to their author (Tomphie · KTommy-star); all rights reserved. The Tomphie PNG files in `assets/logo/tomphie-*` are **not** covered by the MIT or CC BY 4.0 licenses and may not be reused without permission.

## License

MIT for the generator and generated SVGs, same as the repository (`LICENSE`). Fonts remain under SIL OFL 1.1 (`docs/asset-provenance.md`).
