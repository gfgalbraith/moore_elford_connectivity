Level 3: ~250 m nest around Moore-Elford, with GBR1 (eReefs) boundaries regridded to a regular grid (DECISIONS row 17), a few model days.

Boundary and initial files (DECISIONS row 17):

- Source: daily GBR1 files `gbr1_simple_YYYY-MM-DD.nc` in `data/forcing/ereefs_gbr1/gbr1_2.0/`.
- Regrid: `scripts/03_regrid_gbr1.py <source> <output>` cuts the box lon 145.9–146.8, lat −17.3 to −16.6, and writes a regular lon/lat grid at the source spacing. It keeps time and depth, and interpolates each slice linearly. Output goes to `data/forcing/gbr1_regular/`.
- Why: croco_pytools' `ereefs_gbr1` reader only regrids 2D variables on irregular grids. Without this step, `make_ini.py` fails because `eta`, `temp`, `salt`, `u` and `v` are skipped.
- Status: one-day test (2020-09-15) pending. `ibc.ini` will point at the regridded files (prefix `gbr1_regular`) only after the test passes.

Run periods (from [DECISIONS.md](../../docs/DECISIONS.md) row 3):

- Baseline: 2020-09-15 to 2021-01-31 (spin-up from mid-September, spawning in November, larval window into January).
- Comparison: 2021-09-15 to 2022-01-31 (warm onset during the spawning window).

Particle settings (from DECISIONS row 9):

- Competency 4–28 days, daily mortality 0.4, settlement probability 0.01 per 15-minute step over reef while competent.
- Maximum run 30 days per larva.
- Release from both depth zones (0–30 m and 30–60 m) in the Moore cluster, with equal release counts per zone per source reef.

Run settings (`croco.in`, from the template in `runs/L3_250m_build`; starting values to confirm in a short test):

- Period: all model times are UTC. Start 2020-09-14 14:00:00 UTC (= 15 Sep 00:00 AEST), end 2021-01-31 14:00:00 UTC (= 1 Feb 00:00 AEST). The GBR1 daily files store UTC times, so boundaries and the initial file use the same clock. 139 days.
- Time step: dt = 60 s, NDTFAST = 60, so NTIMES = 200160.
- Restart every 1 day: NRST = 1440 steps (DT_RST = 24 h).
- History every 6 h: NWRT = 360 steps (DT_HIS = 6 h). The template's NWRT = 72 is 72 steps, which is 72 min at dt = 60 s, so it must change. L4 boundaries need the 6-hourly history; check storage against the xe19 quota.
- Averages every 24 h: NAVG = 1440 steps, NTSAVG = 1 (DT_AVG = 24 h).
- File paths: point grid, forcing, boundary, initial and history files at `/g/data/xe19/moore_elford/forcing/L3_250m/` (grid linked there), not the template's relative `CROCO_FILES/`.
