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
