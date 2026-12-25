"""Second reader's trial of the rule in limit.py: nobody answers, but a part of the bouts begins just after the listener has left the surface, as in the real table.

  python -I review_artefact.py CODAS.csv DIR... [tries]

A bout whose first coda came 0 to 120 s after a real start of a dive goes to another start of a dive of the same whale, with the same delay.
All other bouts are moved by limit.py itself. The true ratio is 1. Mood: dives are 3 times rarer within 10 min of a coda, except those that a bout follows.
Chosen after the result was public."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import limit as L  # noqa: E402


def main():
    rest = sys.argv[2:]
    tries = int(rest.pop()) if rest[-1].isdigit() else 200
    tags = L.load(sys.argv[1], rest)
    act, w = "goes down", 120
    pre = post = both = 0
    for name in ("goes down", "turns sharply", "swims harder"):
        W = L.WINDOW[name]
        pre = post = both = 0
        for t in tags:
            risk = t["acts"][name][0]
            a, b = L.after(t["calls"], t["n"], W) & risk, L.after(t["n"] - 1 - t["calls"], t["n"], W)[::-1] & risk
            pre, post, both = pre + b.sum(), post + a.sum(), both + (a & b).sum()
        print(f"{name}: {pre} s at risk before a coda, {both} of them ({both / pre:.0%}) are also after a coda")
    linked, plan = 0, []
    for t in tags:
        risk, ev, _ = t["acts"][act]
        starts = np.flatnonzero(risk & ev)
        rows = []
        for b in L.bouts(t["calls"]):
            lag = b[0] - starts
            lag = lag[(lag >= 0) & (lag <= w)]
            rows.append((b, float(lag.min()) if len(lag) else None))
            linked += len(lag) > 0
        plan.append((starts, rows))
    print(f"{linked} of {sum(len(r) for _, r in plan)} bouts of listed codas begin within 120 s after the listener began a dive")
    for couple in (False, True):
        for mood in (1, 1 / 3):
            rng, day, spell = np.random.default_rng(11), [], []
            for _ in range(tries):
                calls, extra = [], []
                for t, (starts, rows) in zip(tags, plan):
                    new, spare = [], np.zeros(t["n"], bool)
                    for b, lag in rows:
                        if couple and lag is not None:
                            s = rng.choice(starts)
                            spare[s] = True
                            new.append(b - b[0] + s + lag)
                        else:
                            new.append(L.move(dict(t, calls=b), rng))
                    c = np.sort(np.concatenate(new)) if new else np.zeros(0)
                    c = c[c < t["n"]]
                    near = L.after(c, t["n"], 600) | L.after(t["n"] - 1 - c, t["n"], 600)[::-1]
                    calls.append(c)
                    extra.append((np.zeros(t["n"], bool), near & ~spare & (rng.random(t["n"]) > mood)))
                for out, sp in ((day, False), (spell, True)):
                    out.append(L.ratio(L.table(tags, act, w, calls, spell=sp, extra=extra)))
            D, S = (np.array([x["high"] for x in g]) for g in (day, spell))
            top = np.maximum(D, S)
            print(f"bouts tied to dives: {'yes' if couple else 'no '}, mood: {'none' if mood == 1 else '3 times rarer'} | middle ratio day {np.median([x['est'] for x in day]):.2f}, "
                  f"near codas {np.median([x['est'] for x in spell]):.2f} | upper limit below the truth: day {np.mean(D < 1):.0%}, near codas {np.mean(S < 1):.0%}, larger of the two {np.mean(top < 1):.0%} | "
                  f"larger limit: middle {np.median(top):.2f}, below 2 {np.mean(top < 2):.0%}", flush=True)


if __name__ == "__main__":
    main()
