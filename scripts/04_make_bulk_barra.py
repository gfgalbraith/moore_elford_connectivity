#!/usr/bin/env python3
"""Build the CROCO bulk surface forcing file (croco_blk.nc) for the L3 domain
from hourly BARRA-C2 fields, read in place from the NCI ob53 project (no copy).

Usage (on Gadi, from the project root):
    python scripts/04_make_bulk_barra.py <output-croco_blk.nc> [grid-croco_grd.nc]

The grid defaults to the L3 grid. Pass the L4 zoom grid to build L4 forcing.

Variables written (names and units follow CROCO's get_bulk.F / init_scalars.F):
    tair      air temperature at 1.5 m (degC, from tas)
    rhum      relative humidity (fraction, from hurs; CROCO treats values below 2 as fractions)
    uwnd      10 m eastward wind (m s-1, uas)
    vwnd      10 m northward wind (m s-1, vas)
    patm      sea-level pressure (Pa, psl)
    radlw_in  downward longwave radiation (W m-2, rlds)
    radsw     downward shortwave radiation (W m-2, rsds)
    prate     precipitation rate (kg m-2 s-1, pr)

Fields are interpolated linearly from the BARRA-C2 source grid onto the L3 rho
grid. Land or missing source points are filled from the nearest valid source
point. Source times are used as stored (hourly, at :30). Times are written as
days since 2000-01-01, the origin CROCO uses when USE_CALENDAR is off. This
must match the time origin of the boundary file.
"""
import sys

import netCDF4 as nc
import numpy as np
import xarray as xr
from scipy.spatial import Delaunay, cKDTree

RAW_DIR = "/g/data/ob53/BARRA2/output/reanalysis/AUST-04/BOM/ERA5/historical/hres/BARRA-C2/v1/1hr"
FILE_TAG = "AUST-04_ERA5_historical_hres_BOM_BARRA-C2_v1_1hr"
GRID_FILE = "/g/data/xe19/moore_elford/forcing/L3_250m/croco_grd.nc"
MONTHS = ("202009", "202010", "202011", "202012", "202101")
WINDOW = (np.datetime64("2020-09-14T00:00"), np.datetime64("2021-02-01T00:00"))
TIME_ORIGIN = np.datetime64("2000-01-01T00:00")  # CROCO time origin (USE_CALENDAR off)
# CROCO name -> BARRA-C2 variable
VARS = {
    "tair": "tas",
    "rhum": "hurs",
    "uwnd": "uas",
    "vwnd": "vas",
    "patm": "psl",
    "radlw_in": "rlds",
    "radsw": "rsds",
    "prate": "pr",
}
CHUNK = 48  # hours per block; keeps memory small
MARGIN = 0.2  # degrees of source grid kept around the L3 domain


def linear_weights(points, xi):
    """Triangle vertices and barycentric weights for each query point.

    Points outside the source hull have inside == False.
    """
    tri = Delaunay(points)
    simplex = tri.find_simplex(xi)
    inside = simplex >= 0
    T = tri.transform[simplex[inside]]
    b = np.einsum("nij,nj->ni", T[:, :2, :], xi[inside] - T[:, 2, :])
    bary = np.column_stack([b, 1.0 - b.sum(axis=1)])
    verts = tri.simplices[simplex[inside]]
    return inside, verts, bary


def interp_stack(stack, inside, verts, bary, src_pts, tgt_pts):
    """Interpolate a (nt, n_src) stack to the target points, one time at a time.

    Any NaN left by a land or missing source vertex is replaced by the value
    of the nearest valid source point at that time.
    """
    vals = (stack[:, verts] * bary).sum(axis=-1)
    out = np.full((stack.shape[0], tgt_pts.shape[0]), np.nan)
    out[:, inside] = vals
    for k in range(out.shape[0]):
        bad = ~np.isfinite(out[k])
        if not bad.any():
            continue
        valid = np.isfinite(stack[k])
        _, nearest = cKDTree(src_pts[valid]).query(tgt_pts[bad])
        out[k, bad] = stack[k, valid][nearest]
    return out


def open_var(var, month, region):
    """Lazily open one raw BARRA-C2 variable for one month, cropped to the region."""
    path = f"{RAW_DIR}/{var}/latest/{var}_{FILE_TAG}_{month}-{month}.nc"
    da = xr.open_dataset(path, decode_timedelta=False)[var]
    return da.sel(lat=region["lat"], lon=region["lon"])


def main(out_path, grid_path=GRID_FILE):
    grd = xr.open_dataset(grid_path)
    tgt_lon = grd.lon_rho.values.ravel()
    tgt_lat = grd.lat_rho.values.ravel()
    rho_dims = grd.lon_rho.dims
    rho_shape = grd.lon_rho.shape

    region = {
        "lat": slice(float(grd.lat_rho.min()) - MARGIN, float(grd.lat_rho.max()) + MARGIN),
        "lon": slice(float(grd.lon_rho.min()) - MARGIN, float(grd.lon_rho.max()) + MARGIN),
    }
    first = open_var(VARS["patm"], MONTHS[0], region)
    lon_src, lat_src = np.meshgrid(first.lon.values, first.lat.values)
    src_pts = np.column_stack([lon_src.ravel(), lat_src.ravel()])
    tgt_pts = np.column_stack([tgt_lon, tgt_lat])
    inside, verts, bary = linear_weights(src_pts, tgt_pts)
    if not inside.all():
        sys.exit(f"{(~inside).sum()} L3 rho points lie outside the BARRA-C2 hull")

    # Each block is written to the file as soon as it is interpolated, so memory
    # holds one block rather than the whole record.
    with nc.Dataset(out_path, "w") as f:
        f.createDimension("bulk_time", None)
        for name, size in zip(rho_dims, rho_shape):
            f.createDimension(name, size)
        btime = f.createVariable("bulk_time", "f8", ("bulk_time",))
        btime.units = f"days since {str(TIME_ORIGIN).replace('T', ' ')}:00"
        out = {k: f.createVariable(k, "f4", ("bulk_time",) + tuple(rho_dims)) for k in VARS}

        n = 0
        for m in MONTHS:
            srcs = {k: open_var(v, m, region) for k, v in VARS.items()}
            t = srcs["tair"].time.values
            idx = np.where((t >= WINDOW[0]) & (t < WINDOW[1]))[0]
            for c0 in range(0, idx.size, CHUNK):
                sl = idx[c0:c0 + CHUNK]
                nt = len(sl)
                s = slice(sl[0], sl[-1] + 1)
                fields = {
                    k: da.isel(time=s).values.reshape(nt, -1) for k, da in srcs.items()
                }
                fields["tair"] = fields["tair"] - 273.15  # K -> degC
                fields["rhum"] = fields["rhum"] / 100.0  # % -> fraction
                for k, arr in fields.items():
                    vals = interp_stack(arr, inside, verts, bary, src_pts, tgt_pts)
                    out[k][n:n + nt] = vals.reshape((nt,) + rho_shape).astype(np.float32)
                btime[n:n + nt] = (t[sl] - TIME_ORIGIN) / np.timedelta64(1, "D")
                n += nt
                print(f"{m}: hours {sl[0]}-{sl[-1]} done", flush=True)
    print(f"wrote {out_path}: {n} times")


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    main(*sys.argv[1:])
