"""Check an L4 zoom boundary file against the L3 parent history it was built from.

Checks:
1. Boundary times match the parent history times record by record
   (bry_time is in days since 2000-01-01, parent time in seconds).
2. NaN counts in the boundary file.
3. At each open edge midpoint, the boundary surface and bottom values for
   temp, salt and zeta against the parent cell nearest that point. Each record
   i of the boundary file is compared with parent record i.

Exits with status 1 if times differ by more than 60 s, the boundary has NaNs,
or the largest surface temperature difference exceeds --tol.

Usage (on Gadi, from anywhere):
    python3 scripts/18_check_l4_bry_vs_parent.py \
        /g/data/xe19/moore_elford/forcing/L4_50m/croco_bry_zoom_offline_20200914-20210115.nc \
        --parent /g/data/xe19/moore_elford/forcing/L3_250m/croco_his.nc \
        --parent-grd /g/data/xe19/moore_elford/grids/L3_250m/croco_grd.nc \
        --grd /g/data/xe19/moore_elford/forcing/L4_50m/croco_grd_zoom_offline.nc
"""

import argparse
import sys

import numpy as np
import xarray as xr

TIME_TOL_S = 60.0


def nearest_cell(lat2d, lon2d, la, lo):
    coslat = np.cos(np.deg2rad(la))
    d2 = (lat2d - la) ** 2 + ((lon2d - lo) * coslat) ** 2
    return np.unravel_index(np.argmin(d2), d2.shape)


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("bry", help="L4 boundary file (croco_bry_zoom_offline_*.nc)")
    parser.add_argument("--parent", required=True, help="L3 history file (croco_his.nc)")
    parser.add_argument("--parent-grd", required=True, help="L3 grid file")
    parser.add_argument("--grd", required=True, help="L4 zoom grid file")
    parser.add_argument("--tol", type=float, default=1.0, help="surface temp tolerance in degC")
    args = parser.parse_args()

    child = xr.open_dataset(args.grd)
    pgrd = xr.open_dataset(args.parent_grd)
    bry = xr.open_dataset(args.bry, decode_times=False)
    par = xr.open_dataset(args.parent, decode_times=False)

    failed = False

    bry_t = bry["bry_time"].values.astype(float) * 86400.0
    par_t = par["time"].values.astype(float)
    print(f"records: boundary {bry_t.size}, parent {par_t.size}")
    if bry_t.size != par_t.size:
        print("FAIL: record counts differ, cannot match records by index")
        sys.exit(1)
    max_dt = float(np.max(np.abs(bry_t - par_t)))
    origin = np.datetime64("2000-01-01T00:00:00")
    first = origin + np.int64(par_t[0]).astype("timedelta64[s]")
    last = origin + np.int64(par_t[-1]).astype("timedelta64[s]")
    time_ok = max_dt <= TIME_TOL_S
    failed = failed or not time_ok
    print(f"time: {first} to {last}, max |bry - parent| = {max_dt:.1f} s "
          f"{'OK' if time_ok else 'FAIL'}")

    lat = child["lat_rho"].values
    lon = child["lon_rho"].values
    plat = pgrd["lat_rho"].values
    plon = pgrd["lon_rho"].values
    ne, nx = lat.shape

    edges = {
        "south": (0, nx // 2),
        "north": (ne - 1, nx // 2),
        "west": (ne // 2, 0),
        "east": (ne // 2, nx - 1),
    }

    n_nan_total = 0
    for name, (j, i) in edges.items():
        la, lo = float(lat[j, i]), float(lon[j, i])
        pj, pi = nearest_cell(plat, plon, la, lo)
        print(f"{name}: child lat {la:.3f} lon {lo:.3f}, parent cell eta {pj} xi {pi}")

        for var in ["temp", "salt", "zeta"]:
            key = f"{var}_{name}"
            if key not in bry:
                print(f"  {key} not in boundary file, skipped")
                continue
            arr = bry[key].values
            n_nan = int(np.isnan(arr).sum())
            n_nan_total += n_nan
            mid = arr.shape[-1] // 2

            if var == "zeta":
                b_top = arr[:, mid]
                p_top = par["zeta"].isel(eta_rho=pj, xi_rho=pi).values
                diff = float(np.max(np.abs(b_top - p_top)))
                print(f"  zeta: max |bry - parent| {diff:.4f} m, NaNs {n_nan}")
                continue

            b_top = arr[:, -1, mid]
            b_bot = arr[:, 0, mid]
            pv = par[var].isel(eta_rho=pj, xi_rho=pi).values
            p_top, p_bot = pv[:, -1], pv[:, 0]
            d_top = float(np.max(np.abs(b_top - p_top)))
            d_bot = float(np.max(np.abs(b_bot - p_bot)))
            print(f"  {var}: surface max |diff| {d_top:.3f}, bottom max |diff| {d_bot:.3f}, "
                  f"NaNs {n_nan}")
            if var == "temp":
                failed = failed or d_top > args.tol

    print(f"NaNs in boundary file: {n_nan_total}")
    failed = failed or n_nan_total > 0
    print(f"temperature surface tolerance {args.tol} degC")
    print("RESULT:", "FAIL" if failed else "OK")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
