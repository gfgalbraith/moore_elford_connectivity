# Decisions log (fill in as they are made)

| # | Decision | Options | Chosen | Date | Why |
|---|----------|---------|--------|------|-----|
| 1 | Model | CROCO / UCLA-ROMS / Rutgers ROMS / ask CSIRO about RECOM | | | |
| 2 | Nesting | offline one-way / online AGRIF | | | |
| 3 | Spawning year(s) and dates | e.g. 2015-2017 to match published Moore Reef study | | | |
| 4 | Depth zones | shallow 0-30 m, mesophotic 30-60 m (to confirm) | Provisional: shallow 0-30 m, mesophotic 30-60 m | 2026-12-15 | Matches the zone split in the scripts' default `--zones` and the mesophotic range in the Moore Reef study. Still to confirm with the paper's definition. |
| 5 | Domain bounds (L3/L4) | Wide box lon 146.05–146.50, lat −17.10 to −16.75 (~43 × 39 km) / reef-scale box close to the paper's (~14 × 20 km, lon 146.16–146.31, lat −16.95 to −16.77, read from figure) | Provisional: start reef-scale for L3; keep the wide box for GBR1 analysis and boundary checks | 2026-12-15 | The paper's domain stops near the 80 m contour, so the steep drop-off is kept away from the open boundary and is easier to model. The wide box covers the full 60–100 m slope, which we need for the GBR1 analysis. The boundary distance to the reefs must be tested at L3. |
| 11 | GBR1 adequacy (level 0) | Use GBR1 directly / downscale | Downscale for reef-scale work; GBR1 for broad shelf and boundary forcing | 2026-12-15 | Narrow box: 0–10 m has 32 cells, and a 200–500 m slope band is 0.2–0.5 of one 1 km cell. Wide box (lon 146.05–146.50): 60–200 m has 299 cells, 30–60 m has 1265. The broad shelf and drop-off are represented, but reef tops are still unresolved (32 cells). |
| 12 | Source reefs | Moore + Elford only / cluster incl. Briggs and Sudbury | Sudbury included as a source reef; Briggs inside the wide box | 2026-12-15 | Larvae from Sudbury can settle on Moore/Elford, so it must lie inside the domain. Wide box south edge set to −17.15 (provisional, from −17.10; −17.25 looked too large); verify Sudbury's southern extent in QGIS. |
| 6 | Vertical layers / stretching | | | | |
| 7 | Atmospheric forcing | ERA5 / BARRA2 | | | |
| 8 | Release depths and times | | | | |
| 9 | Larval competency/PLD settings | | | | |
| 10 | Particle tracker | OceanParcels / OpenDrift | | | |
