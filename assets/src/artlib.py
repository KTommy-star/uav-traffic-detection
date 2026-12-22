"""Hand-built SVG toolkit for the uav-traffic-detection README / site illustrations.

Everything is composed as SVG geometry.  Lettering is converted to outlined
paths (Barlow Condensed, Barlow, JetBrains Mono, Noto Sans SC — all SIL OFL
1.1), so the exported files carry no live <text>, no font-family and no
external requests.  Each scene is rendered twice from one geometry with two
token palettes: light (for GitHub's white README) and dark (for #0d1117).
"""
from __future__ import annotations

import math
from pathlib import Path
from xml.sax.saxutils import escape

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

# ---------------------------------------------------------------------------
# Palettes — one meaning per colour, two independent themes (not an inversion)
# Derived from the dashboard's own tokens (#1565c0 headings, #4fc3f7 header
# line, #66bb6a/#ffa726/#ff7043/#ef5350 congestion ramp) deepened for contrast.
# ---------------------------------------------------------------------------

LIGHT = {
    "name": "light",
    "ink": "#102A43",          # outer contours, wordmark, headings
    "ink2": "#334E68",         # secondary text and lines
    "muted": "#627D98",        # captions, tick labels
    "paper": "#FFFFFF",        # bright paper objects (same in both themes)
    "paper2": "#F2F6FA",       # cool mist panel
    "paper_ink": "#102A43",    # ink printed on bright paper — fixed in both themes
    "paper_line": "#C7D7E8",   # hairlines on paper
    "paper_shade": "#DCE7F2",  # soft inner shadow on paper
    "paper_ink2": "#486581",   # secondary ink on bright paper (fixed)
    "paper_muted": "#6B7F96",  # muted ink on bright paper (fixed)
    "paper_blue": "#1565C0",   # accent ink on bright paper (fixed)
    "paper_sky": "#0E8FBF",
    "ci_green": "#2F9E58",     # CI fills — fixed on both themes
    "ci_amber": "#E39A12",
    "ci_orange": "#E3632C",
    "ci_red": "#CE3A42",
    "ci_green_soft": "#DCEFE2",
    "ci_amber_soft": "#FBEBCF",
    "ci_orange_soft": "#FBE1D4",
    "ci_red_soft": "#F8D9DB",
    "car_a": "#FFFFFF",        # vehicle paints — fixed bright in both themes
    "car_b": "#E4EEF8",
    "car_sky": "#C7E9FB",
    "car_blue": "#CBDCF5",
    "car_yellow": "#FFC53D",

    "blue": "#1565C0",         # primary brand blue (dashboard h3)
    "blue_deep": "#0D47A1",
    "blue_soft": "#BBDEFB",
    "sky": "#4FC3F7",          # dashboard header line -> scan cones, trails
    "sky_deep": "#0E8FBF",
    "sky_soft": "#D9F1FD",
    "yellow": "#FFC53D",       # safety yellow -> callout pills, drone LED
    "yellow_deep": "#DE9B0C",
    "green": "#35A45C",        # congestion level 1 / signal green
    "amber": "#F29A1F",        # congestion level 2
    "orange": "#EC6A32",       # congestion level 3
    "red": "#D93F45",          # congestion level 4 / signal red
    "asphalt": "#16304F",      # road band
    "asphalt2": "#22456B",     # road shoulder / highlight
    "lane": "#FFFFFF",         # lane markings
    "white": "#FFFFFF",
    "shadow": "#102A43",       # hard offset shadows
    "cone": "#4FC3F7",         # translucent drone scan cone
}

DARK = {
    "name": "dark",
    "ink": "#EAF2FB",
    "ink2": "#B8CADF",
    "muted": "#8FA6BF",
    "paper": "#FFFFFF",
    "paper2": "#F2F6FA",
    "paper_ink": "#102A43",    # fixed dark ink on bright paper
    "paper_line": "#C7D7E8",
    "paper_shade": "#DCE7F2",
    "paper_ink2": "#486581",   # secondary ink on bright paper (fixed)
    "paper_muted": "#6B7F96",  # muted ink on bright paper (fixed)
    "paper_blue": "#1565C0",   # accent ink on bright paper (fixed)
    "paper_sky": "#0E8FBF",
    "ci_green": "#2F9E58",     # CI fills — fixed on both themes
    "ci_amber": "#E39A12",
    "ci_orange": "#E3632C",
    "ci_red": "#CE3A42",
    "ci_green_soft": "#DCEFE2",
    "ci_amber_soft": "#FBEBCF",
    "ci_orange_soft": "#FBE1D4",
    "ci_red_soft": "#F8D9DB",
    "car_a": "#FFFFFF",        # vehicle paints — fixed bright in both themes
    "car_b": "#E4EEF8",
    "car_sky": "#C7E9FB",
    "car_blue": "#CBDCF5",
    "car_yellow": "#FFC53D",
    "blue": "#7DB6FF",
    "blue_deep": "#5C9DF0",
    "blue_soft": "#244B78",
    "sky": "#7AD8FF",
    "sky_deep": "#5BC8F2",
    "sky_soft": "#17405B",
    "yellow": "#FFD45C",
    "yellow_deep": "#F2B722",
    "green": "#56C97B",
    "amber": "#FFB53D",
    "orange": "#FF8A57",
    "red": "#F4656B",
    "asphalt": "#13293F",
    "asphalt2": "#1D3D5C",
    "lane": "#EAF2FB",
    "white": "#FFFFFF",
    "shadow": "#4E8CD9",
    "cone": "#7AD8FF",
}

PALETTES = {"light": LIGHT, "dark": DARK}


def n(v: float) -> str:
    """Compact number formatting for path coordinates."""
    if abs(v - round(v)) < 1e-6:
        return str(int(round(v)))
    return ("%.2f" % v).rstrip("0").rstrip(".")


def n1(v: float) -> str:
    """Coarser (0.1) formatting for dense glyph outlines."""
    if abs(v - round(v)) < 1e-6:
        return str(int(round(v)))
    return ("%.1f" % v).rstrip("0").rstrip(".")


class Outliner:
    """Convert a line of text into one outlined SVG path."""

    def __init__(self, font_path: str | Path, wght: float | None = None, ntos=None):
        font = TTFont(str(font_path))
        axes = {a.axisTag: (a.minValue, a.defaultValue, a.maxValue) for a in font["fvar"].axes} if "fvar" in font else {}
        loc = {}
        if "wght" in axes and wght is not None:
            loc["wght"] = max(axes["wght"][0], min(axes["wght"][2], wght))
        if loc:
            font = instantiateVariableFont(font, loc, inplace=False)
        self.font = font
        self.gs = font.getGlyphSet()
        self.cmap = font.getBestCmap()
        self.upem = font["head"].unitsPerEm
        self.hmtx = font["hmtx"]
        self._ntos = ntos or n1

    def _layout(self, text: str, size: float, x: float, y: float, tracking: float, anchor: str):
        scale = size / self.upem
        glyph_names = []
        advances = []
        for ch in text:
            gname = self.cmap.get(ord(ch))
            if gname is None:
                raise KeyError(f"Missing glyph for {ch!r} in {self.font['name'].getDebugName(4)}")
            glyph_names.append(gname)
            advances.append(self.hmtx.metrics[gname][0] * scale)
        track = tracking * size
        total = sum(advances) + track * max(0, len(text) - 1)
        if anchor == "middle":
            x -= total / 2
        elif anchor == "end":
            x -= total
        return x, glyph_names, advances, total, track

    def width(self, text: str, size: float, tracking: float = 0.0) -> float:
        _, _, _, total, _ = self._layout(text, size, 0, 0, tracking, "start")
        return total

    def path(self, text: str, size: float, x: float, y: float, tracking: float = 0.0,
             anchor: str = "start", skew: float = 0.0) -> tuple[str, float]:
        """Return (path_d, advance_width).  `skew` in degrees leans the glyphs
        to the right around the baseline (positive = forward italic)."""
        x0, glyph_names, advances, total, track = self._layout(text, size, x, y, tracking, anchor)
        scale = size / self.upem
        pen = SVGPathPen(self.gs, ntos=self._ntos)
        cursor = x0
        ks = math.tan(math.radians(skew))
        for gname, adv in zip(glyph_names, advances):
            # lean around the baseline: x' = x - ks * (y - baseline) == x + ks*(y_baseline - y)
            tpen = TransformPen(pen, (scale, 0, ks * scale, -scale, cursor - ks * y, y))
            self.gs[gname].draw(tpen)
            cursor += adv + track
        return pen.getCommands(), total


class Art:
    """Accumulates SVG fragments and writes a compact standalone file."""

    def __init__(self, width: int, height: int, p: dict, label: str, *, prefix: str = "c"):
        self.w, self.h, self.p, self.label = width, height, p, label
        self.prefix = prefix
        self.defs: list[str] = []
        self.body: list[str] = []
        self._ids: set[str] = set()
        self._order = 0

    # ---- token / id helpers ------------------------------------------------
    def c(self, v: str | None) -> str | None:
        """Resolve a palette token (or pass through a literal colour)."""
        if v is None or v == "none":
            return v
        if v in self.p:
            return self.p[v]
        if v.startswith("#") or v.startswith("url("):
            return v
        raise KeyError(f"Unknown colour token: {v}")

    def uid(self, hint: str = "d") -> str:
        self._ids.add(hint)
        return hint

    def add(self, s: str) -> None:
        self.body.append(s)

    # ---- gradients / patterns ---------------------------------------------
    def linear(self, hint: str, stops: list[tuple[float, str, float]], x1=0, y1=0, x2=0, y2=1,
               user: bool = True) -> str:
        """Register a linear gradient. stops = [(offset, token, opacity)]."""
        gid = f"{self.prefix}-{hint}"
        if gid in self._ids:
            return f"url(#{gid})"
        self._ids.add(gid)
        units = ' gradientUnits="userSpaceOnUse"' if user else ""
        parts = [f'<linearGradient id="{gid}" x1="{n(x1)}" y1="{n(y1)}" x2="{n(x2)}" y2="{n(y2)}"{units}>']
        for off, col, op in stops:
            parts.append(f'<stop offset="{n(off)}" stop-color="{self.c(col)}" stop-opacity="{n(op)}"/>')
        parts.append("</linearGradient>")
        self.defs.append("".join(parts))
        return f"url(#{gid})"

    def radial(self, hint: str, stops: list[tuple[float, str, float]], cx: float = 0.5, cy: float = 0.5,
               r: float = 0.5, fx: float | None = None, fy: float | None = None, user: bool = False) -> str:
        """Register a radial gradient. stops = [(offset, token_or_hex, opacity)]."""
        gid = f"{self.prefix}-{hint}"
        if gid in self._ids:
            return f"url(#{gid})"
        self._ids.add(gid)
        units = ' gradientUnits="userSpaceOnUse"' if user else ""
        foc = f' fx="{n(fx)}" fy="{n(fy)}"' if fx is not None and fy is not None else ""
        parts = [f'<radialGradient id="{gid}" cx="{n(cx)}" cy="{n(cy)}" r="{n(r)}"{foc}{units}>']
        for off, col, op in stops:
            c = self.c(col) if (col in self.p or col.startswith("#")) else col
            parts.append(f'<stop offset="{n(off)}" stop-color="{c}" stop-opacity="{n(op)}"/>')
        parts.append("</radialGradient>")
        self.defs.append("".join(parts))
        return f"url(#{gid})"

    def clip(self, hint: str, d: str) -> str:
        """Register a clipPath from a path string; returns url(#id)."""
        gid = f"{self.prefix}-clip-{hint}"
        if gid not in self._ids:
            self._ids.add(gid)
            self.defs.append(f'<clipPath id="{gid}"><path d="{d}"/></clipPath>')
        return f"url(#{gid})"

    def dots_pattern(self, hint: str, color: str, size: float = 14, r: float = 2.6,
                     opacity: float = 0.9) -> str:
        gid = f"{self.prefix}-{hint}"
        if gid in self._ids:
            return f"url(#{gid})"
        self._ids.add(gid)
        self.defs.append(
            f'<pattern id="{gid}" width="{n(size)}" height="{n(size)}" patternUnits="userSpaceOnUse">'
            f'<circle cx="{n(size/2)}" cy="{n(size/2)}" r="{n(r)}" fill="{self.c(color)}" opacity="{n(opacity)}"/>'
            "</pattern>"
        )
        return f"url(#{gid})"

    # ---- shapes ------------------------------------------------------------
    def path(self, d: str, fill: str = "none", stroke: str | None = None, sw: float = 3.0, *,
             opacity: float | None = None, fill_opacity: float | None = None,
             stroke_opacity: float | None = None, dash: str | None = None,
             transform: str | None = None, cap: str = "round", join: str = "round",
             extra: str = "") -> None:
        parts = [f'd="{d}"', f'fill="{self.c(fill)}"']
        sc = self.c(stroke)
        if sc and sc != "none":
            parts += [f'stroke="{sc}"', f'stroke-width="{n(sw)}"',
                      f'stroke-linecap="{cap}"', f'stroke-linejoin="{join}"']
        if opacity is not None:
            parts.append(f'opacity="{n(opacity)}"')
        if fill_opacity is not None:
            parts.append(f'fill-opacity="{n(fill_opacity)}"')
        if stroke_opacity is not None:
            parts.append(f'stroke-opacity="{n(stroke_opacity)}"')
        if dash:
            parts.append(f'stroke-dasharray="{dash}"')
        if transform:
            parts.append(f'transform="{transform}"')
        if extra:
            parts.append(extra)
        self.add("<path " + " ".join(parts) + "/>")

    def line(self, x1, y1, x2, y2, stroke="ink", sw=2.6, *, dash: str | None = None,
             opacity: float | None = None, cap: str = "round", cls: str = "") -> None:
        d = f"M {n(x1)} {n(y1)} L {n(x2)} {n(y2)}"
        self.path(d, "none", stroke, sw, opacity=opacity, dash=dash, cap=cap,
                  extra=f'class="{cls}"' if cls else "")

    def poly(self, pts, fill="none", stroke="ink", sw=3.0, *, closed=True, opacity: float | None = None) -> None:
        d = "M " + " L ".join(f"{n(x)} {n(y)}" for x, y in pts) + (" Z" if closed else "")
        self.path(d, fill, stroke, sw, opacity=opacity)

    def circle(self, cx, cy, r, fill="none", stroke=None, sw=3.0, *, opacity: float | None = None,
               fill_opacity: float | None = None, cls: str = "", dash: str | None = None) -> None:
        parts = [f'cx="{n(cx)}"', f'cy="{n(cy)}"', f'r="{n(r)}"', f'fill="{self.c(fill)}"']
        sc = self.c(stroke)
        if sc and sc != "none":
            parts += [f'stroke="{sc}"', f'stroke-width="{n(sw)}"']
        if opacity is not None:
            parts.append(f'opacity="{n(opacity)}"')
        if fill_opacity is not None:
            parts.append(f'fill-opacity="{n(fill_opacity)}"')
        if dash:
            parts.append(f'stroke-dasharray="{dash}"')
        if cls:
            parts.append(f'class="{cls}"')
        self.add("<circle " + " ".join(parts) + "/>")

    def ellipse(self, cx, cy, rx, ry, fill="none", stroke=None, sw=3.0, *, opacity: float | None = None,
                fill_opacity: float | None = None, transform: str | None = None, cls: str = "",
                dash: str | None = None) -> None:
        parts = [f'cx="{n(cx)}"', f'cy="{n(cy)}"', f'rx="{n(rx)}"', f'ry="{n(ry)}"', f'fill="{self.c(fill)}"']
        sc = self.c(stroke)
        if sc and sc != "none":
            parts += [f'stroke="{sc}"', f'stroke-width="{n(sw)}"']
        if opacity is not None:
            parts.append(f'opacity="{n(opacity)}"')
        if fill_opacity is not None:
            parts.append(f'fill-opacity="{n(fill_opacity)}"')
        if transform:
            parts.append(f'transform="{transform}"')
        if dash:
            parts.append(f'stroke-dasharray="{dash}"')
        if cls:
            parts.append(f'class="{cls}"')
        self.add("<ellipse " + " ".join(parts) + "/>")

    def rect(self, x, y, w, h, rx=0, fill="none", stroke=None, sw=3.0, *, opacity: float | None = None,
             fill_opacity: float | None = None, transform: str | None = None, dash: str | None = None,
             cls: str = "") -> None:
        parts = [f'x="{n(x)}"', f'y="{n(y)}"', f'width="{n(w)}"', f'height="{n(h)}"', f'rx="{n(rx)}"',
                 f'fill="{self.c(fill)}"']
        sc = self.c(stroke)
        if sc and sc != "none":
            parts += [f'stroke="{sc}"', f'stroke-width="{n(sw)}"', 'stroke-linejoin="round"']
        if opacity is not None:
            parts.append(f'opacity="{n(opacity)}"')
        if fill_opacity is not None:
            parts.append(f'fill-opacity="{n(fill_opacity)}"')
        if transform:
            parts.append(f'transform="{transform}"')
        if dash:
            parts.append(f'stroke-dasharray="{dash}"')
        if cls:
            parts.append(f'class="{cls}"')
        self.add("<rect " + " ".join(parts) + "/>")

    def g(self, transform: str | None = None, extra: str = "") -> "Group":
        return Group(self, transform, extra)

    # ---- small motifs ------------------------------------------------------
    def sparkle(self, cx, cy, r, fill="ink", stroke=None, sw=2.4, *, rot=0, waist=0.26,
                opacity: float | None = None) -> None:
        """Four-point sparkle with concave waist (classic anime star twinkle)."""
        a = r
        b = r * waist
        pts = [(0, -a), (b, -b), (a, 0), (b, b), (0, a), (-b, b), (-a, 0), (-b, -b)]
        ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        d = []
        for i, (x, y) in enumerate(pts):
            xr, yr = x * ca - y * sa + cx, x * sa + y * ca + cy
            d.append(("M" if i == 0 else "L") + f" {n(xr)} {n(yr)}")
        self.path(" ".join(d) + " Z", fill, stroke, sw, opacity=opacity)

    def star(self, cx, cy, r, fill="yellow", stroke="ink", sw=3.0, *, rot=0, inner=0.46, points=5,
             opacity: float | None = None) -> None:
        pts = []
        for i in range(points * 2):
            rad = r if i % 2 == 0 else r * inner
            ang = math.radians(rot) + math.pi * i / points
            pts.append((cx + rad * math.sin(ang), cy - rad * math.cos(ang)))
        d = "M " + " L ".join(f"{n(x)} {n(y)}" for x, y in pts) + " Z"
        self.path(d, fill, stroke, sw, opacity=opacity)

    def plus(self, cx, cy, r, stroke="ink", sw=3.0) -> None:
        self.line(cx - r, cy, cx + r, cy, stroke, sw)
        self.line(cx, cy - r, cx, cy + r, stroke, sw)

    def halftone(self, x, y, cols, rows, step, r, fill="violet", *, opacity=0.55, taper: float = 0.0) -> None:
        """Dot screen field; `taper` > 0 shrinks dots to the right (comic gradient)."""
        for j in range(rows):
            for i in range(cols):
                rr = r * (1 - taper * i / max(1, cols - 1))
                if rr <= 0.35:
                    continue
                self.circle(x + i * step, y + j * step + (step / 2 if i % 2 else 0), rr, fill, opacity=opacity)

    def speed_arc(self, cx, cy, r, a0, a1, stroke="ink", sw=3.0, *, opacity=0.8, dash=None) -> None:
        """Arc used for anime speed lines / motion rings. Angles in degrees."""
        x0, y0 = cx + r * math.cos(math.radians(a0)), cy + r * math.sin(math.radians(a0))
        x1, y1 = cx + r * math.cos(math.radians(a1)), cy + r * math.sin(math.radians(a1))
        large = 1 if abs(a1 - a0) > 180 else 0
        sweep = 1 if a1 > a0 else 0
        d = f"M {n(x0)} {n(y0)} A {n(r)} {n(r)} 0 {large} {sweep} {n(x1)} {n(y1)}"
        self.path(d, "none", stroke, sw, opacity=opacity, dash=dash)

    def burst(self, cx, cy, r0, r1, rays=18, fill="pink", *, opacity=0.16, rot=0.0,
              alt=0.72, phase=0) -> None:
        """Manga focus bursts: wedge rays radiating from (cx, cy).  Alternating
        rays are shortened by `alt` so the fan reads as speed lines, not a pie."""
        for i in range(rays):
            a0 = math.radians(rot + 360.0 * i / rays)
            a1 = math.radians(rot + 360.0 * (i + 0.5) / rays)
            rr = r1 if i % 2 == 0 else r0 + (r1 - r0) * alt
            p0 = (cx + r0 * math.cos(a0), cy + r0 * math.sin(a0))
            p1 = (cx + rr * math.cos(a0), cy + rr * math.sin(a0))
            p2 = (cx + rr * math.cos(a1), cy + rr * math.sin(a1))
            p3 = (cx + r0 * math.cos(a1), cy + r0 * math.sin(a1))
            d = "M " + " L ".join(f"{n(x)} {n(y)}" for x, y in (p0, p1, p2, p3)) + " Z"
            self.path(d, fill, None, opacity=opacity)

    def streaks(self, x, y, length, count, gap, angle, fill="ink", *, opacity=0.5, sw=5.0,
                taper=0.0) -> None:
        """Parallel capsule speed lines.  The first line starts at (x, y) and runs
        `length` along `angle` degrees; each next line is offset `gap` perpendicular."""
        ca, sa = math.cos(math.radians(angle)), math.sin(math.radians(angle))
        for i in range(count):
            ox, oy = x - sa * gap * i, y + ca * gap * i
            ln = length * (1 - taper * i / max(1, count - 1))
            self.line(ox, oy, ox + ca * ln, oy + sa * ln, fill, sw, opacity=opacity, cap="round")

    # ---- output ------------------------------------------------------------
    def render(self) -> str:
        parts = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}" role="img" aria-label="{escape(self.label)}">',
            f'<title>{escape(self.label)}</title>',
        ]
        if self.defs:
            parts.append("<defs>" + "".join(self.defs) + "</defs>")
        parts.extend(self.body)
        parts.append("</svg>")
        return "\n".join(parts) + "\n"


class Group:
    def __init__(self, art: Art, transform: str | None = None, extra: str = ""):
        self.art, self.transform, self.extra = art, transform, extra

    def __enter__(self):
        attrs = []
        if self.transform:
            attrs.append(f'transform="{self.transform}"')
        if self.extra:
            attrs.append(self.extra)
        self.art.add("<g" + (" " + " ".join(attrs) if attrs else "") + ">")
        return self.art

    def __exit__(self, *exc):
        self.art.add("</g>")
        return False
