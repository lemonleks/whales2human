"""How long are the sperm whales at each place, and what would the pace of their clicks have said?

    python3 lengths.py SEEN.csv INSIDE.csv visits.csv [lengths.png]        tables from rows.py. visits.csv: one line for each visit of a whale

Only visits count: the spacing of the pulses was read twice or more within 65 minutes from the same side, strictly (count.py). One reading alone can be a slip: at the entrance
of the Gulf of Maine readings under 3.2 ms do not come back more often than by chance. At Blake Escarpment two recorders lay 89 m apart for two weeks and heard the same whales. From
those weeks only the first one counts"""

import csv
import datetime
import pathlib
import sys

import numpy as np

import count as C

HERE = pathlib.Path(__file__).resolve().parent
PLACES = {}
for path in (HERE.parent / "whale-minutes" / "recorders.csv", HERE / "recorders.csv"):
    with path.open() as f:
        PLACES |= {r["recorder"]: r for r in csv.DictReader(f)}
TWICE = "BLE2019-705", datetime.datetime(2019, 11, 13, tzinfo=datetime.timezone.utc).timestamp()  # until then BLE2018-384 was still there
NAMES = {"Northeast Channel": "Entrance of the Gulf of Maine", "Gulf of Maine, second site": "85 km inside the Gulf of Maine"}


def metres(ms):
    """Gordon 1991 up to 11 m, Growcott 2011 above, as Posdaljian 2024 does"""
    small = 4.833 + 1.453 * ms - 0.001 * ms**2
    return np.where(small < 11, small, 1.257 * ms + 5.736)


def middle(x, week, draws=4000):
    """95% interval of the middle, whole weeks drawn"""
    g, n = np.unique(week, return_inverse=True)
    if len(g) < 8:
        return "few weeks"
    parts, rng = [x[n == k] for k in range(len(g))], np.random.default_rng(27)
    low, high = np.percentile([np.median(np.concatenate([parts[k] for k in rng.integers(len(g), size=len(g))])) for _ in range(draws)], [2.5, 97.5])
    return f"{low:.1f} to {high:.1f}"


if __name__ == "__main__":
    data, rows = C.load(sys.argv[1], True) | C.load(sys.argv[2], True), []
    for r, a in data.items():
        p = PLACES[r]
        for t, pace, ms, n in C.visits(a):
            if r == TWICE[0] and t < TWICE[1]:
                continue
            rows.append((float(p["latitude"] or "nan"), NAMES.get(p["place"], p["place"]), p["depth_m"], r, t, int(n), pace, ms, float(metres(ms))))
    rows.sort(key=lambda r: (r[1], r[4]))
    with open(sys.argv[3], "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("recorder,place,latitude,depth_m,begins,readings,pace_s,spacing_ms,length_m,class_by_pace".split(","))
        for lat, name, depth, r, t, n, pace, ms, m in rows:
            begins = datetime.datetime.fromtimestamp(t, datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            w.writerow([r, name, f"{lat:.2f}", depth, begins, n, f"{pace:.3f}", f"{ms:.3f}", f"{m:.1f}", C.CLASS[0 if pace <= C.FAST else 1 if pace < C.SLOW else 2]])
    names = sorted({r[1] for r in rows}, key=lambda n: np.nanmean([r[0] for r in rows if r[1] == n]))
    print(f"{len(rows)} visits. Length in m: middle half, [middle, 95%], share under 11 m and of 12.5 m or more. By the pace alone: share called a social group, an adult male")
    for name in names:
        v = [r for r in rows if r[1] == name]
        m, pace, week = np.array([r[8] for r in v]), np.array([r[6] for r in v]), np.array([r[4] // 604800 for r in v])
        days, kinds = len({r[4] // 86400 for r in v}), sum(np.count_nonzero(np.diff(np.sort([r[7] for r in v if r[3] == q])) > 0.05) + 1 for q in {r[3] for r in v})
        q = np.percentile(m, [25, 50, 75])
        print(
            f"{np.nanmean([r[0] for r in v]):5.1f} N {name:31s} {v[0][2]:>3s} m deep: {len(v):3d} visits on {days:3d} days, {kinds:2d} spacings | {q[0]:4.1f} [{q[1]:4.1f}, {middle(m, week)}] {q[2]:4.1f} | "
            f"{np.mean(m < 11):4.0%} {np.mean(m >= 12.5):4.0%} | {np.mean(pace <= C.FAST):4.0%} {np.mean(pace >= C.SLOW):4.0%} | "
            f"of {np.sum(pace <= C.FAST)} at 0.6 s or less {np.sum(m[pace <= C.FAST] >= 12)} are 12 m or longer, {np.sum(m[pace <= C.FAST] >= 13)} 13 m"
        )
    if sys.argv[4:]:
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt

        names, rng = [n for n in names if sum(r[1] == n for r in rows) >= 5], np.random.default_rng(3)
        f, ax = plt.subplots(figsize=(11, 6.2))
        ax.axvspan(7, 11, color="#f7ead9", lw=0)
        for y, name in enumerate(names):
            v = [r for r in rows if r[1] == name]
            m, pace = np.array([r[8] for r in v]), np.array([r[6] for r in v])
            for k, colour, label in ((pace <= C.FAST, "#c8641e", "0.6 s or less: “social group”"), ((pace > C.FAST) & (pace < C.SLOW), "0.55", "between: “midsize”"), (pace >= C.SLOW, "#1f5f99", "0.8 s or more: “adult male”")):
                ax.plot(m[k], y + rng.uniform(-0.3, 0.3, k.sum()), "o", ms=4.5, alpha=0.55, mec="none", color=colour, label=label if not y else None)
            ax.plot([np.median(m)] * 2, [y - 0.4, y + 0.4], color="k", lw=2)
        ax.set_yticks(range(len(names)), [f"{n}\n{np.nanmean([r[0] for r in rows if r[1] == n]):.0f}° N, {next(r[2] for r in rows if r[1] == n)} m deep, {sum(r[1] == n for r in rows)} visits" for n in names], fontsize=8.5)
        ax.set_xlim(7.5, 17.5)
        ax.set_ylim(-0.6, len(names) - 0.4)
        ax.set_xlabel("length of the whale from the pulses of its clicks, m (black: the middle one)")
        ax.text(7.6, len(names) - 0.45, "females and young: up to 11 m", fontsize=9, color="#8a4b1f", va="top")
        ax.legend(title="time from click to click", loc="lower right", fontsize=9, framealpha=1)
        plt.tight_layout()
        plt.savefig(sys.argv[4], dpi=110)
