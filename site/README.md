# site — single-file project page

`site/index.html` is a self-contained page (≈ 1.09 MB) published to GitHub Pages from the `gh-pages` branch by `.github/workflows/pages.yml`.
Live URL: <https://ktommy-star.github.io/uav-traffic-detection/>

Everything except outbound links is inlined: both theme variants of the SVG art (scene, pipeline, index, start, brand mark + wordmark, Tomphie signature), the favicon data URI, and two woff2 font subsets (Barlow Condensed ExtraBold, JetBrains Mono). No external requests on load.

## Layout

```text
site/
├── index.html            built page — do not edit by hand
├── og-cover.png          1280×640 social preview (og:image / twitter:image)
├── README.md             this file
└── src/                  build sources (excluded from gh-pages)
    ├── build_site.py     body.html + style.css + app.js + fonts + art → index.html
    ├── body.html         page markup with {{ART:name}} placeholders
    ├── style.css         tokens, layout, components, motion layer, print
    ├── app.js            theme cycle, motion pause, scroll reveal, CI calculator, tabs, copy
    ├── make_og.py        renders og-cover.png with headless Chrome
    └── fonts/            Latin woff2 subsets (OFL 1.1)
```

## Build

```bash
python3 site/src/build_site.py            # write site/index.html
python3 site/src/build_site.py --check    # verify index.html matches a rebuild
python3 site/src/make_og.py               # optional: regenerate og-cover.png (needs Chrome)
```

Edit `site/src/*`, never `site/index.html`. `assets/src/build_art.py` regenerates the inline SVG art (needs local fonts, see `assets/README.md`); `build_site.py` only reads committed artifacts and `site/src/fonts/`, so `--check` runs in CI without fonts.

## Sections

`#top` hero + metrics → `#overview` → `#pipeline` → `#modules` → `#index` (interactive four-factor CI calculator: speed 0.35 · density 0.40 · travel time 0.20 · queue 0.05) → `#config` (detection / tracking / congestion weights / warning levels / VisDrone training) → `#start` (Windows / macOS / manual tabs) → `#advanced` (four-factor CI, TTC / PET engine, VisDrone fine-tuning, dashboard & deployment) → `#cite` → footer.

## Interactions

- Theme button cycles `auto → light → dark` (`localStorage['uav-theme']`); `prefers-color-scheme` is respected in auto mode.
- Motion button toggles `html.motion-paused` (pauses every CSS animation); hidden when `prefers-reduced-motion: reduce`, which also makes the page fully static.
- CI calculator evaluates the weighted index: `I = [1 − v/50, k/120, t/30 − 1, q/100]` clamped to `[0,1]`, `CI = 0.35·I_speed + 0.40·I_density + 0.20·I_time + 0.05·I_queue`, levels at `0.3 / 0.6 / 0.8`; defaults `28 km/h · 54 veh/km/lane · 42 s · 8 queued` → `0.42 轻度拥堵`; reset button restores defaults.
- Scroll progress hairline, 10 px reveal, display-only count-up (5 / 4 / 6), nav scroll-spy, OS tabs (arrow keys supported), copy buttons (clipboard API with selection fallback).

## Verification used in this pass

- `build_site.py --check` → `SITE CHECK OK`.
- Headless Chrome 1280 px tall-page screenshots in light and dark + 390 px iframe probe: `scrollWidth == 390`, 0 broken images (all art inline SVG), theme cycle & tabs & calculator extremes (speed 0 / density 150 / time 90 s / queue 40 → `0.97 重度拥堵`; speed 60 / density 0 / time 10 s / queue 0 → `0.00 畅通`; reset → `0.42 轻度拥堵`).
- Footer: UAV wordmark on the left, the restyled **Tomphie signature** (`assets/logo/tomphie-logo{,-dark}.png`) on the right with “Designed & maintained by · Tomphie · KTommy-star”, links row and colophon.
- Print: `@media print` hides chrome, expands reveals, avoids breaking cards.
