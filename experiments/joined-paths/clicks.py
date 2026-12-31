"""Search flattened click times. Row and role labels are not part of the match score."""
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from decimal import Decimal as D
from itertools import accumulate, pairwise, permutations
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from events import EXP, H, load, metrics, parent, write

WIDTH = D(".005")


def paths(q, stream, width=WIDTH):
    """Enumerate strictly ordered injections with bounded lag range."""
    if len(q) < 3:
        return []
    found = []
    times = [time for time, _ in stream]
    def walk(k, after, low, high, used):
        if k == len(q):
            found.append(tuple(stream[j][1] for j in used))
            return
        i = bisect_left(times, q[k] + low, lo=after)
        end = bisect_right(times, q[k] + high, lo=i)
        for j in range(i, end):
            lag = times[j] - q[k]
            walk(k + 1, bisect_right(times, times[j]), max(low, lag - width),
                 min(high, lag + width), used + [j])
    walk(0, 0, -H, H, [])
    return found


def unique(result):
    return result[0][0] if len(result) == 1 and len(set(result[0])) == 1 else None


def decoys(q):
    gaps = tuple(b - a for a, b in pairwise(q))
    for rearranged in sorted(set(permutations(gaps)) - {gaps}):
        yield tuple(accumulate(rearranged, initial=q[0]))


def material(folder):
    source, _, shared = parent.inputs(folder)
    _, recs = parent.read_marks(source)
    exclude = defaultdict(set)
    for r in parent.rows(shared):
        if r["table"] == "S19A":
            for key in ("", "other_"):
                exclude[int(r[key + "line"])].add(int(r[key + "click"]))
    return recs, exclude


def query(e, recs, exclude):
    def clicks(m, origin):
        if m.complete:
            for j, t in enumerate(accumulate(m.gaps, initial=m.time - origin), 1):
                if j not in exclude.get(m.line, ()):
                    yield t, j
    a = e.alt
    lead = list(clicks(e.join, e.home.time))
    stream = sorted((t, m.line) for m in recs[a.tag, a.rec] for t, _ in clicks(m, a.time))
    return [t for t, _ in lead], stream, [t for t, i in lead if i >= 3]


def study(folder, dest):
    cases = load(folder)
    recs, exclude = material(folder)
    full, details = [], []
    tests = ("primary", "retain_shared", "drop_one", "suffix", "narrow", "no_decoy")
    accepted = {test: set() for test in tests}
    for e in cases:
        q, stream, tail = query(e, recs, exclude)
        result = paths(q, stream)
        recovered = unique(result)
        proposal = next(iter(e.blocked["joiner"]), None)
        full.append(dict(opener=e.home.line, day=e.day, joiner=e.join.line,
                         proposed=proposal or "", retained=len(q), paths=len(result),
                         mixed=sum(len(set(p)) > 1 for p in result), owner=recovered or ""))
        if not proposal:
            continue
        alternate = [m for m in stream if m[1] != proposal]
        false = paths(q, alternate)
        leave = [paths(q[:j] + q[j+1:], stream) for j in range(len(q))]
        drops = sum(unique(p) == proposal for p in leave)
        other = [paths(p, stream) for p in decoys(q)]
        original_q, with_shared, _ = query(e, recs, {})
        unfiltered = paths(original_q, with_shared)
        suffix = paths(tail, stream)
        narrow = paths(q, stream, D(".002"))
        verdicts = dict(primary=recovered == proposal, retain_shared=unique(unfiltered) == proposal,
                        drop_one=recovered == proposal and drops == len(q),
                        suffix=recovered == proposal and unique(suffix) == proposal,
                        narrow=unique(narrow) == proposal,
                        no_decoy=recovered == proposal and not any(other))
        for test, ok in verdicts.items():
            if ok:
                accepted[test].add(e)
        details.append(dict(opener=e.home.line, joiner=e.join.line, nominated=proposal,
                            decisive=int(e.outcome("local")[0] != e.outcome("joiner")[0]),
                            retained=len(q), paths=len(result), alternatives=len(false),
                            drop_success=drops, drop_total=len(q), suffix_size=len(tail),
                            decoys=len(other), hits=sum(bool(p) for p in other),
                            unique_hits=sum(unique(p) is not None for p in other),
                            **{k: int(v) for k, v in verdicts.items()}))
    summary = []
    for test in tests:
        for widen in (False, True):
            outcomes = {}
            for e in cases:
                outcome = e.outcome("joiner" if e in accepted[test] else "local")
                if widen and e.blocked["joiner"] and e not in accepted[test]:
                    outcome = ((0, 1), outcome[1], outcome[2])
                outcomes[e] = outcome
            row = metrics(cases, outcomes)
            summary.append(dict(test=test, widen=int(widen), retained_links=len(accepted[test]), **row))
            print(test, int(widen), len(accepted[test]), row["low"], row["high"])
    write(dest / "queries.csv", full)
    write(dest / "identity.csv", details)
    write(dest / "identity-score.csv", summary)
    print("All openings", dict(sorted(Counter(r["paths"] for r in full).items())))
    print("Proposed links", len(details), "permutations", sum(r["decoys"] for r in details),
          "hits", sum(r["hits"] for r in details), "false substitutes", sum(r["alternatives"] for r in details))


if __name__ == "__main__":
    study(*(Path(x) for x in sys.argv[1:]))
