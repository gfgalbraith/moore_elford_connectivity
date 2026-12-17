#!/usr/bin/env python3
"""Find the largest hourly precipitation in the L3 bulk forcing and compare it
with the raw BARRA-C2 precipitation at the nearest grid point and time.

Usage (on Gadi, from the project root):
    python scripts/05_check_l3_precip_peak.py
"""
import numpy as np
import xarray as xr
from scipy.spatial import cKDTree

BLK_FILE = "/g/data/xe19/moore_elford/forcing/L3_250m/croco_blk.nc"
GRID_FILE = "/g/data/xe19/moore_elford/forcing/L3_250m/croco_grd.nc"
RAW_DIR = (
    "/g/data/ob53/BARRA2/output/reanalysis/AUST-04/BOM/ERA5/historical/"
    "hres/BARRA-C2/v1/1hr/pr/v20250528"
)
TIME_ORIGIN = np.datetime64("2000-01-01T00:00")  # CROCO time origin (USE_CALENDAR off)
TOP_N = 5
WINDOW_H = 3
SEARCH_DEG = 0.1


def raw_path(month):
    tag = month.replace("-", "")
    return f"{RAW_DIR}/pr_AUST-04_ERA5_historical_hres_BOM_BARRA-C2_v1_1hr_{tag}-{tag}.nc"


def main():
    blk = xr.open_dataset(BLK_FILE, decode_timedelta=False)
    grd = xr.open_dataset(GRID_FILE)
    lon = grd.lon_rho.values.ravel()
    lat = grd.lat_rho.values.ravel()

    mmh = blk.prate.values.reshape(blk.prate.shape[0], -1) * 3600.0  # kg m-2 s-1 -> mm/h
    times = TIME_ORIGIN + np.round(blk.bulk_time.values * 86400).astype("int64").astype("timedelta64[s]")
    tmax = np.nanmax(mmh, axis=1)
    peaks = np.argsort(tmax)[::-1][:TOP_N]

    print("Top hourly L3 precipitation peaks (mm/h):")
    for it in peaks:
        ip = int(np.nanargmax(mmh[it]))
        print(f"  {times[it]}  {mmh[it, ip]:8.1f} mm/h at lon {lon[ip]:.3f} lat {lat[ip]:.3f}")

    it = int(peaks[0])
    ip = int(np.nanargmax(mmh[it]))
    t_peak = times[it]
    month = str(t_peak.astype("datetime64[M]"))
    raw = xr.open_dataset(raw_path(month), decode_timedelta=False)
    rlat, rlon = raw.lat.values, raw.lon.values
    if rlon.ndim == 1:
        rlon, rlat = np.meshgrid(rlon, rlat)
    tree = cKDTree(np.column_stack([rlon.ravel(), rlat.ravel()]))
    dist, flat_idx = tree.query([lon[ip], lat[ip]])
    iy, ix = np.unravel_index(flat_idx, rlat.shape)
    print(f"\nNearest raw grid point: lon {rlon[iy, ix]:.3f} lat {rlat[iy, ix]:.3f} "
          f"(distance {dist:.4f} deg)")

    near = np.hypot(rlon - lon[ip], rlat - lat[ip]) <= SEARCH_DEG
    ir_peak = int(np.argmin(np.abs(raw.time.values - t_peak)))
    raw_peak_box = raw.pr.isel(time=ir_peak).values[near] * 3600.0
    print(f"Raw max within {SEARCH_DEG} deg at {raw.time.values[ir_peak]}: "
          f"{np.nanmax(raw_peak_box):.1f} mm/h")

    print("\nTime-series comparison at the nearest raw point (L3 mm/h vs raw mm/h):")
    for k in range(max(0, it - WINDOW_H), min(len(times), it + WINDOW_H + 1)):
        ir = int(np.argmin(np.abs(raw.time.values - times[k])))
        raw_val = float(raw.pr.isel(time=ir, lat=iy, lon=ix).values) * 3600.0
        print(f"  L3 {times[k]}  {mmh[k, ip]:8.1f}   raw {raw.time.values[ir]}  {raw_val:8.1f}")


if __name__ == "__main__":
    main()
