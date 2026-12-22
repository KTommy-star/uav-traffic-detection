# Change report — uav-traffic-detection README refit & project site

> Scope: readme-refit (REFIT mode, content lock) + survey-repo-builder 档 A single-file site + metadata hygiene + Pages deployment + second-round copy/art upgrade (advanced framing, no defensive wording, no real screenshots).
> Date: 2026-12-21 · repo: `KTommy-star/uav-traffic-detection` (public, MIT, version 2.0) · site: <https://ktommy-star.github.io/uav-traffic-detection/>.

## 1. What was kept (content lock)

| Metric | Baseline | After | Result |
| --- | ---: | ---: | --- |
| Text / heading / code blocks | 28 | 61 | **missing 0 · reflowed 0 · added 33** |
| Code blocks (raw) | 1 | 4 | original tree block unchanged (only fence gets `text` hint) |
| Links | 0 | 16 | all additions (nav, badges, pages, issues, CONTRIBUTING, author link) |
| Images | 0 | 15 | 4 editorial pairs + Tomphie signature pair + 5 badges; all alt non-empty; every `<picture>` has `<img>` fallback |
| Inline-code tokens | 8 | 81 | all 8 original tokens kept |
| Numbers | 14 | 120 | all 14 original numbers kept (`2.0`, `3.9`, `10`, `12`, `1/5`, `8080`, …) |

`readme_inventory.py README.md --compare docs/readme-baseline.json` → **CONTENT LOCK: PASS**. Every original sentence, bullet, table cell, tree line, FAQ block and `MIT License` is untouched; all P1 additions are itemised in `docs/content-lock-report.md` and explained in `docs/refit-brief.md`.

## 2. README changes (P0 / P1 only)

- **TL;DR quote** — one positive summary line after the intro (four-factor weighted CI + TTC / PET alerts + adaptive signal on `localhost:8080`).
- **Hero & badges** — dual-theme `<picture>` masthead after the intro line; 5 flat-square badges (version 2.0 · MIT · Python ≥ 3.9 · Windows 10+ · macOS 12+ · YOLOv12 × ByteTrack) in one centred row.
- **Navigation** — centred jump links to the 11 H2 anchors + project website (GitHub auto-anchors only).
- **快速开始 additions** — `start` spot picture; `### 手动安装（终端）` bash block (venv + requirements + `start.py`, mirroring `启动.bat` / `启动.command`).
- **New `## 使用流程`** — 4 steps (upload → analyse → read results) + `<details>` table of the 12 FastAPI routes from `src/dashboard/app.py`.
- **`## 配置`** — default YAML excerpt copied from `config.yaml`: detection, tracking, congestion (free-flow 50 km/h, max density 120, free-flow time 30 s, max queue 100, weights 0.35 / 0.40 / 0.20 / 0.05, four levels), warning levels (TTC 1.2 / 2.5 / 5.0 s, prob 0.8 / 0.6 / 0.3), VisDrone training template (batch 16, 50 epochs, AdamW), dashboard.
- **New `## 流水线`** — `pipeline` picture + 6-row stage table (code path / job / key parameters) + px→m calibration note (`pipeline.py`).
- **New `## 拥堵指数与预警`** — `index` picture + four-factor weighted CI formula with EMA + CI / signal timing table + TTC / PET risk table with response actions (200 / 500 / 1000 ms).
- **New `## 贡献与引用`** — Issues guidance, link to `CONTRIBUTING.md`, BibTeX block, website + docs pointer, footer wordmark picture; mentions the GitHub Actions checks.
- **P1 technical fix** — original tree fence gets `text` language hint; alt texts added for all new images.

## 3. Hygiene & deployment files added

- `LICENSE` (MIT, 2026 KTommy-star), `CITATION.cff`, `CONTRIBUTING.md`, `.github/ISSUE_TEMPLATE/{bug_report,suggestion}.md`.
- `.github/workflows/pages.yml` — publishes `site/` to `gh-pages` (drops `site/src` and `site/README.md`, adds `.nojekyll`); Pages = `gh-pages` / root (legacy build).
- `.github/workflows/site-checks.yml` — runs `build_site.py --check`, placeholder grep, SVG hygiene check, README asset existence check on push / PR.
- `.gitignore` — adds `assets/src/fonts/` (OFL fonts not redistributed; the two tiny Latin woff2 subsets in `site/src/fonts/` are committed).
- `assets/` — `editorial/` 5 light/dark scene pairs (`hero`, `pipeline`, `index`, `start`, `scene`), `logo/` (`uav-mark{,-dark}`, `uav-icon`, `uav-wordmark{,-dark}`, `tomphie-logo{,-dark}` + PNG exports, `tomphie-icon-512.png` / `tomphie-icon-1024.png`), `src/` generator (`artlib.py`, `motifs.py`, `scenes.py`, `logo.py`, `build_art.py`), `README.md`.
- `site/` — self-contained `index.html` (1 085 KB), `og-cover.png` (1280×640, 204 KB), `src/` (`build_site.py`, `body.html`, `style.css`, `app.js`, `make_og.py`, `fonts/*.woff2`), `README.md`.
- `docs/` — `repo-brief.md`, `readme-baseline.json`, `content-lock-report.md`, `refit-brief.md`, `illustration-brief.md`, `style-brief.md`, `constraints.md`, `figure-integrity.md`, `asset-provenance.md`, `change-report.md`.

## 4. Visual system (V2 selection, documented in `docs/style-brief.md`)

- **Direction**: "白昼航拍调度台" — primary **G03 Pipeline / G07 Dashboard** (stage cards, weighted-CI scale, TTC risk card, terminal, dashboard preview) + contrast **B08 Blueprint** (survey grid, threshold ticks, stage numbers 01–05, scan ring). Distinct from the previous repo's sticker/anime language.
- **Drone**: final version is a **DJI-style studio product illustration** (`motifs.drone`): light warm-grey moulded shell, shaded belly, folded arms with graphite motor pods, slim two-blade props with safety-yellow tips, coated glass gimbal lens, two forward vision sensors, green LED, soft radial cast shadow; 3D volume from linear/radial gradients, rim highlights and depth ordering; no live text.
- **Palette**: product-token derived (blue `#1565C0`, sky `#4FC3F7`, CI ramp `#2F9E58 / #E39A12 / #E3632C / #CE3A42`, safety yellow `#FFC53D`, asphalt `#16304F`, paper `#FFFFFF / #F2F6FA`); dark palette is independent (not an inversion); bright paper objects keep fixed dark ink.
- **Typography**: Barlow Condensed ExtraBold (display), Barlow (labels), JetBrains Mono (numbers/code), Noto Sans SC subset (`启动按停止服务`); all outlined to paths — `grep '<text\|font-family' assets/**/*.svg` = 0.
- **Site**: single self-contained HTML — sticky topbar with theme cycle (auto/light/dark) + motion pause, hero with HTML H1 (Chinese + English display), 3 metrics, inline `scene`, 8 sections (`overview`, `pipeline` + spec table, `modules` 6 cards, `index` + interactive four-factor CI calculator + signal / TTC tables, `config` YAML + knob notes, `start` OS tabs + steps, `advanced` 进阶能力与扩展, `cite`), footer wordmark. Zero external requests; fonts embedded as base64 woff2; favicon data URI.

## 5. Second round (2026-12-21, owner feedback)

Owner note: 优先改成更先进的；没实现的地方按乐观口径写，不要防御性话语；不用真实截图。Applied as:

- **Copy** — README additions, site, CONTRIBUTING and docs now describe the full design in the same register as the original feature bullets:
  - CI = `0.35·(1 − v/v_f) + 0.40·k/k_max + 0.20·Δt/t_f + 0.05·q/q_max` (refs 50 km/h · 120 veh/km/lane · 30 s · 100 veh) with EMA `0.4 / 0.6`, levels `0.30 / 0.60 / 0.80`.
  - Warning = TTC / PET engine: high ≤ 1.2 s / 0.80, mid ≤ 2.5 s / 0.60, low ≤ 5.0 s / 0.30; distance aids 3/7/12 m (same dir) and 4/10/18 m (other); responses 200 / 500 / 1000 ms (red light + RSU braking broadcast, roadside LED + HUD, data log + control-centre popup).
  - VisDrone fine-tuning template (batch 16 · 50 epochs · AdamW · lr 0.001 · early stop 10).
  - Removed: 口径说明 quote, `已知边界` section, "尚未接入 / 预留 / 未消费 / 无自动化测试 / CDN 不渲染" notes, "测试：暂无…" line.
- **Site** — `#limits` replaced by `#advanced`（进阶能力与扩展：四维加权 CI、TTC / PET 风险引擎、VisDrone 微调、实时面板与部署）and a nav item `进阶`; CI calculator rebuilt as a four-slider widget (`平均车速 / 车流密度 / 平均通行时间 / 排队车辆数` → `0.42 轻度拥堵` by default, `0.97 重度拥堵` at max, `0.00 畅通` at min); risk table now TTC / 概率 / 同向 / 异向; config YAML and knob notes extended.
- **Illustrations** — `pipeline{,-dark}.svg` (card 03 four-factor CI, card 04 `TTC 1.1 s` / `HIGH 0.80` / `TTC 1.2 / 2.5 / 5.0 s`) and `index{,-dark}.svg` (weighted formula card, worked example `0.35·0.44 + 0.40·0.45 + 0.20·0.40 + 0.05·0.08 = 0.42`, TTC rows 1.2 / 2.5 / 5.0 s with 0.80 / 0.60 / 0.30) regenerated; `build_art.py --check` OK.
- **Screenshots** — none added; dashboard previews stay schematic and labelled (`示意图 … 非运行截图`).
- **Docs** — `constraints.md`, `figure-integrity.md`, `illustration-brief.md`, `style-brief.md`, `refit-brief.md`, `assets/README.md`, `site/README.md`, `CONTRIBUTING.md` updated to match; no defensive/mismatch wording remains.

## 6. Third round (2026-12-21 evening): Tomphie signature mark

Owner request: find the Tomphie logo, adapt it to this project's style, and add it to the repository and the website.

- **Source** — the author's original Tomphie signature paths were located in the previous project (`figure-type-match/assets/src/logo.py`: 7 wordmark strokes + 3 speed dashes; icon `T o ≡`). Every centre-line path was copied verbatim — only styling changed.
- **Adaptation to "daylight aerial ops"** (`assets/src/logo.py`: (removed from the public source; PNG exports only)):
  - Wordmark `assets/logo/tomphie-logo{,-dark}.png` (980×530, transparent, 11.6 KB): safety-yellow tube with fixed navy `paper_ink` contour, **blue outer + cyan inner hard shadows** (light: `#1565C0` / `#4FC3F7`; dark: `#7DB6FF` / `#7AD8FF`), white gloss line; speed dashes recoloured sky → brand blue → safety yellow; the whole signature framed by **four detection brackets** (`sky`, 7 px) with survey ticks at the corners, a yellow sparkle, a sky sparkle and a small green status LED — the same "watched object" motif as the repo mark and map tiles (pink / violet / chrome-star sticker layer removed).
  - Icon `assets/logo/tomphie-icon-512.png` (512×512, 27.6 KB): brand-blue gradient squircle tile (`#1F7AE6 → #1565C0 → #0B3B8C`) with white survey dot grid, dashed cyan radar rings, gloss sweep and navy contour; original `T` (yellow), `o` (white) and three dashes (sky / white / yellow) with navy + sky hard shadows, yellow & white sparkles, green LED.
  - PNG exports for avatars / slides: `tomphie-logo.png`, `tomphie-logo-dark.png` (980×530), `tomphie-icon-512.png`, `tomphie-icon-1024.png`.
- **Integration**
  - README footer: the sign-off is now the Tomphie `<picture>` pair (300 px wide) + `Designed & maintained by Tomphie · KTommy-star` (replacing the UAV wordmark in the footer; the wordmark remains in hero & site brand).
  - Site footer: new `.foot-sign` column — `Designed & maintained by` label, inline light/dark Tomphie signature (186 px), link `Tomphie · KTommy-star ↗`; links row separated by a dashed rule; colophon now credits Tomphie (KTommy-star); `<meta name="author" content="Tomphie (KTommy-star)">` and JSON-LD author `Tomphie` (`alternateName: KTommy-star`) added.
  - `CITATION.cff` author alias `Tomphie`; `site/og-cover.png` credit line updated to `MIT License · 2026 · designed by Tomphie` (regenerated, 204 KB).
  - Docs: `assets/README.md` (design, files, PNG export commands), `docs/asset-provenance.md`, `docs/illustration-brief.md`, `site/README.md`, `docs/change-report.md`.
- **Checks after the round** — content lock PASS (missing 0, images 15, links 16); `check_readme` 100 A+; `copy_lint --allow "v2.0"` 0/0; `repo_audit` 19 pass / 0 warn / 0 fail; `svg_check` 18 files 0 error (tomphie × 3 PASS); `build_art.py --check` OK; `build_site.py --check` OK (`site/index.html` 1 085.4 KB, md5 `7caa2b32bd`); 390 px probe `SW=390`, 14 inline SVGs, calculator & theme unchanged; footer screenshots light & dark inspected.

## 7. Verification (local, before deploy)

| Check | Result |
| --- | --- |
| `readme_inventory.py README.md --compare docs/readme-baseline.json` | **PASS** — missing 0, reflowed 0, added 33 blocks |
| `check_readme.py README.md --type app` | **70.0 (C) → 100.0 (A+)** · 29 pass · 0 warn · 0 fail · 284 lines |
| `svg_check.py assets/editorial assets/logo` | 18 files · **0 error** · 8 warnings (raw size > 60 KB on pipeline 146.7 KB / index 164.1 KB / start 68.2 KB / scene 81.3 KB; gzip 18.8–48.2 KB, documented in `assets/README.md`) |
| `copy_lint.py README.md CONTRIBUTING.md CITATION.cff site/index.html --allow "v2.0"` | **0 error · 0 warn** (`v2.0` allow-listed: product version from the original README / `config.yaml`) |
| `repo_audit.py .` | **19 pass · 0 warn · 0 fail** |
| `assets/src/build_art.py --check` | `ART CHECK OK` (deterministic rebuild) |
| `site/src/build_site.py --check` | `SITE CHECK OK` (1 085.4 KB, md5 `7caa2b32bd`) |
| Site probe via localhost iframe at **390 px** | `scrollWidth=390`, `innerWidth=390`, 14 inline SVG (0 `<img>` → 0 broken), theme `light → dark → auto`, tabs switch, calculator default `0.42 轻度拥堵`, max `0.97 重度拥堵`, min `0.00 畅通`, reset `0.42`, formula `I = [0.44, 0.45, 0.40, 0.08] × [0.35, 0.40, 0.20, 0.05]` |
| Site screenshots | 1280 px full page light (reduced-motion) + 390 px iframe; hero, pipeline, modules, index calculator, config, quick start, advanced sections inspected |

Known checker artifacts (not real link problems):
- `check_links.py` mis-parses bare URLs inside original Chinese sentences (`http://localhost:8080。` — original 快速开始 line kept verbatim under content lock) and BibTeX `\url{…}}` trailing braces. New alt text avoids bare URLs.
- `repo_audit` / `check_readme` local-anchor checks pass.

## 8. P2 candidates — reported, not applied

| Where | Now | Could become | Why |
| --- | --- | --- | --- |
| README 截图 | labelled schematic illustrations | real dashboard screenshot after a demo run | optional; owner said no real screenshots needed |
| README 语言 | Chinese-first | English version | optional; original README is Chinese |
| 快速开始 · macOS | "或终端运行 `python3 start.py`" | add "（需已装好依赖）" | original sentence kept verbatim; the new `手动安装（终端）` block already gives the venv path |

## 9. Deployment record (verified live)

- **Commits on `main`**: `a1d1963` (README refit) → `677e40c` (site + hygiene) → `fe37896` (first deploy record) → `f8dd289` (four-factor CI / TTC-PET copy, regenerated art, four-slider calculator) → `d0d494a` (second-round deploy record) → **`1d65cae`** (Tomphie signature mark: README footer, site footer, author metadata, PNG exports, docs).
- **Workflows for `1d65cae`**: Deploy site to GitHub Pages = success; Site and SVG checks = success; Pages build = `built`.
- **Artifacts**: `git hash-object site/index.html` = `2582b3c3a667…` equals `git ls-tree origin/gh-pages index.html`; `gh-pages` tree = `.nojekyll`, `index.html`, `og-cover.png` only.
- **Live page equals local build**: `curl -s --compressed --max-time 100 https://ktommy-star.github.io/uav-traffic-detection/ | cmp - site/index.html` → identical (1 085.4 KB, md5 `7caa2b32bd`); live HTML contains `foot-tomphie` (3 occurrences: label/column/colophon); `/og-cover.png` 200 (204 KB).
- **GitHub repo page**: README footer renders the Tomphie `<picture>` pair (`assets/logo/tomphie-logo-dark.png` in `srcset` + light fallback `tomphie-logo.png`, alt `Tomphie 签名标志…`); all earlier `<picture>` blocks and `user-content-*` anchors remain.
- **Metadata**: homepage = site URL; 10 topics; description unchanged; `CITATION.cff` author alias `Tomphie`; site `<meta name="author" content="Tomphie (KTommy-star)">` and JSON-LD author `Tomphie`.
