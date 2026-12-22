# Illustration brief — uav-traffic-detection

> readme-refit Step 3/4 brief. One primary direction + one contrast direction; all assets are original SVG generated from `assets/src/`, transparent canvas, light / dark pairs, 0 live text.

## Direction (1 primary + 1 contrast)

| Role | Direction | What it contributes |
| --- | --- | --- |
| **Primary** | **G03 Pipeline / DAG + G07 Dashboard / Telemetry** (Data & Systems) | The system is a measuring instrument: five stage cards with parameters, a four-level CI scale, a dark local dashboard preview and terminal card. Explains the product before decorating it. |
| **Contrast** | **B08 Blueprint / Technical Drawing** (Print & Pigment) | Survey-grid map tile, dimension ticks at 0.30 / 0.60 / 0.80, numbered stage badges (01–05), dashed scan ring and bracket corners. Only as annotation layer; never full-page blueprint. |

Personality anchor: a **studio-lit folding quadcopter** drawn after DJI product illustrations (light warm-grey moulded shell, folded arms with graphite motor pods, slim two-blade props with safety-yellow tips, coated glass gimbal lens) — a product object, not an anthropomorphic mascot. It appears once per map tile as the "observer". The **Tomphie signature** is adapted to the same system: original centre-line letterforms kept verbatim, yellow tube + navy ink, blue / cyan hard shadows, sky / blue / yellow speed dashes, and four detection brackets framing the signature.

Palette tokens (identical to `assets/src/artlib.py`):

| Token | Light | Dark | Meaning |
| --- | --- | --- | --- |
| ink / ink2 | `#102A43` / `#334E68` | `#EAF2FB` / `#B8CADF` | contours, headings |
| blue / sky | `#1565C0` / `#4FC3F7` | `#7DB6FF` / `#7AD8FF` | brand blue, scan cone & trajectories |
| yellow | `#FFC53D` | `#FFD45C` | safety-yellow callouts, prop tips, stage badges |
| ci_green / amber / orange / red | `#2F9E58` `#E39A12` `#E3632C` `#CE3A42` | same (fixed) | four congestion levels + signal lamps only |
| paper / paper2 | `#FFFFFF` / `#F2F6FA` | same (fixed) | bright panels, map tile (paper objects stay bright) |

## Assets

| File (assets/editorial unless noted) | Canvas | Role | Alt summary (zh) |
| --- | --- | --- | --- |
| `hero{,-dark}.svg` | 1200 × 400 | README masthead: wordmark + aerial tile with 5 labelled classes, drone, CI chip | UAV Traffic Detection 插画… |
| `pipeline{,-dark}.svg` | 1200 × 310 | Five stage cards + arrows (four-factor CI, TTC / PET risk, signal) | 流水线插画：五张卡片… |
| `index{,-dark}.svg` | 1200 × 400 | Weighted CI formula card, four-level scale, TTC thresholds, signal timing | 拥堵指数说明图… |
| `start{,-dark}.svg` | 1200 × 300 | 启动.bat / 启动.command → terminal → dashboard | 一键启动插画… |
| `scene{,-dark}.svg` | 1200 × 420 | Site hero: bigger tile + terminal + dashboard preview | 航拍瓦片、扫描无人机… |
| `assets/logo/uav-mark{,-dark}.svg` | 120 × 120 | "The watched lane" mark: yellow car on white lane inside brackets | 蓝色圆角方块里一条白色车道… |
| `assets/logo/uav-icon.svg` | 64 × 64 | Favicon (fixed colours) | — |
| `assets/logo/uav-wordmark{,-dark}.svg` | 540 × 96 | Mark + wordmark (README footer, site footer) | UAV Traffic Detection 标志… |
| `assets/logo/tomphie-logo{,-dark}.png` | 980 × 530 | Tomphie author signature (README footer, site footer, og credit) | Tomphie 签名标志… |
| `assets/logo/tomphie-icon-512.png` / `tomphie-icon-1024.png` | 512 × 512 | Tomphie avatar tile (blue survey-grid tile) | — |

## Guardrails

- Every number printed in the art is traceable: `5 classes`, `conf 0.25`, `skip 2`, `640 px`, `track_thresh 0.5`, `buffer 30`, `max_density 120`, weights `0.35 / 0.40 / 0.20 / 0.05`, `0.30 / 0.60 / 0.80`, `0.42 Mild` (worked example `0.35·0.44 + 0.40·0.45 + 0.20·0.40 + 0.05·0.08 = 0.42`), `TTC 1.1 s`, `HIGH 0.80`, `TTC 1.2 / 2.5 / 5.0 s`, probabilities `0.80 / 0.60 / 0.30`, same-direction `3 / 7 / 12 m`, other `4 / 10 / 18 m`, `45/3/30 … 80/4/15`, `localhost:8080`. See `docs/figure-integrity.md`.
- The terminal card shows literal strings from `start.py` / launch flow (`$ python3 start.py`, `[GPU] Apple MPS (Metal Performance Shaders)`, `Dashboard: http://localhost:8080`, `按 Ctrl+C 停止服务`); the GPU line is a real line from `start.py` on an Apple Silicon Mac and the caption states it varies by device.
- Dashboard previews are labelled `示意图 … 非运行截图` in figcaptions and alts; they never pose as screenshots.
- No live `<text>` / `font-family` / scripts / external images / fonts inside SVG; transparent corners on every scene (no full-canvas background rect); light / dark pairs share geometry.
- Text sizes in SVG stay within readable range at GitHub's 880 px column (labels ≥ 12.3 units on 1200 canvas ≈ 9 px; primary values 16–27 units); all key information is repeated in Markdown text so the art is never the only carrier.
