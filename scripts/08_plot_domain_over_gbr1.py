#!/usr/bin/env python3
"""Plot GBR1 cells with the current L3 grid outline and a proposed east edge.

Usage:
    python scripts/08_plot_domain_over_gbr1.py <gbr1_file.nc> <croco_grd.nc> \
        <out.png> [--east-edge 146.36]

GBR1 depth is drawn as cells (botz, longitude, latitude) and the 200 m contour
is overlaid. The L3 grid outline is in red, and the proposed east edge is a
dashed line across the grid's latitude range.
"""
import argparse
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import netCDF4 as nc  # noqa: E402
import numpy as np  # noqa: E402


def main():
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("gbr1")
    p.add_argument("grd")
    p.add_argument("out")
    p.add_argument("--east-edge", type=float, default=146.36)
    a = p.parse_args()

    g = nc.Dataset(a.gbr1)
    lon = np.asarray(g["longitude"][:], dtype=float)
    lat = np.asarray(g["latitude"][:], dtype=float)
    depth = np.asarray(g["botz"][:], dtype=float)
    if depth.ndim == 3:
        depth = depth[0]
    if np.nanmedian(depth) < 0:
        depth = -depth
    if lon.ndim == 1:
        lon, lat = np.meshgrid(lon, lat)
    if depth.shape != lon.shape:
        sys.exit(f"Shape mismatch: depth {depth.shape}, lon {lon.shape}")

    d = nc.Dataset(a.grd)
    glon = np.asarray(d["lon_rho"][:], dtype=float)
    glat = np.asarray(d["lat_rho"][:], dtype=float)
    pad = 0.1
    view = ((lon >= glon.min() - pad) & (lon <= glon.max() + pad + 0.1) &
            (lat >= glat.min() - pad) & (lat <= glat.max() + pad))
    rows = np.where(view.any(axis=1))[0]
    cols = np.where(view.any(axis=0))[0]
    r0, r1, c0, c1 = rows.min(), rows.max() + 1, cols.min(), cols.max() + 1
    sl = (slice(r0, r1), slice(c0, c1))

    fig, ax = plt.subplots(figsize=(8, 8))
    pm = ax.pcolormesh(lon[sl], lat[sl], depth[sl], shading="auto",
                       vmin=0, vmax=300, cmap="viridis_r")
    ax.contour(lon[sl], lat[sl], depth[sl], levels=[200], colors="k", linewidths=1)
    fig.colorbar(pm, label="GBR1 depth (m, clipped at 300)")

    # L3 grid outline (rho-point boundary)
    bx = np.concatenate([glon[0, :], glon[:, -1], glon[-1, ::-1], glon[::-1, 0]])
    by = np.concatenate([glat[0, :], glat[:, -1], glat[-1, ::-1], glat[::-1, 0]])
    ax.plot(bx, by, "r-", lw=1.5, label="current L3 grid")

    ax.axvline(a.east_edge, color="m", ls="--", lw=1.5,
               label=f"proposed east edge {a.east_edge:.2f}")
    ax.set_xlim(glon.min() - pad, a.east_edge + 0.1)
    ax.set_ylim(glat.min() - pad, glat.max() + pad)
    ax.set_xlabel("lon")
    ax.set_ylabel("lat")
    ax.set_title("GBR1 cells, 200 m contour (black), current L3 grid (red)")
    ax.legend(loc="lower right")
    fig.savefig(a.out, dpi=150, bbox_inches="tight")
    print(f"wrote {a.out}")


if __name__ == "__main__":
    main()
