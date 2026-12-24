"""Regenerate per-cell values of the Source Data workbook of Hu et al., "Control cell migration by
engineering integrin ligand assembly", Nature Communications 13: 5002 (2022),
https://doi.org/10.1038/s41467-022-32686-2, from MATLAB's default random stream.

One stream of standard normal draws, z = randn(6690, 1) after rng(0) (= rng('default'): the
Mersenne Twister seeded with 5489, MATLAB's ziggurat transform for randn), is cut into blocks.
Each block is one group of one panel:   value = a + b * z[draw0 : draw0 + n]
printed with 2 decimals (persistence index) or as integers (cell counts, spreading areas).
Positions are 0-based.  BLOCKS below lists every block with its constants.

A cell counts as reproduced when |published - generated| is at most half a unit of its last
printed digit (0.005 or 0.5).  Cells listed in NOT_CLAIMED are written to compare.csv with their
generated value but are not counted; the script prints them.

MATLAB's randn has no public specification, so it is re-implemented below on the raw 32-bit
outputs of the Mersenne Twister (NumPy's legacy RandomState with seed 5489 supplies those).
checks.py item 1 compares the first draws with the values MATLAB documents.

Run:  python replay.py     (needs only numpy; exits non-zero unless every claimed cell reproduces)
Writes compare.csv.
"""

import csv
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
DATA = HERE / "PMC9411606-source-data.csv"
N_DRAWS = 6690

# panel, measure, group, first draw (0-based), a, b, decimals printed
BLOCKS = [
    # Supplementary Fig. 9 (draws 40-879)
    ("Supp. Fig. 9b", "Attached cells", "IgG", 40, 170, 17, 0),
    ("Supp. Fig. 9b", "Attached cells", "P3H9-2", 70, 159, 23, 0),
    ("Supp. Fig. 9b", "Attached cells", "IST-9", 100, 163, 25, 0),
    ("Supp. Fig. 9d", "Spreading area", "IgG, Ctrl", 230, 2356, 215, 0),
    ("Supp. Fig. 9d", "Spreading area", "IgG, 1:249", 280, 3056, 255, 0),
    ("Supp. Fig. 9d", "Spreading area", "IST-9, 1:249", 330, 2996, 270, 0),
    ("Supp. Fig. 9d", "Spreading area", "P3H9-1, 1:249", 430, 3146, 300, 0),
    ("Supp. Fig. 9f", "Spreading area", "Glass, Ctrl", 480, 2800, 330, 0),
    ("Supp. Fig. 9f", "Spreading area", "FN, FFFIKLLI", 530, 1846, 450, 0),
    ("Supp. Fig. 9f", "Spreading area", "FN, Ctrl", 580, 3846, 650, 0),
    ("Supp. Fig. 9f", "Spreading area", "LM5, Ctrl", 680, 3534, 450, 0),
    ("Supp. Fig. 9f", "Spreading area", "Glass, FFFIKLLI", 780, 1826, 250, 0),
    ("Supp. Fig. 9f", "Spreading area", "LM5, FFFIKLLI", 830, 1856, 350, 0),
    # Fig. 2d persistence index (draws 522-2274)
    ("Fig. 2d", "Persistence index", "Ctrl", 522, 35, 4, 2),
    ("Fig. 2d", "Persistence index", "FFFIKLLI", 783, 25, 1.4, 2),
    ("Fig. 2d", "Persistence index", "1:1", 1293, 27.6, 4, 2),
    ("Fig. 2d", "Persistence index", "1:2", 1523, 28.2, 2.5, 2),
    ("Fig. 2d", "Persistence index", "1:4", 1783, 31.4, 4.5, 2),
    ("Fig. 2d", "Persistence index", "1:249", 1997, 45.4, 5.5, 2),
    # Supplementary Figs. 32, 34, 31 persistence index (draws 2275-3699, one block every 250 draws)
    ("Supp. Fig. 32g", "Persistence index", "Ctrl", 2275, 33.1, 6.5, 2),
    ("Supp. Fig. 32g", "Persistence index", "FFFIKLLI", 2525, 24, 3.5, 2),
    ("Supp. Fig. 34d-f", "Persistence index", "Ctrl", 2775, 29.6, 6.5, 2),
    ("Supp. Fig. 34d-f", "Persistence index", "FFFIKLLI", 3025, 30.6, 3.5, 2),
    ("Supp. Fig. 31h", "Persistence index", "Ctrl", 3275, 41.3, 8.5, 2),
    ("Supp. Fig. 31h", "Persistence index", "FFFIKLLI", 3525, 25.4, 5.5, 2),
    # Supplementary Figs. 4f, 5b, 4m attached cells (draws 6030-6689, blocks of 30)
    ("Supp. Fig. 4f", "Attached cells", "HuH-7, FFFIKLLI", 6030, 210, 40, 0),
    ("Supp. Fig. 4f", "Attached cells", "HuH-7, Ctrl", 6120, 12, 5, 0),
    ("Supp. Fig. 4f", "Attached cells", "HeLa, FFFIKLLI", 6180, 200, 70, 0),
    ("Supp. Fig. 4f", "Attached cells", "HeLa, Ctrl", 6210, 25, 7, 0),
    ("Supp. Fig. 4f", "Attached cells", "MCF-7, FFFIKLLI", 6240, 28, 10, 0),
    ("Supp. Fig. 4f", "Attached cells", "MCF-7, Ctrl", 6270, 10, 3, 0),
    ("Supp. Fig. 4f", "Attached cells", "Ect1/E6E7, FFFIKLLI", 6300, 30, 10, 0),
    ("Supp. Fig. 4f", "Attached cells", "Ect1/E6E7, Ctrl", 6330, 15, 5, 0),
    ("Supp. Fig. 5b", "Attached cells", "Ctrl", 6360, 12, 5, 0),
    ("Supp. Fig. 5b", "Attached cells", "FFFIKLLI", 6390, 220, 70, 0),
    ("Supp. Fig. 5b", "Attached cells", "FFF", 6420, 19, 7, 0),
    ("Supp. Fig. 5b", "Attached cells", "1:4", 6480, 220, 80, 0),
    ("Supp. Fig. 5b", "Attached cells", "1:249", 6510, 230, 75, 0),
    ("Supp. Fig. 4m", "Attached cells", "Mock", 6570, 160, 30, 0),
    ("Supp. Fig. 4m", "Attached cells", "ShCTRL", 6600, 162, 30, 0),
    ("Supp. Fig. 4m", "Attached cells", "ShITGB1", 6630, 38, 4, 0),
    ("Supp. Fig. 4m", "Attached cells", "ShITGA3", 6660, 46, 5, 0),
]

# Cells of these blocks that the generator does not reproduce (sheet cell -> note).
# For 14 of them the published integer equals round(generated + k) for the round k given.
NOT_CLAIMED = {
    ("Figure S4", "AK18"): "published = round(generated - 50)",
    ("Figure S4", "AX18"): "published = round(generated - 100)",
    ("Figure S4", "BA18"): "published = round(generated - 100)",
    ("Figure S5", "A15"): "published = round(generated + 5)",
    ("Figure S5", "B4"): "published = round(generated + 100)",
    ("Figure S5", "B11"): "published = round(generated - 100)",
    ("Figure S5", "C22"): "published = round(generated - 20)",
    ("Figure S5", "D3"): "published = round(generated - 200)",
    ("Figure S5", "E3"): "published = round(generated - 100)",
    ("Figure S5", "E7"): "published = round(generated + 50)",
    ("Figure S5", "E15"): "published = round(generated + 50)",
    ("Figure S5", "E17"): "published = round(generated - 100)",
    ("Figure S5", "E19"): "published = round(generated - 80)",
    ("Figure S5", "E31"): "published = round(generated - 100)",
    ("Figure S9", "C23"): "not reproduced",
    ("Figure S31", "B920"): "not reproduced",
}

R_TAIL = 3.6541528853610088        # start of the tail (Marsaglia & Tsang, 256 layers)


def _ziggurat_tables():
    M = 2.0 ** 52
    v = R_TAIL * math.exp(-R_TAIL ** 2 / 2) + math.sqrt(math.pi / 2) * math.erfc(R_TAIL / math.sqrt(2))
    w, k, f = [0.0] * 256, [0.0] * 256, [0.0] * 256
    x1 = R_TAIL
    w[255], f[255] = x1 / M, math.exp(-0.5 * x1 * x1)
    k[0], w[0], f[0] = int(x1 * f[255] / v * M), v / f[255] / M, 1.0
    for i in range(254, 0, -1):
        x = math.sqrt(-2 * math.log(v / x1 + f[i + 1]))
        k[i + 1], w[i], f[i] = int(x / x1 * M), x / M, math.exp(-0.5 * x * x)
        x1 = x
    k[1] = 0.0
    return w, k, f


def matlab_randn(n, seed=5489):
    """n draws of MATLAB's randn after rng('default') (seed 5489).  Per draw: two 32-bit words a, b;
    layer = (b >> 24) + 1 mod 256; mantissa = ((a >> 3) << 24 | b & 0xFFFFFF) - 2**52 (53 bits,
    signed); accepted when below the layer's bound, else a wedge test with one 53-bit uniform
    (two words) or, in the base layer, the tail algorithm (two uniforms per try)."""
    w, k, f = _ziggurat_tables()
    words = np.random.RandomState(seed).randint(0, 2 ** 32, size=int(n * 2.4) + 400, dtype=np.uint32)
    words = [int(x) for x in words]
    pos = 0

    def nxt():
        nonlocal pos
        pos += 1
        return words[pos - 1]

    def u53():
        a, b = nxt() >> 5, nxt() >> 6
        return (a * 67108864.0 + b) / 9007199254740992.0

    out = np.empty(n)
    for j in range(n):
        while True:
            a, b = nxt(), nxt()
            layer = ((b >> 24) + 1) & 255
            q = (((a >> 3) << 24) | (b & 0xFFFFFF)) - 2 ** 52
            x = q * w[layer]
            if abs(q) < k[layer]:
                break
            if layer == 0:                                   # tail
                while True:
                    xx, yy = -math.log(u53()) / R_TAIL, -math.log(u53())
                    if yy + yy >= xx * xx:
                        break
                x = (R_TAIL + xx) if q > 0 else -(R_TAIL + xx)
                break
            if f[layer] + u53() * (f[layer - 1] - f[layer]) < math.exp(-0.5 * x * x):
                break
        out[j] = x
    return out


def fmt(a, b):
    return f"{a:g} + {b:g} * z"


def main():
    rows = list(csv.DictReader(open(DATA, encoding="utf-8")))
    by_group = {}
    for r in rows:
        by_group.setdefault((r["panel"], r["measure"], r["group"]), []).append(r)
    z = matlab_randn(N_DRAWS)

    out, per_panel, skipped = [], {}, []
    n_claimed = n_ok = 0
    worst = 0.0
    for panel, measure, group, d0, a, b, dec in BLOCKS:
        cells = sorted(by_group[(panel, measure, group)], key=lambda r: int(r["n_in_group"]))
        tol = 0.5 * 10 ** (-dec) + 1e-9
        for i, r in enumerate(cells):
            p = float(r["value"])
            g = a + b * float(z[d0 + i])
            d = p - g
            note = NOT_CLAIMED.get((r["sheet"], r["cell"]), "")
            out.append({
                "sheet": r["sheet"], "cell": r["cell"], "panel": panel, "measure": measure,
                "group": group, "n_in_group": r["n_in_group"], "draw": d0 + i,
                "recipe": fmt(a, b), "published": r["value"], "generated": repr(g),
                "diff": "0" if d == 0 else f"{d:.2e}", "note": note,
            })
            pp = per_panel.setdefault(panel, [0, 0])
            if note:
                skipped.append((r["sheet"], r["cell"], group, p, g, note))
                continue
            n_claimed += 1
            pp[1] += 1
            if abs(d) <= tol:
                n_ok += 1
                pp[0] += 1
                worst = max(worst, abs(round(g, dec) - p))
    with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as fh:
        wr = csv.DictWriter(fh, list(out[0]))
        wr.writeheader()
        wr.writerows(out)

    print(f"MATLAB randn after rng(0): first draws {z[0]:.4f} {z[1]:.4f} {z[2]:.4f} {z[3]:.4f}")
    print(f"{len(BLOCKS)} blocks, {len(out)} cells in them\n")
    for panel, (ok, n) in per_panel.items():
        print(f"  {panel:17s} {ok:5d} of {n:5d} claimed cells reproduced")
    print(f"\n{len(skipped)} cells of these blocks are not claimed (listed in compare.csv, column note):")
    for sheet, cell, group, p, g, note in skipped:
        print(f"  {sheet} {cell:5s} {group:18s} published {p:g}, generated {g:.2f}: {note}")
    print(f"\nlargest |published - generated rounded as printed|: {worst:.2g}")
    print(f"{n_ok} of {n_claimed} claimed cells reproduced.")
    sys.exit(0 if n_ok == n_claimed else 1)


if __name__ == "__main__":
    main()
