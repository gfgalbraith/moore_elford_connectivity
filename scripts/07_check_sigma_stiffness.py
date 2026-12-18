"""Check CROCO grid stiffness (rx0, rx1) for candidate S-coordinate settings.

Reproduces CROCO's grid_stiffness.F for the NEW_S_COORD branch of
set_scoord.F and set_depth.F, with zeta = 0. The current settings
(THETA_S=7, THETA_B=2, Hc=200) should reproduce the startup value
rx1 = 12.3669 in croco_test.out.

Usage (Gadi, from the repo root):
    python3 scripts/07_check_sigma_stiffness.py <croco_grd.nc>
"""
import sys

import netCDF4 as nc
import numpy as np

N = 32


def cs_curve(sc, theta_s, theta_b):
    if theta_s > 0:
        csrf = (1.0 - np.cosh(theta_s * sc)) / (np.cosh(theta_s) - 1.0)
    else:
        csrf = -sc**2
    if theta_b > 0:
        return (np.exp(theta_b * csrf) - 1.0) / (1.0 - np.exp(-theta_b))
    return csrf


def depths_w(h, theta_s, theta_b, hc):
    """Level depths z_w(k), k = 0..N, shape (N+1, ny, nx), with zeta = 0."""
    sc_w = (np.arange(N + 1) - N) / N
    cs_w = cs_curve(sc_w, theta_s, theta_b)
    sc_w = sc_w[:, None, None]
    cs_w = cs_w[:, None, None]
    return h * (hc * sc_w + h * cs_w) / (h + hc)


def stiffness(z):
    """Return (rx0, rx1) following grid_stiffness.F, over xi and eta faces."""
    rx0 = 0.0
    rx1 = 0.0
    for axis in (2, 1):  # xi faces (i-1, i), then eta faces (j-1, j)
        if axis == 2:
            a, b = z[:, :, 1:], z[:, :, :-1]
        else:
            a, b = z[:, 1:, :], z[:, :-1, :]
        rx0 = max(rx0, np.max(np.abs((a[0] - b[0]) / (a[0] + b[0]))))
        num = (a[1:] - b[1:]) + (a[:-1] - b[:-1])
        den = (a[1:] + b[1:]) - (a[:-1] + b[:-1])
        rx1 = max(rx1, np.max(np.abs(num / den)))
    return rx0, rx1


def locate_max_rx1(z, h, lon, lat, label):
    """Print the location and depths of the face with the largest rx1."""
    for axis, name in ((2, "xi"), (1, "eta")):
        if axis == 2:
            a, b = z[:, :, 1:], z[:, :, :-1]
        else:
            a, b = z[:, 1:, :], z[:, :-1, :]
        num = (a[1:] - b[1:]) + (a[:-1] - b[:-1])
        den = (a[1:] + b[1:]) - (a[:-1] + b[:-1])
        r = np.abs(num / den)
        k, j, i = np.unravel_index(np.argmax(r), r.shape)
        if axis == 2:
            p1, p2 = (j, i), (j, i + 1)
        else:
            p1, p2 = (j, i), (j + 1, i)
        print(f"{label} max rx1 on {name} faces = {r[k, j, i]:.4f} at level k={k}")
        for (y, x) in (p1, p2):
            print(f"    cell j={y} i={x}  lon={lon[y, x]:.4f}  lat={lat[y, x]:.4f}"
                  f"  h={h[y, x]:.1f} m")


def main(grid_path):
    with nc.Dataset(grid_path) as g:
        h = np.array(g.variables["h"][:], dtype=float)
        lon = np.array(g.variables["lon_rho"][:], dtype=float)
        lat = np.array(g.variables["lat_rho"][:], dtype=float)

    print(f"{'theta_s':>8} {'theta_b':>8} {'hc':>6} {'rx0':>10} {'rx1':>10}")
    for theta_s, theta_b, hc in [
        (7.0, 2.0, 200.0),
        (5.0, 2.0, 200.0),
        (5.0, 1.0, 200.0),
        (5.0, 0.5, 200.0),
        (5.0, 1.0, 300.0),
        (5.0, 1.0, 500.0),
        (6.0, 1.0, 300.0),
        (4.0, 1.0, 300.0),
    ]:
        z = depths_w(h, theta_s, theta_b, hc)
        rx0, rx1 = stiffness(z)
        print(f"{theta_s:8.1f} {theta_b:8.1f} {hc:6.0f} {rx0:10.4f} {rx1:10.4f}")

    print()
    locate_max_rx1(depths_w(h, 7.0, 2.0, 200.0), h, lon, lat, "current (7,2,200)")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
