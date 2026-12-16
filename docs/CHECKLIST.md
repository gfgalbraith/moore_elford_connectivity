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
- [ ] L3: regrid one GBR1 day with `scripts/03_regrid_gbr1.py`, check NaN fractions, then build the initial and boundary files from the regridded set (DECISIONS row 17)
- [ ] L3: 250 m real nest runs for a few model days; compare against eReefs
- [ ] L4: 50 m production nest
