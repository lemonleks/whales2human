"""Same-mark comparison over the continuous range, with sign influence."""

from functools import lru_cache

from angles import ENDS, envelope
from degree import decision
from fixed import nested, summarize
from ranges import extent


@lru_cache(maxsize=3000)
def endpoint(n, w):
    mark = (0, 0, 0, n)
    return envelope(mark, w, extent(mark, w, ENDS), ENDS)


def contrast(label, full, baseline):
    n = len(full)
    if not n:
        print(label, "inconclusive")
        return
    hits = sum(decision(a) is True for a in full.values())
    possible = sum(decision(baseline[m]) is not False for m in full)
    met = 10*hits >= 9*n and 10*(hits-possible) >= n
    print(label, "N", n, "full yes", hits, "baseline possible", possible,
          "minimum gain pp", f"{100*(hits-possible)/n:.6f}", "both targets", met)


def scan(rows, w):
    full, ends = {}, {}
    for mark, span in rows.items():
        full[mark] = envelope(mark, w, span)
        ends[mark] = endpoint(mark[-1], w)
        nested(full[mark], ends[mark])
    return full, ends


def profile(label, rows, full, ends):
    print(label, "unbounded R", sum(x.far is None for x in rows.values()))
    summarize("endpoints", ends)
    summarize("four", full)
    contrast("all", full, ends)
    for sign in (-1, 0, 1):
        keep = {m: a for m, a in full.items() if (m[-1] > 0) - (m[-1] < 0) == sign}
        other = {m: a for m, a in full.items() if m not in keep}
        contrast(f"n sign {sign}", keep, ends)
        contrast(f"omit sign {sign}", other, ends)
    for agree in (True, False):
        key = next((m for m, a in full.items()
                    if (decision(a) == decision(ends[m])) == agree), None)
        if key is not None:
            print("same decision", agree, key, "widths four/two",
                  f"{full[key].width():.8f}", f"{ends[key].width():.8f}")
