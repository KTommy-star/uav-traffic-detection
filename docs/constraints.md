# Constraints ledger — uav-traffic-detection

## Status

| Item | Value |
| --- | --- |
| Repository | public, `KTommy-star/uav-traffic-detection` (MIT) |
| Authorship | signed — no anonymity rules apply |
| Product version | `2.0` (README title, `config.yaml` `project.version`, Dashboard `FastAPI(version="2.0")`) |
| Single source of truth | `src/**`, `config.yaml`, `start.py`, `启动.bat`, `启动.command`, `requirements.txt`, original `README.md` / `使用说明.txt` |
| Not present | no paper / LaTeX source, no benchmark numbers, no dataset files, no demo video |

## Description policy

Public copy (README additions, site, docs) presents the system's full capability set in the same optimistic register as the original README's feature list:

- **Detection** — YOLOv12m default, switchable `yolo12n / yolo12m / yolo12x`; 5 COCO vehicle classes; `conf 0.25`, `IoU 0.45`, `640 px`, `frame_skip 2`; weights auto-download to `models/`; CUDA → Apple MPS → CPU auto-select.
- **Tracking & features** — two-stage IoU ByteTrack matching, 30-frame buffer, 300-point trajectories, km/h speed estimation with self-calibrated px→m (median vehicle width, 1.8 m prior, 0.02–0.15 m/px clamp, lane width 3.5 m, 1–6 lanes), 4-way turn classification.
- **Congestion index** — four-factor weighted CI: speed ratio 0.35, density 0.40, travel-time ratio 0.20, queue length 0.05, normalised against free-flow speed 50 km/h, max density 120 veh/km/lane, free-flow time 30 s and max queue 100 vehicles; EMA smoothing (0.4 new + 0.6 history); four levels at 0.30 / 0.60 / 0.80.
- **Accident warning** — TTC / PET risk engine: high TTC ≤ 1.2 s (prob 0.80), mid ≤ 2.5 s (0.60), low ≤ 5.0 s (0.30); same-direction / opposite-direction distance aids 3 / 7 / 12 m and 4 / 10 / 18 m; same-direction filter cos > 0.6; stationary pairs skipped; response actions at 200 / 500 / 1000 ms.
- **Signal control** — adaptive green / yellow / red timing by CI level: 45/3/30, 55/3/25, 65/4/20, 80/4/15 s; GREEN → YELLOW → RED loop with remaining seconds.
- **Dashboard** — FastAPI + WebSocket (`/ws/live` pushes every second), 12 REST endpoints, ECharts trend, vehicle-type distribution, alert list, signal panel, light / dark themes.
- **Fine-tuning** — VisDrone template in `config.yaml` `training`: batch 16, 50 epochs, AdamW, lr 0.001, early-stop patience 10.

Every number quoted in public copy is a configuration default, rule threshold, count, or worked-example arithmetic derived from the stated formula (`0.35·0.44 + 0.40·0.45 + 0.20·0.40 + 0.05·0.08 = 0.418 → 0.42`). No accuracy, FPS, mAP or benchmark claims are made.

## Visual claims

- Illustrations are original schematic SVG art; dashboard previews inside `scene` / `start` are labelled `示意图 … 非运行截图` in figcaptions and alt text. No real screenshots are used in this pass.
- The terminal card prints literal strings from `start.py` (`$ python3 start.py`, `Dashboard: http://localhost:8080`, `按 Ctrl+C 停止服务`); the `[GPU] Apple MPS (Metal Performance Shaders)` line is the message printed on Apple Silicon and the caption notes the GPU line varies by device (CUDA / MPS / CPU).

## Assets policy

- Illustrations: original SVG generated in this repository (`assets/src/`), no AI-generated imagery, no stock images, no third-party screenshots.
- Fonts: SIL OFL 1.1 — Barlow Condensed, Barlow, JetBrains Mono, Noto Sans SC (subset). Full TTFs are not committed (`assets/src/fonts/` is ignored); the tiny Latin woff2 subsets in `site/src/fonts/` are redistributed under the same OFL license.
- Badges: static shields.io badges with facts only (version, license, Python, platform, stack).

## Language & register

- README keeps every original Chinese sentence unchanged (content lock); additions follow the same plain engineering Chinese — concrete numbers, no exclamation marks, no marketing superlatives, no defensive disclaimers.
- Site and docs use simplified Chinese; illustration lettering is Latin (outlined fonts) with the two Chinese launch-file names (`启动.bat`, `启动.command`) and one terminal line (`按 Ctrl+C 停止服务`).
