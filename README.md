# Reproducing data in "Control cell migration by engineering integrin ligand assembly" with a random number generator

**Summary**

- 3,854 per-cell values in the Source Data workbook equal MATLAB's default random stream (`rng(0)`, `randn`), scaled as `a + b·z` and rounded as printed: the persistence index of Fig. 2d and Supplementary Figs. 31h, 32g and 34, and the adhesion, spreading-area and count columns of Supplementary Figs. 4f, 4m, 5b, 9b, 9d and 9f (42 blocks, one stream, draws 40–6689). 14 more cells equal a generated value plus a round number; 2 are not reproduced.
- The paper presents them as measurements of tracked cells ("n = 261, 280, 230, 260, 214, and 278 cells") and of adhesion assays, and does not say any were generated. The authors' linked MATLAB code only plots TrackMate trajectories.
- The published panels plot these values. Supplementary Figs. 31h, 32g and 34 draw 250 dots per group, more than the file and captions have (169–232); the extra dots equal the next draws of the same blocks.
- Some printed p-values do not follow from the file (Supp. Fig. 34: printed 0.2391, file 0.026), and the Fig. 2d error bars span ± the file's s.d. where the legend says s.e.m.

## Paper

Xunwu Hu, Sona Rani Roy, Chengzhi Jin, Guanying Li, Qizheng Zhang, Natsuko Asano, Shunsuke Asahina, Tomoko Kajiwara, Atsushi Takahara, Bolu Feng, Kazuhiro Aoki, Chenjie Xu, Ye Zhang.
"Control cell migration by engineering integrin ligand assembly". *Nature Communications* 13, 5002 (2022).
DOI: [10.1038/s41467-022-32686-2](https://doi.org/10.1038/s41467-022-32686-2) · Europe PMC: [PMC9411606](https://europepmc.org/article/PMC/PMC9411606)

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** Download the Source Data workbook `41467_2022_32686_MOESM4_ESM.xlsx` from the article's Supplementary Information at [doi.org/10.1038/s41467-022-32686-2](https://doi.org/10.1038/s41467-022-32686-2), or directly from the PMC Open Access copy: <https://pmc-oa-opendata.s3.amazonaws.com/PMC9411606.1/41467_2022_32686_MOESM4_ESM.xlsx>. The claimed cells are:
   - sheet `Figure 2`, persistence index, columns A–F, rows 710–990;
   - sheet `Figure S31`, columns A–B, rows 745–920;
   - sheet `Figure S32`, columns A–B, rows 653–875;
   - sheet `Figure S34`, columns A–B, rows 626–857;
   - sheet `Figure S4`, rows 17–20, columns B–BI (panel f), and columns A–D, rows 36–65 (panel m);
   - sheet `Figure S5`, columns A–E, rows 3–32;
   - sheet `Figure S9`, columns A–C, rows 3–32 (b), columns A–D, rows 36–85 (d), and rows 89–90, columns B–EU (f).

   `PMC9411606-source-data.csv` in this repository transcribes these sections of the workbook (9,697 cells, including the speed and persistence columns next to them), one row per cell with its sheet and cell address, so you can check it against the original.
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/Nature-Communications-2022-PMC9411606-10.1038--s41467-022-32686-2-cell-migration-source-data.git
   cd Nature-Communications-2022-PMC9411606-10.1038--s41467-022-32686-2-cell-migration-source-data
   ```
3. **Install.** Python 3, then
   ```
   pip install -r requirements.txt
   ```
   `replay.py` needs only NumPy. It rebuilds MATLAB's `randn` (the ziggurat on the Mersenne Twister seeded with 5489, which is what `rng(0)` selects) from NumPy's `RandomState(5489)` words. `replay.m` runs in MATLAB or GNU Octave.
4. **Run the replay.**
   ```
   python replay.py
   ```
   It prints:
   ```
   MATLAB randn after rng(0): first draws 0.5377 1.8339 -2.2588 0.8622
   42 blocks, 3870 cells in them

     Supp. Fig. 9b        89 of    89 claimed cells reproduced
     Supp. Fig. 9d       200 of   200 claimed cells reproduced
     Supp. Fig. 9f       300 of   300 claimed cells reproduced
     Fig. 2d            1523 of  1523 claimed cells reproduced
     Supp. Fig. 32g      440 of   440 claimed cells reproduced
     Supp. Fig. 34d-f    462 of   462 claimed cells reproduced
     Supp. Fig. 31h      344 of   344 claimed cells reproduced
     Supp. Fig. 4f       237 of   237 claimed cells reproduced
     Supp. Fig. 5b       139 of   139 claimed cells reproduced
     Supp. Fig. 4m       120 of   120 claimed cells reproduced

   16 cells of these blocks are not claimed (listed in compare.csv, column note):
     Figure S9 C23   IST-9              published 182, generated 235.70: not reproduced
     Figure S31 B920  FFFIKLLI           published 25.6, generated 16.19: not reproduced
     Figure S4 AK18  HeLa, FFFIKLLI     published 208, generated 257.89: published = round(generated - 50)
     Figure S4 AX18  HeLa, FFFIKLLI     published 201, generated 300.82: published = round(generated - 100)
     Figure S4 BA18  HeLa, FFFIKLLI     published 181, generated 280.60: published = round(generated - 100)
     Figure S5 A15   Ctrl               published 6, generated 0.91: published = round(generated + 5)
     Figure S5 B4    FFFIKLLI           published 129, generated 28.60: published = round(generated + 100)
     Figure S5 B11   FFFIKLLI           published 274, generated 374.04: published = round(generated - 100)
     Figure S5 C22   FFF                published 18, generated 37.85: published = round(generated - 20)
     Figure S5 D3    1:4                published 199, generated 399.38: published = round(generated - 200)
     Figure S5 E3    1:249              published 218, generated 317.63: published = round(generated - 100)
     Figure S5 E7    1:249              published 165, generated 114.78: published = round(generated + 50)
     Figure S5 E15   1:249              published 180, generated 129.93: published = round(generated + 50)
     Figure S5 E17   1:249              published 176, generated 275.64: published = round(generated - 100)
     Figure S5 E19   1:249              published 169, generated 249.15: published = round(generated - 80)
     Figure S5 E31   1:249              published 295, generated 395.26: published = round(generated - 100)

   largest |published - generated rounded as printed|: 0
   3854 of 3854 claimed cells reproduced.
   ```
   A successful run ends with `3854 of 3854 claimed cells reproduced.` and exit status 0. It writes `compare.csv`, which gives the published value, the generated value and the difference for each of the 3,870 cells in the blocks.
5. **Check it by hand, without this repository's code.** In MATLAB:
   ```matlab
   rng(0);                                % MATLAB's default generator
   z = randn(1, 527);
   fprintf('%.2f\n', 35 + 4 * z(523:527)) % draws 522-526 counting from 0
   ```
   prints
   ```
   38.61
   27.66
   35.27
   35.14
   43.91
   ```
   These are the first five cells of the Ctrl persistence-index column of Fig. 2d: sheet `Figure 2`, cells A710 = 38.61, A711 = 27.66, A712 = 35.27, A713 = 35.14 and A714 = 43.91. The printed output was computed from draws exported from MATLAB itself (`rngdetect_replay_kit/matlab_matlab_normal_seed0_522-782.txt`), not from a MATLAB session on this machine. GNU Octave's `randn` is a different algorithm, so in Octave use step 6.
6. **The other languages.** `octave --no-gui --quiet replay.m` (or `replay` in MATLAB) ends with `3854 of 3854 claimed cells reproduced.`

## Dataset

The workbook (`41467_2022_32686_MOESM4_ESM.xlsx`) has one sheet per figure, with per-cell or per-replicate values under panel headings, one group per column (per row in Supp. Figs. 4f and 9f).

What the paper says they are:
- Fig. 2 legend: "The trajectory plots c, and the correlated quantitative analysis of travel speed, persistence and persistence index d of randomly selected migrating cells for each incubation condition. Live cell images were taken every 10 min for a total of 10 h. Kruskal-Wallis with Dunn's multiple comparisons test was applied in data analysis. Error bars represent standard error of mean. From left to right, n = 261, 280, 230, 260, 214, and 278 cells, respectively."
- Methods: "A custom MATLAB script generated by Mr. B. Feng was applied to reconstruct the cell migration trajectory."
- Supplementary Fig. 34 legend: "(d-f) The migration speed, directional persistence time and persistence index of randomly selected migrating Tiam1/Rac1-activated HuH-7 cells. Two-sided Mann-Whitney test was used for analysis of the data. Data are presented as mean ± s.d.. n= 230, 232 cells, respectively." Supp. Figs. 31 and 32 read the same with "n= 169, 176" and "n= 219, 221". Supp. Figs. 4, 5 and 9 are adhesion and spreading assays with n = 30 or 50 per group.
- Data availability: "All data generated in this study are provided in the Supplementary Information/Source Data file. Source data are provided with this paper." The code link (<https://github.com/XunwuHu/source-code-for-nucleus-tracking>) holds one 1 KB file that plots trajectories from a TrackMate table and has no random-number call.

The peer-review file (MOESM2) shows these panels were added in revision after Reviewer #1 asked: "To demonstrate cell migration, the authors should use random migration assay, and calculate migration speed, velocity, and directional persistence." No reviewer commented on the per-cell values.

## Finding

```matlab
% Hu et al., Nat Commun 13: 5002 (2022), Source Data (41467_2022_32686_MOESM4_ESM.xlsx):
% the 3,854 claimed cells, all from one randn stream after rng(0), MATLAB's default generator.
% Each block is a + b * z for n consecutive draws starting at draw0 (0-based),
% rounded to 2 decimals (persistence index) or to integers (counts, areas).
% Writes generated_blocks.csv: block, panel, group, row, draw, value.

rng(0);
z = randn(1, 6690);

% Columns: panel, group, draw0, a, b, decimals, n (rows in the file)
B = {
  'Supp. Fig. 9b',   'IgG',                   40,  170,   17, 0,  30
  'Supp. Fig. 9b',   'P3H9-2',                70,  159,   23, 0,  30
  'Supp. Fig. 9b',   'IST-9',                100,  163,   25, 0,  30
  'Supp. Fig. 9d',   'IgG, Ctrl',            230, 2356,  215, 0,  50
  'Supp. Fig. 9d',   'IgG, 1:249',           280, 3056,  255, 0,  50
  'Supp. Fig. 9d',   'IST-9, 1:249',         330, 2996,  270, 0,  50
  'Supp. Fig. 9d',   'P3H9-1, 1:249',        430, 3146,  300, 0,  50
  'Supp. Fig. 9f',   'Glass, Ctrl',          480, 2800,  330, 0,  50
  'Supp. Fig. 9f',   'FN, FFFIKLLI',         530, 1846,  450, 0,  50
  'Supp. Fig. 9f',   'FN, Ctrl',             580, 3846,  650, 0,  50
  'Supp. Fig. 9f',   'LM5, Ctrl',            680, 3534,  450, 0,  50
  'Supp. Fig. 9f',   'Glass, FFFIKLLI',      780, 1826,  250, 0,  50
  'Supp. Fig. 9f',   'LM5, FFFIKLLI',        830, 1856,  350, 0,  50
  'Fig. 2d',         'Ctrl',                 522,   35,    4, 2, 261
  'Fig. 2d',         'FFFIKLLI',             783,   25,  1.4, 2, 280
  'Fig. 2d',         '1:1',                 1293, 27.6,    4, 2, 230
  'Fig. 2d',         '1:2',                 1523, 28.2,  2.5, 2, 260
  'Fig. 2d',         '1:4',                 1783, 31.4,  4.5, 2, 214
  'Fig. 2d',         '1:249',               1997, 45.4,  5.5, 2, 278
  'Supp. Fig. 32g',  'Ctrl',                2275, 33.1,  6.5, 2, 219
  'Supp. Fig. 32g',  'FFFIKLLI',            2525,   24,  3.5, 2, 221
  'Supp. Fig. 34e',  'Ctrl',                2775, 29.6,  6.5, 2, 230
  'Supp. Fig. 34e',  'FFFIKLLI',            3025, 30.6,  3.5, 2, 232
  'Supp. Fig. 31h',  'Ctrl',                3275, 41.3,  8.5, 2, 169
  'Supp. Fig. 31h',  'FFFIKLLI',            3525, 25.4,  5.5, 2, 176
  'Supp. Fig. 4f',   'HuH-7, FFFIKLLI',     6030,  210,   40, 0,  30
  'Supp. Fig. 4f',   'HuH-7, Ctrl',         6120,   12,    5, 0,  30
  'Supp. Fig. 4f',   'HeLa, FFFIKLLI',      6180,  200,   70, 0,  30
  'Supp. Fig. 4f',   'HeLa, Ctrl',          6210,   25,    7, 0,  30
  'Supp. Fig. 4f',   'MCF-7, FFFIKLLI',     6240,   28,   10, 0,  30
  'Supp. Fig. 4f',   'MCF-7, Ctrl',         6270,   10,    3, 0,  30
  'Supp. Fig. 4f',   'Ect1/E6E7, FFFIKLLI', 6300,   30,   10, 0,  30
  'Supp. Fig. 4f',   'Ect1/E6E7, Ctrl',     6330,   15,    5, 0,  30
  'Supp. Fig. 5b',   'Ctrl',                6360,   12,    5, 0,  30
  'Supp. Fig. 5b',   'FFFIKLLI',            6390,  220,   70, 0,  30
  'Supp. Fig. 5b',   'FFF',                 6420,   19,    7, 0,  30
  'Supp. Fig. 5b',   '1:4',                 6480,  220,   80, 0,  30
  'Supp. Fig. 5b',   '1:249',               6510,  230,   75, 0,  30
  'Supp. Fig. 4m',   'Mock',                6570,  160,   30, 0,  30
  'Supp. Fig. 4m',   'ShCTRL',              6600,  162,   30, 0,  30
  'Supp. Fig. 4m',   'ShITGB1',             6630,   38,    4, 0,  30
  'Supp. Fig. 4m',   'ShITGA3',             6660,   46,    5, 0,  30
};

fid = fopen('generated_blocks.csv', 'w');
fprintf(fid, 'block,panel,group,row,draw,value\n');
for i = 1:size(B, 1)
  [panel, grp, d0, a, b, dec, n] = B{i, :};
  draws = d0 + (0:n - 1);
  v = round((a + b * z(draws + 1)) * 10^dec) / 10^dec;   % z(1) is draw 0
  for r = 1:n
    fprintf(fid, '%d,%s,"%s",%d,%d,%.*f\n', i, panel, grp, r, draws(r), dec, v(r));
  end
end
fclose(fid);
```

- **Distributions.** Normal blocks with round constants (for example 35 + 4·z, 170 + 17·z); persistence index rounded to 2 decimals, counts and areas to integers. Standardised values have mean −0.10 to +0.10 and s.d. 0.91 to 1.02 per figure. For a few small-`b` blocks other constants on a 0.1 grid also fit; the roundest are listed.
- **Stream positions.** Supp. Fig. 9 (draws 40–879), Fig. 2d (522–2274), Supp. Figs. 32, 34, 31 (2275–3700, blocks 250 draws apart), then Supp. Figs. 4f, 5b, 4m (6030–6689, slots of 30). Fig. 2d and Supp. Fig. 9f share draws 522–879, so either two runs from the seed or one stream used twice.
- **Shifted cells.** 3 cells of Supp. Fig. 4f (HeLa, FFFIKLLI) and 11 of Supp. Fig. 5b equal `round(generated + k)`, `k` in {−200, −100, −80, −50, −20, +5, +50, +100}.
- **Not generated.** The speed and persistence columns beside the persistence index, and all other sheets, match no window of the stream.
- The paper does not say these values were simulated or generated.

`replay.py` regenerates the same blocks; see "How to reproduce" for running and checking it.

## Published vs generated values

One row per panel: its first and last cell in stream order. Every cell is in `compare.csv`; the table is built by `readme_tables.py`.

<table>
<tr><th rowspan="2">panel</th><th rowspan="2">sheet</th><th rowspan="2">blocks</th><th colspan="3">first cell</th><th colspan="3">last cell</th><th rowspan="2">reproduced</th></tr>
<tr><th>cell</th><th>published</th><th>generated</th><th>cell</th><th>published</th><th>generated</th></tr>
<tr><td>Supp. Fig. 9b</td><td>Figure S9</td><td>3</td><td>A3</td><td>168</td><td>168</td><td>C32</td><td>112</td><td>112</td><td>89 of 90</td></tr>
<tr><td>Supp. Fig. 9d</td><td>Figure S9</td><td>4</td><td>A36</td><td>2440</td><td>2440</td><td>D85</td><td>2965</td><td>2965</td><td>200 of 200</td></tr>
<tr><td>Supp. Fig. 9f</td><td>Figure S9</td><td>6</td><td>B89</td><td>2858</td><td>2858</td><td>EU90</td><td>2196</td><td>2196</td><td>300 of 300</td></tr>
<tr><td>Fig. 2d</td><td>Figure 2</td><td>6</td><td>A710</td><td>38.61</td><td>38.61</td><td>F987</td><td>47.83</td><td>47.83</td><td>1523 of 1523</td></tr>
<tr><td>Supp. Fig. 32g</td><td>Figure S32</td><td>2</td><td>A653</td><td>27.88</td><td>27.88</td><td>B873</td><td>20.70</td><td>20.70</td><td>440 of 440</td></tr>
<tr><td>Supp. Fig. 34d-f</td><td>Figure S34</td><td>2</td><td>A626</td><td>30.84</td><td>30.84</td><td>B857</td><td>36.29</td><td>36.29</td><td>462 of 462</td></tr>
<tr><td>Supp. Fig. 31h</td><td>Figure S31</td><td>2</td><td>A745</td><td>35.09</td><td>35.09</td><td>B920</td><td>25.60</td><td>16.19</td><td>344 of 345</td></tr>
<tr><td>Supp. Fig. 4f</td><td>Figure S4</td><td>8</td><td>AF17</td><td>165</td><td>165</td><td>AE20</td><td>10</td><td>10</td><td>237 of 240</td></tr>
<tr><td>Supp. Fig. 5b</td><td>Figure S5</td><td>5</td><td>A3</td><td>5</td><td>5</td><td>E32</td><td>210</td><td>210</td><td>139 of 150</td></tr>
<tr><td>Supp. Fig. 4m</td><td>Figure S4</td><td>4</td><td>A36</td><td>154</td><td>154</td><td>D65</td><td>48</td><td>48</td><td>120 of 120</td></tr>
</table>

## Figure 2 compared with the source data

`extract_figure_points.py` reads every dot of six vector panels from the article and Supplementary Information PDFs and converts heights with each panel's axis ticks (residual ≤ 0.0001 axis units). `checks.py` item 8 sorts each group's dots and compares them rank by rank with the file's values and with the generator's values for as many draws as there are dots (`figure_comparison.csv`):

| panel | groups | plotted points | file values | groups whose dots equal the file's values | groups whose dots equal the generated values | tolerance | largest deviation from a constant shift |
|---|---|---|---|---|---|---|---|
| Fig. 2d | 6 | 1523 | 1523 | 6 of 6 | 6 of 6 | ±0.1 | 0.036 |
| Supp. Fig. 31h | 2 | 500 | 345 | 1 of 2 | 2 of 2 | ±0.1 | 0.034 |
| Supp. Fig. 32g | 2 | 500 | 440 | 2 of 2 | 2 of 2 | ±0.1 | 0.033 |
| Supp. Fig. 34d-f | 2 | 500 | 462 | 2 of 2 | 2 of 2 | ±0.1 | 0.029 |
| Supp. Fig. 9f | 6 | 300 | 300 | 6 of 6 | 6 of 6 | ±5 | 2.419 |
| Supp. Fig. 4f | 8 | 240 | 240 | 8 of 8 | 7 of 8 | ±0.8 | 0.000 |

- **Fig. 2d:** the 1,523 dots are the file's values (constant shift −0.03). The error-bar caps span mean ± 3.84, 1.44, 3.76, 2.53, 4.50, 5.50: the file's s.d. (3.81, 1.46, 3.77, 2.51, 4.49, 5.51), not its s.e.m. (0.09–0.33) named in the legend.
- **Supp. Figs. 31h, 32g, 34:** 250 dots per group against 169/176, 219/221 and 230/232 file values; the dots equal draws `draw0` to `draw0 + 249`, of which the file holds the first n. In 31h FFFIKLLI the plot has 16.14 (generated 16.19) where cell B920 holds 25.6.
- **Supp. Fig. 9f:** the 300 dots are the file's values (shift about −2 µm²).
- **Supp. Fig. 4f:** the 240 dots are the file's values (shift −0.737, deviation 0.000), including the shifted HeLa values 208, 201, 181.

## Figure overlays

Right-hand panels: red dashes are file cells the generator reproduces, blue dashes other file cells of the group, orange dashes generated values that are drawn in the figure but not in the file, and black the file mean with caps at ± the legend's statistic (grey: ± s.d. for Fig. 2d).

![Fig. 2d: published, and with the source data values drawn on top](overlays/figure_2d_overlay.png)

Fig. 2d of Hu et al. 2022 (CC BY 4.0), with the source data values drawn on top.

![Fig. S31h: published, and with the source data values drawn on top](overlays/figure_S31h_overlay.png)

Fig. S31h of Hu et al. 2022 (CC BY 4.0), with the source data values drawn on top.

![Fig. S32g: published, and with the source data values drawn on top](overlays/figure_S32g_overlay.png)

Fig. S32g of Hu et al. 2022 (CC BY 4.0), with the source data values drawn on top.

![Fig. S34e: published, and with the source data values drawn on top](overlays/figure_S34e_overlay.png)

Fig. S34e of Hu et al. 2022 (CC BY 4.0), with the source data values drawn on top.

![Fig. S9f: published, and with the source data values drawn on top](overlays/figure_S9f_overlay.png)

Fig. S9f of Hu et al. 2022 (CC BY 4.0), with the source data values drawn on top.

![Fig. S4f: published, and with the source data values drawn on top](overlays/figure_S4f_overlay.png)

Fig. S4f of Hu et al. 2022 (CC BY 4.0), with the source data values drawn on top.

## Supporting observations (`python checks.py`)

2. **Group sizes.** The persistence-index and speed columns have the captions' n; the persistence columns of the same panels do not (Fig. 2d: 261, 279, 250, 264, 250, 272).
3. **Unused draws:** 0–39, 130–229, 380–429, 630–679, 730–779, 1063–1292, the tails of each 250-draw allotment, 3701–6029, and slots 6060, 6090, 6150, 6450, 6540.
4. **Standardised values** look like normal draws (item 4 prints mean, s.d. and extremes per figure).
5. **Shifted cells:** all 14 equal `round(generated + k)` exactly.
6. **Printed means agree with the file:** Supp. Fig. 9b 171.2/157.4/162.2, 9d 2331/3026/2964/3129, 9f 2823/3980/3457/1802/1882/1763.
7. **Some printed p-values do not follow from the file** (tests named in the legends):

   | panel | printed | from the file |
   |---|---|---|
   | Fig. 2d vs Ctrl (Dunn) | 5e-13, 6e-11, <1e-15, 0.0240, 1e-10 | 3.8e-92, 1.1e-37, 3.3e-30, 1.5e-7, 2.7e-18 |
   | Supp. Fig. 31h / 32g / 34 (Mann–Whitney) | <1e-15 / 8e-14 / 0.2391 | 1.9e-47 / 2.7e-46 / 0.026 |
   | Supp. Fig. 9b vs IgG (Dunn) | 0.0220, 0.2298 | 0.034, 0.41 |
   | Supp. Fig. 4m vs Mock (Dunn) | 0.9993, <1e-15, <1e-15 | 1, 2.3e-15, 6.2e-7 |
   | Supp. Fig. 4f (Mann–Whitney) | <1e-15, 4e-9, 0.0004, 0.0018 | 2.9e-11, 3.0e-11, 2.5e-9, 6.1e-8 |

8. **Figure comparison** and 9. **Fig. 2d error bars:** see the section above.

`window_search.py` (`screen/window_search.txt`) correlated every 20-cell run in every row and column (121,211 windows) with the first 10,000 MATLAB `randn` and `rand` draws: all 39 groups above |r| = 0.97 lie in the blocks above (13 `rand` echoes of them not listed).

## Not explained

- **Two cells:** Supp. Fig. 9b C23 (182; generated 235.70) and Supp. Fig. 31h B920 (25.6; generated 16.19, plotted 16.14).
- **The 14 shifted cells:** why they differ from generated values by round amounts.
- **The unused draws** and the shared draws 522–879 of Fig. 2d and Supp. Fig. 9f.
- **The p-values and the s.e.m. legend:** they may come from data other than the file.
- **Panels without an overlay:** Supp. Figs. 9d (200 reproduced cells), 5b (139), 4m (120) and 9b (89); only the six panels with the most reproduced cells are shown.
- **Why the values equal draws:** placeholder or illustrative values, or a procedure we could not see; the repository cannot tell.

## Open checks

- Whether the authors' TrackMate tracks exist; they would settle the persistence index.
- Whether earlier versions of the data exist. In the peer-review file, the original Figure 1f showed "maximal and total travel distance" for the same n = 261, 280, 230, 260, 214, 278.
- Supp. Figs. 9b, 9d, 5b and 4m against their figures.

## Technical notes

- `rng(0)` is the Mersenne Twister seeded with 5489; `randn` is a 256-layer ziggurat on 32-bit words. `replay.py` rebuilds it from NumPy's `RandomState(5489)` words; under Octave `replay.m` loads `mt19937_seed5489_state.txt` into `zig_randn_from_state.m`.
- Draws are 0-based in `replay.py`, `compare.csv` and the tables; MATLAB indexes `z(draw + 1)`.
- Tolerance: ≤ 0.005 for 2-decimal cells, ≤ 0.5 for integers.
- The kit ("Generator details") covers the screen's 25 blocks (3,330 cells; its Supp. Fig. 5b blocks are partial) and reads draws exported from MATLAB. Its generic note on NumPy's polar method does not apply: these are MATLAB ziggurat draws.
- `transcribe_source_data.py`, `window_search.py` and `extract_figure_points.py` read `sources/` (not published); their outputs are committed.

## Status

- Found with `rngdetect` version 0.6.1 (PMC Open Access supplementary-spreadsheet screen, 2026-12-24). The screen's replay kit claimed 3,330 cells; this repository reproduces 3,854, adding Supp. Figs. 9b, 4f and 4m and the rest of Supp. Fig. 5b.
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.

This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | 41467_2022_32686_MOESM4_ESM.xlsx | `matlab:normal`, seed 0, value = `25 + 1.4 * draw` | — | 783–1062 | 280 of 280 |
| F1B2 | 41467_2022_32686_MOESM4_ESM.xlsx | `matlab:normal`, seed 0, value = `45.4 + 5.5 * draw` | — | 1997–2274 | 278 of 278 |
| F1B3 | 41467_2022_32686_MOESM4_ESM.xlsx | `matlab:normal`, seed 0, value = `35 + 4 * draw` | — | 522–782 | 261 of 261 |
| F1B4 | 41467_2022_32686_MOESM4_ESM.xlsx | `matlab:normal`, seed 0, value = `28.2 + 2.5 * draw` | — | 1523–1782 | 260 of 260 |
| F1B5 | 41467_2022_32686_MOESM4_ESM.xlsx | `matlab:normal`, seed 0, value = `27.6 + 4 * draw` | — | 1293–1522 | 230 of 230 |
| F1B6 | 41467_2022_32686_MOESM4_ESM.xlsx | `matlab:normal`, seed 0, value = `31.4 + 4.5 * draw` | — | 1783–1996 | 214 of 214 |
| F2B1 | 41467_2022_32686_MOESM4_ESM.xlsx | `matlab:normal`, seed 0, value = `25.4 + 5.5 * draw` | — | 3525–3699 | 175 of 175 |
| F2B2 | 41467_2022_32686_MOESM4_ESM.xlsx | `matlab:normal`, seed 0, value = `41.3 + 8.5 * draw` | — | 3275–3443 | 169 of 169 |
| F3B1 | 41467_2022_32686_MOESM4_ESM.xlsx | `matlab:normal`, seed 0, value = `24 + 3.5 * draw` | — | 2525–2745 | 221 of 221 |
| F3B2 | 41467_2022_32686_MOESM4_ESM.xlsx | `matlab:normal`, seed 0, value = `33.1 + 6.5 * draw` | — | 2275–2493 | 219 of 219 |
| F4B1 | 41467_2022_32686_MOESM4_ESM.xlsx | `matlab:normal`, seed 0, value = `30.6 + 3.5 * draw` | — | 3025–3256 | 232 of 232 |
| F4B2 | 41467_2022_32686_MOESM4_ESM.xlsx | `matlab:normal`, seed 0, value = `29.6 + 6.5 * draw` | — | 2775–3004 | 230 of 230 |
| F5B1 | 41467_2022_32686_MOESM4_ESM.xlsx | `matlab:normal`, seed 0, value = `220 + 80 * draw` | — | 6481–6509 | 29 of 29 |
| F5B2 | 41467_2022_32686_MOESM4_ESM.xlsx | `matlab:normal`, seed 0, value = `220 + 70 * draw` | — | 6399–6419 | 21 of 21 |
| F5B3 | 41467_2022_32686_MOESM4_ESM.xlsx | `matlab:normal`, seed 0, value = `230 + 75 * draw` | — | 6527–6537 | 11 of 11 |
| F6B1 | 41467_2022_32686_MOESM4_ESM.xlsx | `matlab:normal`, seed 0, value = `2356 + 215 * draw` | — | 230–279 | 50 of 50 |
| F6B2 | 41467_2022_32686_MOESM4_ESM.xlsx | `matlab:normal`, seed 0, value = `3056 + 255 * draw` | — | 280–329 | 50 of 50 |
| F6B3 | 41467_2022_32686_MOESM4_ESM.xlsx | `matlab:normal`, seed 0, value = `2996 + 270 * draw` | — | 330–379 | 50 of 50 |
| F6B4 | 41467_2022_32686_MOESM4_ESM.xlsx | `matlab:normal`, seed 0, value = `3146 + 300 * draw` | — | 430–479 | 50 of 50 |
| F6B5 | 41467_2022_32686_MOESM4_ESM.xlsx | `matlab:normal`, seed 0, value = `2800 + 330 * draw` | — | 480–529 | 50 of 50 |
| F6B6 | 41467_2022_32686_MOESM4_ESM.xlsx | `matlab:normal`, seed 0, value = `3846 + 650 * draw` | — | 580–629 | 50 of 50 |
| F6B7 | 41467_2022_32686_MOESM4_ESM.xlsx | `matlab:normal`, seed 0, value = `3534 + 450 * draw` | — | 680–729 | 50 of 50 |
| F6B8 | 41467_2022_32686_MOESM4_ESM.xlsx | `matlab:normal`, seed 0, value = `1826 + 250 * draw` | — | 780–829 | 50 of 50 |
| F6B9 | 41467_2022_32686_MOESM4_ESM.xlsx | `matlab:normal`, seed 0, value = `1846 + 450 * draw` | — | 530–579 | 50 of 50 |
| F6B10 | 41467_2022_32686_MOESM4_ESM.xlsx | `matlab:normal`, seed 0, value = `1856 + 350 * draw` | — | 830–879 | 50 of 50 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `PMC9411606-source-data.csv`, `transcribe_source_data.py` | transcription of the workbook sections used (9,697 cells), and the script that writes it |
| `replay.py` | NumPy regeneration; writes `compare.csv`; exits non-zero on a mismatch |
| `replay.m`, `zig_randn_from_state.m`, `mt19937_seed5489_state.txt` | the same in MATLAB / GNU Octave |
| `compare.csv` | published, generated and difference for every cell of the blocks |
| `checks.py` | supporting observations; writes `figure_comparison.csv` |
| `window_search.py`, `screen/window_search.txt` | stream-window search of the workbook |
| `extract_figure_points.py` | dots, ticks and error-bar caps from the PDFs (`figure_points.csv`, `figure_axes.csv`, `figure_errorbars.csv`) |
| `make_overlays.py`, `overlays/` | figure overlays |
| `readme_tables.py` | the README tables |
| `requirements.txt` | Python packages |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
octave --no-gui --quiet replay.m
python make_overlays.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Acknowledgements). "This work was supported by CAS Songshan Lake Materials Laboratory (Y.Z.), Takeda Science Foundation (2017 medical science) (Y.Z.), and JSPS Grant-in-Aid for Scientific Research (B) (21H02063, Y.Z.), and OIST Proof-of-Concept (POC) Program 2019 (Y.Z.)."
