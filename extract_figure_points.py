"""Read the plotted dots of six vector panels from the article PDF and the Supplementary Information
PDF, and convert their heights to axis units with each panel's own y-axis ticks.

Panels: Fig. 2d (persistence index), Supplementary Figs. 31h, 32g and 34e (persistence index),
9f (spreading area) and 4f (attached cells).  Each dot is a small circle path in the PDF; its
centre is the centre of the path's bounding box.  Groups are the clusters of dot x positions,
named left to right.

Y calibration:
  * Fig. 2d: the tick marks are stroked line segments on the y axis (found in the PDF); their
    labels 0, 40, 80 are outlined glyphs, so the values are given here, bottom to top.
  * Supplementary panels: the tick labels are text; the calibration uses the vertical centre of
    each numeric label beside the y axis (the PDF has no separate tick-mark paths for them).
A straight line through all (position, value) pairs gives value = v0 + (y - y0) * slope.

Needs sources/10.1038--s41467-022-32686-2.pdf and sources/41467_2022_32686_MOESM1_ESM.pdf
(PyMuPDF).  Writes figure_points.csv (panel, group, x_pt, y_pt, value), figure_axes.csv, and
figure_errorbars.csv (the Fig. 2d error-bar caps in axis units).

Run:  python extract_figure_points.py
"""
import csv
import re
from pathlib import Path

import fitz
import numpy as np

HERE = Path(__file__).resolve().parent
ARTICLE = "10.1038--s41467-022-32686-2.pdf"
SUPP = "41467_2022_32686_MOESM1_ESM.pdf"

PANELS = [
    dict(panel="Fig. 2d", pdf=ARTICLE, page=4, clip=(436, 395, 535, 500),
         dot_size=(2.8, 3.6), dot_rule="grey_fill_or_stroke",
         ticks=dict(kind="strokes", x1=435.33, values=[0, 40, 80]),
         groups=["Ctrl", "FFFIKLLI", "1:1", "1:2", "1:4", "1:249"], exclude=[]),
    dict(panel="Supp. Fig. 31h", pdf=SUPP, page=51, clip=(398, 440, 470, 575),
         dot_size=(3.0, 4.0), dot_rule="stroke",
         ticks=dict(kind="labels", x1=397.0, xrange=(380, 398)),
         groups=["Ctrl", "FFFIKLLI"], exclude=[]),
    dict(panel="Supp. Fig. 32g", pdf=SUPP, page=53, clip=(302, 545, 372, 680),
         dot_size=(3.0, 4.0), dot_rule="stroke",
         ticks=dict(kind="labels", x1=300.8, xrange=(285, 302)),
         groups=["Ctrl", "FFFIKLLI"], exclude=[]),
    dict(panel="Supp. Fig. 34d-f", pdf=SUPP, page=56, clip=(195, 230, 262, 380),
         dot_size=(3.0, 4.0), dot_rule="stroke",
         ticks=dict(kind="labels", x1=193.12, xrange=(176, 195)),
         groups=["Ctrl", "FFFIKLLI"], exclude=[]),
    dict(panel="Supp. Fig. 9f", pdf=SUPP, page=16, clip=(394, 360, 565, 480),
         dot_size=(3.0, 4.0), dot_rule="stroke",
         ticks=dict(kind="labels", x1=392.6, xrange=(370, 394)),
         groups=["Glass, Ctrl", "FN, Ctrl", "LM5, Ctrl", "Glass, FFFIKLLI", "FN, FFFIKLLI", "LM5, FFFIKLLI"],
         exclude=[(398, 445, 404.5, 475)]),         # the Glass / FN / LM5 legend markers
    dict(panel="Supp. Fig. 4f", pdf=SUPP, page=9, clip=(363, 440, 500, 557),
         dot_size=(2.4, 3.0), dot_rule="stroke",
         ticks=dict(kind="labels", x1=362.0, xrange=(345, 363)),
         groups=["HuH-7, Ctrl", "HuH-7, FFFIKLLI", "HeLa, Ctrl", "HeLa, FFFIKLLI",
                 "MCF-7, Ctrl", "MCF-7, FFFIKLLI", "Ect1/E6E7, Ctrl", "Ect1/E6E7, FFFIKLLI"],
         exclude=[(446, 474, 451, 494)]),           # the Ctrl / FFFIKLLI legend markers
]


def calibration(page, spec):
    t = spec["ticks"]
    if t["kind"] == "strokes":
        ys = sorted({round(d["rect"].y0, 2) for d in page.get_drawings()
                     if d["type"] == "s" and abs(d["rect"].height) < 0.01 and abs(d["rect"].x1 - t["x1"]) < 0.05
                     and 2 < d["rect"].width < 6}, reverse=True)
        pairs = list(zip(ys, t["values"]))
        assert len(ys) == len(t["values"]), ys
    else:
        pairs = []
        for w in page.get_text("words"):
            if re.fullmatch(r"\d+", w[4]) and abs(w[2] - t["x1"]) < 0.3 and spec["clip"][1] - 15 < w[1] < spec["clip"][3] + 15:
                pairs.append(((w[1] + w[3]) / 2, float(w[4])))
        pairs.sort(reverse=True)
    y = np.array([p[0] for p in pairs])
    v = np.array([p[1] for p in pairs])
    slope, v0 = np.polyfit(y, v, 1)
    return pairs, slope, v0


def dots(page, spec):
    clip = fitz.Rect(*spec["clip"])
    lo, hi = spec["dot_size"]
    out = []
    for d in page.get_drawings():
        r = d["rect"]
        if not (r.intersects(clip) and lo < r.width < hi and lo < r.height < hi):
            continue
        if spec["dot_rule"] == "stroke" and d["type"] != "s":
            continue
        if spec["dot_rule"] == "grey_fill_or_stroke":
            fill = d.get("fill")
            if not (d["type"] == "s" or (fill is not None and abs(fill[0] - 0.42353) < 1e-3)):
                continue
        cx, cy = (r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2
        if any(a <= cx <= c and b <= cy <= e for a, b, c, e in spec["exclude"]):
            continue
        out.append((cx, cy))
    return np.array(out)


def split_groups(x, n):
    """indices of the n clusters of x positions, split at the n-1 widest gaps"""
    order = np.argsort(x)
    gaps = np.diff(x[order])
    cuts = np.sort(np.argsort(gaps)[-(n - 1):]) if n > 1 else []
    labels = np.zeros(len(x), int)
    for k, c in enumerate(cuts):
        labels[order[c + 1:]] = k + 1
    return labels


def error_bar_caps(page, spec, slope, v0):
    """Fig. 2d: the error-bar caps are short black horizontal line segments; returns
    (group, lower cap, upper cap) in axis units, groups left to right."""
    x0, y0, x1, y1 = spec["clip"]
    caps = set()
    for d in page.get_drawings():
        if d.get("color") != (0.0, 0.0, 0.0):
            continue
        for it in d["items"]:
            if it[0] == "l" and abs(it[1].y - it[2].y) < 0.01 and 2 < abs(it[1].x - it[2].x) < 12 \
                    and x0 < min(it[1].x, it[2].x) < x1 and y0 < it[1].y < y1:
                caps.add((round(min(it[1].x, it[2].x), 2), round(it[1].y, 2)))
    xs = sorted({x for x, _ in caps})
    assert len(xs) == len(spec["groups"]), xs
    out = []
    for name, x in zip(spec["groups"], xs):
        ys = sorted(y for xx, y in caps if xx == x)
        assert len(ys) == 2, ys
        out.append((name, v0 + slope * ys[1], v0 + slope * ys[0]))
    return out


def main():
    rows, axes, bars = [], [], []
    for spec in PANELS:
        page = fitz.open(HERE / "sources" / spec["pdf"])[spec["page"] - 1]
        pairs, slope, v0 = calibration(page, spec)
        P = dots(page, spec)
        g = split_groups(P[:, 0], len(spec["groups"]))
        if spec["panel"] == "Fig. 2d":
            for name, lo, hi in error_bar_caps(page, spec, slope, v0):
                bars.append([spec["panel"], name, f"{lo:.3f}", f"{hi:.3f}"])
        for (x, y), k in zip(P, g):
            rows.append([spec["panel"], spec["groups"][k], f"{x:.3f}", f"{y:.3f}", f"{v0 + slope * y:.4f}"])
        resid = max(abs(v0 + slope * y - v) for y, v in pairs)
        axes.append([spec["panel"], spec["pdf"], spec["page"], spec["ticks"]["kind"],
                     " ".join(f"{v:g}@{y:.2f}" for y, v in pairs), f"{slope:.6f}", f"{v0:.4f}", f"{resid:.4f}"])
        counts = ", ".join(f"{name} {np.sum(g == k)}" for k, name in enumerate(spec["groups"]))
        print(f"{spec['panel']:17s} {len(P):5d} dots ({counts}); ticks {axes[-1][4]}; "
              f"largest tick residual {resid:.4f} axis units")
    with open(HERE / "figure_points.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["panel", "group", "x_pt", "y_pt", "value"])
        w.writerows(rows)
    with open(HERE / "figure_axes.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["panel", "pdf", "page", "tick_source", "ticks_value@y_pt", "slope_per_pt", "value_at_y0",
                    "max_tick_residual"])
        w.writerows(axes)
    with open(HERE / "figure_errorbars.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["panel", "group", "lower_cap", "upper_cap"])
        w.writerows(bars)


if __name__ == "__main__":
    main()
