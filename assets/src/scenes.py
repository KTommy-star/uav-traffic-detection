"""Scenes for the uav-traffic-detection README + project site (transparent, dual-theme).

Four README pairs — hero, pipeline, index, start — plus the site hero scene
and the logo lockup.  Every printed value comes from the repository:

  config.yaml         yolo12m · conf 0.25 · IoU 0.45 · 640 px · frame_skip 2 ·
                      classes 1,2,3,5,7 · track_thresh 0.5 · buffer 30 ·
                      max_density 120 · levels 0.30 / 0.60 / 0.80 · port 8080
  src/pipeline.py     max(3, road_km × lanes × 120); lane width 3.5 m; 1.8 m car
  src/analysis/congestion.py   CI = 0.4 · raw + 0.6 · prev (EMA)
  src/warning/warning.py       3 / 7 / 12 m same direction; 4 / 10 / 18 m other;
                               0.9 / 0.6 / 0.3 probabilities; cos > 0.6 filter
  src/control/__init__.py      green / yellow / red = 45·3·30, 55·3·25,
                               65·4·20, 80·4·15 s
  start.py, 启动.bat, 启动.command   one-click launch → localhost:8080
"""
from __future__ import annotations

import math

from artlib import Art, n
import motifs
from motifs import label, pill, text_w, tr

FONTS: dict = {}


def _art(p: dict, name: str, h: int, aria: str) -> Art:
    a = Art(1200, h, p, aria, prefix=f"{name}-{p['name']}")
    a.fonts = FONTS
    return a


def fit(a: Art, text: str, font: str, size: float, maxw: float, tracking: float = 0.0) -> float:
    """Shrink `size` until `text` fits maxw (keeps labels inside their card)."""
    while size > 8 and text_w(a, font, text, size, tracking) > maxw:
        size -= 0.5
    return size


def vehicle_at(a: Art, p: dict, x: float, y: float, rot: float, s: float, kind: str, paint: str) -> None:
    with a.g(tr(x, y, rot, s)):
        motifs.vehicle(a, p, kind, paint)


# ---------------------------------------------------------------------------
# Shared traffic tile (aerial map panel)
# ---------------------------------------------------------------------------

def tile_frame(a: Art, p: dict, x: float, y: float, w: float, h: float, rx: float = 26,
               shadow: tuple[float, float] = (8, 9)) -> str:
    a.rect(x + shadow[0], y + shadow[1], w, h, rx, fill="shadow", stroke=None)
    a.rect(x, y, w, h, rx, fill="paper2", stroke="paper_ink", sw=3.4)
    clip = a.clip("tile", motifs.rr_path(x, y, w, h, rx))
    with a.g(None, extra=f'clip-path="{clip}"'):
        gx = x + 26
        while gx < x + w:
            a.line(gx, y + 8, gx, y + h - 8, "paper_line", 1.3, opacity=0.55)
            gx += 36
        gy = y + 26
        while gy < y + h:
            a.line(x + 8, gy, x + w - 8, gy, "paper_line", 1.3, opacity=0.55)
            gy += 36
    return clip


def traffic_tile(a: Art, p: dict, x: float, y: float, w: float, h: float, *, zoom: float = 1.0,
                 angle: float = -15.0, drone: bool = True) -> None:
    """Aerial tile: road + 9 vehicles (5 classes), 5 labelled detection brackets,
    dotted trajectories and a scanning DJI-style drone."""
    cx, cy = x + w / 2, y + h / 2
    clip = tile_frame(a, p, x, y, w, h, rx=26, shadow=(8, 9))
    road_w = 152.0 * zoom
    lane = road_w / 3.0
    rlen = (w + 260) * 1.15
    ca, sa = math.cos(math.radians(angle)), math.sin(math.radians(angle))

    fleet = [
        (-176.0, -lane, "car", "car_a", 0),
        (2.0, -lane, "bus", "car_b", 0),
        (148.0, -lane, "car", "car_sky", 0),
        (-72.0, 0.0, "truck", "car_a", 0),
        (96.0, 0.0, "car", "car_b", 0),
        (-134.0, lane, "motorcycle", "car_b", 180),
        (-26.0, lane, "car", "car_a", 180),
        (64.0, lane, "bicycle", "car_a", 180),
        (172.0, lane, "car", "car_sky", 180),
    ]
    tags = {
        -176.0: (36.0, 24.0, "car 0.94", "above", "36 km/h"),
        2.0: (52.0, 26.0, "bus 0.88", "above", None),
        -72.0: (48.0, 26.0, "truck 0.91", "below", None),
        -134.0: (24.0, 18.0, "moto 0.84", "below", None),
        64.0: (23.0, 17.0, "bike 0.81", "below", None),
    }
    vscale = 1.35 * zoom
    vf = 1.38 * zoom

    def rp(lx: float, ly: float) -> tuple[float, float]:
        return cx + (lx * vf) * ca - (ly * zoom) * sa, cy + (lx * vf) * sa + (ly * zoom) * ca

    positions = {lx: rp(lx, dy) for lx, dy, *_ in fleet}

    # drone anchor inside the tile (top-left quadrant)
    dx0, dy0 = x + 84 * zoom, y + 46 * zoom
    ds = 0.58 * zoom
    lens_x, lens_y = dx0, dy0 + 55.0 * ds

    # --- cone + road + trajectories + vehicles (clipped to the tile) ---
    with a.g(None, extra=f'clip-path="{clip}"'):
        if drone:
            cone_grad = a.linear("cone", [(0, "cone", 0.36), (1, "cone", 0.02)],
                                 lens_x, lens_y, lens_x + 300 * zoom, lens_y + 150 * zoom)
            a.path(f"M {n(lens_x)} {n(lens_y)} L {n(lens_x + 96 * zoom)} {n(lens_y + 140 * zoom)} "
                   f"L {n(lens_x + 318 * zoom)} {n(lens_y + 78 * zoom)} Z", cone_grad, None)
        motifs.road(a, p, cx, cy, rlen, road_w, angle=angle, lanes=3, edge=10.0 * zoom,
                    dash=f"{n(16 * zoom)} {n(16 * zoom)}", rx=20 * zoom)
        for lx, ly, span in ((2.0, -lane, 112.0), (-72.0, 0.0, 96.0), (-26.0, lane, -118.0)):
            if span > 0:
                p0, p1 = rp(lx - span, ly), rp(lx - 46.0, ly)
            else:
                p0, p1 = rp(lx + 40.0, ly), rp(lx + 92.0, ly)
            a.line(p0[0], p0[1], p1[0], p1[1], "sky", 3.2 * zoom,
                   dash=f"{n(2.5 * zoom)} {n(9 * zoom)}", opacity=0.95)
        for lx, dy, kind, paint, facing in fleet:
            px, py = positions[lx]
            vehicle_at(a, p, px, py, angle + facing, vscale, kind, paint)

    # --- overlays ---
    if drone:
        motifs.drone(a, p, dx0, dy0, s=ds, led="green")
    bx, by = positions[2.0]
    a.ellipse(bx, by, 64 * zoom, 44 * zoom, fill="none", stroke="sky", sw=2.6,
              dash=f"{n(5 * zoom)} {n(8 * zoom)}", transform=f"rotate({n(angle)} {n(bx)} {n(by)})",
              cls="a-scan")
    for lx, (hw0, hh0, tag, pos, speed) in tags.items():
        hw, hh = hw0 * zoom, hh0 * zoom
        px, py = positions[lx]
        motifs.det_box(a, p, px, py, hw, hh, "yellow", corner=9 * zoom, sw=3.0 * zoom, cls="a-box")
        fs = 13.5 * zoom * 0.82
        th = 24.0 * zoom * 0.82
        pad = 8 * zoom
        if pos == "above":
            motifs.pill(a, p, px - hw + 2, py - hh - 15 * zoom, tag, "paper", "paper_ink", font="mono",
                        size=fs, h=th, pad=pad, sw=2.2, cls="a-tag")
        else:
            motifs.pill(a, p, px - hw + 2, py + hh + 15 * zoom, tag, "paper", "paper_ink", font="mono",
                        size=fs, h=th, pad=pad, sw=2.2, cls="a-tag")
        if speed:
            motifs.pill(a, p, px + hw - 2, py + hh + 15 * zoom, speed, "yellow", "paper_ink", font="mono",
                        size=fs, h=th, pad=pad, sw=2.2, anchor="end", cls="a-tag")


# ---------------------------------------------------------------------------
# 1 · README hero (1200 × 400)
# ---------------------------------------------------------------------------

def hero(p: dict) -> str:
    a = _art(p, "hero", 400,
             "UAV Traffic Detection — aerial road tile with five labelled vehicle classes (car, bus, truck, motorcycle, bicycle), a quadcopter drone scanning the lane, and a CI 0.42 Mild chip")

    pill(a, p, 50, 44, "YOLOv12 × ByteTrack", "yellow", "paper_ink", font="mono", size=17.0, h=38,
         pad=16, sw=2.6, shadow="blue", off=(5, 5), tilt=-1.2)
    label(a, p, 44, 182, "UAV Traffic", "display", 118, "ink", tracking=-0.01)
    d2, _ = a.fonts["display"].path("Detection", 144, 42, 314, -0.005)
    a.path(d2, "blue", None, transform="translate(9 10)")
    a.path(d2, "paper_ink", "paper_ink", 13)
    a.path(d2, "white", None)
    label(a, p, 50, 352, "Aerial vehicle flow analytics · local dashboard", "text_m", 23.5, "ink2")
    label(a, p, 50, 382, "5 vehicle classes · 4 CI levels · localhost:8080", "mono_m", 15.0, "muted")

    traffic_tile(a, p, 596, 44, 556, 312, zoom=1.0, angle=-15.0, drone=True)
    motifs.ci_chip(a, p, 984, 10, 0.42, "Mild", w=152, h=58)
    return a.render()


# ---------------------------------------------------------------------------
# 2 · Pipeline (1200 × 310)
# ---------------------------------------------------------------------------

def pipeline(p: dict) -> str:
    a = _art(p, "pipeline", 310,
             "Pipeline: five cards — YOLOv12 detection, ByteTrack tracking, four-factor weighted congestion index with a four-colour CI bar, TTC / PET risk alerts (TTC 1.1 s, HIGH 0.80), and a traffic signal with adaptive timing")

    w, h, y0 = 204.0, 176.0, 26.0
    gap = 23.5
    xs = [44 + i * (w + gap) for i in range(5)]

    def card(i: int, num: str, title: str, subs: list[str], note: str) -> float:
        x = xs[i]
        motifs.panel(a, p, x, y0, w, h, rx=18, sw=3.0, off=(5, 6))
        motifs.pill(a, p, x + 14, y0 + 22, num, "yellow", "paper_ink", font="mono", size=13.0, h=24,
                    pad=9, sw=2.2)
        label(a, p, x + 13, y0 + 158, note, "mono_m", fit(a, note, "mono_m", 12.8, w - 28), "paper_muted")
        label(a, p, x + 12, y0 + h + 26, title, "text_b", 20.5, "ink")
        for k, s_ in enumerate(subs):
            fs = fit(a, s_, "text_m", 14.5, w - 4)
            label(a, p, x + 12, y0 + h + 48 + k * 20, s_, "text_m", fs, "muted")
        return x

    # 01 · detect
    x = card(0, "01", "YOLOv12", ["5 vehicle classes", "conf 0.25 · frame skip 2"], "conf 0.25 · skip 2")
    ty0 = y0 + 46
    a.rect(x + 13, ty0, w - 26, 82, 12, fill="paper2", stroke="paper_ink", sw=2.2)
    clip = a.clip("p1", motifs.rr_path(x + 15, ty0 + 2, w - 30, 78, 10))
    with a.g(None, extra=f'clip-path="{clip}"'):
        a.rect(x + 15, ty0 + 22, w - 30, 40, 0, fill="asphalt", stroke=None)
        a.line(x + 22, ty0 + 42, x + w - 22, ty0 + 42, "lane", 2.0, dash="9 9", opacity=0.72)
        vehicle_at(a, p, x + 56, ty0 + 50, 0, 0.6, "car", "car_a")
        vehicle_at(a, p, x + 101, ty0 + 32, 0, 0.6, "car", "car_sky")
        vehicle_at(a, p, x + 146, ty0 + 50, 0, 0.6, "bus", "car_a")
        motifs.det_box(a, p, x + 56, ty0 + 50, 17, 12, "yellow", 5, 2.4)
        motifs.det_box(a, p, x + 146, ty0 + 50, 26, 12, "sky", 5, 2.4)

    # 02 · track
    x = card(1, "02", "ByteTrack", ["two-stage IoU matching", "30-frame track buffer"], "IoU match · buffer 30")
    a.path(f"M {n(x + 26)} {n(y0 + 136)} C {n(x + 56)} {n(y0 + 130)} {n(x + 34)} {n(y0 + 114)} {n(x + 56)} {n(y0 + 104)}",
           "none", "sky", 3.2, dash="3 8")
    a.path(f"M {n(x + 50)} {n(y0 + 100)} L {n(x + 56)} {n(y0 + 104)} L {n(x + 51)} {n(y0 + 109)}",
           "none", "sky", 3.2)
    vehicle_at(a, p, x + 66, y0 + 100, 0, 0.82, "car", "car_a")
    motifs.det_box(a, p, x + 66, y0 + 100, 23, 16, "yellow", 6, 2.6)
    motifs.pill(a, p, x + 102, y0 + 74, "#12", "paper", "paper_ink", font="mono", size=11.5, h=21, pad=8,
                sw=2.0)
    motifs.pill(a, p, x + 102, y0 + 99, "36 km/h", "yellow", "paper_ink", font="mono", size=11.5, h=21,
                pad=8, sw=2.0)

    # 03 · congestion
    x = card(2, "03", "Congestion index", ["four-factor weighted CI", "EMA smoothing · 4 levels"],
             "speed · density · time · queue")
    motifs.ci_scale(a, p, x + 17, y0 + 68, w - 34, 20)
    mx = x + 17 + (w - 34) * 0.42
    a.path(f"M {n(mx - 5)} {y0 + 94} L {n(mx)} {y0 + 100} L {n(mx + 5)} {y0 + 94} Z", "paper_ink", None)
    label(a, p, x + w / 2, y0 + 114, "0.30 · 0.60 · 0.80", "mono_m", 11.5, "paper_muted", anchor="middle")
    label(a, p, x + 18, y0 + 136, "0.42", "mono", 26, "paper_ink")
    label(a, p, x + w - 18, y0 + 135, "Mild", "text_b", 17, "paper_blue", anchor="end")

    # 04 · risk
    x = card(3, "04", "Risk alerts", ["TTC / PET risk engine", "same-direction filter"], "TTC 1.2 / 2.5 / 5.0 s")
    motifs.pill(a, p, x + w - 14, y0 + 66, "HIGH 0.80", "ci_red", "white", font="mono", size=12.0, h=23,
                pad=9, sw=2.0, anchor="end")
    vehicle_at(a, p, x + 52, y0 + 104, 0, 0.8, "car", "car_a")
    vehicle_at(a, p, x + 118, y0 + 104, 0, 0.8, "car", "car_sky")
    x1, x2 = x + 70, x + 100
    a.line(x1, y0 + 104, x2, y0 + 104, "ci_red", 2.6)
    a.path(f"M {n(x1 + 6)} {y0 + 99} L {n(x1)} {y0 + 104} L {n(x1 + 6)} {y0 + 109}", "none", "ci_red", 2.6)
    a.path(f"M {n(x2 - 6)} {y0 + 99} L {n(x2)} {y0 + 104} L {n(x2 - 6)} {y0 + 109}", "none", "ci_red", 2.6)
    label(a, p, (x1 + x2) / 2, y0 + 126, "TTC 1.1 s", "mono", 12.6, "ci_red", anchor="middle")

    # 05 · signal + dashboard
    x = card(4, "05", "Signal & dashboard", ["adaptive green/yellow/red", "FastAPI + WS + ECharts"],
             "localhost:8080")
    motifs.signal(a, p, x + 46, y0 + 92, s=0.62, lit="green", edge="paper_ink")
    rows = [("ci_green", "45 / 3 / 30"), ("ci_amber", "55 / 3 / 25"),
            ("ci_orange", "65 / 4 / 20"), ("ci_red", "80 / 4 / 15")]
    for k, (col, txt) in enumerate(rows):
        yy = y0 + 58 + k * 21
        a.circle(x + 96, yy - 4.5, 5.0, fill=col, stroke="paper_ink", sw=1.6)
        label(a, p, x + 108, yy, txt, "mono_m", 12.6, "paper_ink")

    for i in range(4):
        ax = xs[i] + w + 4
        motifs.arrow(a, p, ax, y0 + h / 2, ax + 15.5, y0 + h / 2, "blue", 4.6, 8.5)
    return a.render()


# ---------------------------------------------------------------------------
# 3 · Congestion index & rules (1200 × 400)
# ---------------------------------------------------------------------------

def index(p: dict) -> str:
    a = _art(p, "index", 400,
             "Congestion index explainer: weighted formula card (0.35 speed, 0.40 density, 0.20 travel time, 0.05 queue) with a worked example giving 0.42 Mild, a four-colour CI scale with 0.30 / 0.60 / 0.80 cuts and a CI 0.42 marker, TTC risk alert thresholds (1.2 / 2.5 / 5.0 s) and signal timing bars")

    # --- left: weighted formula card ---
    px, py, pw, ph = 44, 30, 396, 340
    motifs.panel(a, p, px, py, pw, ph, rx=20, sw=3.2, off=(7, 8))
    motifs.panel_title(a, p, px, py, pw, "Weighted congestion index", size=18)
    lx = px + 20
    label(a, p, lx, py + 62, "WEIGHTED SUM", "mono", 12.0, "paper_muted")
    label(a, p, lx, py + 88, "CI = 0.35·I_speed + 0.40·I_density", "mono", 16.8, "paper_ink")
    label(a, p, lx + 34, py + 112, "+ 0.20·I_time + 0.05·I_queue", "mono", 16.8, "paper_ink")
    a.line(px + 16, py + 134, px + pw - 16, py + 134, "paper_line", 2.0)
    label(a, p, lx, py + 158, "WORKED EXAMPLE", "mono", 12.0, "paper_muted")
    label(a, p, lx, py + 186, "0.35·0.44 + 0.40·0.45 + 0.20·0.40", "mono", 15.2, "paper_ink")
    label(a, p, lx, py + 210, "+ 0.05·0.08 = 0.42", "mono", 15.2, "paper_ink")
    motifs.pill(a, p, px + pw - 22, py + 204, "Mild", "ci_amber_soft", "paper_ink", font="text_b",
                size=14.0, h=27, pad=12, sw=2.2, anchor="end")
    label(a, p, lx, py + 242, "28 km/h · 54 veh/km/lane · 42 s · 8 queued", "mono_m",
          fit(a, "28 km/h · 54 veh/km/lane · 42 s · 8 queued", "mono_m", 12.6, pw - 40), "paper_muted")
    label(a, p, lx, py + 270, "EMA: CI_t = 0.4·CI_raw + 0.6·CI_prev", "mono", 13.4, "paper_ink")
    ref = "refs: 50 km/h · 120 veh/km/lane · 30 s · 100 veh"
    label(a, p, lx, py + 298, ref, "mono_m", fit(a, ref, "mono_m", 12.2, pw - 40), "paper_muted")
    label(a, p, lx, py + 322, "levels 0.30 / 0.60 / 0.80 → 4 classes", "mono_m", 12.2, "paper_muted")

    # --- right top: four-level scale ---
    sx, sy, sw_ = 480.0, 88.0, 672.0
    label(a, p, sx, 50, "Four CI levels", "text_b", 22, "ink")
    motifs.ci_scale(a, p, sx, sy, sw_, 30, rounded=True)
    for cut in (0.30, 0.60, 0.80):
        tx = sx + sw_ * cut
        a.line(tx, sy + 30, tx, sy + 38, "ink", 2.4)
        label(a, p, tx, sy - 9, f"{cut:.2f}", "mono", 14.5, "ink", anchor="middle")
    label(a, p, sx - 10, sy - 9, "0", "mono_m", 13.5, "muted", anchor="end")
    label(a, p, sx + sw_ + 10, sy - 9, "1.0", "mono_m", 13.5, "muted", anchor="start")
    mx = sx + sw_ * 0.42
    a.path(f"M {n(mx - 8)} {sy - 4} L {n(mx)} {sy + 4} L {n(mx + 8)} {sy - 4} Z", "ink", None)
    motifs.pill(a, p, mx, sy - 36, "CI 0.42 · Mild", "paper", "paper_ink", font="mono", size=14.0, h=27,
                pad=12, sw=2.2, anchor="middle", shadow="shadow", off=(3, 4))
    seg_ranges = [("Smooth", "0 – 0.30", 0.15, "ci_green"), ("Mild", "0.30 – 0.60", 0.45, "ci_amber"),
                  ("Moderate", "0.60 – 0.80", 0.70, "ci_orange"), ("Severe", "0.80 – 1.00", 0.90, "ci_red")]
    for name, rng, ctr, col in seg_ranges:
        nx = sx + sw_ * ctr
        a.circle(nx - text_w(a, "text_b", name, 18) / 2 - 11, sy + 56, 5.2, fill=col, stroke="paper_ink",
                 sw=1.6)
        label(a, p, nx, sy + 62, name, "text_b", 18, "ink", anchor="middle")
        label(a, p, nx, sy + 84, rng, "mono_m", 13.0, "muted", anchor="middle")

    # --- right bottom: two rule cards ---
    cy0, ch = 204.0, 172.0
    rx0, rw = 480.0, 334.0
    motifs.panel(a, p, rx0, cy0, rw, ch, rx=18, sw=3.0, off=(5, 6))
    motifs.panel_title(a, p, rx0, cy0, rw, "Risk alert thresholds", size=16.5)
    rows = [("HIGH", "ci_red", "1.2 s", "0.80", "white"),
            ("MID", "ci_orange", "2.5 s", "0.60", "white"),
            ("LOW", "ci_amber", "5.0 s", "0.30", "paper_ink")]
    for k, (lvl, col, ttc, prob, fg) in enumerate(rows):
        yy = cy0 + 64 + k * 26
        motifs.pill(a, p, rx0 + 18, yy, lvl, col, fg, font="mono", size=12.0, h=22, pad=9, sw=2.0)
        label(a, p, rx0 + 88, yy + 5, f"TTC ≤ {ttc}", "mono", 14.4, "paper_ink")
        label(a, p, rx0 + 200, yy + 5, f"prob {prob}", "mono_m", 13.6, "paper_ink2")
    label(a, p, rx0 + 18, cy0 + 154, "same dir 3 / 7 / 12 m", "mono_m", 12.4, "paper_muted")
    label(a, p, rx0 + rw - 18, cy0 + 154, "other 4 / 10 / 18 m", "mono_m", 12.4, "paper_muted", anchor="end")

    gx0, gw = 830.0, 322.0
    motifs.panel(a, p, gx0, cy0, gw, ch, rx=18, sw=3.0, off=(5, 6))
    motifs.panel_title(a, p, gx0, cy0, gw, "Signal timing (green / yellow / red)", size=16.5)
    sig = [("Smooth", 45, 3, 30), ("Mild", 55, 3, 25), ("Moderate", 65, 4, 20), ("Severe", 80, 4, 15)]
    for k, (name, g, yl, r) in enumerate(sig):
        yy = cy0 + 60 + k * 27
        label(a, p, gx0 + 18, yy + 5, name, "text", 13.5, "paper_ink")
        bx, bw, bh = gx0 + 84, 98.0, 10.0
        scale = bw / 99.0
        wg, wy, wr = g * scale, max(4.0, yl * scale), r * scale
        a.rect(bx, yy - 5, wg, bh, 3, fill="ci_green", stroke="paper_ink", sw=1.4)
        a.rect(bx + wg, yy - 5, wy, bh, 0, fill="ci_amber", stroke="paper_ink", sw=1.4)
        a.rect(bx + wg + wy, yy - 5, wr, bh, 3, fill="ci_red", stroke="paper_ink", sw=1.4)
        label(a, p, gx0 + gw - 14, yy + 5, f"{g} / {yl} / {r} s", "mono_m", 12.0, "paper_ink", anchor="end")
    return a.render()


# ---------------------------------------------------------------------------
# 4 · One-click start (1200 × 300)
# ---------------------------------------------------------------------------

def start(p: dict) -> str:
    a = _art(p, "start", 300,
             "One-click start: double-click 启动.bat on Windows or 启动.command on macOS, or run python3 start.py; the terminal opens the dashboard at http://localhost:8080")

    pill(a, p, 46, 38, "ONE-CLICK START", "yellow", "paper_ink", font="mono", size=14.5, h=32, pad=14, sw=2.4,
         shadow="blue", off=(4, 4), tilt=-1.6)
    label(a, p, 42, 122, "One-click", "display", 62, "ink", tracking=-0.01)
    d, _ = a.fonts["display"].path("start", 88, 40, 204, -0.01)
    a.path(d, "blue", None, transform="translate(6 7)")
    a.path(d, "ink", None)
    label(a, p, 46, 234, "Windows 10+ · macOS 12+", "text_m", 19.5, "ink2")
    motifs.pill(a, p, 46, 268, "启动.bat", "yellow", "paper_ink", font="cjk", size=17.5, h=37, pad=14, sw=2.4)
    motifs.pill(a, p, 168, 268, "启动.command", "car_sky", "paper_ink", font="cjk", size=17.5, h=37, pad=14,
                sw=2.4)

    motifs.arrow(a, p, 376, 158, 420, 158, "blue", 5.0, 10.0)

    motifs.terminal(a, p, 438, 46, 396, 180, [
        ("$ python3 start.py", "paper_ink", "mono"),
        ("[GPU] Apple MPS (Metal Performance Shaders)", "paper_muted", "mono_m"),
        ("Dashboard: http://localhost:8080", "paper_ink", "mono_m"),
        ("按 Ctrl+C 停止服务", "paper_muted", "cjk_m"),
    ], title="start.py", size=13.8, lh=22.5)

    motifs.arrow(a, p, 842, 158, 880, 158, "blue", 5.0, 10.0)

    motifs.dashboard_strip(a, p, 892, 34, 276, 232)
    return a.render()


# ---------------------------------------------------------------------------
# 5 · Site hero scene (1200 × 420) — larger tile + terminal + dashboard
# ---------------------------------------------------------------------------

def scene(p: dict) -> str:
    a = _art(p, "scene", 420,
             "Aerial traffic tile with a scanning drone and labelled vehicles beside a terminal card and the local dashboard preview")

    traffic_tile(a, p, 36, 34, 724, 352, zoom=1.26, angle=-14.0, drone=True)
    motifs.ci_chip(a, p, 590, 12, 0.42, "Mild", w=152, h=58)

    motifs.terminal(a, p, 794, 44, 372, 140, [
        ("$ python3 start.py", "paper_ink", "mono"),
        ("Dashboard: http://localhost:8080", "paper_ink", "mono_m"),
        ("按 Ctrl+C 停止服务", "paper_muted", "cjk_m"),
    ], title="start.py", size=14.0, lh=22.0)
    motifs.dashboard_strip(a, p, 794, 198, 372, 206)
    return a.render()
