# Asset provenance — uav-traffic-detection

## Original assets (generated in this repository)

| Asset | Generator | License | Notes |
| --- | --- | --- | --- |
| `assets/editorial/{hero,pipeline,index,start,scene}{,-dark}.svg` | `assets/src/{artlib,motifs,scenes,build_art}.py` | MIT (same as repo) | hand-written geometry, no AI generation, no stock art, no reference images |
| `assets/logo/{uav-mark,uav-icon,uav-wordmark}{,-dark}.svg` | `assets/src/logo.py` | MIT | "the watched lane": yellow car on a white lane inside four detection brackets |
| `assets/logo/tomphie-logo{,-dark}.png`, `tomphie-icon-*.png` | Raster PNG exports of the author's own Tomphie brand mark; vector sources and generator are not included | All rights reserved for the Tomphie mark (belongs to Tomphie · KTommy-star); not covered by MIT or CC BY 4.0; other illustration assets CC BY 4.0 compatible | signature restyled to the aerial-ops palette: yellow tube + navy ink, blue/cyan hard shadows, sky/blue/yellow speed dashes, four detection brackets; icon on a blue survey-grid tile |
| `site/index.html` | `site/src/build_site.py` (+ `body.html`, `style.css`, `app.js`) | MIT | self-contained; inlines the SVG pairs, favicon data URI and two woff2 subsets |
| `site/og-cover.png` | `site/src/make_og.py` (headless Chrome screenshot of a 1280×640 card) | MIT | social preview; re-run only when title / art changes |
| README additions & docs | this pass | MIT | original text preserved under content lock (`README.md`, see `docs/content-lock-report.md`) |

No third-party photos, screenshots, icons or AI-generated images are used. The dashboard previews inside `scene` / `start` are hand-drawn schematic sketches, not copies of the product UI.

## Fonts (SIL Open Font License 1.1)

Full TTF/VF files are used only at generation time from `assets/src/fonts/` and are **not committed** (`.gitignore`). The two Latin woff2 subsets in `site/src/fonts/` are redistributed under the same OFL 1.1 license.

| Font | Source | Used for | Committed subset |
| --- | --- | --- | --- |
| Barlow Condensed ExtraBold / Bold / SemiBold | google/fonts `ofl/barlowcondensed` (OFL 1.1) | display headings in SVG; site display face | `site/src/fonts/BarlowCondensed-ExtraBold-sub.woff2` (Latin, 9.5 KB) |
| Barlow Medium / SemiBold / Bold | google/fonts `ofl/barlow` (OFL 1.1) | labels, sub-captions in SVG | — |
| JetBrains Mono VF (weights 500 / 700) | google/fonts `ofl/jetbrainsmono` (OFL 1.1) | numbers, tags, code in SVG; site mono face | `site/src/fonts/JetBrainsMono-var-sub.woff2` (Latin variable, 18.4 KB) |
| Noto Sans SC VF (weights 500 / 700) | google/fonts `ofl/notosanssc` (OFL 1.1) | 7 CJK glyphs only: `启动按停止服务` | — (local subset `NotoSansSC-sub-VF.ttf`, generated with `pyftsubset`) |

How the local fonts were obtained (for reproducibility):

```bash
curl -fsSL -o BarlowCondensed-ExtraBold.ttf https://cdn.jsdelivr.net/gh/google/fonts@main/ofl/barlowcondensed/BarlowCondensed-ExtraBold.ttf
# same for BarlowCondensed-{Bold,SemiBold}, Barlow-{Medium,SemiBold,Bold}, JetBrainsMono-VF, NotoSansSC-VF
pyftsubset NotoSansSC-VF.ttf --text="启动按停止服务" --unicodes="U+0020-007E" --output-file=NotoSansSC-sub-VF.ttf --layout-features='' --no-hinting
```

Site woff2 subsets were produced with `pyftsubset <font> --unicodes="U+0020-007E,U+00A0-00FF,U+2013-2014,U+2018-201D,U+2022,U+00D7,U+2192,U+2197,U+00B7" --flavor=woff2 --layout-features='' --no-hinting`.

## Badges & external links

- `img.shields.io` static badges in `README.md`: version `2.0`, license `MIT`, `python ≥ 3.9`, `platform Windows 10+ · macOS 12+`, `stack YOLOv12 × ByteTrack` — all facts copied from the original README / `config.yaml`.
- Links point to the GitHub repository / Issues and the project page `https://ktommy-star.github.io/uav-traffic-detection/`.

## Runtime third-party software (not redistributed)

The system itself depends on `ultralytics` (YOLOv12 weights are auto-downloaded at first run into `models/`), `opencv-python-headless`, `fastapi`, `uvicorn`, `torch` etc. via `requirements.txt`; the Dashboard HTML loads `echarts@5.5.0` from jsDelivr at runtime. Their licenses apply to the user's local installation; nothing from them is bundled in this repository.
