#!/usr/bin/env bash
# setup_project.sh  (v2: adds Level 0 = GBR1 baseline)
# Creates the project skeleton for the Moore-Elford reef-cluster nested
# CROCO/ROMS + larval connectivity project on NCI Gadi.
#
# Usage:   bash setup_project.sh [BASE_DIR]
# Example: bash setup_project.sh /g/data/$PROJECT/$USER/moore_elford
# Default BASE_DIR is ./moore_elford_connectivity
# Safe to re-run on an existing project: it only adds what is missing and
# overwrites the scripts/ and docs/CHECKLIST.md it generates.
#
# Suggested placement on Gadi (check your project's quotas first):
#   code, scripts, docs  -> BASE_DIR in /g/data (persistent), under git
#   model runs, big I/O  -> /scratch/$PROJECT/$USER/... (purged if unused), symlinked as runs/
#   $HOME is small      -> keep only dotfiles and any python environment there

set -euo pipefail

BASE="${1:-$PWD/moore_elford_connectivity}"
mkdir -p "$BASE"
cd "$BASE"

dirs=(
  docs
  env
  src
  config/L0_gbr1_baseline
  config/L1_idealised_test
  config/L2_reef_slope_idealised
  config/L3_250m_small_real
  config/L4_50m_moore_elford
  data/bathymetry/gbr30/raw
  data/bathymetry/gbr30/processed
  data/forcing/ereefs_gbr1/L0_subsets
  data/forcing/atmosphere
  data/forcing/tides
  data/habitat
  data/obs
  data/reference
  grids/L3_250m
  grids/L4_50m
  jobs
  runs
  tracking/L0_gbr1_baseline
  analysis/L0_resolution_check
  figures
  scripts
  logs
)
for d in "${dirs[@]}"; do mkdir -p "$d"; done

note() { printf '%s\n' "$2" > "$1/README.md"; }

note data/bathymetry/gbr30 "gbr30 bathymetry (Beaman). Raw download in raw/, subsets and model-grid versions in processed/. Record the source URL, version and download date in docs/LOG.md. Check the metadata table of source surveys for the 30-60 m SE slopes of Moore and Elford reefs. Note: eReefs GBR1 itself is reported to use the older 100 m GBR bathymetry, not gbr30."
note data/forcing/ereefs_gbr1 "eReefs GBR1 hydrodynamics v2.0 (covers 2014-12 to 2024-01). Subsets for Level 0 go in L0_subsets/. Source: NCI THREDDS fx3/gbr1_2.0 (OPeNDAP / NetCDF Subset), or /g/data/fx3 if your Gadi project has fx3 access."
note data/forcing/atmosphere "Atmospheric forcing for the bulk-flux formulation (winds, air temperature, humidity, radiation, rain, pressure). Candidates: ERA5, BARRA2. Needed from Level 1 onwards, not for Level 0."
note data/forcing/tides "Optional. eReefs boundaries already include tides, so only needed if you add a separate tide model."
note data/habitat "Depth-zone masks (0-30 m shallow, 30-60 m mesophotic), crest/slope classification, and the source/sink patch polygons used for particle release."
note data/obs "Validation data: AIMS/IMOS moorings, temperature loggers, any ADCP records near Moore-Elford. One folder per source, with a metadata file."
note data/reference "Papers and the published Moore Reef cluster connectivity code/data (Zenodo) and Beaman 2018 report. Not under git."
note config/L0_gbr1_baseline "Level 0: no model build. Use GBR1 output directly. Steps: (1) scripts/01_inspect_gbr1.py to learn the file structure; (2) scripts/02_gbr1_depth_zone_counts.py to count GBR1 cells in each depth zone around Moore-Elford; (3) particle tracking on GBR1 (tracking/L0_gbr1_baseline) once the file structure and tracker version are known."
note config/L1_idealised_test "Level 1: CROCO's bundled idealised test case. Purpose: compile, run, scale on 1/10/40 cores. No grid to build."
note config/L2_reef_slope_idealised "Level 2: synthetic reef-and-slope bathymetry at 50 m. Purpose: vertical layers, slope parameters (rx0/rx1), tidal forcing, stability, tracking pipeline."
note config/L3_250m_small_real "Level 3: ~250 m nest around Moore-Elford, real gbr30 + eReefs boundaries, a few model days."
note config/L4_50m_moore_elford "Level 4: the production 50 m nest. Only start once L3 is stable and benchmarked."
note runs "Symlink this to /scratch/\$PROJECT/\$USER/moore_elford_runs (large model output). Copy only what matters back to /g/data."
note tracking "Particle-tracking setup (OceanParcels or OpenDrift): release files, competency settings, connectivity-matrix scripts. One subfolder per level."
note tracking/L0_gbr1_baseline "Level 0 particle tracking on GBR1: release at ~2 m and ~40 m around Moore-Elford. Script to be written after 01_inspect_gbr1.py output is known."
note analysis/L0_resolution_check "Output of scripts/02_gbr1_depth_zone_counts.py (tables, PNG). Answers: how many GBR1 cells represent each depth zone at Moore-Elford?"
note jobs "PBS job templates. Use the -P project, -q queue, -l ncpus/mem/walltime and -l storage=gdata/<proj> flags that your Gadi project needs."

cat > .gitignore <<'EOF'
data/
runs/
figures/
logs/
*.nc
*.tif
*.o*
*.e*
__pycache__/
.ipynb_checkpoints/
EOF

cat > env/modules_gadi.sh <<'EOF'
# Fill this in after running scripts/00_record_environment.sh and checking
# the module output. Example shape only; module names/versions on Gadi differ.
# module purge
# module load intel-compiler/<version>
# module load openmpi/<version>
# module load netcdf/<version>   # with Fortran and parallel HDF5 if available
EOF

cat > env/environment.yml <<'EOF'
# Optional conda environment for analysis. On Gadi an existing shared python
# environment (see `module avail conda`) may already provide most of these.
name: reefconn
channels: [conda-forge]
dependencies:
  - python=3.11
  - numpy
  - scipy
  - pandas
  - xarray
  - netcdf4
  - dask
  - matplotlib
  - pyproj
  - cartopy
  - jupyterlab
  - pip
  # Particle tracker: install after scripts/01 shows the file structure and
  # after checking the current docs/version (OceanParcels or OpenDrift).
EOF

# ---------------------------------------------------------------- scripts
cat > scripts/00_record_environment.sh <<'EOF'
#!/usr/bin/env bash
# Run on a Gadi login node. Paste env/environment_report.txt back to your assistant.
OUT="$(dirname "$0")/../env/environment_report.txt"
{
  echo "== date =="; date
  echo "== host =="; hostname
  echo "== PROJECT/USER =="; echo "PROJECT=${PROJECT:-unset} USER=$USER"
  echo "== modules: compilers/mpi/netcdf/hdf5/python =="
  module avail intel-compiler 2>&1 | head -40
  module avail openmpi 2>&1 | head -40
  module avail netcdf 2>&1 | head -40
  module avail hdf5 2>&1 | head -40
  module avail python3 2>&1 | head -20
  module avail conda 2>&1 | head -20
  module avail nco 2>&1 | head -20
  module avail cdo 2>&1 | head -20
  module avail croco 2>&1 | head -20
  module avail roms 2>&1 | head -20
  echo "== allocation and quota =="
  (nci_account -P "${PROJECT:-}" 2>&1 || true)
  (lquota 2>&1 || true)
  echo "== /g/data access (fx3 eReefs, ERA5 rt52, BARRA2 ob53) =="
  ls -d /g/data/fx3 /g/data/rt52 /g/data/ob53 2>&1
  echo "== eReefs GBR1 listing (if fx3 is readable) =="
  (ls /g/data/fx3 2>&1 | head -20)
  (ls /g/data/fx3/gbr1_2.0 2>&1 | head -20)
  echo "== login-node internet check =="
  (curl -sI --max-time 15 https://thredds.nci.org.au/thredds/catalog/fx3/gbr1_2.0/catalog.html | head -1 || echo "thredds not reachable")
  (curl -sI --max-time 15 https://github.com | head -1 || echo "github not reachable")
} > "$OUT" 2>&1
echo "Wrote $OUT"
EOF
chmod +x scripts/00_record_environment.sh

cat > scripts/01_inspect_gbr1.py <<'PYEOF'
#!/usr/bin/env python3
"""Describe the structure of an eReefs GBR1 (or any NetCDF / OPeNDAP) dataset.

Usage:
    python scripts/01_inspect_gbr1.py <local-file-or-OPeNDAP-URL>

Prints dimensions, every variable (dims, shape, units, long_name) and the
time range. Paste the output back to your assistant: the particle-tracking
script depends on the exact variable and dimension names.
"""
import sys

import xarray as xr


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    ds = xr.open_dataset(sys.argv[1])

    print("== dimensions ==")
    for name, size in ds.sizes.items():
        print(f"  {name}: {size}")

    print("== variables ==")
    for name, var in ds.variables.items():
        units = var.attrs.get("units", "")
        long_name = var.attrs.get("long_name", "")
        print(f"  {name:24s} dims={var.dims} shape={tuple(var.shape)} "
              f"units={units!r} {long_name}")

    print("== time ==")
    for tname in ("time", "t"):
        if tname in ds.variables:
            t = ds[tname].values
            print(f"  {tname}: n={t.size} first={t[0]} last={t[-1]}")
            if t.size > 1:
                print(f"  step between first two: {t[1] - t[0]}")
            break
    else:
        print("  no 'time' variable found")

    print("== global attributes (first 20) ==")
    for i, (k, v) in enumerate(ds.attrs.items()):
        if i >= 20:
            break
        print(f"  {k}: {str(v)[:120]}")


if __name__ == "__main__":
    main()
PYEOF

cat > scripts/02_gbr1_depth_zone_counts.py <<'PYEOF'
#!/usr/bin/env python3
"""Count how many GBR1 grid cells represent each depth zone around Moore-Elford.

Usage:
    python scripts/02_gbr1_depth_zone_counts.py <local-file-or-OPeNDAP-URL> \
        [--bbox LON_MIN LON_MAX LAT_MIN LAT_MAX] [--zones 0-10,10-30,30-60,60-200] \
        [--depth-var botz] [--lon-var longitude] [--lat-var latitude] [--png out.png]

Defaults assume eReefs naming (botz, longitude, latitude as 2-D arrays). If a
name is wrong the script lists the variables that exist; rerun with the right
--*-var option. Depth is converted to positive-down metres.
The default bbox is a rough box around Moore/Elford/Briggs reefs; adjust it
once you have looked at the bathymetry.
"""
import argparse
import sys

import numpy as np
import xarray as xr

R_KM = 6371.0


def dist_km(lon1, lat1, lon2, lat2):
    x = np.radians(lon2 - lon1) * np.cos(np.radians(0.5 * (lat1 + lat2)))
    y = np.radians(lat2 - lat1)
    return R_KM * np.hypot(x, y)


def main():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("src")
    p.add_argument("--bbox", nargs=4, type=float,
                   metavar=("LON_MIN", "LON_MAX", "LAT_MIN", "LAT_MAX"),
                   default=[146.05, 146.40, -17.10, -16.75])
    p.add_argument("--zones", default="0-10,10-30,30-60,60-200")
    p.add_argument("--depth-var", default="botz")
    p.add_argument("--lon-var", default="longitude")
    p.add_argument("--lat-var", default="latitude")
    p.add_argument("--png", default=None, help="optional output image path")
    a = p.parse_args()

    ds = xr.open_dataset(a.src)
    for v in (a.depth_var, a.lon_var, a.lat_var):
        if v not in ds.variables:
            sys.exit(f"Variable {v!r} not found. Available: {sorted(ds.variables)}")

    depth = ds[a.depth_var]
    if "time" in depth.dims:
        depth = depth.isel(time=0)
    depth = np.asarray(depth.squeeze(drop=True).load().values, dtype=float)
    lon = np.asarray(ds[a.lon_var].load().values, dtype=float)
    lat = np.asarray(ds[a.lat_var].load().values, dtype=float)

    if lon.ndim == 1 and lat.ndim == 1:
        lon, lat = np.meshgrid(lon, lat)  # assumes depth dims are (lat, lon)
    if depth.ndim != 2 or depth.shape != lon.shape or lon.shape != lat.shape:
        sys.exit(f"Shapes do not line up: depth {depth.shape}, lon {lon.shape}, lat {lat.shape}")

    finite = np.isfinite(depth)
    if finite.any() and np.nanmedian(depth[finite]) < 0:
        depth = -depth  # eReefs botz is negative below sea level

    lon_min, lon_max, lat_min, lat_max = a.bbox
    inbox = (lon >= lon_min) & (lon <= lon_max) & (lat >= lat_min) & (lat <= lat_max)
    if not inbox.any():
        sys.exit("No grid cells fall inside the bbox. Check lon/lat conventions and --bbox.")

    # approximate cell size inside the box
    di = dist_km(lon[:, :-1], lat[:, :-1], lon[:, 1:], lat[:, 1:])
    dj = dist_km(lon[:-1, :], lat[:-1, :], lon[1:, :], lat[1:, :])
    dx = float(np.median(di[inbox[:, :-1]]))
    dy = float(np.median(dj[inbox[:-1, :]]))
    cell_area = dx * dy

    wet = finite & (depth > 0)
    print(f"bbox lon {lon_min}..{lon_max}, lat {lat_min}..{lat_max}")
    print(f"cells in bbox: {int(inbox.sum())}   wet: {int((inbox & wet).sum())}   "
          f"dry/land/NaN: {int((inbox & ~wet).sum())}")
    print(f"median cell size in bbox: {dx:.3f} km x {dy:.3f} km")
    print()
    print(f"{'zone (m)':>12} {'cells':>8} {'area km2':>10}")
    for z in a.zones.split(","):
        lo, hi = (float(s) for s in z.split("-"))
        m = inbox & wet & (depth > lo) & (depth <= hi)
        print(f"{z:>12} {int(m.sum()):>8d} {m.sum() * cell_area:>10.1f}")

    print()
    for width_m in (200, 300, 500):
        print(f"A {width_m} m-wide slope band is ~{width_m / 1000 / min(dx, dy):.2f} of one cell width.")
    print("If most zones have only a handful of cells, GBR1 cannot resolve the")
    print("shallow vs 30-60 m structure around these reefs.")

    if a.png:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        pad = 0.1
        view = ((lon >= lon_min - pad) & (lon <= lon_max + pad) &
                (lat >= lat_min - pad) & (lat <= lat_max + pad))
        rows = np.where(view.any(axis=1))[0]
        cols = np.where(view.any(axis=0))[0]
        r0, r1, c0, c1 = rows.min(), rows.max() + 1, cols.min(), cols.max() + 1
        fig, ax = plt.subplots(figsize=(7, 7))
        pm = ax.pcolormesh(lon[r0:r1, c0:c1], lat[r0:r1, c0:c1],
                           np.where(wet, depth, np.nan)[r0:r1, c0:c1],
                           shading="auto", vmin=0, vmax=100, cmap="viridis_r")
        ax.plot([lon_min, lon_max, lon_max, lon_min, lon_min],
                [lat_min, lat_min, lat_max, lat_max, lat_min], "r-", lw=1)
        fig.colorbar(pm, label="GBR1 depth (m, clipped at 100)")
        ax.set_title("GBR1 cells and depth around the bbox (grid cells visible)")
        ax.set_xlabel("lon")
        ax.set_ylabel("lat")
        fig.savefig(a.png, dpi=150, bbox_inches="tight")
        print(f"wrote {a.png}")


if __name__ == "__main__":
    main()
PYEOF
chmod +x scripts/01_inspect_gbr1.py scripts/02_gbr1_depth_zone_counts.py

# ---------------------------------------------------------------- docs
cat > docs/DECISIONS.md <<'EOF'
# Decisions log (fill in as they are made)

| # | Decision | Options | Chosen | Date | Why |
|---|----------|---------|--------|------|-----|
| 1 | Model | CROCO / UCLA-ROMS / Rutgers ROMS / ask CSIRO about RECOM | | | |
| 2 | Nesting | offline one-way / online AGRIF | | | |
| 3 | Spawning year(s) and dates | e.g. 2015-2017 to match published Moore Reef study | | | |
| 4 | Depth zones | shallow 0-30 m, mesophotic 30-60 m (to confirm) | | | |
| 5 | Domain bounds (L3/L4) | | | | |
| 6 | Vertical layers / stretching | | | | |
| 7 | Atmospheric forcing | ERA5 / BARRA2 | | | |
| 8 | Release depths and times | | | | |
| 9 | Larval competency/PLD settings | | | | |
| 10 | Particle tracker | OceanParcels / OpenDrift | | | |
EOF

[ -f docs/LOG.md ] || cat > docs/LOG.md <<'EOF'
# Lab log
Record every download (URL, version, date), every compile (modules, flags),
every run (config, git commit, job ID, core count, seconds per model day).
EOF

cat > docs/CHECKLIST.md <<'EOF'
# Materials checklist

## Access
- [ ] Gadi project with compute (SU) and /g/data + /scratch storage; note expiry date
- [ ] Apply for fx3 project membership (eReefs data on Gadi), if not already a member
- [ ] Confirm which atmospheric datasets your project can read on /g/data
- [ ] (Optional) Email team@ereefs.info about RECOM access / the Moore Reef RECOM output

## Data
- [ ] gbr30 bathymetry (Geoscience Australia / AusSeabed), plus its source-survey metadata table
- [ ] Check for newer bathymetry covering Moore-Elford (GA / AusSeabed)
- [ ] eReefs GBR1 hydrodynamics v2.0 (2014-12 to 2024-01), subset to region and spawning windows
- [ ] Atmospheric forcing (ERA5 and/or BARRA2) for the same periods (Level 1+)
- [ ] Habitat/depth-zone masks derived from gbr30
- [ ] Validation observations (moorings, loggers)
- [ ] Moore Reef cluster paper code and data (Zenodo) and Beaman 2018 report

## Software
- [ ] Python environment on Gadi (numpy, xarray, netCDF4, matplotlib; see env/environment.yml)
- [ ] Particle tracker (OceanParcels or OpenDrift): choose after Level 0 step 1
- [ ] git repository initialised (git init; first commit)
- [ ] CROCO source (pin a release or commit hash) and its pre-processing tools (Level 1+)
- [ ] Compilers, MPI, NetCDF-Fortran (+ HDF5) from Gadi modules; record versions in env/ (Level 1+)

## Test ladder
- [ ] L0 step 0: scripts/00_record_environment.sh run, report shared
- [ ] L0 step 1: scripts/01_inspect_gbr1.py run on one GBR1 file, output shared
- [ ] L0 step 2: scripts/02_gbr1_depth_zone_counts.py run, table + PNG shared
- [ ] L0 step 3: particle tracking on GBR1 (releases at ~2 m and ~40 m), baseline connectivity
- [ ] L1: bundled idealised case compiles and runs; benchmark on 1/10/40 cores
- [ ] L2: idealised reef-slope case runs stably at 50 m
- [ ] L3: 250 m real nest runs for a few model days; compare against eReefs
- [ ] L4: 50 m production nest
EOF

cat > README.md <<'EOF'
# Moore-Elford reef cluster: nested CROCO/ROMS downscaling and shallow-mesophotic larval connectivity

Goal: depth-resolved (shallow vs ~30-60 m) larval connectivity for the Moore-Elford reef cluster, GBR,
using a nested ~250 m -> ~50 m model forced by eReefs GBR1.

Start with docs/CHECKLIST.md and docs/DECISIONS.md.

Level 0 (no model build), in order, on a Gadi login node:
  1. bash scripts/00_record_environment.sh            -> share env/environment_report.txt
  2. python scripts/01_inspect_gbr1.py <GBR1 file or OPeNDAP URL>   -> share the printed output
  3. python scripts/02_gbr1_depth_zone_counts.py <same file> --png analysis/L0_resolution_check/zones.png
EOF

[ -d .git ] || git init -q 2>/dev/null || true

echo "Project created at: $BASE"
find . -maxdepth 3 -type d -not -path './.git*' | sort
