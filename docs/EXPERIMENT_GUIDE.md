# Experiment guide: what each part of the model does

This page explains the whole experiment in plain language, for anyone new to ocean modelling. The decisions behind each part are in [DECISIONS.md](./DECISIONS.md), and the day-to-day record is in [LOG.md](./LOG.md).

## The big question

Do baby corals (larvae) released on shallow reef tops (0–30 m) and on deeper reef slopes (30–60 m, "mesophotic") reach each other? We want to know this for the Moore and Elford reefs, and for the reefs nearby that feed them (Briggs and Sudbury).

To answer it we run a computer model of the water movement, then release virtual larvae into it and track where they go. The key output is which reefs and depths the larvae end up on.

## Why we need a fine model

The ocean model we already have for the whole reef, GBR1, has a grid cell about 1 km across. That's too coarse to see reef tops and the steep drop-off next to them. Level 0 showed this: GBR1 has only 32 cells at 0–10 m across the Moore and Elford box.

So we **downscale**: we run a finer model over the small area around the reefs, and feed it information from GBR1 at its edges. The fine model then resolves the reefs.

## The nesting chain

We don't go from GBR1 straight to 50 m. We step down in two nests, each one feeding the next:

```
GBR1 (about 1 km, already run by CSIRO)
  └─ Level 3 nest (about 250 m, reef-scale box around Moore, Elford, Briggs and Sudbury)
       └─ Level 4 nest (about 50 m, production run over the reef tops and drop-offs)
```

- **Parent** means the model that supplies the edge values. GBR1 is the parent of the level 3 nest. The level 3 nest is the parent of the level 4 nest.
- **One-way** means information flows only downward. Each child reads its edge values from its parent. The parent never changes because of the child.
- **Why two steps?** Going from 1 km straight to 50 m is a 20-fold jump in resolution, which is too large for one nest to handle well. The 250 m step is an intermediate size.
- **Unconfirmed:** the records say the level 4 nest is "from parent" but don't say whether that parent is the level 3 nest or GBR1. The chain above assumes the level 3 nest. Confirm this before building level 4.

## Which years we model

Coral larvae are released during the spawning season, which on the central Great Barrier Reef is roughly October to December. The model must cover that season, plus the weeks it takes larvae to drift, and start early enough for the currents to settle.

- **Baseline run: 2020-09-15 to 2021-01-15.** This is a normal year, with minor bleaching and no prolonged heat stress. It is the run we check the model against.
- **Comparison run: 2021-09-15 to 2022-01-31.** Water was unusually warm during the 2021 spawning, so this shows how the connectivity result changes under heat stress.

We don't use a year where bleaching or a cyclone hit after the spawning window, since that wouldn't test the spawning signal. The full reasoning, and the checks still to do, are in [DECISIONS.md](./DECISIONS.md) (row 3).

## Assumptions we make

Some biology is unknown for the deeper reefs, so we state these assumptions up front. The model can't test them, so any result that depends on them is untested.

- **Same spawning time at all depths.** We assume the 30–60 m corals spawn on the same nights as the shallow corals. Their spawning timing is not known.
- **Same gamete output.** Each colony produces the same number of larvae, at any depth.
- **No bleaching effect.** We assume bleaching in 2020–2022 did not change spawning or output at any depth. We don't know whether deep corals bleached.
- **Equal releases.** Each depth zone releases the same number of larvae per source reef. The results therefore show where larvae go, not how many settle. Comparisons are between pathways (for example, deep to deep versus deep to shallow).

Row 16 in [DECISIONS.md](./DECISIONS.md) holds these assumptions, and row 8 holds the release design.

## How the level 3 run is set up

These are the main `croco.in` settings for the 250 m run, with the starting values from the template. They're provisional until a short test run checks the time step. The model counts output frequencies in time steps, so changing the time step means recalculating them.

| Setting | Template value | Level 3 value | What it means |
|---|---|---|---|
| Period | 2000-01-01 to 2000-02-01 | 2020-09-14 14:00 to 2021-01-15 13:00 UTC (122 days 23 hours, 123 model days) | Covers the baseline run through 15 Jan 2021. |
| Time step (`dt`) | 3600 s | 30 s | How often the model updates the water. A 250 m grid needs a shorter step than 1 km. |
| Number of steps (`NTIMES`) | 720 | 354120 | 122 days 23 hours at 2880 steps per day. |
| Barotropic substeps (`NDTFAST`) | 60 | 60 | Fast sub-steps for the surface waves, so they stay stable. |
| Restart files (`NRST`) | 720 steps | 2880 steps (1 day) | Saves the model state each day, so a crashed run can resume. |
| History output (`NWRT`) | 72 steps | 720 steps (6 h) | Saves the full fields every 6 hours. This is the planned source for the level 4 nest's edges (not yet confirmed). |
| Averages (`NAVG`) | 72 steps | 2880 steps (1 day) | Saves daily averages. |

The history output is the largest cost. Six-hourly fields for 123 days need to be checked against the xe19 storage quota before the full run.

## The parts of the experiment

| Part | What it is | What it does for us | Where it lives |
|---|---|---|---|
| **The model engine (CROCO)** | Open-source software that simulates currents, temperature, salinity and sea level on a grid. It is the program we will run. | Does the water-movement simulation for our nest. | Gadi, once installed (level 1). |
| **The nest** | The small, fine-grid area we simulate. Our reef-scale box is lon 146.05–146.50, lat −17.15 to −16.75. | Where the detail is. Cells are about 250 m (first run) and about 50 m (final run). | Defined by the box and the grid we build (levels 2 to 4). |
| **The boundary model (GBR1)** | A regional ocean model someone else already ran for the whole reef, at about 1 km. | Gives the nest its edge conditions (sea level, currents, temperature, salinity) over time. | `/g/data/fx3/gbr1_2.0` on Gadi, linked into our project. |
| **Bathymetry (seabed depth)** | A map of how deep the water is at each point. | The nest's grid needs a depth for every cell. It sets where reef tops and drop-offs are. | gbr30 GeoTIFF (30 m, Geoscience Australia), copied to our project. The 3DGBR reef shapes are used to check reef tops. |
| **Atmospheric forcing** | Weather data: wind, air temperature, humidity, pressure, sunlight, and rain. | Drives the water at the surface. | BARRA-C2 (4.4 km, hourly, 2010–2024) with BARRA-R2 (about 12 km) as a backup, both in `et4/data/forcing`. |
| **Tides** | The regular rise and fall of the sea, from the moon and sun. | Drives the water at the open edges. Tides are already in GBR1's sea level, so we must not add them twice. | `et4/data/forcing/jhtide2` (tidal constituents). Use only to check or to fill gaps. |
| **Virtual larvae (particle tracker)** | Tiny virtual particles released at reefs and carried by the modelled currents. | Shows where larvae end up, and whether they settle on reefs at each depth. | Not yet chosen (DECISIONS row 10). |
| **Gadi and PBS** | Gadi is NCI's supercomputer. PBS is the system that queues our jobs. | Runs the model on many cores at once, which a laptop can't do. | Project `xe19` (our work) and `et4` (shared data). |

## Things we have checked, and corrections

These came out of reviewing our conversation and the files. They correct things we assumed earlier.

1. **CROCO isn't formally recorded as chosen yet.** We discussed it as the plan, but the "Chosen" column in [DECISIONS.md](./DECISIONS.md) (row 1) was blank. It is now recorded as the plan; please confirm it.
2. **How the nest is linked to GBR1 isn't chosen yet.** The likely approach is *offline one-way nesting*: GBR1 writes its output to files, and our model reads its edge values. It doesn't feed back into GBR1. The other option, *online* nesting, is more complicated. Row 2 is provisional.
3. **GBR1 isn't a measurement.** It's another model's output. It's the best regional source we have, but it has its own errors, so we should compare it with real observations where we can.
4. **Tides must not be counted twice.** My earlier suggestion to add the `jhtide2` tides on top of GBR1 could double-count them, since GBR1's sea level already includes tides. The `jhtide2` files are for checks or gaps only. Row 14 is updated to say this.
5. **"BARRA2" is ambiguous.** The shared folders are BARRA-R2 (about 12 km) and BARRA-C2 (4.4 km). The "ob53" in the folder names is just a label. We use BARRA-C2 first.
6. **The depth zones are provisional.** The 0–30 m and 30–60 m split is our working choice, and should be checked against the study we're comparing with (row 4).
7. **The paper link is a 2024 Scientific Reports article** (`s41598-024-64388-8`). I earlier called it "Ani et al. 2021". We still need to check the author and year before citing it.

## The conceptual steps

1. **Set the domain.** Choose the nest box and check its open edges sit in deep water (deeper than about 80 m), away from the reefs.
2. **Build the bathymetry.** Crop the gbr30 tile to the box, check for gaps, and check the reef tops against the 3DGBR shapes.
3. **Build the grid.** Turn the depth map into a model grid of about 250 m cells, with layers that follow the seabed.
4. **Prepare the boundary.** Take GBR1 output along the nest's open edges, so the nest gets its edge values from GBR1 (one-way nesting). GBR1 sits on a curved grid, and the CROCO tools can't read its time and depth layers directly. So we first copy one GBR1 file onto a regular grid around the nest (`scripts/03_regrid_gbr1.py`). It keeps every time step and depth level, and we check the result before using it (DECISIONS row 17).
5. **Prepare the forcing.** Cut the BARRA-C2 weather data to the box and time period, and check the variables we need.
6. **Run and check the model.** Start with the test case (level 1), then the synthetic reef (level 2), then the real 250 m nest (level 3). Check the water levels against the GBR1 sea-level point and the GBR4 time series, and check for unstable steep slopes.
7. **Release larvae.** Choose the release times, depths and reefs. Run the particle tracker and record where each larva ends up.
8. **Analyse connectivity.** Count how many larvae from each source reef settle on Moore and Elford, by depth zone (0–30 m and 30–60 m). Compare the results across the time periods we run.
9. **Refine.** Run the 50 m production nest (level 4) with the settings that worked, and repeat the analysis.

## Where to look next

- Decisions and their status: [DECISIONS.md](./DECISIONS.md)
- What we did and when, plus the current handover: [LOG.md](./LOG.md)
- The checklist of tasks: [CHECKLIST.md](./CHECKLIST.md)
