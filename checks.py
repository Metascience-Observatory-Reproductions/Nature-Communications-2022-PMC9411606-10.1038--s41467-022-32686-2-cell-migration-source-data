"""Consistency checks for the reproduction of the Source Data of Hu et al., Nat Commun 13: 5002 (2022).

Prints numbered observations and writes figure_comparison.csv.  Reads PMC9411606-source-data.csv,
compare.csv (written by replay.py) and figure_points.csv (written by extract_figure_points.py).
Uses matlab_randn, BLOCKS and NOT_CLAIMED from replay.py for items 1, 3, 5 and 8.

Run:  python checks.py      (needs numpy and scipy)
"""
import csv
from pathlib import Path

import numpy as np
from scipy import stats

from replay import BLOCKS, NOT_CLAIMED, matlab_randn

HERE = Path(__file__).resolve().parent


def load(name):
    return list(csv.DictReader(open(HERE / name, encoding="utf-8")))


DATA = load("PMC9411606-source-data.csv")
COMPARE = load("compare.csv")
POINTS = load("figure_points.csv")


def values(panel, measure, group):
    rows = [r for r in DATA if r["panel"] == panel and r["measure"] == measure and r["group"] == group]
    return np.array([float(r["value"]) for r in sorted(rows, key=lambda r: int(r["n_in_group"]))])


def groups(panel, measure):
    out = []
    for r in DATA:
        if r["panel"] == panel and r["measure"] == measure and r["group"] not in out:
            out.append(r["group"])
    return out


def dunn_vs_first(gs, n_comp):
    """Kruskal-Wallis ranks; Dunn's z for each group against the first, Bonferroni x n_comp."""
    allv = np.concatenate(gs)
    r = stats.rankdata(allv)
    n = len(allv)
    _, cnt = np.unique(allv, return_counts=True)
    ties = np.sum(cnt ** 3 - cnt)
    means, i = [], 0
    for g in gs:
        means.append(r[i:i + len(g)].mean())
        i += len(g)
    out = []
    for k in range(1, len(gs)):
        se = np.sqrt((n * (n + 1) / 12 - ties / (12 * (n - 1))) * (1 / len(gs[0]) + 1 / len(gs[k])))
        p = 2 * stats.norm.sf(abs(means[k] - means[0]) / se)
        out.append(min(1.0, p * n_comp))
    return out


def main():
    z = matlab_randn(6690)
    item = 0

    def head(text):
        nonlocal item
        item += 1
        print(f"\n{item}. {text}")

    # 1 -------------------------------------------------------------------------------------
    head("The randn re-implementation starts like MATLAB's rng('default'); randn.")
    print(f"   first draws {z[0]:.4f} {z[1]:.4f} {z[2]:.4f} {z[3]:.4f}  (MATLAB documents 0.5377 1.8339 -2.2588 0.8622)")
    kit = sorted((HERE / "rngdetect_replay_kit").glob("matlab_matlab_normal_seed0_*.txt"))
    if kit:
        worst, n = 0.0, 0
        for f in kit:
            a, b = map(int, f.stem.rsplit("_", 1)[1].split("-"))
            e = np.loadtxt(f, ndmin=1)
            worst = max(worst, float(np.abs(e - z[a:b + 1]).max()))
            n += len(e)
        print(f"   rngdetect_replay_kit/ holds {n} draws exported from MATLAB itself ({len(kit)} files); "
              f"largest |difference| from replay.py's draws: {worst:.1e}")

    # 2 -------------------------------------------------------------------------------------
    head("Group sizes: the persistence-index columns have the caption's n; the persistence columns do not.")
    for panel_pi, panel_sp, panel_pe, caption in [
            ("Fig. 2d", "Fig. 2d", "Fig. 2d", "261, 280, 230, 260, 214, 278"),
            ("Supp. Fig. 31h", "Supp. Fig. 31f", "Supp. Fig. 31g", "169, 176"),
            ("Supp. Fig. 32g", "Supp. Fig. 32e", "Supp. Fig. 32f", "219, 221"),
            ("Supp. Fig. 34d-f", "Supp. Fig. 34d-f", "Supp. Fig. 34d-f", "230, 232")]:
        gs = groups(panel_pi, "Persistence index")
        pi = [len(values(panel_pi, "Persistence index", g)) for g in gs]
        sp = [len(values(panel_sp, "Speed", g)) for g in gs]
        pe = [len(values(panel_pe, "Persistence", g)) for g in gs]
        print(f"   {panel_pi:17s} caption n = {caption}; file: persistence index {pi}, speed {sp}, persistence {pe}")

    # 3 -------------------------------------------------------------------------------------
    head("Stream layout (0-based draws of one randn stream after rng(0)), in draw order.")
    blocks = []
    for panel, measure, group, d0, a, b, dec in BLOCKS:
        n = len(values(panel, measure, group))
        blocks.append((d0, d0 + n - 1, panel, group))
    blocks.sort()
    prev = None
    for d0, d1, panel, group in blocks:
        gap = "" if prev is None else (f"   gap {prev + 1}-{d0 - 1} ({d0 - prev - 1} draws)" if d0 > prev + 1 else
                                       ("" if d0 == prev + 1 else f"   overlaps draws {d0}-{prev}"))
        print(f"   {d0:5d}-{d1:5d}  {panel:17s} {group:20s}{gap}")
        prev = max(prev or 0, d1)
    print("   Supp. Figs. 32, 34 and 31: each block starts 250 draws after the previous one "
          "(2275, 2525, 2775, 3025, 3275, 3525).")

    # 4 -------------------------------------------------------------------------------------
    head("Standardised published values (published - a) / b look like standard normal draws.")
    per_panel = {}
    for panel, measure, group, d0, a, b, dec in BLOCKS:
        per_panel.setdefault(panel, []).extend(((values(panel, measure, group) - a) / b).tolist())
    for panel, s in per_panel.items():
        s = np.array(s)
        print(f"   {panel:17s} n = {len(s):4d}  mean {s.mean():+.3f}  sd {s.std(ddof=1):.3f}  "
              f"min {s.min():+.2f}  max {s.max():+.2f}")

    # 5 -------------------------------------------------------------------------------------
    head("The 16 cells of the blocks that the generator does not reproduce.")
    for r in COMPARE:
        if not r["note"]:
            continue
        p, g = float(r["published"]), float(r["generated"])
        k = None
        if r["note"].startswith("published = round(generated"):
            k = float(r["note"].split("generated ")[1].rstrip(")").replace(" ", ""))
        check = f"round({g:.2f} {k:+g}) = {round(g + k):g}" if k is not None else ""
        ok = "" if k is None else ("  holds" if round(g + k) == p else "  DOES NOT HOLD")
        print(f"   {r['sheet']:10s} {r['cell']:5s} {r['group']:16s} published {p:6g}  generated {g:8.2f}  "
              f"difference {p - g:+8.2f}  {check}{ok}")
    print("   Groups with shifted cells (published = round(generated + k), k a round number): "
          "Supp. Fig. 5b (11 of 150 cells) and Supp. Fig. 4f HeLa, FFFIKLLI (3 of 30).")

    # 6 -------------------------------------------------------------------------------------
    head("Means printed in the figures, recomputed from the file.")
    printed = {
        ("Supp. Fig. 9b", "Attached cells"): [171.2, 157.4, 162.2],
        ("Supp. Fig. 9d", "Spreading area"): [2331, 3026, 2964, 3129],
        ("Supp. Fig. 9f", "Spreading area"): [2823, 3980, 3457, 1802, 1882, 1763],
        ("Fig. 2d", "Speed"): [0.118, 0.0624, 0.0782, 0.103, 0.103, 0.197],
    }
    order = {("Supp. Fig. 9f", "Spreading area"): ["Glass, Ctrl", "FN, Ctrl", "LM5, Ctrl", "Glass, FFFIKLLI",
                                                    "FN, FFFIKLLI", "LM5, FFFIKLLI"]}
    for (panel, measure), pv in printed.items():
        gs = order.get((panel, measure), groups(panel, measure))
        got = [values(panel, measure, g).mean() for g in gs]
        print(f"   {panel} {measure}: printed {pv}; file {[float(f'{m:.4g}') for m in got]}")

    # 7 -------------------------------------------------------------------------------------
    head("P values printed in the figures, recomputed from the file (tests named in the legends).")
    pi = [values("Fig. 2d", "Persistence index", g) for g in groups("Fig. 2d", "Persistence index")]
    kw = stats.kruskal(*pi).pvalue
    dunn = dunn_vs_first(pi, len(pi) - 1)
    print(f"   Fig. 2d persistence index vs Ctrl (Kruskal-Wallis p = {kw:.2g}; Dunn, 5 comparisons): "
          f"printed 5e-13, 6e-11, <1e-15, 0.0240, 1e-10; file {', '.join(f'{p:.2g}' for p in dunn)}")
    for panel, printed_p in [("Supp. Fig. 31h", "<1e-15"), ("Supp. Fig. 32g", "8e-14"), ("Supp. Fig. 34d-f", "0.2391")]:
        a, b = (values(panel, "Persistence index", g) for g in groups(panel, "Persistence index"))
        print(f"   {panel} persistence index, two-sided Mann-Whitney: printed {printed_p}; "
              f"file {stats.mannwhitneyu(a, b).pvalue:.3g} (n = {len(a)}, {len(b)})")
    g9 = [values("Supp. Fig. 9b", "Attached cells", g) for g in groups("Supp. Fig. 9b", "Attached cells")]
    print(f"   Supp. Fig. 9b vs IgG (Dunn, 2 comparisons): printed 0.0220, 0.2298; file "
          f"{', '.join(f'{p:.3g}' for p in dunn_vs_first(g9, 2))}")
    g4 = [values("Supp. Fig. 4m", "Attached cells", g) for g in groups("Supp. Fig. 4m", "Attached cells")]
    print(f"   Supp. Fig. 4m vs Mock (Dunn, 3 comparisons): printed 0.9993, <1e-15, <1e-15; file "
          f"{', '.join(f'{p:.2g}' for p in dunn_vs_first(g4, 3))}")
    mw = []
    for line in ["HuH-7", "HeLa", "MCF-7", "Ect1/E6E7"]:
        a, b = values("Supp. Fig. 4f", "Attached cells", f"{line}, Ctrl"), values("Supp. Fig. 4f", "Attached cells", f"{line}, FFFIKLLI")
        mw.append(stats.mannwhitneyu(a, b).pvalue)
    print(f"   Supp. Fig. 4f Ctrl vs FFFIKLLI per cell line (two-sided Mann-Whitney): printed <1e-15, 4e-9, "
          f"0.0004, 0.0018; file {', '.join(f'{p:.2g}' for p in mw)}")

    # 8 -------------------------------------------------------------------------------------
    head("Figure panels against two lists per group: the file's values, and the generator's values for the "
         "same number of draws (figure_comparison.csv).")
    print("   Both lists and the plotted dots are sorted and compared rank by rank; 'shift' is the mean of "
          "plotted - list (a calibration offset), 'worst' the largest deviation from that shift.")
    tol = {"Fig. 2d": 0.1, "Supp. Fig. 31h": 0.1, "Supp. Fig. 32g": 0.1, "Supp. Fig. 34d-f": 0.1,
           "Supp. Fig. 9f": 5.0, "Supp. Fig. 4f": 0.8}
    measure_of = {"Supp. Fig. 9f": "Spreading area", "Supp. Fig. 4f": "Attached cells"}
    block_of = {(p, g): (d0, a, b, dec) for p, m, g, d0, a, b, dec in BLOCKS}
    out = []
    for panel, t in tol.items():
        measure = measure_of.get(panel, "Persistence index")
        for g in groups(panel, measure):
            f = values(panel, measure, g)
            pts = np.sort([float(r["value"]) for r in POINTS if r["panel"] == panel and r["group"] == g])
            d0, a, b, dec = block_of[(panel, g)]
            gen = np.round(a + b * z[d0:d0 + len(pts)], dec)
            # file values, followed by the block's next draws when the panel shows more dots than the file has
            filelist = np.concatenate([f, gen[len(f):]])
            row = dict(panel=panel, group=g, plotted_points=len(pts), file_values=len(f),
                       generated_draws=f"{d0}-{d0 + len(pts) - 1}", tolerance=t)
            for name, lst in (("file", filelist), ("generated", gen)):
                if len(lst) != len(pts):
                    row[f"shift_vs_{name}"], row[f"worst_vs_{name}"] = "", ""
                    continue
                r = pts - np.sort(lst)
                row[f"shift_vs_{name}"] = f"{r.mean():+.3f}"
                row[f"worst_vs_{name}"] = f"{np.abs(r - r.mean()).max():.3f}"
            fits = [n for n in ("file", "generated") if row[f"worst_vs_{n}"] != "" and float(row[f"worst_vs_{n}"]) <= t]
            row["plotted_dots_match"] = " and ".join(fits) if fits else "neither"
            out.append(row)
            extra = f" (file n = {len(f)}, + next {len(pts) - len(f)} draws)" if len(pts) > len(f) else ""
            print(f"   {panel:17s} {g:20s} {len(pts):3d} dots{extra}: vs file shift {row['shift_vs_file']} "
                  f"worst {row['worst_vs_file']}; vs generated shift {row['shift_vs_generated']} "
                  f"worst {row['worst_vs_generated']}  -> matches {row['plotted_dots_match']}")
    with open(HERE / "figure_comparison.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, list(out[0]))
        w.writeheader()
        w.writerows(out)
    print("   Supp. Figs. 31h, 32g and 34: each group is drawn with 250 dots; the dots equal the generator's "
          "values for draws draw0 .. draw0+249, of which the file lists only the first n.")
    print("   Supp. Fig. 31h, FFFIKLLI: the dots match the generated value of draw 3700 (16.19; a dot at 16.14), "
          "not the file's 25.6 in cell B920.")
    print("   Supp. Fig. 4f, HeLa FFFIKLLI: the dots match the file's shifted values (208, 201, 181), "
          "not the generated 258, 301, 281.")

    # 9 -------------------------------------------------------------------------------------
    head("Fig. 2d error bars (caps read from the PDF, figure_errorbars.csv) against the file's s.d. and s.e.m.")
    print("   The legend says: 'Error bars represent standard error of mean.'")
    for r in load("figure_errorbars.csv"):
        v = values(r["panel"], "Persistence index", r["group"])
        lo, hi = float(r["lower_cap"]), float(r["upper_cap"])
        sd = v.std(ddof=1)
        print(f"   {r['group']:9s} caps {lo:6.2f}-{hi:6.2f}: centre {(lo + hi) / 2:6.2f}, half-length {(hi - lo) / 2:5.2f}; "
              f"file mean {v.mean():6.2f}, s.d. {sd:5.2f}, s.e.m. {sd / np.sqrt(len(v)):5.2f}")


if __name__ == "__main__":
    main()
