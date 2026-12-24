"""Draw the Source Data values on top of six published panels.

Each output image has two panels: left, the published panel rendered from the PDF; right, the same
panel with the file's values drawn on top as short horizontal dashes at each group's position:
  red    cells of the file that replay.py reproduces from MATLAB randn (dashes centred on the group),
  blue   other cells of the file in that group,
  orange generator values that are not in the file but are drawn in the figure
         (Supp. Figs. 31h/32g/34: draws after the file's last row; 31h FFFIKLLI: the draw of cell B920),
         drawn just to the right of the red dashes,
  black  file mean (left of the dashes) with caps at +/- the statistic the legend names (s.e.m. for Fig. 2d, also s.d. in grey;
         s.d. for the supplementary panels).
Heights use each panel's y-axis calibration from figure_axes.csv (tick marks or tick labels only).
Group positions are the mean x of each group's dots from figure_points.csv.

Needs: sources/ PDFs, PMC9411606-source-data.csv, compare.csv, figure_points.csv, figure_axes.csv.
Run:   python extract_figure_points.py && python replay.py && python make_overlays.py
"""
import csv
from pathlib import Path

import fitz
import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from replay import BLOCKS, matlab_randn  # noqa: E402

HERE = Path(__file__).resolve().parent
OUT = HERE / "overlays"
SCALE = 6  # pixels per PDF point

# panel, output name, figure number in the file name, measure, render rectangle (pt), error statistic
PANELS = [
    ("Fig. 2d", "2d", "Persistence index", (414, 392, 537, 522), "sem"),
    ("Supp. Fig. 31h", "S31h", "Persistence index", (378, 446, 472, 580), "sd"),
    ("Supp. Fig. 32g", "S32g", "Persistence index", (282, 552, 374, 694), "sd"),
    ("Supp. Fig. 34d-f", "S34e", "Persistence index", (174, 242, 264, 394), "sd"),
    ("Supp. Fig. 9f", "S9f", "Spreading area", (368, 362, 506, 492), "sd"),
    ("Supp. Fig. 4f", "S4f", "Attached cells", (343, 448, 502, 568), "sd"),
]


def load(name):
    return list(csv.DictReader(open(HERE / name, encoding="utf-8")))


def main():
    OUT.mkdir(exist_ok=True)
    data, compare, points = load("PMC9411606-source-data.csv"), load("compare.csv"), load("figure_points.csv")
    axes = {r["panel"]: r for r in load("figure_axes.csv")}
    reproduced = {(r["sheet"], r["cell"]): not r["note"] for r in compare}
    generated = {(r["sheet"], r["cell"]): float(r["generated"]) for r in compare}
    block = {(p, g): (d0, a, b, dec) for p, m, g, d0, a, b, dec in BLOCKS}
    z = matlab_randn(6690)
    for panel, tag, measure, rect, stat in PANELS:
        ax_cal = axes[panel]
        slope, v0 = float(ax_cal["slope_per_pt"]), float(ax_cal["value_at_y0"])
        to_y = lambda v: (np.asarray(v, float) - v0) / slope  # noqa: E731
        page = fitz.open(HERE / "sources" / ax_cal["pdf"])[int(ax_cal["page"]) - 1]
        pix = page.get_pixmap(matrix=fitz.Matrix(SCALE, SCALE), clip=fitz.Rect(*rect))
        img = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width, pix.n)[:, :, :3]
        x0, y0, x1, y1 = rect
        w_in = (x1 - x0) / 72 * 3.2
        h_in = (y1 - y0) / 72 * 3.2
        fig, (a1, a2) = plt.subplots(1, 2, figsize=(2 * w_in + 0.4, h_in + 1.1), dpi=110)
        n_red = n_blue = n_orange = 0
        groups = []
        for r in points:
            if r["panel"] == panel and r["group"] not in groups:
                groups.append(r["group"])
        for a in (a1, a2):
            a.imshow(img, extent=(x0, x1, y1, y0), interpolation="lanczos")
            a.set_xlim(x0, x1)
            a.set_ylim(y1, y0)
            a.axis("off")
        for g in groups:
            px = np.array([float(r["x_pt"]) for r in points if r["panel"] == panel and r["group"] == g])
            cx, half = px.mean(), 1.6
            rows = [r for r in data if r["panel"] == panel and r["measure"] == measure and r["group"] == g]
            vals = np.array([float(r["value"]) for r in rows])
            red = np.array([reproduced.get((r["sheet"], r["cell"]), False) for r in rows])
            extra = [generated[(r["sheet"], r["cell"])] for r in rows if not reproduced.get((r["sheet"], r["cell"]), True)
                     and panel == "Supp. Fig. 31h"]
            d0, a_, b_, dec = block[(panel, g)]
            n_plot = len(px)
            extra += list(np.round(a_ + b_ * z[d0 + len(vals): d0 + n_plot], dec)) if n_plot > len(vals) else []
            for v, col, lw, off in ((vals[red], "red", 0.6, 0), (vals[~red], "blue", 1.2, 0), (np.array(extra), "darkorange", 0.6, 2 * half + 0.6)):
                if len(v):
                    a2.hlines(to_y(v), cx - half + off, cx + half + off, colors=col, linewidth=lw, alpha=0.8, zorder=3)
            n_red += int(red.sum())
            n_blue += int((~red).sum())
            n_orange += len(extra)
            m, sd = vals.mean(), vals.std(ddof=1)
            err = sd / np.sqrt(len(vals)) if stat == "sem" else sd
            cap = half * 2.2
            a2.hlines(to_y(m), cx - cap - 0.8, cx - half, colors="black", linewidth=1.6, zorder=4)
            a2.vlines(cx - cap, to_y(m - err), to_y(m + err), colors="black", linewidth=1.2, zorder=4)
            a2.hlines(to_y([m - err, m + err]), cx - cap - 0.8, cx - cap + 0.8, colors="black", linewidth=1.2, zorder=4)
            if stat == "sem":
                a2.vlines(cx - cap - 2.2, to_y(m - sd), to_y(m + sd), colors="dimgrey", linewidth=1.2, zorder=4)
                a2.hlines(to_y([m - sd, m + sd]), cx - cap - 3.0, cx - cap - 1.4, colors="dimgrey", linewidth=1.2, zorder=4)
        name = "Supp. Fig. 34e" if tag == "S34e" else panel  # the PDF letters the persistence-index panel "e"
        a1.set_title(f"{name}: published", fontsize=9)
        a2.set_title(f"{name}, source data on top\n"
                     f"red: {n_red} reproduced cells; blue: {n_blue} other cell{'' if n_blue == 1 else 's'}"
                     + (f"\norange: {n_orange} generated values not in the file" if n_orange else ""), fontsize=8)
        legend = ("black: file mean ± s.e.m. (the legend's statistic); grey: ± s.d." if stat == "sem"
                  else "black: file mean ± s.d. (the legend's statistic)")
        fig.text(0.5, 0.01, legend, ha="center", fontsize=8)
        fig.tight_layout(rect=(0, 0.03, 1, 1))
        path = OUT / f"figure_{tag}_overlay.png"
        fig.savefig(path, dpi=110 * 1.0)
        plt.close(fig)
        print(f"{path.relative_to(HERE)}: {n_red} red, {n_blue} blue, {n_orange} orange, {path.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main()
