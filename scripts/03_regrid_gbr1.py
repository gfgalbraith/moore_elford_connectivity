#!/usr/bin/env python3
"""Regrid one daily eReefs GBR1 file from its curvilinear (j, i) grid onto a
regular longitude/latitude grid, keeping time and depth (zc) dimensions.

Usage:
    python scripts/03_regrid_gbr1.py <source-gbr1-file.nc> <output-file.nc>

Only the box around the L3 domain is kept. Grid spacing is the median source
spacing, so the regular grid is about as fine as the original. Linear
triangulation weights are computed once per day and applied to every time and
depth slice (the same result as scipy griddata linear, without rebuilding the
triangulation for each slice). Only the variables in KEEP_VARS are written, as
float32. Output variables keep their names, so the croco_pytools ereefs_gbr1
reader can read the file.
"""
import sys

import numpy as np
import xarray as xr
from scipy.spatial import Delaunay

LON_BOUNDS = (145.9, 146.8)
LAT_BOUNDS = (-17.3, -16.6)
KEEP_VARS = ("eta", "u", "v", "temp", "salt", "botz")
OUT_DTYPE = np.float32


def linear_weights(points, xi):
    """Return the triangle vertices and barycentric weights for each query point.

    Points outside the source hull have inside == False and become NaN.
    """
    tri = Delaunay(points)
    simplex = tri.find_simplex(xi)
    inside = simplex >= 0
    T = tri.transform[simplex[inside]]
    b = np.einsum("nij,nj->ni", T[:, :2, :], xi[inside] - T[:, 2, :])
    bary = np.column_stack([b, 1.0 - b.sum(axis=1)])
    verts = tri.simplices[simplex[inside]]
    return inside, verts, bary


def apply_weights(slabs, inside, verts, bary, shape):
    out = np.full((slabs.shape[0], inside.size), np.nan)
    out[:, inside] = np.einsum("pk,spk->sp", bary, slabs[:, verts])
    return out.reshape((slabs.shape[0],) + shape)


def regrid_gbr1(src, dst):
    ds = xr.open_dataset(src)

    lon = ds["longitude"].values
    lat = ds["latitude"].values
    in_box = (
        (lon >= LON_BOUNDS[0]) & (lon <= LON_BOUNDS[1])
        & (lat >= LAT_BOUNDS[0]) & (lat <= LAT_BOUNDS[1])
    )
    rows = np.where(in_box.any(axis=1))[0]
    cols = np.where(in_box.any(axis=0))[0]
    ds = ds.isel(j=slice(rows[0], rows[-1] + 1), i=slice(cols[0], cols[-1] + 1))

    lon = ds["longitude"].values
    lat = ds["latitude"].values
    dlon = np.nanmedian(np.abs(np.diff(lon, axis=1)))
    dlat = np.nanmedian(np.abs(np.diff(lat, axis=0)))
    lon_reg = np.arange(LON_BOUNDS[0], LON_BOUNDS[1] + dlon / 2, dlon)
    lat_reg = np.arange(LAT_BOUNDS[0], LAT_BOUNDS[1] + dlat / 2, dlat)
    lon_grid, lat_grid = np.meshgrid(lon_reg, lat_reg)
    points = np.column_stack([lon.ravel(), lat.ravel()])
    xi = np.column_stack([lon_grid.ravel(), lat_grid.ravel()])
    inside, verts, bary = linear_weights(points, xi)
    print(f"Source subset: j={ds.sizes['j']} i={ds.sizes['i']}")
    print(f"Target grid: nlon={lon_reg.size} nlat={lat_reg.size} "
          f"dlon={dlon:.5f} dlat={dlat:.5f}")

    out_vars = {}
    for name, var in ds.data_vars.items():
        if name not in KEEP_VARS or not {"j", "i"} <= set(var.dims):
            continue
        other = [d for d in var.dims if d not in ("j", "i")]
        arr = var.transpose(*other, "j", "i").values
        flat = arr.reshape((-1, arr.shape[-2] * arr.shape[-1]))
        regridded = apply_weights(flat, inside, verts, bary, lon_grid.shape)
        regridded = regridded.reshape(arr.shape[:-2] + lon_grid.shape).astype(OUT_DTYPE)
        attrs = {k: v for k, v in var.attrs.items() if k != "coordinates"}
        out_vars[name] = xr.DataArray(
            regridded, dims=other + ["latitude", "longitude"], attrs=attrs
        )
        nan_frac = np.isnan(regridded).mean()
        print(f"  {name:16s} dims={other + ['latitude', 'longitude']} "
              f"NaN fraction={nan_frac:.3f}")

    keep = [
        c for c in ds.coords
        if c not in ("longitude", "latitude") and set(ds[c].dims).isdisjoint({"i", "j"})
    ]
    coords = {c: ds[c] for c in keep}
    coords["latitude"] = ("latitude", lat_reg, {"units": "degrees_north"})
    coords["longitude"] = ("longitude", lon_reg, {"units": "degrees_east"})
    out = xr.Dataset(out_vars, coords=coords, attrs=ds.attrs)
    # The reader renames the zc coordinate to depth, so zc must also be the dimension name.
    zc = out["zc"]
    out = out.drop_vars("zc").rename_dims({"k": "zc"})
    out = out.assign_coords(zc=("zc", zc.values, zc.attrs))
    for c in keep:
        out[c].encoding = dict(ds[c].encoding)
    out.to_netcdf(dst)
    print(f"Wrote {dst}")


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    regrid_gbr1(sys.argv[1], sys.argv[2])


if __name__ == "__main__":
    main()
