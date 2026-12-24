"""Transcribe the Source Data cells this repository uses into PMC9411606-source-data.csv.

Reads sources/41467_2022_32686_MOESM4_ESM.xlsx (the paper's Source Data workbook, downloaded from
the PMC Open Access bucket) and writes one row per numeric cell of the sections listed in SECTIONS,
with the sheet's own group names.  The CSV is committed, so replay.py and checks.py do not need the
workbook; this script documents where every row came from.

Run:  python transcribe_source_data.py
"""

import csv
from pathlib import Path

import openpyxl
from openpyxl.utils import column_index_from_string, get_column_letter

HERE = Path(__file__).resolve().parent
XLSX = HERE / "sources" / "41467_2022_32686_MOESM4_ESM.xlsx"
OUT = HERE / "PMC9411606-source-data.csv"

# sheet, section (panel label used here), measure, header row with the group names,
# first data row, last data row, columns (or None for "rows", see ROW_SECTIONS)
SECTIONS = [
    ("Figure 2", "Fig. 2d", "Speed", 145, 146, 426, "ABCDEF"),
    ("Figure 2", "Fig. 2d", "Persistence", 428, 429, 707, "ABCDEF"),
    ("Figure 2", "Fig. 2d", "Persistence index", 709, 710, 990, "ABCDEF"),
    ("Figure S31", "Supp. Fig. 31f", "Speed", 312, 313, 489, "AB"),
    ("Figure S31", "Supp. Fig. 31g", "Persistence", 491, 492, 742, "AB"),
    ("Figure S31", "Supp. Fig. 31h", "Persistence index", 744, 745, 920, "AB"),
    ("Figure S32", "Supp. Fig. 32e", "Speed", 178, 179, 400, "AB"),
    ("Figure S32", "Supp. Fig. 32f", "Persistence", 402, 403, 650, "AB"),
    ("Figure S32", "Supp. Fig. 32g", "Persistence index", 652, 653, 875, "AB"),
    ("Figure S34", "Supp. Fig. 34d-f", "Speed", 137, 138, 370, "AB"),
    ("Figure S34", "Supp. Fig. 34d-f", "Persistence", 372, 373, 623, "AB"),
    ("Figure S34", "Supp. Fig. 34d-f", "Persistence index", 625, 626, 857, "AB"),
    ("Figure S4", "Supp. Fig. 4m", "Attached cells", 35, 36, 65, "ABCD"),
    ("Figure S5", "Supp. Fig. 5b", "Attached cells", 2, 3, 32, "ABCDE"),
    ("Figure S9", "Supp. Fig. 9b", "Attached cells", 2, 3, 32, "ABC"),
    ("Figure S9", "Supp. Fig. 9d", "Spreading area", 35, 36, 85, "ABCD"),
]
# sections stored one group per row: sheet, panel, measure, data rows, label column,
# then (first column, last column, group suffix) for each block of the row
ROW_SECTIONS = [
    ("Figure S4", "Supp. Fig. 4f", "Attached cells", range(17, 21), "A",
     [("B", "AE", "Ctrl"), ("AF", "BI", "FFFIKLLI")]),
    ("Figure S9", "Supp. Fig. 9f", "Spreading area", range(89, 91), "A",
     [("B", "AY", "Glass"), ("AZ", "CW", "FN"), ("CX", "EU", "LM5")]),
]


def main():
    wb = openpyxl.load_workbook(XLSX, read_only=True, data_only=True)
    out = []
    grid = {}
    for name in {s[0] for s in SECTIONS + ROW_SECTIONS}:
        grid[name] = [list(r) for r in wb[name].iter_rows(values_only=True)]

    def cell(sheet, row, col):
        r = grid[sheet][row - 1]
        c = column_index_from_string(col) - 1
        return r[c] if c < len(r) else None

    for sheet, panel, measure, hdr, r0, r1, cols in SECTIONS:
        for col in cols:
            group = str(cell(sheet, hdr, col)).strip()
            k = 0
            for row in range(r0, r1 + 1):
                v = cell(sheet, row, col)
                if isinstance(v, (int, float)):
                    k += 1
                    out.append([sheet, panel, measure, group, k, f"{col}{row}", repr(float(v))])
    for sheet, panel, measure, rows, labcol, blocks in ROW_SECTIONS:
        for row in rows:
            label = str(cell(sheet, row, labcol)).strip()
            for c0, c1, suffix in blocks:
                k = 0
                for ci in range(column_index_from_string(c0), column_index_from_string(c1) + 1):
                    col = get_column_letter(ci)
                    v = cell(sheet, row, col)
                    if isinstance(v, (int, float)):
                        k += 1
                        out.append([sheet, panel, measure, f"{label}, {suffix}" if panel.endswith("4f")
                                    else f"{suffix}, {label}", k, f"{col}{row}", repr(float(v))])
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["sheet", "panel", "measure", "group", "n_in_group", "cell", "value"])
        w.writerows(out)
    print(f"wrote {OUT.name}: {len(out)} cells")


if __name__ == "__main__":
    main()
