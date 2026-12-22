# Figure integrity — uav-traffic-detection

> This repository has **no L0 evidence figures** (no paper figures, no experiment plots, no real screenshots).
> Everything visual is **L1 / L2 editorial** (schematic explanations and cover art) generated from code in `assets/src/`, kept separate from any future `assets/figures/` evidence folder.

## L0 · evidence layer

| Figure id | Source | Status |
| --- | --- | --- |
| — | none present | No original figures / screenshots exist in the repository. If a dashboard screenshot or result plot is added later, store it under `assets/figures/` untouched (no recolour, no redraw, no `invert()` in dark mode) and register it here. |

## L1 / L2 · editorial layer (`assets/editorial/`, `assets/logo/`)

All editorial files are schematic SVG illustrations; lettering is outlined (`0 <text>`, `0 font-family`). None of them is presented as a measurement or a real screenshot.

| File | Layer | Declared schematic? | Values printed | Verified against |
| --- | --- | --- | --- | --- |
| `hero{,-dark}.svg` | L2 masthead | yes — caption/alt on README | `YOLOv12 × ByteTrack`, `5 vehicle classes`, `4 CI levels`, `localhost:8080`, tags `car 0.94 / bus 0.88 / truck 0.91 / moto 0.84 / bike 0.81`, `36 km/h`, `CI 0.42 Mild` | `config.yaml`, `src/detection/detector.py` (5 COCO classes), `congestion.py` (levels), `dashboard/app.py` (port 8080); confidence / speed / CI values are illustrative examples inside the valid ranges; `0.42` matches the worked example |
| `pipeline{,-dark}.svg` | L1 pipeline | yes | `conf 0.25`, `skip 2`, `IoU match · buffer 30`, `0.30 · 0.60 · 0.80`, `0.42 Mild`, `TTC 1.1 s`, `HIGH 0.80`, `TTC 1.2 / 2.5 / 5.0 s`, `45/3/30 … 80/4/15`, `localhost:8080`, `36 km/h`, `#12` | `config.yaml` (`detection`, `tracking`, `congestion.levels`, `warning.levels`), `control/__init__.py`, `dashboard/app.py`; `TTC 1.1 s ≤ 1.2 s` → high → prob `0.80` |
| `index{,-dark}.svg` | L1 explainer | yes | `CI = 0.35·I_speed + 0.40·I_density + 0.20·I_time + 0.05·I_queue`; example `0.35·0.44 + 0.40·0.45 + 0.20·0.40 + 0.05·0.08 = 0.42` (`Mild`); inputs `28 km/h · 54 veh/km/lane · 42 s · 8 queued`; `EMA: CI_t = 0.4·CI_raw + 0.6·CI_prev`; refs `50 km/h · 120 veh/km/lane · 30 s · 100 veh`; level cuts `0.30 / 0.60 / 0.80`; TTC rows `1.2 / 2.5 / 5.0 s` with `0.80 / 0.60 / 0.30`; same-dir `3 / 7 / 12 m`, other `4 / 10 / 18 m`; signal timings | `config.yaml` (`congestion`, `warning`), `control/__init__.py`; arithmetic: `I_speed = 1 − 28/50 = 0.44`, `I_density = 54/120 = 0.45`, `I_time = 42/30 − 1 = 0.40`, `I_queue = 8/100 = 0.08` → `0.154 + 0.18 + 0.08 + 0.004 = 0.418 → 0.42` (`< 0.60` → Mild) |
| `start{,-dark}.svg` | L1 launch flow | yes | `启动.bat`, `启动.command`, `$ python3 start.py`, `[GPU] Apple MPS (Metal Performance Shaders)`, `Dashboard: http://localhost:8080`, `按 Ctrl+C 停止服务`, dashboard preview `12 veh / CI 0.42 / 36 km/h / REC / GREEN / trend` | `启动.bat`, `启动.command`, `start.py` (GPU message, banner), `dashboard/templates/index.html` (panel set) |
| `scene{,-dark}.svg` | L2 site hero | yes — site figcaption says 示意图 / 非运行截图 | same set as hero + terminal + dashboard preview (`localhost:8080`, `12 veh`, `CI 0.42 Mild`, `36 km/h`, `REC`, `trend`) | same as above |
| `assets/logo/uav-mark{,-dark}.svg`, `uav-icon.svg`, `uav-wordmark{,-dark}.svg` | L2 brand | n/a | `UAV Traffic`, `Detection System · YOLOv12 + ByteTrack` | README intro, `config.yaml` |

Notes:
- Illustrative per-frame values (`0.94`, `36 km/h`, `#12`, `12 veh`) sit inside plausible output ranges (confidence ≥ 0.25 threshold, speed filter ≤ 150 km/h, CI ∈ [0, 1]). They are diagram examples, not recorded measurements; the surrounding text never presents them as measured data.
- Dashboard previews are abstract sketches (video tile, CI value + mini scale, signal dots, sparkline), not replicas of `dashboard/templates/index.html`, and captions / alt text call them schematic.
- All printed values map directly to `config.yaml` defaults or to the worked example arithmetic shown in the README formulas.
