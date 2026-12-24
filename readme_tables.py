"""Print the two README tables: published vs generated (one row per panel, its first and last cell
in stream order) from compare.csv, and the figure comparison (one row per panel) from figure_comparison.csv.

Run:  python readme_tables.py
"""
import csv
from pathlib import Path

HERE = Path(__file__).resolve().parent


def printed(v, dec):
    return f"{float(v):.{dec}f}"


def main():
    rows = list(csv.DictReader(open(HERE / "compare.csv", encoding="utf-8")))
    panels = {}
    for r in rows:
        panels.setdefault(r["panel"], []).append(r)
    print("<table>")
    print('<tr><th rowspan="2">panel</th><th rowspan="2">sheet</th><th rowspan="2">blocks</th>'
          '<th colspan="3">first cell</th><th colspan="3">last cell</th><th rowspan="2">reproduced</th></tr>')
    print("<tr><th>cell</th><th>published</th><th>generated</th><th>cell</th><th>published</th><th>generated</th></tr>")
    for panel, p in panels.items():
        dec = 2 if panel in ("Fig. 2d", "Supp. Fig. 31h", "Supp. Fig. 32g", "Supp. Fig. 34d-f") else 0
        p.sort(key=lambda r: int(r["draw"]))
        f, l = p[0], p[-1]
        ok = sum(1 for r in p if not r["note"])
        nb = len({r["group"] for r in p})
        cells = [f"<td>{r['cell']}</td><td>{printed(r['published'], dec)}</td><td>{printed(r['generated'], dec)}</td>"
                 for r in (f, l)]
        print(f"<tr><td>{panel}</td><td>{f['sheet']}</td><td>{nb}</td>{cells[0]}{cells[1]}<td>{ok} of {len(p)}</td></tr>")
    print("</table>")
    print()
    fc = list(csv.DictReader(open(HERE / "figure_comparison.csv", encoding="utf-8")))
    print("| panel | groups | plotted points | file values | groups whose dots equal the file's values | "
          "groups whose dots equal the generated values | tolerance | largest deviation from a constant shift |")
    print("|---|---|---|---|---|---|---|---|")
    panels = []
    for r in fc:
        if r["panel"] not in panels:
            panels.append(r["panel"])
    for p in panels:
        g = [r for r in fc if r["panel"] == p]
        nf = sum("file" in r["plotted_dots_match"] for r in g)
        ng = sum("generated" in r["plotted_dots_match"] for r in g)
        worst = max(min(float(r["worst_vs_file"]), float(r["worst_vs_generated"])) for r in g)
        print(f"| {p} | {len(g)} | {sum(int(r['plotted_points']) for r in g)} | "
              f"{sum(int(r['file_values']) for r in g)} | {nf} of {len(g)} | {ng} of {len(g)} | "
              f"±{float(g[0]['tolerance']):g} | {worst:.3f} |")


if __name__ == "__main__":
    main()
