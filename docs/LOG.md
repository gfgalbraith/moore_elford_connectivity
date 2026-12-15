# Lab log

Record every download (URL, version, date), every compile (modules, flags),
every run (config, git commit, job ID, core count, seconds per model day).

## Handover (read this first)

**Current status:** Level 0 (GBR1 depth-zone check) is done. GBR1 represents the broad 30–60 m shelf but cannot resolve reef tops or the narrow drop-off (see the level 0 entry below). The gbr30 bathymetry has been inspected locally (see the gbr30 entry below), and it covers the domain at 30 m.

**Next step:** Confirm the wide box (lon 146.05–146.50, lat −17.15 to −16.75) as the L3 nest, with Briggs and Sudbury included (DECISIONS rows 5 and 12). Check the open boundary sits in water deeper than ~80 m, then crop the gbr30 tile to that box on Gadi. Check the GBR4 wind file variables (`ncdump -h` on `gbr4_win_map_48W_E2_TPX_v2p0_def.nc`). Then start level 1 (CROCO idealised test). Also confirm the ERA5 (rt52) and BARRA2 (ob53) access requests.

**Where things live:**
- Code, scripts and docs: this GitHub repo, cloned on the Mac at `/Users/jc445452/Git_Repos/moore_elford_connectivity`. Start with [EXPERIMENT_GUIDE.md](./EXPERIMENT_GUIDE.md) for a plain-language overview of the whole experiment. The living model configuration table is [CONFIGURATION.md](./CONFIGURATION.md); update it whenever a setting is decided.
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

### gbr30 bathymetry inspection (2026-12-15)
- Source: Geoscience Australia, Great Barrier Reef Bathymetry 2020, 30 m (http://pid.geoscience.gov.au/dataset/ga/115066). Local folder: `Mapping/Spatial_files/Great Barrier Reef Bathymetry 2020 30m/` (outside this repo, 3.6 GB).
- Four tiles, Cloud-Optimised GeoTIFF, Float32, values in metres relative to MSL (negative = below sea level), NoData = −9999. CRS WGS 84 (EPSG:4326 geographic), pixel size 0.0003° (about 30 m).
  - Tile A: lon 142.0–147.0, lat −10.0 to −17.0
  - Tile B: lon 144.0–149.0, lat −16.0 to −23.0 (covers the wide box)
  - Tiles C and D: further south, not needed for this domain
- Sample depths (negative values from tile B): Moore (−16.8675, 146.2183) −14.8 m; Elford (−16.9156, 146.2523) −23.1 m; (−16.95, 146.20) −24.9 m; (−17.10, 146.30) −49.0 m.
- Command used: `gdalinfo <tif>` and `gdallocationinfo -wgs84 <tif> <lon> <lat>` (GDAL from `/opt/anaconda3/bin`).
- Copied to Gadi (tile B only, 1,065,064,225 bytes): `/g/data/xe19/moore_elford/data/bathy/gbr30/Great_Barrier_Reef_B_2020_30m_MSL_cog.tif`. Checked on Gadi with `gdalinfo` (size 16667 × 23333, WGS 84). Copy command: `rsync -avP` from the Mac folder above.
- Also checked the `et4` project: `/g/data/et4/data/bathy/gbr30/` holds an ASCII XYZ copy (zip plus `gbr30_all1.xyh`, `gbr30_whit.xyh`). Not used; the GeoTIFF is the chosen source.
- Other copies found: `cel599`'s GBR4 point time series in `/g/data/et4/cel599/gbr4_tran/outputs_2/` (sea level only). Not bathymetry, so not used for this step.
- Interpretation: at 30 m the reef tops and the slope are resolved about 30 times better than GBR1. Tile B covers the whole wide box, so the south edge of Sudbury is not cut off by the data.

### Forcing inventory: et4 shared forcing folder (2026-12-15)
- Location: `/g/data/et4/data/forcing/` (read access only; not copied to xe19).
- Atmospheric:
  - `BARRAC2_ob53/`: hourly BARRA-C2 (about 1.5 km), monthly files from 2010-09 to at least 2024-11. Some files split by variable (for example `swr`).
  - `BARRAv2_ob53/`: hourly BARRA-R2 (about 12 km; the file names say BARRAR2, although the folder says v2), monthly files from 2010-10 to 2026-04.
  - `access/`: monthly GBR files from 2010-08 (ACCESS-derived, not checked in detail). Backup only.
  - `uas_`/`vas_` BARRA-R2 files: 2023 samples only.
- Ocean boundary and tides:
  - `BRAN2020/`: empty folder, not usable.
  - `jhtide2/`: tidal constituent files (`.con`), for the open-boundary tides.
  - GBR1 (on hand, 2014–2024) is the ocean boundary source.
- GBR4 inputs (for reference): `gbr4_win_map_*`, `K_heat_gbr4_*`, river files. Variables of the wind file not yet checked.
- Commands used: `ls`, `ls -la` on the folders above. The `ncdump -h` check on the GBR4 wind file did not return output.
- Decisions: see DECISIONS row 7 (BARRA-C2 atmospheric, BARRA-R2 fallback) and row 14 (ocean boundary from GBR1; `jhtide2` only for checks, because GBR1 already includes tides). Both are provisional until we check the variables.

### Experiment overview and decisions (2026-12-15)
- New plain-language guide: [EXPERIMENT_GUIDE.md](./EXPERIMENT_GUIDE.md). It covers each component (CROCO, nest, GBR1 boundary, bathymetry, forcing, tides, particle tracker), corrections to earlier assumptions, and the nine conceptual steps.
- Corrections recorded:
  - CROCO and offline one-way nesting are now provisional entries in DECISIONS rows 1 and 2 (previously blank).
  - Tides: GBR1 already includes them, so `jhtide2` is only for checks or gaps (row 14).
  - The paper link is a 2024 Scientific Reports article. The "Ani et al. 2021" attribution is still unchecked.
- Next: confirm CROCO (row 1), then start level 1 (CROCO idealised test on Gadi).
- 2026-12-15: Added [CONFIGURATION.md](./CONFIGURATION.md), a living table of model settings by nest level (modelled on Takeyasu et al. 2023, Table 1). Each setting now carries a status (decided, provisional, TBD).
- 2026-12-15: Added a TBD row for the biological time scale (larval duration and release timing) to CONFIGURATION.md. It will be set once a target species is chosen, likely a depth-generalist coral that can spawn across shallow and deep zones.
- 2026-12-15: Open-boundary check on gbr30 tile B. West (146.05) and south (−17.15) edges of the wide box are on the shelf (22–50 m). East edge at 146.40 is partly shallow (10–301 m). The 60 m contour is near lon 146.45–146.50, and depths reach about 80 m near 146.55. Decision: extend the east edge to about 146.60 so it sits in deep water. West and south edges stay as a known limitation (test for spurious currents at L2). DECISIONS row 5 updated. Depth threshold (60 m or 80 m) still to agree.
- 2026-12-15: Decisions: CROCO confirmed as the model (DECISIONS row 1; CONFIGURATION.md updated). Open-boundary depth threshold set to 80 m (row 5). Sudbury's southern extent checked and accepted (row 12). Next: `ncdump` of the GBR4 wind file, then CROCO on Gadi.
