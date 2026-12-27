"""Looked at after the one count of towards.py, without a vote, asked by an adviser (GPT-6.3 Astra) on 27 December 2026, 12:15 UTC. The verdict of the plan stays as it is

    python3 towards_after.py OUT FOLDER     OUT and FOLDER as for towards.py

1. Two recorders stood at Blake Escarpment, on some dates both. What is left if a date at one place is one day, whichever recorder heard it?
2. The rehearsal put made-up turns into calm minutes. After real buzzes the readings scatter twice as much. How often would a turn have been seen then?"""

import sys

import numpy as np

import towards
from towards import judge, kind, of, toward, words


def main(out, folder):
    calm, _, buzzes = towards.read(out, folder, True)
    keep = np.sum(of(calm, "one") * of(calm, "two")) / np.sum(of(calm, "one") ** 2)
    plain, turned, hits = toward(calm, keep), toward(calm, keep, "turned"), toward(buzzes, keep)
    full = (turned - plain)[:, 0].mean()
    pure = [np.array([bool(f(r)) for r in buzzes]) for f in (lambda r: r["first"], lambda r: r["certain"] and r["stops"] <= .25)]
    show = lambda v: f"{v[0, 0]:.0%} ({v[0, 1]:.0%} to {v[0, 2]:.0%}) and {v[1, 0]:.0%} ({v[1, 1]:.0%} to {v[1, 2]:.0%})"
    everyone = np.ones(len(buzzes), bool)

    def three(day, cut=None):
        """All buzzes and the two purest groups, with days named by `day`"""
        a, b = (x if cut is None else np.clip(x, -cut, cut) for x in (hits, plain))
        draw, base = np.random.default_rng(1), (np.array([day(r) for r in calm]), kind(calm), b)
        return [judge(([day(r) for r, x in zip(buzzes, k) if x], kind(buzzes)[k], a[k]), base, full, draw) for k in (everyone, *pure)]

    ways = {"days of a recorder, as in the plan": lambda r: r["day"], "dates of a place": lambda r: r["day"][:3] + r["day"].split()[1]}
    for name, day in ways.items():
        for cut in (None, 5):
            v = three(day, cut)
            print(f"{name}{'' if cut is None else f', readings cut at {cut} degrees a minute'}: {len({day(r) for r in buzzes})} days")
            for what, x in zip(("all buzzes", "no buzz of any whale before", "certain, and A's clicks stop"), v):
                print(f"   {what:30} {show(x)}")
            print(f"   would read: {words(*v)}")

    rest = lambda x: x - x.mean(0)
    print(f"\nScatter of the two numbers after a buzz {hits.std(0).round(2)}, in calm minutes {plain.std(0).round(2)}; with readings cut at 5 {np.clip(hits, -5, 5).std(0).round(2)} and {np.clip(plain, -5, 5).std(0).round(2)}")
    draw, day = np.random.default_rng(2), ways["dates of a place"]
    base = np.array([day(r) for r in calm]), kind(calm), plain
    days, what = np.array([day(r) for r in buzzes]), kind(buzzes)
    print("The real buzzes, each with its own scatter and its middle taken out, and so many neighbours turning (200 tries each, dates of a place):")
    size = (turned - plain).mean(0)
    for share in (.1, .2, .3, .4, .5, 1):
        said = []
        for _ in range(200):
            made = rest(hits) * draw.choice((-1, 1), len(hits))[:, None] + plain.mean(0) + np.where(draw.random(len(hits))[:, None] < share, size, 0)
            v = [judge((days[k], what[k], made[k]), base, full, draw, 400 if k is everyone else 2) for k in (everyone, *pure)]
            said.append(words(*v))
        print(f"   {share:4.0%} turn: " + ", ".join(f"{w} {said.count(w) / 2:.0f}%" for w in sorted(set(said), key=said.count, reverse=True)))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(*sys.argv[1:])
