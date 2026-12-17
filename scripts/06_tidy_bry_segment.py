"""Tidy one monthly boundary segment before joining.

Drops records that do not advance time (duplicate timestamps) and any leading
records separated from the main hourly sequence by a gap of more than 2 hours.
Only use this when duplicate pairs hold identical values.

Usage: python3 scripts/06_tidy_bry_segment.py IN.nc OUT.nc
"""
import sys

import numpy as np
import xarray as xr

MAX_STEP_MIN = 60
LEADING_GAP_MIN = 120


def main(src, dst):
    ds = xr.open_dataset(src, decode_timedelta=False)
    t = ds["bry_time"].values
    keep = np.r_[True, np.diff(t) > np.timedelta64(0, "m")]
    idx = np.flatnonzero(keep)
    t2 = t[idx]

    gaps = np.diff(t2).astype("timedelta64[m]").astype(int)
    first = int(np.flatnonzero(gaps <= LEADING_GAP_MIN)[0])
    idx = idx[first:]
    t3 = t[idx]

    gaps = np.diff(t3).astype("timedelta64[m]").astype(int)
    bad = int((gaps <= 0).sum() + (gaps > MAX_STEP_MIN).sum())
    print(f"{src}: kept {len(idx)} of {len(t)} records, "
          f"{str(t3[0])[:16]} to {str(t3[-1])[:16]}, "
          f"non-monotonic or gapped steps: {bad}")
    if bad:
        sys.exit("time axis still has gaps or duplicates; not written")

    ds.isel(bry_time=idx).to_netcdf(dst)
    print(f"wrote {dst}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
