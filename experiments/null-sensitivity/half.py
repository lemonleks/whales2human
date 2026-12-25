"""Check of the plan, section 10: the headline cells again with half the range of shifts, 200 worlds each."""
import importlib
from pathlib import Path
import report as r


def two(s, g):
    """The two labels of the plan as far as moved worlds decide them."""
    notice = s[g[0]]["passed"] >= .8
    speaks = [s[c]["low"] <= .05 for c in g[:2]]
    ok = .025 <= s["zero"]["low"] <= .975 and s[g[3]]["low"] <= .05
    return bool(notice), "open" if not speaks[0] else "limited" if not ok else "strong" if speaks[1] else "informative"


if __name__ == "__main__":
    print("yes / as low as published, in percent; full range, then half")
    changed = 0
    for t in r.TESTS:
        full, half = ({k: r.summary(v, r.PUBLISHED[t]) for k, v in r.load(x).items() if k != "errors"} for x in (t, t + "-half"))
        g, line = r.GRID[t], []
        for c in ["zero"] + g[:4]:
            line.append(f"{c} {100*full[c]['passed']:.1f} {100*half[c]['passed']:.1f} / {100*full[c]['low']:.1f} {100*half[c]['low']:.1f}")
        a, b = two(full, g), two(half, g)
        changed += a != b
        print(t, " | ".join(line), "|", a, b, "CHANGED" if a != b else "same", "| worlds", half["zero"]["n"])
    print("tests whose label changes:", changed)
