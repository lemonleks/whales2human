"""Earliest arrival of a click that goes by the seabed first and then the surface, after the direct sound: python -I seabed_route.py
Smallest value over whales from 20 m under the surface to 20 m above the hydrophone (steps of 20 m) and up to 15 or 20 km away (steps of 50 m), flat seabed, for two kinds of rays:
straight at 1,500 m/s: (sqrt(r^2 + (2D - z + h)^2) - sqrt(r^2 + (h - z)^2)) / 1500, with D water depth, h = D - 10 hydrophone depth, z whale depth, r distance;
curved: the same two paths traced through the sound speed profile below, a typical one for the Gulf, assumed and not measured at the recorders. Distances no ray reaches are left out."""
import csv, pathlib, numpy as np
Z = [0, 50, 100, 200, 300, 500, 700, 900, 1100, 1500, 2000, 2500]; V = [1540, 1534, 1525, 1511, 1503, 1493, 1488, 1487, 1488, 1493, 1501, 1509]   # depth m, sound speed m/s
def earliest(D, far, curved):
    h = D - 10; m = np.arange(D) + .5; c = np.interp(m, Z, V) if curved else np.full(D, 1500.); ch = np.interp(h, Z, V) if curved else 1500.
    p = np.cos(np.radians(np.r_[np.linspace(.02, 20, 2500), np.linspace(20.02, 90, 1500)]))[::-1, None] / ch; q = np.sqrt(np.maximum(1 - (p * c)**2, 1e-12)); stuck = p * c >= 1 - 1e-9
    X, T = (np.concatenate([np.zeros((len(p), 1)), np.cumsum(a, 1)], 1) for a in (p * c / q, 1 / (c * q))); r = np.arange(0, far + 1, 50); best = np.inf
    for z in range(20, h - 19, 20):
        a, b = ~stuck[:, z:h].any(1), ~stuck.any(1)
        direct = np.interp(r, (X[:, h] - X[:, z])[a], (T[:, h] - T[:, z])[a], right=np.nan); late = np.interp(r, (2 * X[:, D] - X[:, z] + X[:, h])[b], (2 * T[:, D] - T[:, z] + T[:, h])[b], right=np.nan)
        best = min(best, np.nanmin(late - direct))
    return 1e3 * best
if __name__ == "__main__":
    for g in csv.DictReader(open(pathlib.Path(__file__).parent / "recorders.csv")):
        e = {(k, f): earliest(int(g["water_depth_m"]), f, k) for k in (0, 1) for f in (15000, 20000)}
        print(g["recorder"], g["water_depth_m"], "m:", " ".join(f"{'curved' if k else 'straight'} {f // 1000} km {v:.1f}" for (k, f), v in e.items()), f"| smallest {min(e.values()):.3f} ms, table {g['earliest_seabed_route_ms']}"); assert abs(min(e.values()) - float(g["earliest_seabed_route_ms"])) < .01
