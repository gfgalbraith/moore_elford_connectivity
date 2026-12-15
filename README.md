# Moore-Elford reef cluster: nested CROCO/ROMS downscaling and shallow-mesophotic larval connectivity

Goal: depth-resolved (shallow vs ~30-60 m) larval connectivity for the Moore-Elford reef cluster, GBR,
using a nested ~250 m -> ~50 m model forced by eReefs GBR1.

Start with docs/CHECKLIST.md and docs/DECISIONS.md.

Level 0 (no model build), in order, on a Gadi login node:
  1. bash scripts/00_record_environment.sh            -> share env/environment_report.txt
  2. python scripts/01_inspect_gbr1.py <GBR1 file or OPeNDAP URL>   -> share the printed output
  3. python scripts/02_gbr1_depth_zone_counts.py <same file> --png analysis/L0_resolution_check/zones.png
