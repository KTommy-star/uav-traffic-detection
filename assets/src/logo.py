"""Brand marks for uav-traffic-detection — "the watched lane".

One idea: a top-down car on a single lane, held inside four detection
brackets.  Navy-blue tile + white lane/brackets + one safety-yellow car, so
the mark survives 16 px favicons as well as the 84 px lockup.
"""
from __future__ import annotations

from artlib import Art, n

FONTS: dict = {}


def mark(a: Art, p: dict, x: float, y: float, s: float = 1.0) -> None:
    """Square mark, centred at (x, y); 100 units wide before scaling."""
    with a.g(f"translate({n(x)} {n(y)}) scale({n(s)})"):
        # tile with a thin inner rim
        a.rect(-50, -50, 100, 100, 26, fill="paper_blue", stroke=p["ink"], sw=2.6)
        a.rect(-46, -46, 92, 92, 22, fill="none", stroke="#0D47A1", sw=2.0, opacity=0.55)
        # single lane band
        a.rect(-14, -35, 28, 70, 8, fill="white", stroke=None)
        for dy in (-24, -3, 18):
            a.line(0, dy, 0, dy + 7.5, "paper_blue", 3.0)
        # the watched car, nose up (-y)
        a.rect(-9.2, -14.8, 18.4, 27.6, 5.8, fill="car_yellow", stroke="paper_ink", sw=2.6)
        a.rect(-6.4, -10.8, 12.8, 5.2, 1.9, fill="paper_ink")
        # four detection brackets
        for sx in (-1, 1):
            for sy in (-1, 1):
                x0, y0 = sx * 36, sy * 36
                a.path(f"M {n(x0 - sx * 11)} {n(y0)} H {n(x0)} V {n(y0 - sy * 11)}", "none", "white", 4.6)


def mark_svg(p: dict) -> str:
    a = Art(120, 120, p, "UAV Traffic Detection mark: a yellow car on a white lane inside four detection brackets on a blue tile", prefix=f"mark-{p['name']}")
    mark(a, p, 60, 60, 0.96)
    return a.render()


def icon_svg(p: dict) -> str:
    a = Art(64, 64, p, "UAV Traffic Detection favicon", prefix="icon")
    with a.g("translate(32 32) scale(0.62)"):
        a.rect(-50, -50, 100, 100, 26, fill="paper_blue", stroke=p["ink"], sw=2.6)
        a.rect(-14, -35, 28, 70, 8, fill="white", stroke=None)
        for dy in (-24, -3, 18):
            a.line(0, dy, 0, dy + 7.5, "paper_blue", 3.0)
        a.rect(-9.2, -14.8, 18.4, 27.6, 5.8, fill="car_yellow", stroke="paper_ink", sw=2.6)
        a.rect(-6.4, -10.8, 12.8, 5.2, 1.9, fill="paper_ink")
        for sx in (-1, 1):
            for sy in (-1, 1):
                x0, y0 = sx * 36, sy * 36
                a.path(f"M {n(x0 - sx * 11)} {n(y0)} H {n(x0)} V {n(y0 - sy * 11)}", "none", "white", 4.6)
    return a.render()


def wordmark_svg(p: dict) -> str:
    a = Art(540, 96, p, "UAV Traffic Detection wordmark: the watched-lane mark beside the name", prefix=f"wordmark-{p['name']}")
    a.fonts = FONTS
    mark(a, p, 48, 48, 0.82)
    d, _ = a.fonts["display"].path("UAV Traffic", 56, 100, 48, -0.01)
    a.path(d, p["ink"], None)
    d2, _ = a.fonts["text_m"].path("Detection System · YOLOv12 + ByteTrack", 20, 102, 76, 0.0)
    a.path(d2, p["ink2"], None)
    return a.render()
