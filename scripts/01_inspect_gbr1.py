#!/usr/bin/env python3
"""Describe the structure of an eReefs GBR1 (or any NetCDF / OPeNDAP) dataset.

Usage:
    python scripts/01_inspect_gbr1.py <local-file-or-OPeNDAP-URL>

Prints dimensions, every variable (dims, shape, units, long_name) and the
time range. Paste the output back to your assistant: the particle-tracking
script depends on the exact variable and dimension names.
"""
import sys

import xarray as xr


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    ds = xr.open_dataset(sys.argv[1])

    print("== dimensions ==")
    for name, size in ds.sizes.items():
        print(f"  {name}: {size}")

    print("== variables ==")
    for name, var in ds.variables.items():
        units = var.attrs.get("units", "")
        long_name = var.attrs.get("long_name", "")
        print(f"  {name:24s} dims={var.dims} shape={tuple(var.shape)} "
              f"units={units!r} {long_name}")

    print("== time ==")
    for tname in ("time", "t"):
        if tname in ds.variables:
            t = ds[tname].values
            print(f"  {tname}: n={t.size} first={t[0]} last={t[-1]}")
            if t.size > 1:
                print(f"  step between first two: {t[1] - t[0]}")
            break
    else:
        print("  no 'time' variable found")

    print("== global attributes (first 20) ==")
    for i, (k, v) in enumerate(ds.attrs.items()):
        if i >= 20:
            break
        print(f"  {k}: {str(v)[:120]}")


if __name__ == "__main__":
    main()
