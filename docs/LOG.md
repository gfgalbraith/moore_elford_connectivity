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

## Lessons from L3 (read before starting L4)

Each lesson is a check to run before the next expensive step. Add new lessons as they come up.

**Units and time**
- Read the units attribute of every time variable before using it. L3 has three conventions: `bry_time` in days, `time` in seconds, and GBR1 source time with its own units. Open files with `decode_times=False` and check the values by hand (e.g. 653407200 s = 14 Sep 2020 14:00).
- Confirm the first and last record of every forcing file covers the run window, including the final step. L3 boundary ended 2 h short of the run end (31 Jan 12:00 vs 14:00).

**Forcing and boundary checks**
- Compare forcing against its source at the same location and time, not just min/max. L3 north and east boundaries (13–15 °C) looked plausible on range alone but did not match the source (24–25 °C at the surface).
- Check boundary profiles through depth. L3 top and bottom levels had identical ranges, suggesting vertical structure was lost.
- Check for NaNs and gaps in every forcing file. This is cheap and was clean for L3, but check it for L4 too.

**Variable and file names**
- Check the names CROCO expects in the input file (`ncdump -h`) before the first run. L3 needed `scrum_time`, which was not in the initial file. Add it with `ncap2` and keep a backup.
- Check the grid dimensions (`xi_rho`, `eta_rho`) match the build before running. A mismatch gives a CHECKDIMS error at startup.

**Test runs and job scripts**
- Run a short test (3 days, 8640 steps) before the full run. It takes about 13 minutes on 12 cores and catches most startup and early-blow-up errors.
- Scripts that edit config files with `sed` must check that each edit applied and exit if not. L3's first test silently ran the full 400320-step config.
- Scripts must fail on CROCO errors, not just on the exit code. CROCO has exited with code 0 after an error.
- Use `resources_used.walltime` and `stime` (from `qstat -xf`) for real run time. `qstat` "Time Use" is CPU time summed over cores (about 12× wall clock).
- Set walltime to 24 h for a full ~10 h run, and write restart files (`NRST`) so a run can resume if it hits the limit.

**Working across sessions**
- After any Gadi session restart, `cd` to the project folder and reload modules before running anything (`module use /g/data/xp65/public/modules; module load conda/analysis3-26.10`).
- Record every run in [CHECKLIST.md](./CHECKLIST.md) with its job ID, exit status and walltime before starting the next step.
- Confirm which copy of a script built a file (repo vs Gadi). L3 had an out-of-date local copy of `04_make_bulk_barra.py`.

**Shared tools and rebuilds**
- When a shared tool is fixed (e.g. `interp_tools.py` in croco_pytools), list every output it built and rebuild the ones made before the fix. L3 boundary segments (built 16–18 Dec) predate the 19 Dec fix, so they still carry the vertical-pairing bug. The initial file was rebuilt after the fix and was correct.
- Compare each output's timestamp with the fix date before using it. Keep `.orig` backups of Gadi tool files, and record the code version in CHECKLIST.md.
- Do not diagnose a bug as "only in X" until you have checked every output that uses the shared code path. I wrongly blamed boundary-only code for the north/east error.
- Use all the evidence from earlier issues. A known fault in a shared tool should be checked first when a new symptom appears in a related product.

**Pre-run boundary check (L3 lesson)**
- Before any test run, compare each boundary edge with its source at the same point and time, through depth. Passing range checks, a clean NaN count and a passing short test did not catch the north/east error.

**For L4 specifically (if L4 is nested inside L3)**
- The L4 boundary would come from L3 output, and L3 is itself forced by GBR1. Run the same boundary-vs-parent profile check on the L4 edges before the full run.
- If L4 starts from an L3 history or restart file, check the time origin and units match before running.

## 2026-12-20 — CROCO documentation notes for GBR1 nesting (reading only, no runs)

Sources read: [CROCO model docs, §7 initial and boundary conditions](https://croco-ocean.gitlabpages.inria.fr/croco/model/model.bdy.obc.html), [croco_pytools, build initial and boundary conditions](https://croco-ocean.gitlabpages.inria.fr/croco_pytools/prepro/tuto.ibc.html), [CROCO download and documentation page](https://www.croco-ocean.org/download-and-documentation/).

**Version caveat:** the model docs describe `croco.nml` (newer CROCO). Our L3 run uses `croco.in` (CROCO v2.1.3). Check every parameter name against our `croco.in` before relying on it.

**Initial file (cold start)**
- A cold start reads one record (`nrrec = 1`). The first step is a forward-Euler step, which is acceptable for a cold start.
- The initial state is not balanced with the model. Expect an adjustment (spin-up) phase in the first days, and exclude it from analysis. A 3-day test shows the run is stable, not that the boundary is right.
- The initial file's time comes from `Ystart`/`Hstart` in `ibc.ini`, not from the source file. `ini_idx` picks the source record.

**Restarts (for splitting the full run into jobs)**
- Set `nrst` to a positive value and `nrpfrst = 0`, so the restart file keeps two records (levels n-1 and n).
- The restarted run must read `nrrec = 2`. With `nrpfrst = -1` the restart is not perfect.
- With the planned 24 h walltime, one job should be enough. Still set `nrst` so a run can resume if it times out.

**Boundary files (`make_bry`)**
- `min_nb_valid_data`: a z-level with fewer valid points than this is treated as not intersecting the ocean. This is the code path in the vertical-pairing bug fixed on 19 Dec.
- `ibc_freq`: if source data are missing at the start or end of the period, the first or last time step is duplicated for time interpolation. For L3 the source starts 15 Sep 00:00, but the run starts 14 Sep 14:00. The first ~10 h of the boundary are therefore a copy of the first source record. Check this before judging the start of the boundary.
- `croco_bry_format = MONTHLY` gives one file per month, with several time frames each. The four boundaries only, not the 3D grid.

**Sigma parameters**
- `theta_s`, `theta_b`, `N` and `hc` in `ibc.ini` must match `croco.in` and `param.h`. Check this before any boundary build for L4 as well.

**For GBR1 nesting (L3 and L4)**
- Ask for the source record used at each boundary edge, including any duplicated first or last step.
- Check the surface and bottom boundary values against GBR1 at the same point and time, as described in the lessons above.

**Not yet verified:** the croco_pytools release notes page did not load (the fetch was interrupted), so we do not know whether upstream fixed the interpolation bug. Check the release list before deciding whether to patch our local copy.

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
module load conda/analysis3-26.10
python -c "import xarray as xr; ds = xr.open_dataset('/g/data/xe19/moore_elford/data/bathy/gbr30/gbr30_wide_subset.nc').sortby('lat'); ds.to_netcdf('/g/data/xe19/moore_elford/data/bathy/gbr30/gbr30_wide_subset_asc.nc'); print('lat first/last:', float(ds.lat[0]), float(ds.lat[-1])); print('depth min/max:', float(ds.Band1.min()), float(ds.Band1.max()))"- 2026-12-15: Added [CONFIGURATION.md](./CONFIGURATION.md), a living table of model settings by nest level (modelled on Takeyasu et al. 2023, Table 1). Each setting now carries a status (decided, provisional, TBD).
- 2026-12-15: Added a TBD row for the biological time scale (larval duration and release timing) to CONFIGURATION.md. It will be set once a target species is chosen, likely a depth-generalist coral that can spawn across shallow and deep zones.
- 2026-12-15: Open-boundary check on gbr30 tile B. West (146.05) and south (−17.15) edges of the wide box are on the shelf (22–50 m). East edge at 146.40 is partly shallow (10–301 m). The 60 m contour is near lon 146.45–146.50, and depths reach about 80 m near 146.55. Decision: extend the east edge to about 146.60 so it sits in deep water. West and south edges stay as a known limitation (test for spurious currents at L2). DECISIONS row 5 updated. Depth threshold (60 m or 80 m) still to agree.
- 2026-12-15: Decisions: CROCO confirmed as the model (DECISIONS row 1; CONFIGURATION.md updated). Open-boundary depth threshold set to 80 m (row 5). Sudbury's southern extent checked and accepted (row 12). Next: `ncdump` of the GBR4 wind file, then CROCO on Gadi.
- 2026-12-15: Checked the GBR4 `gbr4_win_map_*` files on Gadi. They are model grid-index files: "window" means a parallel partition of the GBR4 grid (`:Windows = 48`), not wind. Neither file has wind variables, so GBR4 is dropped from the forcing plan. Wind comes from BARRA-C2 (DECISIONS row 7). Next: confirm BARRA-C2 variable names with `ncdump -h` on one monthly file, then CROCO on Gadi.
- 2026-12-15: Checked BARRA-C2 variables in `BARRAC2_1h_masked_2010_09.nc` (Gadi). Present: `u10`, `v10` (10 m wind), `temp_scrn` (screen air temperature), `rhumidity`, `mslp`, `precipitation`, `cloud`, `cloud_cover`, `sfc_temp`, plus 2D `x`, `y` coordinates. Not in this file: shortwave radiation (separate `BARRAC2_1h_swr_masked_*` files) and longwave (not yet found). Next: check the `swr` file and search for longwave before writing the forcing setup.
- 2026-12-15: Checked the BARRA-C2 shortwave file `BARRAC2_1h_swr_masked_2024_09.nc` (Gadi). Variables: `swr_dif` (diffuse) and `swr_dir` (direct) shortwave, plus `time`, `x`, `y`. Listing the folder found only `BARRAC2_1h_masked_*` and `BARRAC2_1h_swr_masked_*` files, so no longwave file is in BARRA-C2 `ob53`. Next: check BARRA-R2 (`BARRAv2_ob53/`) for longwave, or decide on ERA5 or a bulk longwave formula. DECISIONS row 7 updated.
- 2026-12-15: Checked BARRA-R2 (`BARRAv2_ob53/` on Gadi). All 54 files are `BARRAR2_1h_masked_*`, with no swr or lwr files. Variables match BARRA-C2's masked file (u10, v10, temp_scrn, rhumidity, mslp, precipitation, cloud, cloud_cover, sfc_temp). So shortwave exists only in BARRA-C2 (swr_dif + swr_dir), and longwave is in neither BARRA product. Open decision: source for longwave (ERA5 via the rt52 request, or a bulk formula from cloud cover and air temperature). Asked the user.
- 2026-12-15: Listed `/g/data/et4/data/forcing/` on Gadi. No obvious longwave folder. Candidates to check: `BARRAv1/`, `BARRAv2/` (may hold the full BARRA variable set, including longwave), `access/` (ACCESS model output), and `CMIP6*`. Found only two-month ERA5 `uas`/`vas` wind files (2023-01 and 2023-07) at the top level, so ERA5 radiation is not already on et4. Next: check `BARRAv2/` and `access/` for longwave (`lwr`/`rlds`).
- 2026-12-15: `BARRAv2/` on Gadi is also `BARRAR2_1h_masked_*` (156 files), with no lwr or rlds. The `access/` folder has monthly `gbr_YYYY_MM_access.nc` files from 2010-08. The first file had no variable names matching lwr, rlds or rad, so the full variable list is needed to confirm.
- 2026-12-15: ACCESS file `gbr_2010_08_access.nc` variables: cloud, dewpt_scrn, mslp, precipitation, sfc_temp, temp_scrn, u10, v10, uwnd_strs, vwnd_strs, plus lat, lon, time. No shortwave or longwave. Conclusion: no longwave in any checked et4 forcing set (BARRA-C2, BARRA-R2, ACCESS). Shortwave only in BARRA-C2 (swr). ACCESS has wind stress (uwnd_strs, vwnd_strs) and dew point, which are useful as cross-checks. Open decision: longwave source (ERA5 or bulk formula).
- 2026-12-15: Longwave decision (provisional, expert recommendation accepted in principle): bulk formula from BARRA-C2 cloud cover, air temperature and humidity, with ERA5 longwave as a cross-check if access is granted. Records in DECISIONS row 7. Next: confirm the bulk-formula choice, then decide the commit.
- 2026-12-15: Longwave bulk formula chosen by user (DECISIONS row 7).
- 2026-12-15: Reference methods from the Moore Reef study (Sci Rep 2024, s41598-024-64388-8; model is SHOC/RECOM, not CROCO, so values are guidance only). Useful points:
  - Nesting: offline, one-way. A GBR1 subset (56 × 56 cells, 32 depth levels, 1 m at surface) drives the 200–250 m grid. This matches DECISIONS row 2. Particles that leave the GBR1 subset are removed.
  - Grid and layers: 200–250 m horizontal. Vertical from 0.5 m at the surface to 85.5 m in the deepest layers. Useful for DECISIONS row 6.
  - Spawning period simulated: October to January, for 2015, 2016 and 2017. Useful for DECISIONS row 3.
  - Atmosphere: BoM ACCESS-R, with SWAN waves. The `et4/data/forcing/access/` files (`gbr_YYYY_MM_access.nc`, including wind stress and dew point) are likely the same source, to be confirmed. They are a possible alternative or cross-check to BARRA-C2.
  - Bottom friction: a combined linear and quadratic drag law, with a minimum drag coefficient of 0.002–0.003 and a spatially varying bottom roughness length. Needed when setting CROCO bottom drag at level 1–2.
  - Validation: the GBR-wide model was checked against tide gauges, Argo, IMOS moorings and AIMS temperature loggers, but not at this site. Plan local validation.
  - GBR1 forcing: the same sources as the nested model, plus AUSWAVE-R waves and 22 river flows.
- 2026-12-15: CSIRO COMPAS (unstructured-COMPAS page, user-pasted text). COMPAS is an unstructured finite-volume successor to SHOC, following the MPAS-O framework (C-grid, vector-invariant momentum). It keeps SHOC's z/sigma vertical coordinate, wetting and drying, open boundaries, turbulence closure, sediment/BGC/wave libraries and parameter-file format. Output can be SHOC format or CF UGRID. It uses OpenMP/MPI. Status: basic model works, but the page says "some key functionality remains absent" and tests are on orthogonal quad grids only. Not mentioned on the page: nesting and particle tracking. Implication: COMPAS is the likely future of the eReefs/SHOC family, but not yet a proven nesting and particle-tracking model. CROCO choice (DECISIONS row 1) stands. Open questions for CSIRO: nesting support, particle tracking, release timing, and access.
- 2026-12-15: COMPAS science and grid notes (user-pasted). Keeps SHOC's sparse indexing. Land boundaries use ghost cells. The planned semi-Lagrangian transport (not yet in COMPAS) would use streamline tracing from cell centres, which is a particle-like method. Meshes are built with JIGSAW (CVT meshes) or triangle. Open boundaries need start and end coordinates for each boundary edge, which the page says requires specialist tools. Still no mention of nesting or particle tracking. Implication: COMPAS adds mesh-building and open-boundary work that CROCO's structured grids avoid for a first run.
- 2026-12-15: COMPAS visualisation and tests (user-pasted). Output is UGRID v1.0, but there is no viewer yet, so output is limited to point time series. Test 1 is a 3×3 cell pool with an open boundary and tidal forcing. Test 2 is a closed sloping basin with wind stress and stratification, compared against SHOC for sea level and depth-averaged flow after 10 days. No nesting or particle tracking in these tests. Implication: COMPAS is still at the test-case stage, and there are no particle-tracking or viewing tools for connectivity work yet.
- 2026-12-15: COMPAS tests 3 to 11 and ROAM (user-pasted). Test 3 is an estuary with tide, river inflow and wind. Test 4 is a real application: Fitzroy Estuary, June to August 2012, forced by real fluxes, river flow and eReefs 4 km boundaries. Tests 5–7 use hexagonal meshes. ROAM is said to be operational in COMPAS and to support quad and hex grids with the same automated relocatable features as SHOC, shown at 10 km and about 5 km in the EAC. The page does not say ROAM is nesting, and it does not mention particle tracking. Implication: Test 4 shows real-world boundary forcing from eReefs, similar to our GBR1 plan. ROAM may be the relocatable/nesting route in SHOC's family, but this needs confirming with CSIRO.
- 2026-12-15: COMPAS ROAM, SETAS, Ribbon and advection sections (user-pasted). ROAM with JIGSAW polygon meshes is nested directly into the global BlueLINK model (10 km), with tides, ACCESS surface fluxes, and a mean resolution of 1.8 km (EAC example). This confirms that COMPAS supports nesting from a larger model, which earlier was unconfirmed. SETAS is a coastline-fitted Tasmania model running in near real time, with 10,071 surface cells. Its mesh is ~17× faster on 1 processor than the STORM structured model on 8 processors (ratio as stated). Ribbon is a national-scale unstructured pilot. Advection: FCT (Zalesak) and higher-order least-squares schemes (Skamarock and Gassmann 2012). These are tracer advection schemes, not particle tracking. Still no particle tracker in the pages. Visualisation: Godiva3 with UGRID-1.0.
- 2026-12-15: COMPAS semi-Lagrange transport and conclusion (user-pasted). The semi-Lagrange offline transport model from SHOC is included, but the interpolation schemes "do not provide accurate solutions" yet. The conservative flux-form version (FFSL) is still to be implemented. The offline transport model is the closest thing to a tracer-transport route for connectivity, but it is not ready. Conclusion: basic functionality works for downscaled coastal runs. Stated priorities: MPI optimisation, and the FFSL transport model. Code is public on GitHub (csiro-coasts/EMS), and documentation is on the EMS Documentation page. This answers the access question. Still no particle tracker in the pages.

### Particle tracker, budget and module check (2026-12-15)
- Particle tracker chosen: OceanParcels (Parcels v4), run offline on copied-out output. Hourly velocity output (DECISIONS row 10). Parcels has a documented CROCO conversion workflow (`croco_to_sgrid`, using `xroms`) and nested-grid support. Pin `xroms` and `xgcm` versions (known incompatibility, 0.6.1 vs 0.10.1). OpenDrift not checked for CROCO support.
- Budget on Gadi (`nci_account -P xe19`, 2026.q4): grant 250 KSU, used 5.89 KSU, available 244.09 KSU. Storage: gdata6 22.61 GiB used of 1 TiB; scratch1 1.21 GiB used of 1 TiB. The 2027.q1 allocation is not expected, so the production runs must finish within 2026.q4.
- Module check: `netcdf/4.9.2` loads no compiler, so pair it with `intel-compiler/2021.10.0` and `intel-mpi/2021.10.0`. Intel MPI conflicts with OpenMPI. The `nf-config 4.6.1` result was from outside the module and must be rechecked after loading `netcdf/4.9.2`. Next: verify the module load and `libnetcdff`, then build CROCO at Level 1.

### CROCO setup, Fortran tools and L3 grid build (2026-12-15)
- CROCO v2.1.3 cloned to `/g/data/xe19/moore_elford/CROCO`. croco_pytools cloned to `/g/data/xe19/moore_elford/tools/croco_pytools`.
- Level 1 VORTEX test built and run serially in `/g/data/xe19/moore_elford/runs/level1_vortex` (job 186922644, 600 steps, about 12 s).
- Fortran tools (`prepro/Modules/tools_fort_routines`) built with `module load gcc/13.2.0`, `F90=gfortran FC=gfortran`, and `-fopenmp` removed from the f2py flags (the `C$` OpenMP sentinel lines otherwise fail to compile). Output: `toolsf.cpython-312-x86_64-linux-gnu.so`. Flags are passed on the command line, so `Makedefs` is unchanged.
- Bathymetry: gbr30 subset written to `/g/data/xe19/moore_elford/data/bathy/gbr30/` (`gbr30_wide_subset.nc`, `gbr30_wide_subset_asc.nc` with ascending latitude, `gbr30_etopo1_style.nc`).
- Python environment: the documented `croco_pyenv` build from `env.yml` was killed on the login node (exit 137, out of memory during the solve). Compute nodes have no internet, so they can't build it either. The shared `conda/analysis3-26.10` module works, with `pyinterp` added to the user site-packages (`pip install --user --no-deps pyinterp nanobind-backend`). See DECISIONS row 15.
- Login nodes: after loading the conda module, use `python3`. A bare `python` on a fresh login shell refuses to run scripts.
- `make_grid.py` on `L3_grid.ini` ran with exit 0 and wrote `/g/data/xe19/moore_elford/grids/L3_250m/croco_grd.nc` (5.1 MB). The smoothing converged with `rx_max` about 0.2000, which meets the r-factor target of 0.2.
- Grid check on `croco_grd.nc` (2026-12-15): `xi_rho` 236, `eta_rho` 180 (`xi_u` 235, `eta_v` 179). Depth 2.0 to 1420.4 m (hmin 2 respected). Wet fraction 1.0 (`mask_rho` all wet, no land cells). Lon 146.048 to 146.602, lat -17.151 to -16.749. The `spherical` flag is stored as a variable.
- Resolved: `L3_grid.ini` has `npoints_x = 234` and `npoints_y = 178`. The file's `xi_rho` 236 and `eta_rho` 180 are these plus the two boundary points, so `LLm0` = 234 and `MMm0` = 178 in `param.h` (CROCO: `xi_rho = LLm0 + 2`). Confirm when `param.h` is set.
- `spherical` is a variable in the file (`char spherical(one)`), not a global attribute. Its value has not been printed.
- Decided (user, 2026-12-15): keep the domain as built. Max depth 1420 m is accepted, since connectivity is confined to the Moore cluster. Recorded in DECISIONS row 5.

### Handoff: where we stopped (2026-12-15, evening)
Read this first when picking up. It records the state of the work and the next steps.

**Goal recap:** larval connectivity inside the Moore cluster. Larvae are released from 60 m reef areas, tracked on the shelf, and checked for moves between shallow and deep reefs. Off-shelf grid cells exist only to provide open-boundary conditions. Chain: GBR1 (eReefs) → L3 at 250 m (built from GBR1, no zoom) → L4 at 50 m (offline one-way zoom from L3). Model is CROCO; particles are tracked with OceanParcels offline (DECISIONS rows 1, 2, 10). Allocation 2026.q4 ends 31 Dec 2026, so production must finish this quarter.

**Done:**
- L3 grid built on Gadi: `/g/data/xe19/moore_elford/grids/L3_250m/croco_grd.nc`, from `L3_grid.ini`. Checked: 236 × 180 rho points (interior 234 × 178 → `LLm0`=234, `MMm0`=178), depth 2–1420 m, all wet.
- Fortran tools and Python env for croco_pytools are working (see the section above).
- Level 1 VORTEX build and run succeeded in `/g/data/xe19/moore_elford/runs/level1_vortex`. This is the reference build. Do not edit it.
- L3 build directory created: `/g/data/xe19/moore_elford/runs/L3_250m_build/`. It holds unedited copies of `cppdefs.h`, `param.h`, `jobcomp`, and `croco.in.template`. The `Compile/` directory was not copied.

**Edits in `runs/L3_250m_build/` (applied and confirmed by grep on 2026-12-16):**
- `cppdefs.h`:
  - line 30: `#define VORTEX` → `#undef VORTEX`
  - line 56: `#undef REGIONAL` → `#define REGIONAL`
  - line 72: `# define BENGUELA_LR` → `# define L3_250M`
  - line 75: `# undef MPI` → `# define MPI`
- `param.h`:
  - insert after the GIBRALTAR_VHR5 `parameter` line (about line 200), before `# else`: `# elif defined L3_250M` and `parameter (LLm0=234, MMm0=178, N=32)`
  - line 256: `NP_XI=1, NP_ETA=4` → `NP_XI=6, NP_ETA=2` (12 cores, about 39 × 89 points per tile)
- Verify with: `grep -n "VORTEX\|REGIONAL\|L3_250M\|define MPI" cppdefs.h` and `grep -n "L3_250M\|NP_XI=" param.h`.

**Compile status:** the 2026-12-15 build (18:48) used the unedited VORTEX configuration. It is NOT an L3 build and must not be used. The L3 rebuild (started 2026-12-16 about 11:54, run under `nohup`) finished with "CROCO is OK", no errors and no warnings. `croco` is 1704256 bytes (the old VORTEX binary was 1129280), and it links Intel MPI. The `croco` file's timestamp (13:04) is ahead of the local clock, so the Gadi clock or timezone may differ; this is not a build problem. Module set used: `intel-compiler/2021.10.0`, `intel-mpi/2021.10.0`, `netcdf/4.9.2`. Source: `/g/data/xe19/moore_elford/CROCO/OCEAN`, passed to `jobcomp` with `--src`. Its default `../croco/OCEAN` is wrong from this folder.

**Next steps, in order:**
1. Done: the L3 compile succeeded (2026-12-16).
2. Write `readers.jsonc` for GBR1 (check variable names with `ncdump -h`) and `ibc.ini` for L3, with `Sigma_Params` matching `param.h` (N=32, hc=200, theta_s 7, theta_b 2).
3. Check the TPXO filenames on Gadi before writing `tides.ini`. GBR1 already has tides, so tides may not be needed (DECISIONS row 14).
4. Set up surface forcing: BARRA-C2 for wind, temperature, humidity, pressure, precipitation, cloud, and shortwave (`swr_dif` + `swr_dir`). Longwave is a bulk formula from cloud, air temperature and humidity (DECISIONS row 7). ERA5 longwave is a cross-check only if the rt52 request is granted. Check `cdsapi` in the shared env before any download.
5. Check whether any river mouth lies inside the L3 domain. This decides whether `make_rivers` is needed.
6. Decide the L3 history output frequency. It sets the L4 boundary forcing.
7. Write the PBS job script, then benchmark 12, 24 and 40 cores. Keep tiles at least about 20 × 20 points.
8. Run a short L3 test. Check spurious currents at the west and south open edges, which lie on the shelf (DECISIONS row 5).

**Housekeeping:**
- Delete the incomplete `/g/data/xe19/moore_elford/envs/croco_pyenv` folder when it's no longer needed. The logs in `envs/` can go with it.
- `~/.local` has user-installed `pyinterp` 2026.11.0 and `nanobind-backend` 1.0.0. These are needed for `make_grid.py`.
- DECISIONS rows 3, 8 and 9 are still blank.
- Ask NCI about bonus time and xe19 storage after 31 Dec 2026.
- `docs/CONFIGURATION.md` still has TBD rows for the L3 grid, timestep and boundary conditions. Update them as each is set.
- Local changes to `docs/LOG.md`, `docs/DECISIONS.md` and `docs/CONFIGURATION.md` are not committed. Commit only when asked, with the Copilot co-author trailer. Never commit `docs/.Rhistory`.

### L3 boundary: ibc.ini validation and GBR1 regrid decision (2026-12-16)

- Ran `make_ini.py` on Gadi with `runs/L3_250m_build/ibc.ini` (from `origin/main`) under `conda/analysis3-26.10`. First run failed config validation: missing `[Zoom_Options]` and `ibc_file_ssh/u/v` (`Modules/config_tools.py` ~160–195). Fixed in `87ccb55` (`is_zoom`/`is_agrif` False, `agrif_level` 0; `ibc_file_*` = `gbr1_simple`).
- Second run passed validation and read the GBR1 file, but failed with `Variable 'ssh' expected as 'eta' not found`. Only `botz` survived. Cause: `_regrid_to_regular` in `Modules/input_class.py` (~line 92) keeps only variables with dims equal to `(latitude, longitude)`. GBR1 `eta` is `(time, j, i)` and `temp`, `salt`, `u`, `v` are `(time, k, j, i)`.
- Decision (DECISIONS row 17): pre-regrid GBR1 once with `scripts/03_regrid_gbr1.py` (`a4c3e99`), instead of patching the shared croco_pytools tool. Linear interpolation, box lon 145.9–146.8, lat −17.3 to −16.6.
- Docs updated (not committed): DECISIONS row 17, EXPERIMENT_GUIDE step 4, CONFIGURATION lateral boundary row, CHECKLIST L3 items, L3 README header and forcing-prep section.
- Next: run the script on `gbr1_simple_2020-09-15.nc` on Gadi (output `data/forcing/gbr1_regular/`), check NaN fractions and variable dims, then point `ibc.ini` at the regridded files and rerun `make_ini.py`.
- Regrid test started on Gadi (`gadi-login-06`, `python3 scripts/03_regrid_gbr1.py` with `tee` to `runs/L3_250m_build/regrid_test.log`). It was still running at 13:21. The script was checked on `gadi-login-07` (`ps` showed nothing, `gbr1_regular/` empty), but `ps` only shows the node you are logged into, so this doesn't confirm the job had stopped. Result pending.
- Manuscript skeleton created at `manuscript/MANUSCRIPT.md` (Coral Reefs target). Introduction is bullet points, Methods is a first draft, Results, Discussion and Abstract are empty. Citations are unverified. Not committed.
- Open conflict: CONFIGURATION.md lists 2-hourly output for Level 4 and the L3 README lists 6-hourly for Level 3. Resolve before the Methods are final.

### Regrid speed-up and initial-file check (2026-12-16)

- `make_ini.py` second run (with `time` and `-u`) wrote `forcing/L3_250m/croco_ini_ereefs_gbr1_Y2020M09.nc`. The "no good data in this layer" warnings for levels 0–9 are expected, since the deepest input levels are NaN. Checks: no NaN in any field. `zeta` −0.35 to −0.29 m. `temp` 3.5–29.6 °C (the 3.5 °C minimum is at depth and is not yet checked). `salt` 34.4–36.2. `u` −0.92 to 1.08, `v` −1.44 to 1.49 m/s. Accepted for now.
- Regrid script sped up (not yet committed): the triangulation and barycentric weights are computed once per day and applied to every slice. This gives the same linear interpolation as `griddata`. Checked on a synthetic curvilinear grid with NaNs: max difference 6e-16 and identical NaN masks. Output is limited to `KEEP_VARS` (`eta`, `u`, `v`, `temp`, `salt`, `botz`) and written as float32 (about half the size). The variable list must be checked against the reader's needs in `readers.jsonc` on Gadi before the 139-day run.
- Still to do: re-run the one-day regrid on Gadi and compare with `regrid_test2`. Then time it and size the PBS job.

### L3 test run setup (2026-12-18)

- Sponge set to X_SPONGE 5000 m and V_SPONGE 1.0 m²/s (commit `9a41d55`). V_SPONGE comes from the CROCO test case `croco.in.Igw_nbq`, the only test case with a concrete value. Most test cases use `XXX`.
- Bulk forcing time origin fixed (commit `70463cb`). `croco_blk.nc` had `bulk_time` in days since 2014-01-04, but CROCO reads model time from 2000-01-01 when `USE_CALENDAR` is off, so the bulk data appeared to end in 2007 (`SET_CYCLE ERROR`). `scripts/04_make_bulk_barra.py` now writes days since 2000-01-01. Regenerated file: `bulk_time` 7562.0 to 7701.958, units "days since 2000-01-01 00:00:00". Old file kept as `croco_blk_wrongorigin.nc`.
- The `scrum_time` rename in the initial file, the unrecognised keyword warnings and the effective build options were covered in the earlier entries.
- `jobs/run_l3_test.pbs` now exits 1 if `croco_test.out` contains `ERROR`. CROCO aborted with exit 0 earlier, so the job status was misleading.
- Documentation: BARRA-C2 resolution corrected to 4.4 km in CONFIGURATION.md and EXPERIMENT_GUIDE.md.
- Added `jobs/check_l3_precip_peak.pbs` for `scripts/05_check_l3_precip_peak.py`. Not yet run.
- Test job `187095045` ran and aborted after 4 s (exit 39, MPI_Abort from CROCO). Forcing and initial file loaded. Blow-up at step 3 (`STEP2D: ABNORMAL JOB END`, VMAX 20 km/s) at (i=223, j=122), depth 1156 m. Grid rx0 max is 0.2 and initial values there look reasonable. The reported vertical stiffness rx1 is 12.4, the likely cause.
- Next test: halve dt to 30 s (NTIMES 398998 for the full run, 8640 for the 3-day test). NDTFAST stays at 60. Error check in `run_l3_test.pbs` now also matches `ABNORMAL|Abort`.
- Not done: trimming the disregarded keyword blocks from `config/L3_250m_small_real/croco.in`. The `end_date` line is also used by the `sed` in `run_l3_test.pbs`, so this needs a decision first.

### BARRA precipitation check (2026-12-17)

- Resolution corrected: BARRA-C2 is 4.4 km (`AUST-04`, DOI 10.25914/jz7g-x858), not 1.5 km as the 2026-12-15 entries say. DECISIONS row 7 updated.
- Raw C2 `pr` (kg m⁻² s⁻¹, hourly) found under `/g/data/ob53/BARRA2/output/reanalysis/AUST-04/BOM/ERA5/historical/hres/BARRA-C2/v1/1hr/pr/v20250528/`.
- Masked et4 copy (`BARRAC2_1h_masked_2020_09.nc`) equals raw × 86400 to within about 15% in the domain at 2020-09-13. Its "daily average, mm day-1" label is wrong. The true hourly rate in mm h⁻¹ is masked ÷ 24.
- L3 `prate` conversion (÷86400 in the Gadi copy of `scripts/04_make_bulk_barra.py`, line 86) is correct. The local copy of that script has no `prate` and is out of date.
- Open: the L3 peak is 112 mm/h (0.0312 kg m⁻² s⁻¹). The raw × 3600 domain max at 2020-09-12T23:30 is 88 mm/h, and the reef-box max is 13.3 mm/h. The 30-min offset (raw :30, masked :00) may explain part of the gap, which is unconfirmed.
- Next: write `jobs/check_l3_precip_peak.pbs` and run `scripts/05_check_l3_precip_peak.py` on Gadi. Then confirm which copy of `04_make_bulk_barra.py` built `croco_blk.nc`.

### Raw BARRA-C2 forcing switch (2026-12-17)

- Decision: read the raw `ob53` tree in place (no copy). The et4 masked copy is no longer used.
- Variable check (2020-09): `tas` K (1.5 m), `hurs` % (1.5 m), `uas`/`vas` m s⁻¹ (10 m), `psl` Pa, `rsds` and `rlds` W m⁻², `pr` kg m⁻² s⁻¹. All share the full C2 grid (1D lat/lon, 1018×1298).
- `scripts/04_make_bulk_barra.py` rewritten to map these to CROCO fields. `radlw_in` comes from `rlds`, which replaces the Brunt formula. `radsw` comes from `rsds`, which replaces `swr_dif` + `swr_dir`. `prate` comes from `pr`. Times are kept as stored (at :30). Interpolation and gap-fill are unchanged. Source is cropped to the L3 box plus a 0.2° margin.
- `jobs/make_bulk_barra.pbs` storage now includes `gdata/ob53`.
- Not yet run. The Gadi copy of the script still differs from the repo version and needs replacing before the next build.

### Single 15 Jan L3 run and post-run checks (2026-12-22)

**Result.** Job 187360028 (`jobs/run_l3_full.pbs`, 14 Sep 2020 14:00 to 15 Jan 2021 13:00 UTC, 12 cores, 24 h request) finished with exit 0. Walltime 09:31:54 (hh:mm:ss), 354120 steps at dt 30 s, 0 error lines, `MAIN: DONE`. Output: `runs/L3_250m_build/croco_full.out`.

**Units.** PBS walltime is hh:mm:ss. The earlier "550 h" estimate came from reading `00:11:48` as 11 h 48 min. Always state units when quoting PBS times.

**Rate (walltime hh:mm:ss, step, model days, s per model day).** 00:05:24 / 3,876 / 1.35 / about 240; 01:30:43 / 62,723 / 21.8 / 250; 02:48:48 / 106,794 / 37.1 / 306; 03:26:02 / 126,732 / 44.0 / 323; 04:54:36 / 175,186 / 60.8 / 316; 06:28:45 / 229,600 / 79.7 / 299; 07:33:16 / 270,114 / 93.8 / 275; end 09:31:54 / 354,120 / 122.96. Model days = steps × 30 / 86400. Column 2 of `croco_full.out` is days since 2000-01-01.

**Post-run checks (how we ran them).**
- The login node killed both scripts (memory: the history file is loaded whole). Use a compute node for checks on full output: `qsub -I -q normal -P xe19 -l walltime=00:45:00,ncpus=1,mem=32GB,storage=gdata/xe19+gdata/xp65`.
- Load the Python environment with `module use /g/data/xp65/public/modules` then `module load conda/analysis3-26.10`. The path `/g/data/xp65/public/apps/med_conda/envs/analysis3-26.10/bin/python3` does not exist. Do not hard-code it.
- Scripts: `scripts/10_check_test_run.py croco_his.nc --grd croco_grd.nc` (ranges and NaNs) and `scripts/13_edge_inflow_outflow.py croco_his.nc croco_bry_v133.nc --grd croco_grd.nc` (history vs boundary at the edges).
- The argopy/ERDDAP network warnings are harmless. The compute node has no network.

**Findings.**
- History: 492 records at 6 h. No NaNs. Temp 24.29–32.72 °C (expected 20–33). Zeta, u, v pass.
- Salinity: min 31.44 psu, below the script's 33 psu lower limit. 15 of 492 records have any cell below 33 psu (8.5e-5 of wet cell-records). Worst record 486 (about 121.5 days), 3,652 cells in levels 13–31. All at the south-west shelf corner (lon 146.046–146.082, lat −17.151 to −17.079). The reef release box (lon 146.16–146.31, lat −16.95 to −16.77) is unaffected.
- Boundary (`croco_bry_v133.nc`): salt min 29.16 psu at the south-west corner, which the west and south edges share. East and north are above 32.9 psu. Points below 31 psu: 5,175 on west and 1,874 on south, in 85 records. The history low at the same corner suggests it comes in through the boundary.
- Edge check: inflow mean absolute difference temp 0.20–0.24 °C and salt 0.025–0.040 psu on all edges. Outflow a bit higher (expected for radiative outflow). Largest single outliers about 2.5–2.9 °C and 2.5 psu. Judged a pass (the script has no threshold).
- Unresolved: whether the south-west low is real coastal water or a persistent bad GBR1 source cell. Check the GBR1 cell at that corner before using the salt field for connectivity.

**Restart mismatch (resolved for the test case).** The earlier restarted run (test 187357357) departed from the continuous run at step 1 (zeta 1.08e-05, ubar 7.6e-06, vbar 7.0e-06). The cause was the build lacking `EXACT_RESTART` (`cppdefs.h` line 315 was `# undef`) together with `NRPFRST -1` in `croco.in`. The exact test below used `# define EXACT_RESTART` (run build `runs/L4_50m_exact`) and `NRPFRST 0`. Its day-2 history matches the continuous run bit-for-bit (see the exact-restart entry below).

### L4 50 m exact-restart test (2026-12-28)

**Setup.** `jobs/run_l4_exact_restart_test.pbs`, commit `4046ebf`. Leg A (continuous, 2 days, job 187552189), leg A1 (day 1 with restart write, job 187663868), leg B (restart from A1, job 187663883). Walltimes 5 h 18 min, 2 h 37 min and 3 h 10 min. All exit 0 with no ERROR/ABNORMAL/Abort lines.

**Incident.** The first A1 run (187552190) was killed by SIGBUS (signal 7) on all ranks at step 5999, after history record 10. Job A ran the same I/O without error. The failed folder was kept as `runs/L4_exact_test/A1_bus_error`. The rerun completed cleanly. Cause not confirmed; watch for recurrence.

**Result.** `scripts/19_compare_exact_restart.py` matched 25 history records (day 2 of B against A, `scrum_time` 654919200 s to 655005600 s). zeta, ubar, vbar, u, v, temp and salt are all identical, max |diff| = 0.

**Next.** Set up the full Oct–Dec L4 run with chained restarts (about 23 jobs of 8 h). Decide the comparison period and whether DU_avg/DV_avg/Zt_avg1 need restart output.

**Lessons for L4.**
- L4 (50 m) is an offline one-way zoom (DECISIONS row 2). It needs a new grid, initial and boundary files from L3 history, and surface forcing (BARRA-C2 reused).
- Cost: dt about 6 s at 50 m, so roughly 100× the cost per model day at the same box size. Cells scale with area, so shrinking the box is the main cost lever (halving each side ≈ 4× fewer cells). The user wants a much smaller box; bounds are still to be defined.
- L4 boundary timing depends on L3 history output frequency (currently 6-hourly; 2-hourly was the plan, LOG.md line 288). Apply the same boundary-vs-parent check and time-origin/units match as L3 (LOG.md lines 69–71).
- Check the boundary salinity and temperature against the parent history before running L4, as done here.
- Write the wall time in hh:mm:ss and state the units in every log entry.

**Open items.** Restart fix decision. GBR1 source-cell check at the south-west corner. L4 box bounds. L3 history output frequency. Comparison period in DECISIONS row 3 (2021-09-15 to 2022-01-31, still undecided). Gadi leftovers to tidy (`fix_trim_*`, `tidy_*`, `v131b_tidy_*`, stale 17 Dec files, `*_pre_eh14*`, `croco_bry_pre_interpfix.nc`, `croco.in.bak_400200`). Local scratch `/tmp/croco_gadi/` and `/tmp/ani2024.txt`.

### L4 50 m grid build (2026-12-23)

**Inputs.** Box lon 146.15–146.33, lat −16.942 to −16.77 (DECISIONS row 25). Bathy `data/bathy/gbr30/l4_50m_h.nc` from `scripts/17_make_l4_bathy.py` (383 × 384 cells, 50 m, positive-down `h`). Converted to an etopo1-style file `l4_50m_etopo1_style.nc` (`z` positive-up, `x` lon, `y` lat) because the croco_pytools `etopo1` reader expects that.

**Grid ini.** `config/L4_50m/L4_grid.ini`. Same settings as L3 (`is_zoom = False`, curvilinear, `etopo1` reader, theta_s 7, theta_b 2, N 32, hc 200). `hmin` 1.0 m, `hmax` 6000 m, `rfact` 0.2, `lsmooth`.

**Size change.** First build with 19.15 × 19.20 km failed `_check_input_covers_grid` (the grid edges lie outside the bathy cell-centre span of about 19.1 × 18.97 km). Sizes were reduced to 19.0 × 18.9 km, which passes.

**Build.** `make_grid.py` ran in about 29 s (wall, hh:mm:ss 00:00:29) on the login node. Smoothing converged to rx_max 0.2001 after 500 iterations (target 0.2). Output `grids/L4_50m/croco_grd.nc`. Log `runs/L4_50m_grid.log`.

**Warnings (accepted).** The model grid extends about 0.001° (roughly 80–90 m) beyond the bathy coverage on all four sides. The outermost cells therefore use nearest bathy values, not 50 m averages. The L4 edges sit inside the 5 km L3 sponge, so the effect is expected to be small. Check the outer-cell depths and boundary behaviour in the first L4 run.

**Checks.**
- Dims: `xi_rho` 385, `eta_rho` 386 (includes the grid padding).
- `h` 1.0 to 75.96 m. Wet fraction 1.0 (no land in the box). Wet cells deeper than 50 m: 35.2%.
- rx0 (slope parameter) check: passed. xi and eta max rx0 0.2001, 99th percentile 0.2 (target about 0.2).

**Units.** Wall times are hh:mm:ss.

**Decision.** L4 boundaries are built from the existing 6-hourly L3 history (no L3 re-run). The earlier 2-hourly plan is dropped for now.

**Next.** L4 surface forcing; L4 initial and boundary files from L3 6-hourly history; L4 vertical and time-step decision; short PBS timing test.

### L4 50 m zoom grid (offline nest of L3) (2026-12-23)

**Why.** The standalone grid above cannot feed the offline-zoom boundary and initial tools (they need `Zoom_Options.parent_grid` and `<prefix>_zoom_offline.nc`). The grid was rebuilt as an offline zoom of the L3 grid.

**Ini.** `config/L4_50m/L4_grid_zoom.ini`. `is_zoom = True`, `parent_grid = grids/L3_250m/croco_grd.nc`, all four OBCs on, `merging_area = 10` (was 5; see below). Same box, sizes (19.0 × 18.9 km, 383 × 384), sigma and etopo1 settings as the standalone grid.

**Box inside L3.** L3 rho extent lon 146.046–146.352, lat −17.151 to −16.760. The L4 box is inside, but the north edge is about 1.1 km and the east edge about 2.2 km inside the L3 edge, which is within the L3 5 km sponge. Accepted.

**Build.** `make_grid.py` ran in 00:00:23 (hh:mm:ss). Output `grids/L4_50m/croco_grd_zoom_offline.nc`. Logs `runs/L4_50m_grid_zoom.log` and `runs/L4_50m_grid_zoom_m10.log`.

**Edge slope fix.** With `merging_area = 5`, rx0 reached 0.478 (eta) and 0.281 (xi), with 45 eta cells above 0.3, all within about 6 cells of the open edges. Widening the L3 blend to `merging_area = 10` removed all cells above 0.3.

**Checks (merging_area 10).**
- h 1.0 to 75.96 m, wet fraction 1.0 (no land).
- rx0 max: xi 0.200, eta 0.285 (row 8, col 111, about 8 cells from the south edge). 0 cells above 0.3.
- Standalone grid for comparison: rx0 max 0.200 in both directions.

**Accepted limit.** rx0 0.285 at the south edge is above the 0.2 target. Accepted for the first L4 test run. A second smoothing pass after the merge is not applied, because it would change the edge values that must match L3. If the test shows noisy currents or pressure-gradient artefacts near the south edge, add that pass and recheck the boundary match.

**Next.** L4 initial and boundary files from L3 6-hourly history (the parent-file format for the croco2croco tools still needs checking).

### L4 50 m 3-day test run (2026-12-24)

**Job.** `jobs/run_l4_test.pbs`, job 187529657 (12 CPUs, 96 GB, normal queue). Exit status 0, 288 SU.

**Run.** 43,200 steps at dt 6 s (1–4 Oct 2020, end 2020-10-04 02:00:00). `MAIN: DONE` printed. `croco_test.out` has 0 ERROR/ABNORMAL/Abort lines and 0 NaN. Kinetic, potential and total energy are steady over the final steps.

**Wall time.** 05:59:58 (hh:mm:ss).

**Earlier failure.** Job 187528624 exited with status 1 after 00:00:03 ("CROCO reported an error"). The rerun overwrote `croco_test.out`, so the cause is not recorded.

**Next.** Check the south-edge rx0 (0.285) for noise in the first hours and the boundary match against L3. Decide the L4 run length.

### L4 50 m exact-restart test and full run (2026-12-28)

**Exact-restart test.** `jobs/run_l4_exact_restart_test.pbs`, legs A, A1 and B. A1 was rerun (`187663868`) after a SIGBUS at step 5999 in the first attempt (`187552190`). B (`187663883`) restarted from A1's restart file. `scripts/19_compare_exact_restart.py` matched 25 history records: all seven fields (zeta, ubar, vbar, u, v, temp, salt) identical, max |diff| 0. Result: bit-identical. Both the `EXACT_RESTART` build and `NRPFRST 0` changed in the same test, so their separate effects are not known. Both are kept for the full run.

**Full run, segment 1.** `jobs/run_l4_full.pbs` (`SEG=1`), job 187685556. Exit status 0, walltime 04:02:03 of 08:00:00. Output `runs/L4_full/seg_01/`, with two restart records and 0 ERROR/ABNORMAL/Abort lines. The model clock ran 2020-10-01 02:00 to 2020-10-03 02:00 for 28800 steps. The config's `start_date`/`end_date` were wrong (`2020-10-02 12:00:00` / `2020-10-02 10:00:00`) because of a `date -d` timezone error in the driver, since fixed with UTC dates. This does not change the output: `USE_CALENDAR` is off, so the dates only enter the calendar-based `ntimes` block, which is not compiled in. The history `time` units are plain `"second"`, so no wrong origin was written.

**Full run, segments 2–46.** Chained from segment 1 with `qsub -v SEG=n` and `afterok` dependencies. Job IDs 187710482 (SEG=2) to 187710532 (SEG=46). The chain was checked job by job: each SEG depends on the previous one, with the right `SEG` value. Each segment restarts from the previous `croco_rst.nc` (record 2).

**Progress (2026-12-30).** Walltimes (hh:mm:ss): segment 7 05:36:49, segment 8 04:13:28. Segments 7 and 8 exited with 0 errors, wrote `MAIN: DONE` and restart files. Segment 9 (job 187710489) was running, and segments 10–46 (37 jobs) are held. Across the eight completed segments the mean is about 4 h 39 min. Excluding the two slow segments (2 and 7), it is about 4 h 12 min. Estimated finish is about 5–7 January 2027 (AEDT), plus any queue waits.

**Earlier progress (2026-12-29).** Walltimes (hh:mm:ss): segment 1 04:02:03, segment 2 06:24:22, segment 3 04:13:38, segment 4 04:18:19, segment 5 04:22:29, segment 6 04:00:56. Segments 2–6 exited with 0 errors, wrote `MAIN: DONE` and restart files. Segment 2 ran about 50% longer than the others; cause not yet known.

**Output interval.** History is written every 600 time steps (config line 40 `T 600 0`), not every 600 s. With dt = 6 s (172800 s over 28800 steps) this is 3600 s, matching the hourly `scrum_time` spacing in segment 1 and 2 files. Each 2-day segment has 49 history records.

**Segment boundary.** Each segment's last history record duplicates the next segment's first record (segment 1 ends at `scrum_time` 655005600, which is segment 2's first record). Drop one of each pair when joining segments for Parcels. Restart files are not affected.

**Next.** Check each segment's exit status and restart file as they finish. Confirm the `start_date`/`end_date` written into each segment's config match the segment's own dates. Re-estimate the finish date after segments 4–6 have run.
