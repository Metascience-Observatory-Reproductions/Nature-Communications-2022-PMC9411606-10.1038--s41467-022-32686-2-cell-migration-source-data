% Regenerate per-cell values of the Source Data workbook of Hu et al., "Control cell migration by
% engineering integrin ligand assembly", Nature Communications 13: 5002 (2022),
% https://doi.org/10.1038/s41467-022-32686-2, from MATLAB's default random stream.
% Runs in MATLAB and in GNU Octave.
%
%   rng(0);  z = randn(6690, 1);      value = a + b * z(draw0 + 1 : draw0 + n)   (1-based slices)
%
% MATLAB: rng('default') (the Mersenne Twister seeded with 5489, same as rng(0)); randn is MATLAB's own.
% Octave's randn is a different algorithm, so there the same Mersenne Twister state
% (mt19937_seed5489_state.txt: 624 words, then a position line) is loaded into
% zig_randn_from_state.m, which rebuilds MATLAB's ziggurat transform.
% Reads PMC9411606-source-data.csv; the same blocks and unclaimed cells as replay.py.

nz = 6690;
if exist('OCTAVE_VERSION', 'builtin')
  z = zig_randn_from_state(nz, 'mt19937_seed5489_state.txt');
else
  rng('default');
  z = randn(nz, 1);
end
printf('first draws: %.4f %.4f %.4f %.4f  (MATLAB: 0.5377 1.8339 -2.2588 0.8622)\n', z(1:4));

% panel | measure | group, first draw (0-based), a, b, decimals
B = {
  'Supp. Fig. 9b|Attached cells|IgG', 40, 170, 17, 0
  'Supp. Fig. 9b|Attached cells|P3H9-2', 70, 159, 23, 0
  'Supp. Fig. 9b|Attached cells|IST-9', 100, 163, 25, 0
  'Supp. Fig. 9d|Spreading area|IgG, Ctrl', 230, 2356, 215, 0
  'Supp. Fig. 9d|Spreading area|IgG, 1:249', 280, 3056, 255, 0
  'Supp. Fig. 9d|Spreading area|IST-9, 1:249', 330, 2996, 270, 0
  'Supp. Fig. 9d|Spreading area|P3H9-1, 1:249', 430, 3146, 300, 0
  'Supp. Fig. 9f|Spreading area|Glass, Ctrl', 480, 2800, 330, 0
  'Supp. Fig. 9f|Spreading area|FN, FFFIKLLI', 530, 1846, 450, 0
  'Supp. Fig. 9f|Spreading area|FN, Ctrl', 580, 3846, 650, 0
  'Supp. Fig. 9f|Spreading area|LM5, Ctrl', 680, 3534, 450, 0
  'Supp. Fig. 9f|Spreading area|Glass, FFFIKLLI', 780, 1826, 250, 0
  'Supp. Fig. 9f|Spreading area|LM5, FFFIKLLI', 830, 1856, 350, 0
  'Fig. 2d|Persistence index|Ctrl', 522, 35, 4, 2
  'Fig. 2d|Persistence index|FFFIKLLI', 783, 25, 1.4, 2
  'Fig. 2d|Persistence index|1:1', 1293, 27.6, 4, 2
  'Fig. 2d|Persistence index|1:2', 1523, 28.2, 2.5, 2
  'Fig. 2d|Persistence index|1:4', 1783, 31.4, 4.5, 2
  'Fig. 2d|Persistence index|1:249', 1997, 45.4, 5.5, 2
  'Supp. Fig. 32g|Persistence index|Ctrl', 2275, 33.1, 6.5, 2
  'Supp. Fig. 32g|Persistence index|FFFIKLLI', 2525, 24, 3.5, 2
  'Supp. Fig. 34d-f|Persistence index|Ctrl', 2775, 29.6, 6.5, 2
  'Supp. Fig. 34d-f|Persistence index|FFFIKLLI', 3025, 30.6, 3.5, 2
  'Supp. Fig. 31h|Persistence index|Ctrl', 3275, 41.3, 8.5, 2
  'Supp. Fig. 31h|Persistence index|FFFIKLLI', 3525, 25.4, 5.5, 2
  'Supp. Fig. 4f|Attached cells|HuH-7, FFFIKLLI', 6030, 210, 40, 0
  'Supp. Fig. 4f|Attached cells|HuH-7, Ctrl', 6120, 12, 5, 0
  'Supp. Fig. 4f|Attached cells|HeLa, FFFIKLLI', 6180, 200, 70, 0
  'Supp. Fig. 4f|Attached cells|HeLa, Ctrl', 6210, 25, 7, 0
  'Supp. Fig. 4f|Attached cells|MCF-7, FFFIKLLI', 6240, 28, 10, 0
  'Supp. Fig. 4f|Attached cells|MCF-7, Ctrl', 6270, 10, 3, 0
  'Supp. Fig. 4f|Attached cells|Ect1/E6E7, FFFIKLLI', 6300, 30, 10, 0
  'Supp. Fig. 4f|Attached cells|Ect1/E6E7, Ctrl', 6330, 15, 5, 0
  'Supp. Fig. 5b|Attached cells|Ctrl', 6360, 12, 5, 0
  'Supp. Fig. 5b|Attached cells|FFFIKLLI', 6390, 220, 70, 0
  'Supp. Fig. 5b|Attached cells|FFF', 6420, 19, 7, 0
  'Supp. Fig. 5b|Attached cells|1:4', 6480, 220, 80, 0
  'Supp. Fig. 5b|Attached cells|1:249', 6510, 230, 75, 0
  'Supp. Fig. 4m|Attached cells|Mock', 6570, 160, 30, 0
  'Supp. Fig. 4m|Attached cells|ShCTRL', 6600, 162, 30, 0
  'Supp. Fig. 4m|Attached cells|ShITGB1', 6630, 38, 4, 0
  'Supp. Fig. 4m|Attached cells|ShITGA3', 6660, 46, 5, 0
};
% sheet|cell of the 16 cells of these blocks that are not claimed (see replay.py, NOT_CLAIMED)
skip = {'Figure S4|AK18', 'Figure S4|AX18', 'Figure S4|BA18', 'Figure S5|A15', 'Figure S5|B4', ...
        'Figure S5|B11', 'Figure S5|C22', 'Figure S5|D3', 'Figure S5|E3', 'Figure S5|E7', ...
        'Figure S5|E15', 'Figure S5|E17', 'Figure S5|E19', 'Figure S5|E31', 'Figure S9|C23', ...
        'Figure S31|B920'};

% read the transcription: sheet,panel,measure,group,n_in_group,cell,value (group may be quoted)
lines = strsplit(fileread('PMC9411606-source-data.csv'), "\n");
lines = lines(2:end);
lines = lines(~cellfun(@isempty, lines));
nl = numel(lines);
keys = cell(nl, 1); here = cell(nl, 1); val = zeros(nl, 1); idx = zeros(nl, 1);
for j = 1:nl
  f = regexp(strtrim(lines{j}), '("[^"]*"|[^,]*)', 'match');
  f = strrep(f, '"', '');
  keys{j} = [f{2} '|' f{3} '|' f{4}];
  here{j} = [f{1} '|' f{6}];
  idx(j) = str2double(f{5});
  val(j) = str2double(f{7});
end

n_claimed = 0; n_ok = 0;
for i = 1:size(B, 1)
  rows = find(strcmp(keys, B{i, 1}));
  tol = 0.5 * 10^(-B{i, 5}) + 1e-9;
  for j = rows'
    g = B{i, 3} + B{i, 4} * z(B{i, 2} + idx(j));
    if ~any(strcmp(skip, here{j}))
      n_claimed = n_claimed + 1;
      n_ok = n_ok + (abs(val(j) - g) <= tol);
    end
  end
end
printf('%d blocks; %d cells not claimed\n', size(B, 1), numel(skip));
printf('%d of %d claimed cells reproduced.\n', n_ok, n_claimed);
