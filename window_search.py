"""Search every sheet of the Source Data workbook for runs of cells that follow MATLAB's default stream.

Every column and every row of every sheet is cut into runs of consecutive numeric cells.  Each window
of K = 20 consecutive cells is correlated with every window of the first 10,000 draws of
MATLAB's randn and rand after rng(0) (a cell value = a + b * draw gives |r| = 1 up to rounding).
Windows with |r| > 0.97 are grouped by the stream offset they imply, and each group is printed with
its cells.  A run of 20 published integers with a standard deviation of 3 still reaches r > 0.99
when it follows the stream, so 0.97 leaves room for rounding.

A rand group that lies wholly inside a randn run of the same column is counted but not listed: rand
and randn read the same 32-bit words, so a randn run also correlates with some rand windows.

Needs sources/41467_2022_32686_MOESM4_ESM.xlsx (openpyxl).  Takes about 2 minutes.
Usage: python window_search.py > screen/window_search.txt
"""
from collections import defaultdict
from pathlib import Path

import numpy as np
import openpyxl
from openpyxl.utils import get_column_letter

from replay import matlab_randn

HERE = Path(__file__).resolve().parent
NZ = 10000
K = 20
THRESH = 0.97


def standardised_windows(s):
    w = np.lib.stride_tricks.sliding_window_view(s, K)
    return (w - w.mean(axis=1, keepdims=True)) / w.std(axis=1, keepdims=True)


def main():
    streams = {"randn": standardised_windows(matlab_randn(NZ)),
               "rand": standardised_windows(np.random.RandomState(5489).random_sample(NZ))}
    wb = openpyxl.load_workbook(HERE / "sources" / "41467_2022_32686_MOESM4_ESM.xlsx",
                                read_only=True, data_only=True)
    n_windows = 0
    n_lines = 0
    hits_total = 0
    n_echo = [0]
    for ws in wb.worksheets:
        grid = [[v if isinstance(v, (int, float)) and not isinstance(v, bool) else None for v in r]
                for r in ws.iter_rows(values_only=True)]
        width = max((len(r) for r in grid), default=0)
        grid = [r + [None] * (width - len(r)) for r in grid]
        lines = [("col", c, [r[c] for r in grid]) for c in range(width)]
        lines += [("row", i, r) for i, r in enumerate(grid)]
        for kind, idx, seq in lines:
            if sum(v is not None for v in seq) < K:
                continue
            n_lines += 1
            groups = defaultdict(list)
            for i in range(len(seq) - K + 1):
                x = seq[i:i + K]
                if any(v is None for v in x):
                    continue
                x = np.array(x, dtype=float)
                if x.std() == 0:
                    continue
                n_windows += 1
                xc = (x - x.mean()) / x.std()
                for name, W in streams.items():
                    r = W @ xc / K
                    j = int(np.argmax(np.abs(r)))
                    if abs(r[j]) > THRESH:
                        groups[(name, j - i)].append(i)
            randn_cells = set()
            for (name, base), starts in groups.items():
                if name == "randn":
                    for i in starts:
                        randn_cells.update(range(i, i + K))
            for (name, base), starts in groups.items():
                a, b = starts[0], starts[-1] + K - 1
                if name == "rand" and set(range(a, b + 1)) <= randn_cells:
                    n_echo[0] += 1          # inside a randn run: rand and randn share MT words
                    continue
                if kind == "col":
                    where = f"{get_column_letter(idx + 1)}{a + 1}:{get_column_letter(idx + 1)}{b + 1}"
                else:
                    where = f"{get_column_letter(a + 1)}{idx + 1}:{get_column_letter(b + 1)}{idx + 1}"
                print(f"{ws.title!r:14} {kind} {where:12} {name:5} first cell = draw {base + a:5d}"
                      f"  ({len(starts)} windows of {K})")
                hits_total += 1
    print(f"\n{n_lines} columns/rows with at least {K} numeric cells, {n_windows} windows of {K} cells, "
          f"compared with {NZ} draws of randn and of rand; {hits_total} groups above |r| = {THRESH} listed; "
          f"{n_echo[0]} rand groups not listed because they lie inside a randn run of the same column "
          f"(MATLAB's rand and randn read the same Mersenne Twister words).")


if __name__ == "__main__":
    main()
