#!/usr/bin/env python3
"""Build the 50 m L4 bathymetry from the gbr30 subset.

Usage:
    python scripts/17_make_l4_bathy.py <gbr30_subset_asc.nc> <output.nc>

The gbr30 cells (about 30 m, lat/lon, values negative below sea level) are
averaged into a regular 50 m grid over the L4 box. Land and cells shallower
than MIN_DEPTH_M are set to MIN_DEPTH_M, so reef tops stay wet. Output is a
variable 'h' (depth, positive down, m) on (lat, lon) cell centres.
"""
import sys

import numpy as np
import xarray as xr

LON_BOUNDS = (146.15, 146.33)
LAT_BOUNDS = (-16.942, -16.77)
DX_M = 50.0
MIN_DEPTH_M = 1.0
NODATA = -9000.0
M_PER_DEG_LAT = 111200.0
M_PER_DEG_LON_EQ = 111320.0


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(1)
    src, out = sys.argv[1:]

    lon0, lon1 = LON_BOUNDS
    lat0, lat1 = LAT_BOUNDS
    n_lat = int(round((lat1 - lat0) * M_PER_DEG_LAT / DX_M))
    dlat = (lat1 - lat0) / n_lat
    mean_lat = (lat0 + lat1) / 2
    n_lon = int(round((lon1 - lon0) * M_PER_DEG_LON_EQ * np.cos(np.radians(mean_lat)) / DX_M))
    dlon = (lon1 - lon0) / n_lon

    ds = xr.open_dataset(src)
    z = ds["Band1"].sel(lon=slice(lon0, lon1), lat=slice(lat0, lat1))
    lon = z["lon"].values
    lat = z["lat"].values
    val = z.values.astype(float)
    val[val <= NODATA] = np.nan
    depth = -val
    n_land = int(np.sum(depth < 0))
    depth = np.maximum(depth, MIN_DEPTH_M)

    LON, LAT = np.meshgrid(lon, lat)
    i = np.floor((LON - lon0) / dlon).astype(int)
    j = np.floor((LAT - lat0) / dlat).astype(int)
    ok = np.isfinite(depth) & (i >= 0) & (i < n_lon) & (j >= 0) & (j < n_lat)
    idx = j[ok] * n_lon + i[ok]
    size = n_lat * n_lon
    total = np.bincount(idx, weights=depth[ok], minlength=size)
    count = np.bincount(idx, minlength=size)
    h = np.full(size, np.nan)
    h[count > 0] = total[count > 0] / count[count > 0]
    h = h.reshape(n_lat, n_lon)

    lon_c = lon0 + dlon * (np.arange(n_lon) + 0.5)
    lat_c = lat0 + dlat * (np.arange(n_lat) + 0.5)
    out_ds = xr.Dataset(
        {"h": (("lat", "lon"), h, {"units": "m", "long_name": "depth, positive down"})},
        coords={"lon": lon_c, "lat": lat_c},
    )
    out_ds.to_netcdf(out)

    valid = h[np.isfinite(h)]
    print(f"grid {n_lat} x {n_lon} ({dlat * M_PER_DEG_LAT:.1f} m x {dlon * M_PER_DEG_LON_EQ * np.cos(np.radians(mean_lat)):.1f} m)")
    print(f"empty 50 m cells (no gbr30 data): {int(np.sum(count == 0))}")
    print(f"land or shallow source cells set to {MIN_DEPTH_M} m: {n_land}")
    print(f"min depth (m) {valid.min():.2f}, max depth (m) {valid.max():.2f}")
    print(f"fraction deeper than 50 m {np.mean(valid > 50):.4f}")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
