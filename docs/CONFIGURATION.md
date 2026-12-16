# Model configuration (living table)

This is the current set of model choices for the Moore and Elford nested experiment. It changes as decisions are made. Each change gets a dated line in [LOG.md](./LOG.md), and the matching decision row is updated in [DECISIONS.md](./DECISIONS.md).

Status values: **decided**, **provisional** (chosen but not yet tested), **TBD** (not yet chosen).

Layout is based on the numerical configuration table in Takeyasu et al. (2023), which lists each nest level side by side. Their values are their own choices and are not copied here.

| Setting | GBR1 (parent, saved output) | Level 3 nest | Level 4 nest | Status |
|---|---|---|---|---|
| Model | ereefs GBR1 2.0 (saved output, not run by us) | CROCO | CROCO | CROCO decided (DECISIONS row 1) |
| Computational period | 2014-12-01 to 2024-01-17 | TBD | TBD | TBD (set after level 2) |
| Grid (x × y × z) | TBD (read from file) | TBD | TBD | TBD (set in level 2) |
| Horizontal grid size | ~1 km | ~250 m | ~50 m | Planned |
| Baroclinic time step | n/a | TBD | TBD | TBD (set from stability tests) |
| Lateral boundary conditions | n/a | GBR1, daily files, regridded to a regular grid (DECISIONS rows 14, 17) | Level 3 output, 2-hourly (TBD) | Provisional (DECISIONS rows 14, 17) |
| Surface wind | n/a | BARRA-C2 hourly (~1.5 km), BARRA-R2 fallback | same | Provisional (DECISIONS row 7) |
| Tides | included in GBR1 sea level | from parent | from parent | `jhtide2` for checks only (DECISIONS row 14) |
| Bathymetry | n/a | gbr30 (30 m) | gbr30 (30 m) | Decided (DECISIONS rows 11, 13) |
| Sea surface fluxes, SST, SSS | TBD | TBD | TBD | TBD |
| Biological time scale (larval duration, release timing) | n/a | TBD | TBD | TBD (set after species choice) |

## Change history

- 2026-12-15: Table created. CROCO, nesting and tide handling recorded as provisional.
