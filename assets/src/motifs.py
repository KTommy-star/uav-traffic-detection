"""Motifs for the uav-traffic-detection editorial illustrations.

Aerial-survey visual language: top-down vehicles on an asphalt lane band,
axis-aligned detection brackets, a friendly survey drone, a four-segment
congestion scale, a traffic signal, a terminal card and a dashboard strip.

Bright "paper" objects (panels, map tiles, vehicles) keep a fixed dark ink
(`paper_*` tokens) in both themes; anything drawn directly on the page uses
theme tokens (`ink`, `ink2`, ...).
"""
from __future__ import annotations

import math

from artlib import Art, n

CI_SEGMENTS = [("ci_green", 0.30), ("ci_amber", 0.30), ("ci_orange", 0.20), ("ci_red", 0.20)]
CI_NAMES = ["Smooth", "Mild", "Moderate", "Severe"]
CI_CUTS = [0.30, 0.60, 0.80]


# ---------------------------------------------------------------------------
# Text helpers
# ---------------------------------------------------------------------------

def text_w(a: Art, font: str, text: str, size: float, tracking: float = 0.0) -> float:
    return a.fonts[font].width(text, size, tracking)


def label(a: Art, p: dict, x: float, y: float, text: str, font: str = "text", size: float = 18,
          color: str = "ink", *, tracking: float = 0.0, anchor: str = "start",
          opacity: float | None = None, cls: str = "") -> float:
    d, w = a.fonts[font].path(text, size, x, y, tracking, anchor)
    col = p.get(color, color)
    extra = f'class="{cls}"' if cls else ""
    a.path(d, col, None, opacity=opacity, extra=extra)
    return w


def tr(x: float, y: float, rot: float = 0.0, s: float = 1.0) -> str:
    parts = [f"translate({n(x)} {n(y)})"]
    if rot:
        parts.append(f"rotate({n(rot)})")
    if s != 1.0:
        parts.append(f"scale({n(s)})")
    return " ".join(parts)


def pill(a: Art, p: dict, x: float, y: float, text: str, fill: str = "yellow", fg: str = "paper_ink",
         *, font: str = "mono", size: float = 15.5, h: float = 28, pad: float = 11,
         stroke: str = "paper_ink", sw: float = 2.4, tilt: float = 0.0, anchor: str = "start",
         shadow: str | None = None, off: tuple[float, float] = (4, 4), rx: float | None = None,
         cls: str = "", tracking: float = 0.0) -> float:
    w = text_w(a, font, text, size, tracking) + pad * 2
    cx = x + (w / 2 if anchor == "start" else (-w / 2 if anchor == "end" else 0))
    r = h / 2 if rx is None else rx
    with a.g(f"translate({n(cx)} {n(y)}) rotate({n(tilt)})", extra=f'class="{cls}"' if cls else ""):
        if shadow:
            a.rect(-w / 2 + off[0], -h / 2 + off[1], w, h, r, fill=shadow, stroke=None)
        a.rect(-w / 2, -h / 2, w, h, r, fill=fill, stroke=stroke, sw=sw)
        label(a, p, 0, size * 0.355, text, font, size, fg, anchor="middle", tracking=tracking)
    return w


# ---------------------------------------------------------------------------
# Cards / panels
# ---------------------------------------------------------------------------

def panel(a: Art, p: dict, x: float, y: float, w: float, h: float, *, fill: str = "paper",
          stroke: str = "paper_ink", sw: float = 3.2, rx: float = 18, shadow: str | None = "shadow",
          off: tuple[float, float] = (6, 7), cls: str = "") -> None:
    if shadow:
        a.rect(x + off[0], y + off[1], w, h, rx, fill=shadow, stroke=None)
    a.rect(x, y, w, h, rx, fill=fill, stroke=stroke, sw=sw, cls=cls)


def panel_title(a: Art, p: dict, x: float, y: float, w: float, text: str, *, size: float = 17,
                color: str = "paper_blue", font: str = "text_b", rule: bool = True,
                pad: float = 16) -> None:
    label(a, p, x + pad, y + 26, text, font, size, color)
    if rule:
        a.line(x + 12, y + 38, x + w - 12, y + 38, "paper_line", 2.0)


def window_frame(a: Art, p: dict, x: float, y: float, w: float, h: float, title: str,
                 *, fill: str = "paper", bar: str = "paper2", rx: float = 16,
                 shadow: str | None = "shadow", off: tuple[float, float] = (6, 7),
                 dots: bool = True, title_font: str = "mono_m", title_size: float = 13.5,
                 bar_h: float = 32) -> None:
    """A browser / terminal window shell with a title bar and three dots."""
    if shadow:
        a.rect(x + off[0], y + off[1], w, h, rx, fill=shadow, stroke=None)
    a.rect(x, y, w, h, rx, fill=fill, stroke="paper_ink", sw=2.8)
    r = rx
    d = (f"M {n(x)} {n(y + bar_h)} V {n(y + r)} Q {n(x)} {n(y)} {n(x + r)} {n(y)} "
         f"H {n(x + w - r)} Q {n(x + w)} {n(y)} {n(x + w)} {n(y + r)} V {n(y + bar_h)} Z")
    a.path(d, fill=bar, stroke="paper_ink", sw=2.8)
    a.line(x + 1, y + bar_h, x + w - 1, y + bar_h, "paper_ink", 2.8, cap="butt")
    if dots:
        for i, col in enumerate(("ci_red", "ci_amber", "ci_green")):
            a.circle(x + 17 + i * 15, y + bar_h / 2, 4.4, fill=col, stroke="paper_ink", sw=1.6)
        label(a, p, x + w / 2 + 14, y + bar_h / 2 + 4.8, title, title_font, title_size, "paper_muted",
              anchor="middle")


# ---------------------------------------------------------------------------
# Vehicles (top-down, facing +x, centred at 0,0)
# ---------------------------------------------------------------------------

def vehicle(a: Art, p: dict, kind: str = "car", body: str = "car_a") -> None:
    """Top-down vehicle with fixed dark ink so it reads on asphalt in both themes."""
    if kind == "car":
        a.rect(-22, -11, 44, 22, 7.5, fill=body, stroke="paper_ink", sw=2.9)
        a.rect(4.2, -7.8, 4.4, 15.6, 2.0, fill="paper_ink", opacity=0.82)      # windshield
        a.rect(-11.2, -6.8, 2.8, 13.6, 1.4, fill="paper_ink", opacity=0.40)   # rear glass
        a.line(19.2, -6.2, 19.2, 6.2, "paper_line", 2.0)                      # front bumper
        a.line(-19.2, -6.2, -19.2, 6.2, "paper_line", 2.0)                    # rear bumper
    elif kind == "bus":
        a.rect(-34, -12, 68, 24, 6.5, fill=body, stroke="paper_ink", sw=2.9)
        a.rect(24.2, -9.2, 5.2, 18.4, 2.0, fill="paper_ink", opacity=0.82)
        a.rect(-10, -6.2, 15, 12.4, 2.4, fill="paper_line", stroke="paper_ink", sw=1.4)
        a.line(-21, -7.4, -21, 7.4, "paper_line", 1.8)
        a.line(-25.5, -7.4, -25.5, 7.4, "paper_line", 1.8)
        a.rect(-18, -3.2, 5.6, 6.4, 1.4, fill="paper_line", opacity=0.9)
    elif kind == "truck":
        a.rect(-33, -12, 38, 24, 3.5, fill=body, stroke="paper_ink", sw=2.9)
        for rx in (-24, -14, -4):
            a.line(rx, -9.4, rx, 9.4, "paper_line", 1.8)
        a.rect(7.5, -10.5, 22.5, 21, 5.5, fill="car_sky", stroke="paper_ink", sw=2.9)
        a.rect(21.4, -7.8, 4.6, 15.6, 2.0, fill="paper_ink", opacity=0.82)
    elif kind == "motorcycle":
        a.rect(-13, -5.2, 26, 10.4, 5.0, fill=body, stroke="paper_ink", sw=2.6)
        a.circle(-1.5, 0, 4.9, fill="car_yellow", stroke="paper_ink", sw=2.2)
        a.circle(-2.9, -1.4, 1.2, fill="white")
        a.line(8.5, -3.2, 10.5, 3.2, "paper_ink", 2.0)
    elif kind == "bicycle":
        a.rect(-11.5, -3.2, 23, 6.4, 3.2, fill=body, stroke="paper_ink", sw=2.5)
        a.circle(-1.0, 0, 4.3, fill="car_yellow", stroke="paper_ink", sw=2.0)
        a.circle(-2.2, -1.2, 1.05, fill="white")
    else:
        raise ValueError(f"unknown vehicle kind: {kind}")


def det_box(a: Art, p: dict, cx: float, cy: float, hw: float, hh: float, color: str = "yellow",
            corner: float = 8.5, sw: float = 3.0, cls: str = "", opacity: float | None = None,
            dash: str | None = None) -> None:
    x0, y0, x1, y1 = cx - hw, cy - hh, cx + hw, cy + hh
    c = min(corner, hw, hh)
    d = (f"M {n(x0)} {n(y0 + c)} V {n(y0)} H {n(x0 + c)} "
         f"M {n(x1 - c)} {n(y0)} H {n(x1)} V {n(y0 + c)} "
         f"M {n(x1)} {n(y1 - c)} V {n(y1)} H {n(x1 - c)} "
         f"M {n(x0 + c)} {n(y1)} H {n(x0)} V {n(y1 - c)}")
    col = p.get(color, color)
    a.path(d, "none", col, sw, opacity=opacity, dash=dash, extra=f'class="{cls}"' if cls else "")


# ---------------------------------------------------------------------------
# Road band + helpers
# ---------------------------------------------------------------------------

def road(a: Art, p: dict, cx: float, cy: float, length: float, width: float, *, angle: float = 0.0,
         lanes: int = 3, edge: float = 10.0, dash: str = "16 16", cls: str = "", rx: float = 20) -> None:
    with a.g(tr(cx, cy, angle), extra=f'class="{cls}"' if cls else ""):
        a.rect(-length / 2, -width / 2, length, width, rx, fill="asphalt", stroke="paper_ink", sw=3.2)
        a.line(-length / 2 + 16, -width / 2 + edge, length / 2 - 16, -width / 2 + edge, "lane", 2.4, opacity=0.9)
        a.line(-length / 2 + 16, width / 2 - edge, length / 2 - 16, width / 2 - edge, "lane", 2.4, opacity=0.9)
        for i in range(1, lanes):
            yy = -width / 2 + i * width / lanes
            a.line(-length / 2 + 12, yy, length / 2 - 12, yy, "lane", 2.6, dash=dash, opacity=0.72)


def on_road(cx: float, cy: float, angle: float, lx: float, ly: float) -> tuple[float, float]:
    ca, sa = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    return cx + lx * ca - ly * sa, cy + lx * sa + ly * ca


def arrow(a: Art, p: dict, x1: float, y1: float, x2: float, y2: float, color: str = "blue",
          sw: float = 4.0, head: float = 9.0, cls: str = "", dash: str | None = None) -> None:
    a.line(x1, y1, x2, y2, color, sw, cls=cls, dash=dash)
    ang = math.atan2(y2 - y1, x2 - x1)
    for da in (math.radians(152), math.radians(-152)):
        hx = x2 + head * math.cos(ang + da)
        hy = y2 + head * math.sin(ang + da)
        a.line(x2, y2, hx, hy, color, sw, cls=cls)


# ---------------------------------------------------------------------------
# Survey drone (friendly quadcopter, front view, centred at 0,0)
# ---------------------------------------------------------------------------

def _prop_blade(a: Art, length: float, width: float, fill: str, *, tip: str | None = None,
                stroke: str = "#1E242C", sw: float = 1.3, highlight: str | None = None) -> None:
    """One slim propeller blade along +x from the hub, with optional coloured tip."""
    L, w = length, width
    d = (f"M 4 0 C 9 {n(-w * 0.85)} {n(L * 0.50)} {n(-w * 1.02)} {n(L * 0.84)} {n(-w * 0.52)} "
         f"C {n(L * 0.97)} {n(-w * 0.28)} {n(L * 1.0)} {n(w * 0.12)} {n(L * 0.92)} {n(w * 0.46)} "
         f"C {n(L * 0.62)} {n(w * 0.96)} 10 {n(w * 0.85)} 4 0 Z")
    a.path(d, fill, stroke, sw)
    if tip:
        td = (f"M {n(L * 0.80)} {n(-w * 0.62)} C {n(L * 0.90)} {n(-w * 0.44)} {n(L * 0.98)} {n(-w * 0.16)} "
              f"{n(L * 0.99)} {n(w * 0.08)} C {n(L * 0.99)} {n(w * 0.24)} {n(L * 0.96)} {n(w * 0.36)} {n(L * 0.92)} {n(w * 0.46)} "
              f"C {n(L * 0.88)} {n(w * 0.10)} {n(L * 0.85)} {n(-w * 0.24)} {n(L * 0.80)} {n(-w * 0.58)} Z")
        a.path(td, tip, None)
    if highlight:
        a.path(f"M 10 {n(-w * 0.5)} C {n(L * 0.3)} {n(-w * 0.92)} {n(L * 0.58)} {n(-w * 0.88)} "
               f"{n(L * 0.8)} {n(-w * 0.46)}", "none", highlight, 1.3, opacity=0.42)


def _rotor(a: Art, x: float, y: float, *, scale: float = 1.0, base: float = 12.0, lit: bool = True,
           tip: str = "#FFC53D") -> None:
    """Motor pod + two folded-propeller blades seen from a raised front view."""
    with a.g(tr(x, y, 0, scale)):
        # faint motion disc behind the blades
        a.ellipse(0, -2, 52, 13.5, fill="#FFFFFF", opacity=0.14)
        # blades: near blade sweeps right-down, far blade left-up
        with a.g(tr(0, 0, 8)):
            _prop_blade(a, 46.0, 8.6, "#2E343D", tip=tip, highlight="#7E8894")
        with a.g(tr(0, -1, 188)):
            _prop_blade(a, 44.0, 8.0, "#3A414B", tip=tip, highlight="#7E8894")
        # motor cap with metallic highlight
        a.ellipse(0, 3.2, base * 0.95, base * 0.52, fill="#0B1219", opacity=0.35)
        a.rect(-base * 0.78, -base * 0.62, base * 1.56, base * 1.1, base * 0.42,
               fill=a.linear(f"mt-{int(x)}-{int(y)}", [(0, "#59636F", 1), (0.5, "#2E353F", 1), (1, "#171C23", 1)],
                             x1=-8, y1=-6, x2=8, y2=6), stroke="#1E242C", sw=1.3)
        # cone / hub top
        a.ellipse(0, -base * 0.60, base * 0.62, base * 0.34,
                  fill=a.linear(f"hub-{int(x)}-{int(y)}", [(0, "#E9EDF2", 1), (0.55, "#A9B2BE", 1), (1, "#5E6874", 1)],
                                x1=-5, y1=-3, x2=5, y2=3), stroke="#1E242C", sw=1.1)
        a.ellipse(-base * 0.18, -base * 0.66, base * 0.26, base * 0.12, fill="#FFFFFF", opacity=0.85)


def drone(a: Art, p: dict, x: float, y: float, *, s: float = 1.0, tilt: float = 0.0,
          led: str = "green", edge: str = "ink", cls: str = "a-drone") -> None:
    """Studio-style folding quadcopter after DJI product illustrations.

    Raised three-quarter front view: light warm-grey moulded shell with soft
    gradients, folded arms ending in dark motor pods with slim two-blade
    propellers (safety-yellow tips), a dark gimbal ball with a coated glass
    lens, two forward vision sensors and a green status LED.  Outlines are
    thin graphite rather than heavy ink, so the volume reads as a product
    render.  Local extents: x -144..144, y -56..95.
    """
    ink = "#2C3541"
    with a.g(tr(x, y, tilt, s), extra=f'class="{cls}"' if cls else ""):
        g_shadow = a.radial("dr-shadow", [(0, "#0A1826", 0.30), (0.55, "#0A1826", 0.14), (1, "#0A1826", 0)],
                            cx=0.5, cy=0.5, r=0.5)
        g_shell = a.linear("dj-shell", [(0, "#FAFBFC", 1), (0.34, "#E7EAEE", 1), (0.70, "#CDD2DA", 1),
                                        (1, "#A9B0BB", 1)], x1=-34, y1=-42, x2=36, y2=36)
        g_seam = a.linear("dj-seam", [(0, "#FFFFFF", 0.0), (0.5, "#FFFFFF", 0.55), (1, "#FFFFFF", 0.0)],
                          x1=-36, y1=0, x2=36, y2=0)
        g_visor = a.linear("dj-visor", [(0, "#2C343F", 1), (0.55, "#151B23", 1), (1, "#0B1016", 1)],
                           x1=-26, y1=12, x2=24, y2=30)
        g_arm_f = a.linear("dj-armf", [(0, "#F1F3F6", 1), (0.45, "#D4D9E0", 1), (1, "#9BA3AF", 1)],
                           x1=0, y1=-6, x2=0, y2=20)
        g_arm_b = a.linear("dj-armb", [(0, "#C9CFD7", 1), (1, "#8D95A1", 1)], x1=0, y1=-40, x2=0, y2=-8)
        g_ball = a.radial("dj-ball", [(0, "#5F6B7A", 1), (0.5, "#2B3440", 1), (1, "#0D1218", 1)],
                          cx=0.36, cy=0.28, r=0.82)
        g_lens = a.radial("dj-lens", [(0, "#EAFCFF", 1), (0.24, "#7EDFFF", 1), (0.55, "#1E82D8", 1),
                                      (0.82, "#0C3762", 1), (1, "#041323", 1)], cx=0.35, cy=0.30, r=0.86)
        g_glow = a.radial("dj-glow", [(0, "#C7FFD6", 0.95), (0.4, "#4ADE80", 0.55), (1, "#4ADE80", 0)],
                          cx=0.5, cy=0.5, r=0.5)

        # 0 · soft studio shadow on the plane below
        a.ellipse(0, 82, 122, 16, fill=g_shadow, stroke=None)

        # 1 · rear arms (swept back, darker) + rear motor pods & props
        for sx in (-1, 1):
            a.path(f"M {n(sx * 22)} -22 C {n(sx * 42)} -30 {n(sx * 60)} -36 {n(sx * 76)} -40 "
                   f"L {n(sx * 78)} -30 C {n(sx * 60)} -26 {n(sx * 42)} -16 {n(sx * 28)} -8 Z",
                   g_arm_b, ink, 1.5)
        _rotor(a, -78, -38, scale=0.80, base=11.0)
        _rotor(a, 78, -38, scale=0.80, base=11.0)

        # 2 · fuselage top shell
        shell = ("M 0 -42 C 24 -42 40 -30 42 -10 C 44 6 36 22 22 31 "
                 "C 14 35 8 37 0 37 C -8 37 -14 35 -22 31 C -36 22 -44 6 -42 -10 C -40 -30 -24 -42 0 -42 Z")
        # belly thickness (dark underside)
        a.path("M -34 20 C -24 36 24 36 34 20 L 28 34 C 16 44 -16 44 -28 34 Z", "#7E8794", ink, 1.6)
        a.path(shell, g_shell, ink, 1.9)
        # top gloss + seam lines (battery lid)
        a.ellipse(-12, -24, 24, 9.5, fill="#FFFFFF", opacity=0.55)
        a.path("M -40 -12 C -22 -18 22 -18 40 -12", "none", "#98A1AD", 1.5, opacity=0.85)
        a.path("M 0 -42 V -16", "none", "#A9B1BD", 1.4, opacity=0.7)
        a.path("M -30 -30 C -22 -36 -10 -39 0 -39", "none", g_seam, 1.8, opacity=0.9)
        # side vents
        for k in range(3):
            a.line(26 + k * 4.2, -8 + k * 6.2, 32 + k * 3.4, -6 + k * 6.2, "#8D96A3", 1.6, opacity=0.75)
            a.line(-26 - k * 4.2, -8 + k * 6.2, -32 - k * 3.4, -6 + k * 6.2, "#8D96A3", 1.6, opacity=0.75)

        # 3 · front visor with two vision sensors + status LED
        a.path("M -28 12 C -14 8 14 8 28 12 C 30 18 28 26 22 29 C 10 34 -10 34 -22 29 C -28 26 -30 18 -28 12 Z",
               g_visor, ink, 1.6)
        for sx in (-1, 1):
            a.circle(sx * 13.5, 20.5, 5.4, fill="#0A0F15", stroke="#566270", sw=1.3)
            a.circle(sx * 13.5, 20.5, 2.9, fill="#1C4F7A")
            a.ellipse(sx * 13.5 - 1.2, 19.0, 1.2, 0.8, fill="#BFEFFF", opacity=0.9)
        # LED (status) with glow
        a.circle(25, 6, 10.0, fill=g_glow, stroke=None, cls="a-led-glow")
        a.circle(25, 6, 3.6, fill="#A6FFBC", stroke="#1E8A4C", sw=1.3, cls="a-led")
        a.circle(24.1, 5.2, 1.1, fill="#FFFFFF")

        # 4 · front arms (closer & brighter) + collars
        for sx in (-1, 1):
            a.path(f"M {n(sx * 34)} 2 C {n(sx * 54)} 4 {n(sx * 76)} 10 {n(sx * 92)} 20 "
                   f"L {n(sx * 98)} 10 C {n(sx * 80)} 0 {n(sx * 56)} -6 {n(sx * 36)} -8 Z",
                   g_arm_f, ink, 1.6)
            a.ellipse(sx * 37, -2, 6.0, 9.6, fill="#B4BBC5", stroke=ink, sw=1.3,
                      transform=f"rotate({n(sx * -14)} {n(sx * 37)} -2)")
        _rotor(a, -96, 17, scale=1.0, base=12.6)
        _rotor(a, 96, 17, scale=1.0, base=12.6)

        # 5 · gimbal yoke + camera ball + coated lens
        a.rect(-10, 31, 20, 11, 4.5, fill="#242B34", stroke=ink, sw=1.4)
        a.path("M -14 38 C -27 42 -29 56 -17 62", "none", "#2A323C", 6.4)
        a.path("M 14 38 C 27 42 29 56 17 62", "none", "#2A323C", 6.4)
        a.path("M -14 38 C -25 42 -27 54 -18 59", "none", "#77828F", 1.8, opacity=0.7)
        a.path("M 14 38 C 25 42 27 54 18 59", "none", "#77828F", 1.8, opacity=0.7)
        a.circle(0, 55, 21.0, fill=g_ball, stroke=ink, sw=1.8)
        a.path("M -15 64.5 A 18.5 18.5 0 0 0 17 62", "none", "#9FC4E6", 2.0, opacity=0.5)
        a.circle(0, 55, 14.4, fill="#101720", stroke="#7D8A99", sw=1.7)
        a.circle(0, 55, 11.8, fill=g_lens, stroke="#06121F", sw=1.2)
        a.ellipse(-4.0, 50.4, 4.0, 2.7, fill="#FFFFFF", opacity=0.94)
        a.circle(4.4, 59.6, 1.8, fill="#D6F6FF", opacity=0.85)
        a.circle(-17.5, 55, 4.6, fill="#39434F", stroke=ink, sw=1.2)
        a.circle(17.5, 55, 4.6, fill="#39434F", stroke=ink, sw=1.2)


# ---------------------------------------------------------------------------
# CI scale
# ---------------------------------------------------------------------------

def seg_path(x: float, y: float, w: float, h: float, r: float, left: bool, right: bool) -> str:
    rl = r if left else 0.0
    rr = r if right else 0.0
    return (f"M {n(x + rl)} {n(y)} H {n(x + w - rr)} "
            + (f"A {n(rr)} {n(rr)} 0 0 1 {n(x + w)} {n(y + rr)} " if rr else "")
            + f"V {n(y + h - rr)} "
            + (f"A {n(rr)} {n(rr)} 0 0 1 {n(x + w - rr)} {n(y + h)} " if rr else "")
            + f"H {n(x + rl)} "
            + (f"A {n(rl)} {n(rl)} 0 0 1 {n(x)} {n(y + h - rl)} " if rl else "")
            + f"V {n(y + rl)} "
            + (f"A {n(rl)} {n(rl)} 0 0 1 {n(x + rl)} {n(y)} " if rl else "")
            + "Z")


def ci_scale(a: Art, p: dict, x: float, y: float, w: float, h: float = 22, *, rounded: bool = True,
             stroke: str = "paper_ink", sw: float = 2.8) -> None:
    """Four-segment congestion bar spanning [0, 1]; colours are fixed CI tokens."""
    cx = x
    nseg = len(CI_SEGMENTS)
    for i, (col, frac) in enumerate(CI_SEGMENTS):
        sw_ = w * frac
        if rounded:
            d = seg_path(cx, y, sw_, h, h / 2, i == 0, i == nseg - 1)
            a.path(d, p[col], stroke, sw)
        else:
            a.rect(cx, y, sw_, h, 0, fill=col, stroke=stroke, sw=sw)
        cx += sw_


def ci_chip(a: Art, p: dict, x: float, y: float, value: float, level: str = "Mild", *,
            w: float = 152, h: float = 64, cls: str = "") -> None:
    """White chip: CI label + big value on the left; level word + mini bar on the right.
    Sizes with h <= 58 switch to the compact layout used by the hero scenes."""
    off = (5, 6)
    compact = h <= 58
    with a.g(f"translate({n(x)} {n(y)})", extra=f'class="{cls}"' if cls else ""):
        a.rect(off[0], off[1], w, h, 13, fill="shadow", stroke=None)
        a.rect(0, 0, w, h, 13, fill="paper", stroke="paper_ink", sw=2.8)
        if compact:
            label(a, p, 12, 19, "CI", "mono_m", 12.0, "paper_muted")
            label(a, p, 12, 45, f"{value:.2f}", "mono", 22.0, "paper_ink")
            label(a, p, w - 12, 19, level, "text_b", 14.0, "paper_blue", anchor="end")
            bx, bw = 64.0, w - 76.0
            cx = bx
            for col, frac in CI_SEGMENTS:
                sw_ = bw * frac
                a.rect(cx, 34, sw_, 8.0, 0, fill=col, stroke=None)
                cx += sw_
            mx = bx + bw * max(0.0, min(1.0, value))
            a.path(f"M {n(mx - 4.2)} 29.5 L {n(mx)} 23.5 L {n(mx + 4.2)} 29.5 Z", "paper_ink", None)
            label(a, p, w - 12, 53, "0 – 1", "mono_m", 9.5, "paper_muted", anchor="end")
        else:
            label(a, p, 14, 23, "CI", "mono_m", 13.0, "paper_muted")
            label(a, p, 14, 52, f"{value:.2f}", "mono", 25.0, "paper_ink")
            bx, bw = 82.0, w - 96.0
            label(a, p, w - 14, 23, level, "text_b", 15.0, "paper_blue", anchor="end")
            cx = bx
            for col, frac in CI_SEGMENTS:
                sw_ = bw * frac
                a.rect(cx, 39, sw_, 9.0, 0, fill=col, stroke=None)
                cx += sw_
            mx = bx + bw * max(0.0, min(1.0, value))
            a.path(f"M {n(mx - 4.8)} 34.5 L {n(mx)} 27.5 L {n(mx + 4.8)} 34.5 Z", "paper_ink", None)


def signal(a: Art, p: dict, x: float, y: float, *, s: float = 1.0, lit: str = "green",
           edge: str = "ink", cls: str = "") -> None:
    """Vertical three-lamp traffic signal, centred at (0,0), ~54 x 142 with mount."""
    e = p.get(edge, edge)
    with a.g(tr(x, y, 0, s), extra=f'class="{cls}"' if cls else ""):
        a.line(0, 46, 0, 68, e, 5.0)
        a.rect(-27, -57, 54, 114, 15, fill="paper_ink", stroke=e, sw=3.2)
        a.rect(-19, -50, 38, 100, 9, fill="white", stroke="none", opacity=0.07)
        lamps = [("red", -35), ("amber", 0), ("green", 35)]
        for name, ky in lamps:
            on = name == lit
            col = {"red": "ci_red", "amber": "ci_amber", "green": "ci_green"}[name]
            if on:
                a.circle(0, ky, 20.0, fill=col, opacity=0.30)
                a.circle(0, ky, 12.6, fill=col, stroke="white", sw=2.4, cls="a-lamp")
                a.circle(-3.6, ky - 3.6, 3.4, fill="white", opacity=0.85)
            else:
                a.circle(0, ky, 12.6, fill=col, opacity=0.20)


# ---------------------------------------------------------------------------
# Terminal + dashboard mini cards
# ---------------------------------------------------------------------------

def terminal(a: Art, p: dict, x: float, y: float, w: float, h: float, lines: list[tuple[str, str, str]],
             title: str = "terminal", *, cls: str = "", cursor: bool = True, size: float = 15.5,
             lh: float = 24.0) -> None:
    window_frame(a, p, x, y, w, h, title)
    ty = y + 32 + 28
    last_x, last_y = x + 18, ty
    for text, color, font in lines:
        ww = label(a, p, x + 18, ty, text, font, size, color)
        last_x, last_y = x + 18 + ww, ty
        ty += lh
    if cursor:
        a.rect(last_x + 5, last_y - size * 0.74, size * 0.56, size * 0.96, 2.0, fill="yellow",
               stroke=None, cls="a-cursor")


def dashboard_strip(a: Art, p: dict, x: float, y: float, w: float, h: float, *, cls: str = "") -> None:
    """Schematic dashboard preview inside a browser window (not a screenshot)."""
    window_frame(a, p, x, y, w, h, "localhost:8080", title_font="mono_m", title_size=13.0)
    bx, by, bw, bh = x + 13, y + 32 + 11, w - 26, h - 32 - 22
    vw = bw * 0.55
    # video tile
    a.rect(bx, by, vw, bh, 10, fill="paper2", stroke="paper_ink", sw=2.2)
    clip = a.clip("dash-video", rr_path(bx + 2, by + 2, vw - 4, bh - 4, 8))
    with a.g(None, extra=f'clip-path="{clip}"'):
        a.rect(bx + 2, by + bh * 0.27, vw - 4, bh * 0.46, 0, fill="asphalt", stroke=None)
        a.line(bx + 8, by + bh * 0.50, bx + vw - 8, by + bh * 0.50, "lane", 2.0, dash="8 9", opacity=0.7)
        cx1, cy1 = bx + vw * 0.32, by + bh * 0.39
        cx2, cy2 = bx + vw * 0.66, by + bh * 0.62
        with a.g(tr(cx1, cy1, 0, 0.58)):
            vehicle(a, p, "car", "car_a")
        with a.g(tr(cx2, cy2, 180, 0.58)):
            vehicle(a, p, "bus", "car_a")
        det_box(a, p, cx1, cy1, 18, 13, "yellow", 5, 2.4)
        det_box(a, p, cx2, cy2, 27, 12, "sky", 5, 2.4)
    label(a, p, bx + 9, by + bh - 8, "REC", "mono", 11.0, "ci_red")
    a.circle(bx + vw - 13, by + bh - 12, 3.8, fill="ci_red", cls="a-rec")
    if bh >= 150:
        # vehicle-count pill + tiny speed tag inside the video tile
        a.rect(bx + 8, by + 8, 56, 19, 9.5, fill="paper", stroke="paper_ink", sw=1.5)
        label(a, p, bx + 36, by + 21.5, "12 veh", "mono", 10.5, "paper_ink", anchor="middle")
        a.rect(bx + vw - 58, by + bh * 0.39 + 15, 48, 18, 9.0, fill="yellow", stroke="paper_ink", sw=1.3)
        label(a, p, bx + vw - 34, by + bh * 0.39 + 28, "36 km/h", "mono", 9.6, "paper_ink", anchor="middle")
    # right column
    rx0 = bx + vw + 11
    rw = bw - vw - 11
    label(a, p, rx0, by + 13, "CI", "mono_m", 12.0, "paper_muted")
    label(a, p, rx0, by + 37, "0.42", "mono", 21, "paper_ink")
    label(a, p, rx0 + rw, by + 13, "Mild", "text_b", 13.0, "paper_blue", anchor="end")
    cx = rx0
    for col, frac in CI_SEGMENTS:
        sw_ = rw * frac
        a.rect(cx, by + 47, sw_, 8.0, 0, fill=col, stroke=None)
        cx += sw_
    mx = rx0 + rw * 0.42
    a.path(f"M {n(mx - 4.0)} {by + 43.5} L {n(mx)} {by + 37.5} L {n(mx + 4.0)} {by + 43.5} Z",
           "paper_ink", None)
    # mini signal row
    sy = by + 68
    if sy + 24 <= by + bh:
        a.rect(rx0, sy, rw, 25, 8, fill="paper2", stroke="paper_ink", sw=2.0)
        cols = [("ci_red", 0.22), ("ci_amber", 0.22), ("ci_green", 1.0)]
        for i, (col, op) in enumerate(cols):
            a.circle(rx0 + 15 + i * 17, sy + 12.5, 5.0, fill=col, opacity=op, stroke="paper_ink", sw=1.4)
        a.line(rx0 + 60, sy + 12.5, rx0 + rw - 9, sy + 12.5, "paper_line", 3.0)
        a.line(rx0 + 60, sy + 12.5, rx0 + 60 + (rw - 69) * 0.62, sy + 12.5, "paper_blue", 3.0)
    # CI trend sparkline when the card is tall enough
    ty0 = sy + 33
    if by + bh - ty0 >= 34:
        th_ = by + bh - ty0
        a.rect(rx0, ty0, rw, th_, 8, fill="paper2", stroke="paper_ink", sw=1.8)
        label(a, p, rx0 + 7, ty0 + 13, "trend", "mono_m", 9.6, "paper_muted")
        ys = [0.62, 0.48, 0.55, 0.40, 0.46, 0.30, 0.34, 0.24]
        x0, x1 = rx0 + 7, rx0 + rw - 7
        ytop, ybot = ty0 + 19, ty0 + th_ - 8
        pts = [(x0 + (x1 - x0) * i / (len(ys) - 1), ybot - (ybot - ytop) * v) for i, v in enumerate(ys)]
        d = "M " + " L ".join(f"{n(px)} {n(py)}" for px, py in pts)
        a.path(d + f" L {n(x1)} {n(ybot)} L {n(x0)} {n(ybot)} Z", "paper_blue", None, opacity=0.14)
        a.path(d, "none", "paper_blue", 2.2)
        a.circle(pts[-1][0], pts[-1][1], 3.0, fill="paper_blue", stroke="paper", sw=1.4)


def rr_path(x: float, y: float, w: float, h: float, r: float) -> str:
    return (f"M {n(x + r)} {n(y)} H {n(x + w - r)} Q {n(x + w)} {n(y)} {n(x + w)} {n(y + r)} "
            f"V {n(y + h - r)} Q {n(x + w)} {n(y + h)} {n(x + w - r)} {n(y + h)} "
            f"H {n(x + r)} Q {n(x)} {n(y + h)} {n(x)} {n(y + h - r)} "
            f"V {n(y + r)} Q {n(x)} {n(y)} {n(x + r)} {n(y)} Z")
