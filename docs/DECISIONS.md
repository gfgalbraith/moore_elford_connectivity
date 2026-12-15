# Decisions log (fill in as they are made)

| # | Decision | Options | Chosen | Date | Why |
|---|----------|---------|--------|------|-----|
| 1 | Model | CROCO / UCLA-ROMS / Rutgers ROMS / ask CSIRO about RECOM | | | |
| 2 | Nesting | offline one-way / online AGRIF | | | |
| 3 | Spawning year(s) and dates | e.g. 2015-2017 to match published Moore Reef study | | | |
| 4 | Depth zones | shallow 0-30 m, mesophotic 30-60 m (to confirm) | Provisional: shallow 0-30 m, mesophotic 30-60 m | 2026-12-15 | Matches the zone split in the scripts' default `--zones` and the mesophotic range in the Moore Reef study. Still to confirm with the paper's definition. |
| 5 | Domain bounds (L3/L4) | Wide box lon 146.05–146.50, lat −17.10 to −16.75 (~43 × 39 km) / reef-scale box close to the paper's (~14 × 20 km, lon 146.16–146.31, lat −16.95 to −16.77, read from figure) | Chosen (user, 2026-12-15): wide box lon 146.05–146.50, lat −17.15 to −16.75 for the L3 nest, including Briggs and Sudbury. Still provisional until the open boundary is checked in water deeper than ~80 m. | 2026-12-15 | The paper's domain stops near the 80 m contour, so the steep drop-off is kept away from the open boundary and is easier to model. The wide box covers the full 60–100 m slope, which we need for the GBR1 analysis. The boundary distance to the reefs must be tested at L3. |
| 11 | GBR1 adequacy (level 0) | Use GBR1 directly / downscale | Downscale for reef-scale work; GBR1 for broad shelf and boundary forcing | 2026-12-15 | Narrow box: 0–10 m has 32 cells, and a 200–500 m slope band is 0.2–0.5 of one 1 km cell. Wide box (lon 146.05–146.50): 60–200 m has 299 cells, 30–60 m has 1265. The broad shelf and drop-off are represented, but reef tops are still unresolved (32 cells). |
| 12 | Source reefs | Moore + Elford only / cluster incl. Briggs and Sudbury | Chosen (user, 2026-12-15): Briggs and Sudbury both included as source reefs. Briggs is inside the wide box; Sudbury's southern extent still to be verified in QGIS. | 2026-12-15 | Larvae from Sudbury can settle on Moore/Elford, so it must lie inside the domain. Wide box south edge set to −17.15 (provisional, from −17.10; −17.25 looked too large); verify Sudbury's southern extent in QGIS. |
| 13 | Bathymetry source for nests | GBR1 (~1 km) / gbr30 / 3DGBR reef shapes | Provisional: gbr30 for depth in L3/L4; GBR1 only for boundary forcing | 2026-12-15 | GBR1 is ~1 km per cell, too coarse to build 250 m or 50 m nests. gbr30 is finer, and the 3DGBR reef shapes can check reef tops. Resolution and format of gbr30 still to be checked. |
| 6 | Vertical layers / stretching | | | | |
| 7 | Atmospheric forcing | ERA5 / BARRA2 / BARRA-C2 | Provisional: BARRA-C2 (hourly, about 1.5 km, `/g/data/et4/data/forcing/BARRAC2_ob53/`); BARRA-R2 (`BARRAv2_ob53/`) as fallback | 2026-12-15 | Finest reanalysis already on the shared et4 store, covering 2010 to 2024 with no request needed. BARRA-R2 covers the full period to 2026 as a backup. Check the variables (wind, air temperature, humidity, pressure, radiation, rain) before use. |
| 14 | Ocean boundary and tides | BRAN2020 / GBR1 / GBR4 output | Provisional: GBR1 (2014–2024) for the ocean boundary; `et4/data/forcing/jhtide2/` for tides | 2026-12-15 | BRAN2020 folder is empty. GBR1 is already on hand and covers the period. The tidal `.con` files give the tidal forcing at the open boundary. |
| 8 | Release depths and times | | | | |
| 9 | Larval competency/PLD settings | | | | |
| 10 | Particle tracker | OceanParcels / OpenDrift | | | |
