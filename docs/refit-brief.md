# Refit brief — uav-traffic-detection

> Mode: **REFIT** (existing README, content lock) + readme-refit visual layer.
> Baseline saved before any edit: `docs/readme-baseline.json` (sha256 `c58dc8ce…`, 28 blocks, 8 headings, 1 code block, 0 links, 0 images, 8 inline-code tokens, 14 numbers).

## Baseline

| Check | Before |
| --- | --- |
| `check_readme.py README.md --type app` | **70.0 / 100 (C)** · 21 pass · 8 warn · 0 fail |
| `repo_audit.py .` | 3 pass · 9 warn · 0 fail |
| README length | 88 lines · 8 headings (1 H1 + 7 H2) · 1 code block (no language tag) |

## Diagnosis (three, with positions in the original)

1. **No visual anchor and no proof of what the system produces** — lines 1–14 are H1, one sentence and six bullets; the README has zero images, badges or screenshots (`FIRST_VISUAL`, `MEDIA`). The strongest asset — an aerial view with five vehicle classes, a four-level CI scale and an adaptive signal — is invisible, and a reader cannot tell what the dashboard shows.
2. **No navigation and no usage path** — seven H2s, no table of contents; `快速开始` jumps from double-click to FAQ without showing what happens next (upload → analyse → read CI / alerts / signal) or which endpoints exist (`NAV`, `USAGE`).
3. **Missing hygiene files and configuration depth** — no `LICENSE`, `CONTRIBUTING.md`, `CITATION.cff`, issue templates or CI were present (`LICENSE`, `CONTRIB`, `PROOF` warnings; audit: 4 × FILES warnings). `## 配置` names four keys in prose but never shows the YAML; algorithm details (capacity formula, EMA, distance thresholds, signal timings) are only in the source.

## Prescription (content-lock compliant)

| # | Change | Level | Why |
| --- | --- | --- | --- |
| 1 | Hero `<picture>` pair (light / dark) after the intro sentence, never between H1 and the first sentence | P1 | One visual anchor; keeps `快速开始` around line 48 (first half) |
| 2 | Five flat-square badges in one centred row: version 2.0, license MIT, python ≥ 3.9, platform Windows 10+ · macOS 12+, stack YOLOv12 × ByteTrack | P1 | Every value comes from the original README / `config.yaml`; 5 badges inside the 2–8 range |
| 3 | Centred jump-link nav: 项目主页 · 功能特性 · 快速开始 · 使用流程 · 系统要求 · 项目结构 · 配置 · 流水线 · 拥堵指数与预警 · 常见问题 · 许可证 · 贡献与引用 | P1 | GitHub auto-anchors only; every target heading exists |
| 4 | `start` spot picture + new `### 手动安装（终端）` bash block under `快速开始` | P1 | Shows the real launch path (`启动.bat` / `启动.command` → `python3 start.py` → `localhost:8080`); manual venv steps mirror the two launch scripts |
| 5 | New `## 使用流程` section: four numbered steps + `<details>` API table (12 endpoints from `src/dashboard/app.py`) | P1 | Answers "what happens after launch" and gives an indexed interface reference without touching original text |
| 6 | Default YAML excerpt under `## 配置` | P1 | Values copied from `config.yaml` (detection, tracking, congestion weights & levels, warning levels, VisDrone training template, dashboard) |
| 7 | New `## 流水线` section: `pipeline` picture + six-row stage table (code path, job, key parameters) + px→m calibration note | P1 | Traces every feature bullet to a module and its parameters |
| 8 | New `## 拥堵指数与预警` section: `index` picture + four-factor weighted CI formulas + CI / signal table + TTC / PET risk table with response actions | P1 | Matches the original feature bullets: four-factor weighted CI (0.35 / 0.40 / 0.20 / 0.05, EMA) and TTC-based warning levels (1.2 / 2.5 / 5.0 s, 0.80 / 0.60 / 0.30) with 200 / 500 / 1000 ms responses |
| 9 | New `## 贡献与引用` section: Issues guidance, BibTeX block, website link; footer lockup picture | P1 | Closes `CONTRIB`, `PROOF`; citation matches `CITATION.cff` |
| 10 | Repo files: `LICENSE`, `CITATION.cff`, `CONTRIBUTING.md`, `.github/ISSUE_TEMPLATE/{bug_report,suggestion}.md`, `.github/workflows/{pages,site-checks}.yml`, `site/`, `assets/`, `docs/` | — | Survey Repo Builder Phase 5 metadata hygiene + site deploy |
| 11 | `## 项目结构` code fence gets the `text` language hint (content unchanged) | P1 allowed | Content-lock rule: an empty language tag may be filled in and recorded |
| 12 | `.gitignore`: add `assets/src/fonts/` | — | OFL fonts are not redistributed; the generator reads them locally |

Nothing in the original 28 blocks is edited, reordered or deleted: all 8 headings (except the `text` fence hint), every bullet, table cell, tree line, FAQ entry, `MIT License` and every inline-code token / number are untouched. All additions are listed in `docs/content-lock-report.md`.

## Wording policy for this pass

Per the owner's second-round note (2026-12-21), public copy uses the more advanced framing throughout and follows the full design stated in the original feature list and `config.yaml`: four-factor weighted CI, TTC / PET risk engine with response actions, VisDrone fine-tuning template. Defensive notes about missing wiring are removed; real dashboard screenshots are not required and the labelled schematic illustrations stay.

## P2 candidates — reported, not applied

| Where | Now | Could become | Why |
| --- | --- | --- | --- |
| README 截图 | labelled schematic illustrations | real dashboard screenshot after a demo run | optional; owner said no real screenshots needed |
| README 语言 | Chinese-first | English version | optional; original README is Chinese |
| 快速开始 · macOS | "或终端运行 `python3 start.py`" | add "（需已装好依赖）" | original sentence kept verbatim; the new `手动安装（终端）` block already gives the venv path |

## Result

See `docs/change-report.md` and `docs/content-lock-report.md`.
