"""After the score: our pairs beside the author's, and whether we found enough of the author's whales.

    python compare.py pairs-amar705.csv CLICK_DIR GEOMETRY.json --recorder AMAR705
    python compare.py --made-up                 the same on invented tables

Run only after the score is committed (../amendment.md, question A). Two parts:

1. No vote. The score by station-day, sum of cos*d1*d2 over sum of |cos*d1*d2|, from both tables. The
   author's drifts are already divided by their errors and cut at 3; ours are treated the same here.
   Rank correlation over the days with 10 or more pairs in both; p = share of 10,000 shuffles of the
   days that agree at least as well (one-sided), never below 1 / 10,001.
2. The rule of the plan: fewer than half of the author's whales found makes A "undecided". Defined as:
   for each recording of the author's table that is in our sample, our distinct whales (kept trains of
   one recording, joined when their directions lie within 6 degrees, as in gate_tracks.whales) counted
   at most up to the author's number there; the sum over recordings divided by the sum of the author's
   numbers. Whales are matched by number only, not by direction. The table holds no recording with fewer
   than two whales, so it says nothing on the other recordings of the sample.
"""
import argparse, csv, hashlib, json, pathlib
import numpy as np

ADEON = pathlib.Path(__file__).resolve().parents[2] / "adeon"
CONTROL_SUM = "4f93357ed8316975b6adf844a52154f147a5ffb9cf65e5877637d1abcb4faf23"
SHUFFLES, LEAST = 10_000, 10


def rows_of(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def theirs(rows, recorder):
    """Date -> terms of the author's pairs."""
    out = {}
    for r in rows:
        if r["recorder"] == recorder:
            out.setdefault(r["station_day"][-8:], []).append(float(r["cosine"]) * float(r["drift_1"]) * float(r["drift_2"]))
    return {d: np.array(v) for d, v in out.items()}


def ours(rows, recorder):
    """Date -> terms of our pairs; drift over error, cut at 3."""
    z = lambda r, k: float(np.clip(float(r[f"drift_{k}"]) / float(r[f"error_{k}"]), -3, 3))
    out = {}
    for r in rows:
        name, date = r["station_day"].split(".")
        if name == recorder:
            out.setdefault(date, []).append(float(r["cosine"]) * z(r, 1) * z(r, 2))
    return {d: np.array(v) for d, v in out.items()}


def score(terms):
    size = np.abs(terms).sum()
    return float(terms.sum() / size) if size > 0 else float("nan")


def ranks(x):
    """Ranks with ties shared."""
    values, back, many = np.unique(x, return_inverse=True, return_counts=True)
    return (np.cumsum(many) - (many - 1) / 2)[back]


def spearman(x, y, shuffles=SHUFFLES, seed=11):
    a, b = ranks(x) - (len(x) + 1) / 2, ranks(y) - (len(y) + 1) / 2
    size = np.sqrt((a @ a) * (b @ b))
    if len(x) < 3 or not size > 0:
        return float("nan"), 1.0
    seen = a @ b / size; rng = np.random.default_rng(seed)
    drawn = np.array([a @ rng.permutation(b) for _ in range(shuffles)]) / size
    return float(seen), (1 + int(np.sum(drawn >= seen - 1e-12))) / (shuffles + 1)


def by_day(mine, author):
    common = sorted(set(mine) & set(author))
    print(f"station-days: ours {len(mine)}, the author's {len(author)}, common {len(common)}; "
          f"pairs on the common days: ours {sum(len(mine[d]) for d in common)}, the author's {sum(len(author[d]) for d in common)}")
    if not common:
        print("no common day"); return
    print(f"score on the common days: ours {score(np.concatenate([mine[d] for d in common])):+.3f}, "
          f"the author's {score(np.concatenate([author[d] for d in common])):+.3f}")
    print("date      ours (pairs)    the author's (pairs)")
    for d in common:
        print(f"{d}  {score(mine[d]):+.2f} ({len(mine[d])})  {score(author[d]):+.2f} ({len(author[d])})")
    use = [d for d in common if min(len(mine[d]), len(author[d])) >= LEAST]
    x, y = np.array([score(mine[d]) for d in use]), np.array([score(author[d]) for d in use])
    fine = np.isfinite(x) & np.isfinite(y)
    rho, p = spearman(x[fine], y[fine])
    print(f"rank correlation over {int(fine.sum())} days with {LEAST} or more pairs in both: {rho:+.2f}, one-sided p {p:.4f} ({SHUFFLES} shuffles). No vote.")


def coverage(mine, author):
    """mine: recording -> distinct whales, for every recording of our sample. author: recording -> whales."""
    both = sorted(set(mine) & set(author)); asked = sum(author[n] for n in both)
    print(f"\nthe author's table names {len(author)} recordings of this recorder; {len(both)} are among the {len(mine)} of our sample")
    if not asked:
        print("coverage cannot be measured: A is undecided"); return False
    found = sum(min(mine[n], author[n]) for n in both); share = found / asked
    print(f"whales in these recordings: the author's {asked}, ours {sum(mine[n] for n in both)}; counted at most up to the author's number: {found}, "
          f"that is {share:.1%}; recordings where we have none: {sum(mine[n] == 0 for n in both)}")
    print(f"REQUIRED at least 50%: {'pass, A stays as the score gave it' if share >= 0.5 else 'FAIL, A is undecided'}")
    return share >= 0.5


def distinct_whales(clicks, geometry, recorder):
    """Recording -> distinct whales. Reads directions only, no drift."""
    import geometry as G, trains as T, gate_tracks
    tables = G.read(clicks, recorder)
    trains, _ = T.collect(tables, np.array(json.loads(pathlib.Path(geometry).read_text())["A"]))
    who, _ = gate_tracks.whales(trains); found = {name: set() for name in tables}
    for tr, w in zip(trains, who):
        found[tr["name"]].add(int(w))
    return {name: len(v) for name, v in found.items()}


def made_up():
    """Both tables see the same daily courses through noise of their own; the author's numbers are invented too."""
    print("MADE-UP TABLES: nothing below is a result")
    rng = np.random.default_rng(3); a, b = [], []
    for k in range(20):
        date = f"202006{k + 1:02d}"; lean = rng.uniform(0.2, 0.95)         # share of pairs that agree on this day
        for table in (a, b):
            for _ in range(int(rng.integers(4, 60))):
                cos = rng.uniform(-1, 1); size = rng.uniform(0.2, 3, 2); sign = np.sign(cos) * (1 if rng.random() < lean else -1)
                row = dict(cosine=cos, drift_1=size[0], drift_2=size[1] * sign)
                row |= dict(station_day=f"AMAR705.{date}", error_1=1, error_2=1) if table is a else dict(station_day=f"ble{date}", recorder="AMAR705")
                table.append(row)
    by_day(ours(a, "AMAR705"), theirs(b, "AMAR705"))
    author = {f"r{k}": int(rng.integers(2, 6)) for k in range(30)}
    print("\nenough trains:"); coverage({n: v - (k % 3 == 0) for k, (n, v) in enumerate(author.items())} | {"other": 1}, author)
    print("\ntoo few, although two recordings have many:"); coverage({n: 40 if k < 2 else k % 2 for k, n in enumerate(author)}, author)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("pairs", nargs="?"); p.add_argument("clicks", nargs="?"); p.add_argument("geometry", nargs="?")
    p.add_argument("--recorder", default="AMAR705"); p.add_argument("--made-up", action="store_true")
    a = p.parse_args()
    if a.made_up:
        made_up()
    elif a.geometry is None:
        p.error("give the table of pairs, the clicks and the geometry, or --made-up")
    else:
        control = ADEON / "far-control.csv"
        assert hashlib.sha256(control.read_bytes()).hexdigest() == CONTROL_SUM, "not the planned table"
        by_day(ours(rows_of(a.pairs), a.recorder), theirs(rows_of(control), a.recorder))
        whales = {r["recording"].removesuffix("Z.flac"): int(r["whales"]) for r in rows_of(ADEON / "heading-recordings.csv")
                  if r["recording"].startswith(a.recorder + ".")}
        coverage(distinct_whales(a.clicks, a.geometry, a.recorder), whales)
