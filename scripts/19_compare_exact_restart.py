"""Compare history from a restarted run (B) with a continuous run (A).

Records are matched by scrum_time (model time in seconds), so B's first day-2 records are compared
with the same times in A. Exit status is 1 if any field differs.

Run on Gadi after B finishes, for example:
    python3 scripts/19_compare_exact_restart.py \
        runs/L4_exact_test/A/croco_his.nc runs/L4_exact_test/B/croco_his.nc
"""
import sys

import numpy as np
from netCDF4 import Dataset

FIELDS = ["zeta", "ubar", "vbar", "u", "v", "temp", "salt"]
TIME_TOL_S = 1.0


def main(path_a, path_b):
    with Dataset(path_a) as a, Dataset(path_b) as b:
        ta = np.asarray(a.variables["scrum_time"][:], dtype=float)
        tb = np.asarray(b.variables["scrum_time"][:], dtype=float)
        pairs = []
        for j, t in enumerate(tb):
            for i in np.flatnonzero(np.abs(ta - t) <= TIME_TOL_S):
                pairs.append((i, j))
        if not pairs:
            print("ERROR: no matching ocean_time values between the two files")
            return 1
        print(f"Matched {len(pairs)} history records "
              f"({tb[pairs[0][1]]:.0f} s to {tb[pairs[-1][1]]:.0f} s)")

        all_identical = True
        for name in FIELDS:
            if name not in a.variables or name not in b.variables:
                print(f"{name:6s} missing in one file")
                all_identical = False
                continue
            va, vb = a.variables[name], b.variables[name]
            max_diff = 0.0
            identical = True
            for i, j in pairs:
                xa = np.asarray(va[i])
                xb = np.asarray(vb[j])
                if not np.array_equal(xa, xb, equal_nan=True):
                    identical = False
                    diff = np.nanmax(np.abs(xa - xb))
                    max_diff = max(max_diff, float(diff))
            all_identical &= identical
            status = "identical" if identical else "DIFFERS"
            print(f"{name:6s} {status:10s} max |diff| = {max_diff:.3e}")

    print("RESULT:", "bit-identical" if all_identical else "NOT identical")
    return 0 if all_identical else 1


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(sys.argv[1], sys.argv[2]))
