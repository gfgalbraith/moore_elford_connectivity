# Lab log

Record every download (URL, version, date), every compile (modules, flags),
every run (config, git commit, job ID, core count, seconds per model day).

## Handover (read this first)

**Current status:** Level 0 (GBR1 depth-zone check) is done. GBR1 represents the broad 30–60 m shelf but cannot resolve reef tops or the narrow drop-off (see the level 0 entry below).

**Next step:** Check Sudbury's southern extent and Briggs' position in QGIS, since the box edge is provisional at −17.15. Then decide the reef-scale L3 domain (it must include Briggs if it's in the cluster), then move to level 1 (CROCO idealised test). Also confirm the ERA5 (rt52) and BARRA2 (ob53) access requests.

**Where things live:**
- Code, scripts and docs: this GitHub repo, cloned on the Mac at `/Users/jc445452/Git_Repos/moore_elford_connectivity`.
- Data, outputs and model runs: Gadi, at `/g/data/xe19/moore_elford` (user `gg1809`, project `xe19`). Not in git.
- Keep outputs (PNGs, large files) out of git. Download them to the Mac when needed.

**Working environment (repeat in each new Gadi terminal):**
```bash
cd /g/data/xe19/moore_elford
module use /g/data/xp65/public/modules
module load conda/analysis3
export GBR1_FILE=/g/data/xe19/moore_elford/data/forcing/ereefs_gbr1/gbr1_2.0/gbr1_simple_2016-11-17.nc
```

**Rules for updating this log (for any person or AI):**
- Add a dated entry for each step: the exact command, its key output, and any errors.
- Update the Handover section (status, next step) whenever the status changes.
- Record decisions in [DECISIONS.md](./DECISIONS.md), and keep the checklist in [CHECKLIST.md](./CHECKLIST.md) up to date.
- The user is new to the terminal. Give commands one at a time, and explain each one briefly.

## 2026-12-15 — Level 0: GBR1 check (Gadi, user gg1809, project xe19)

### 1. Link GBR1 data (no copy)
```bash
ln -s /g/data/fx3/gbr1_2.0 data/forcing/ereefs_gbr1/gbr1_2.0
ls data/forcing/ereefs_gbr1/gbr1_2.0 | head -3
```
- `ln -s` makes a symbolic link (shortcut) to the read-only fx3 folder. No data is copied.
- To remove the link only: `rm data/forcing/ereefs_gbr1/gbr1_2.0` (no trailing slash, no `-r`).
^
### 2. Load Python environment (repeat in every new terminal)
```bash
module use /g/data/xp65/public/modules
module load conda/analysis3
python -c "import xarray, netCDF4, matplotlib; print('ok')"
```
- Result: `conda/analysis3-26.11` loaded; prints `ok`.

### 3. Set the test file and inspect it
```bash
export GBR1_FILE=/g/data/xe19/moore_elford/data/forcing/ereefs_gbr1/gbr1_2.0/gbr1_simple_2016-11-17.nc
python scripts/01_inspect_gbr1.py $GBR1_FILE
```
- Dimensions: `i=510`, `j=2389`, `k=44` (44 vertical layers, not the 48 noted earlier), `time=24` hourly steps.
- Time range: 2016-11-16 14:00 to 2016-11-17 13:00.
- Depth variable is `botz` (m), and coordinates are `longitude` and `latitude`. These match the script defaults, so no `--depth-var`/`--lon-var`/`--lat-var` flags are needed.

### Next
- Run the depth-zone counts script and save the plot into `analysis/`:
  ```bash
  python scripts/02_gbr1_depth_zone_counts.py $GBR1_FILE --png analysis/gbr1_zones.png
  ```
- Output image: `/g/data/xe19/moore_elford/analysis/gbr1_zones.png`. Open it from the VS Code Explorer under `analysis/`.
- Result (bbox lon 146.05..146.4, lat -17.1..-16.75; 1564 wet cells; median cell 0.92 km x 1.00 km):

  | zone (m) | cells | area km2 |
  |---|---|---|
  | 0-10 | 32 | 29.6 |
  | 10-30 | 304 | 281.3 |
  | 30-60 | 1087 | 1005.8 |
  | 60-200 | 137 | 126.8 |

- Interpretation: the broad 30–60 m shelf is well represented (about 1000 km²). The narrow features are not: only 32 cells in 0–10 m (reef tops), and a 200–500 m slope band is 0.2–0.5 of one cell width. Reef-scale structure needs downscaling; GBR1 is adequate for the broad shelf and boundary forcing.
- Wide box run (bbox lon 146.05..146.50, lat -17.1..-16.75; 2035 wet cells; median cell 0.92 km x 1.00 km):

  | zone (m) | cells | area km2 |
  |---|---|---|
  | 0-10 | 32 | 29.3 |
  | 10-30 | 310 | 283.5 |
  | 30-60 | 1265 | 1156.8 |
  | 60-200 | 299 | 273.4 |

- Interpretation: extending east adds 162 cells in 60–200 m, so the drop-off is now inside the domain. The 0–10 m count is unchanged at 32, because the extra area is all deep water. Reef tops remain unresolved at 1 km.
- Image: `analysis/gbr1_zones_wide.png` (on Gadi). The first image is `analysis/gbr1_zones.png`.

### Domain decisions (2026-12-15)
- Sudbury is a source reef (DECISIONS row 12), so the wide box's south edge moves from −17.10 to a provisional −17.15 (the −17.25 run looked too large). Briggs (about −16.94°S, 146.19°E) is already inside the box.
- The reef-scale L3 box in the paper's figure stops near −16.95°S, which would cut Briggs. This is recorded as a pending decision in DECISIONS row 5.
- Sudbury-extended run (bbox lon 146.05..146.50, lat −17.15..−16.75; 2319 wet cells; median cell 0.92 km x 1.00 km):

  | zone (m) | cells | area km2 |
  |---|---|---|
  | 0-10 | 40 | 36.7 |
  | 10-30 | 401 | 367.7 |
  | 30-60 | 1450 | 1329.6 |
  | 60-200 | 299 | 274.2 |

- Interpretation: the southern strip adds 284 cells, all shallower than 60 m (0–10 m +8, 10–30 m +91, 30–60 m +185). The 60–200 m count is unchanged, so the drop-off is not affected by the extension. Sudbury's shallow reef tops are therefore inside the domain, but still only at 1 km resolution.
- Command used:
  ```bash
  python scripts/02_gbr1_depth_zone_counts.py $GBR1_FILE --bbox 146.05 146.50 -17.15 -16.75 --png analysis/gbr1_zones_wide_sudbury.png
  ```
