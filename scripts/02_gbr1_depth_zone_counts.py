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
