# Third-party notices

## Original work

Original code, documentation, and SVG illustrations in this repository are
released under the MIT License (see `LICENSE`), except the Tomphie brand assets
identified below. **Tomphie brand assets**: the name "Tomphie", the Tomphie signature wordmark,
and the monogram/icon (`assets/logo/tomphie-*`) are the author's brand assets.
All rights reserved. They are not licensed under MIT, and may not be reused as
a logo, mark, or identity without the author's prior written permission.

## Runtime dependencies (not bundled)

| Dependency | Used for | License |
| --- | --- | --- |
| Ultralytics (`ultralytics`) | YOLOv12 training/inference API | **GNU AGPL-3.0** (or Ultralytics Enterprise License) |
| PyTorch | model runtime | BSD-3-Clause |
| OpenCV (`opencv-python-headless`) | video I/O and drawing | Apache-2.0 |
| FastAPI / Uvicorn | local dashboard API/server | MIT / BSD-3-Clause |
| NumPy / SciPy / scikit-learn | numerical and analysis utilities | BSD-3-Clause |
| ByteTrack | tracking algorithm (implemented here; upstream reference) | MIT |
| Loguru, aiofiles, Jinja2, PyYAML, aiohttp | utilities | MIT / Apache-2.0 / BSD |

**Important — Ultralytics AGPL-3.0**: this repository's MIT license does not
cover Ultralytics. If you use, modify, or distribute a system built with
Ultralytics YOLO, you are responsible for complying with AGPL-3.0 (or obtaining
an appropriate commercial license from Ultralytics).

No pretrained model weights or third-party datasets are redistributed in this
repository. Sample videos placed under `data/` are user-supplied and must be
handled according to their own licenses and privacy rules.

## Fonts (redistributed subsets)

`site/src/fonts/BarlowCondensed-ExtraBold-sub.woff2` — Copyright 2017 The
Barlow Project Authors (https://github.com/jpt/barlow), SIL OFL 1.1.
`site/src/fonts/JetBrainsMono-var-sub.woff2` — Copyright 2020 The JetBrains
Mono Project Authors (https://github.com/JetBrains/JetBrainsMono), SIL OFL 1.1.
Other fonts named in `docs/asset-provenance.md` (Barlow, Noto Sans SC) are
SIL OFL 1.1 and are used locally for outline generation; their binaries are
not committed except where listed above. See `site/src/fonts/OFL.txt`.
