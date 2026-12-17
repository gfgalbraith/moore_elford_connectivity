#!/usr/bin/env python3
"""Build the CROCO bulk surface forcing file (croco_blk.nc) for the L3 domain
from hourly BARRA-C2 fields.

Usage (on Gadi, from the project root):
    python scripts/04_make_bulk_barra.py <output-croco_blk.nc>

Variables written (names and units follow CROCO's get_bulk.F / init_scalars.F):
    tair      air temperature at 2 m (degC)
    rhum      relative humidity (fraction; CROCO treats values below 2 as fractions)
    uwnd      10 m eastward wind (m s-1)
    vwnd      10 m northward wind (m s-1)
    prate     precipitation rate (kg m-2 s-1)
    patm      sea-level pressure (Pa)
    radlw_in  downward longwave radiation (W m-2), Brunt-Berliand formula
    radsw     downward shortwave radiation (W m-2), direct plus diffuse

BARRA-C2 specific humidity is converted to relative humidity with the inverse
of CROCO's spec_hum() (bulk_flux.F), so the moisture matches what CROCO expects.
Fields are computed on the BARRA source grid, then linearly interpolated onto
the L3 rho grid. Land or missing source points are filled from the nearest valid
source point. Times are written as days since xios_origin_date in croco.in.
"""
import sys

import numpy as np
import xarray as xr
from scipy.spatial import Delaunay, cKDTree

BARRA_DIR = "/g/data/et4/data/forcing/BARRAC2_ob53"
GRID_FILE = "/g/data/xe19/moore_elford/forcing/L3_250m/croco_grd.nc"
MONTHS = ("2020_09", "2020_10", "2020_11", "2020_12", "2021_01")
WINDOW = (np.datetime64("2020-09-14T00:00"), np.datetime64("2021-02-01T00:00"))
TIME_ORIGIN = np.datetime64("2014-01-04T00:00")  # xios_origin_date in croco.in
SW_VARS = ("swr_dif", "swr_dir")  # W m-2, diffuse + direct
CHUNK = 48  # hours per block; keeps memory small
SIGMA = 5.670e-8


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


def derive(temp_c, rh_kgkg, mslp_pa, cloud_pct, sw_wm2, precip_mmday, u, v):
    """Compute CROCO bulk fields on the source grid (all inputs shape (nt, n_src))."""
    p_mb = mslp_pa * 0.01
    q = rh_kgkg
    # Vapour pressure (mb) from specific humidity, inverse of CROCO's spec_hum()
    e_mb = q * p_mb / (0.622 + 0.378 * q)
    es_mb = (1.0007 + 3.46e-6 * p_mb) * 6.1121 * np.exp(17.502 * temp_c / (240.97 + temp_c))
    rhum = np.clip(e_mb / es_mb, 0.0, 1.0)
    tk = temp_c + 273.15
    cc = cloud_pct / 100.0
    # Brunt-Berliand downward longwave: clear-sky term scaled by cloud fraction
    radlw_in = SIGMA * tk**4 * (0.39 - 0.05 * np.sqrt(e_mb)) * (1.0 - 0.6 * cc**2)
    prate = precip_mmday / 86400.0  # mm/day (= kg m-2 day-1) to kg m-2 s-1
    return {
        "tair": temp_c,
        "rhum": rhum,
        "uwnd": u,
        "vwnd": v,
        "prate": prate,
        "patm": mslp_pa,
        "radlw_in": radlw_in,
        "radsw": sw_wm2,
    }


def main(out_path):
    grd = xr.open_dataset(GRID_FILE)
    tgt_lon = grd.lon_rho.values.ravel()
    tgt_lat = grd.lat_rho.values.ravel()
    rho_dims = grd.lon_rho.dims
    rho_shape = grd.lon_rho.shape

    first = xr.open_dataset(f"{BARRA_DIR}/BARRAC2_1h_masked_{MONTHS[0]}.nc", decode_timedelta=False)
    src_pts = np.column_stack([first.x.values.ravel(), first.y.values.ravel()])
    tgt_pts = np.column_stack([tgt_lon, tgt_lat])
    inside, verts, bary = linear_weights(src_pts, tgt_pts)
    if not inside.all():
        sys.exit(f"{(~inside).sum()} L3 rho points lie outside the BARRA-C2 hull")

    blocks = {k: [] for k in ("tair", "rhum", "uwnd", "vwnd", "prate", "patm", "radlw_in", "radsw")}
    times = []
    for m in MONTHS:
        ds = xr.open_dataset(f"{BARRA_DIR}/BARRAC2_1h_masked_{m}.nc", decode_timedelta=False)
        sw = xr.open_dataset(f"{BARRA_DIR}/BARRAC2_1h_swr_masked_{m}.nc", decode_timedelta=False)
        t = ds.time.values
        idx = np.where((t >= WINDOW[0]) & (t < WINDOW[1]))[0]
        for c0 in range(0, idx.size, CHUNK):
            sl = idx[c0:c0 + CHUNK]
            s = slice(sl[0], sl[-1] + 1)

            def grab(d, name):
                return d[name].isel(time=s).values.reshape(len(sl), -1)

            fields = derive(
                grab(ds, "temp_scrn"),
                grab(ds, "rhumidity"),
                grab(ds, "mslp"),
                grab(ds, "cloud_cover"),
                sum(grab(sw, v) for v in SW_VARS),
                grab(ds, "precipitation"),
                grab(ds, "u10"),
                grab(ds, "v10"),
            )
            for k, arr in fields.items():
                blocks[k].append(interp_stack(arr, inside, verts, bary, src_pts, tgt_pts))
            times.append(t[sl])
            print(f"{m}: hours {sl[0]}-{sl[-1]} done", flush=True)

    time_all = np.concatenate(times)
    bulk_days = (time_all - TIME_ORIGIN) / np.timedelta64(1, "D")
    data_vars = {}
    for k, parts in blocks.items():
        arr = np.concatenate(parts).reshape((-1,) + rho_shape).astype(np.float32)
        data_vars[k] = (("bulk_time",) + rho_dims, arr)
    out = xr.Dataset(data_vars, coords={"bulk_time": ("bulk_time", bulk_days.astype(np.float64))})
    out.bulk_time.attrs["units"] = f"days since {str(TIME_ORIGIN).replace('T', ' ')}:00"
    out.to_netcdf(out_path)
    print(f"wrote {out_path}: {out.sizes['bulk_time']} times")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
