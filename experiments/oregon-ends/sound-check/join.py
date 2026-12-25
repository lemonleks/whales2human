"""Lays what ridge.py heard over the ends of the tracks. Classes and weights as in plan.md.

    python3 join.py [JUDGED.csv]          reads judged.csv, key.csv, sample.csv, windows.csv, reader.csv, writes classes.csv, prints classes.txt"""
import csv, os, sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SHARE = dict(N0=342, N1=196, N2=64, B1=542, B0=1390)          # ends of pairs in every stratum, 2,534 in all
read = lambda n: list(csv.DictReader(open(f"{HERE}/{n}.csv")))


def judge(r, E):
    v = {k: np.array(r[k].split(), float) for k in ("there", "delay", "pace", "energy")}
    m = float(r["begin"]) + 30 * np.arange(len(v["there"])) + 15 - E
    on, pre, post = v["there"] > 0, (m >= -180) & (m < -30), (m >= 150) & (m < 330)
    b, a, same = on[pre].mean(), on[post].mean(), np.nan
    if (on & pre).any():
        q = on & pre
        like = on & (abs(np.log(np.maximum(v["pace"], 1e-3) / np.median(v["pace"][q]))) < np.log(1.2)) & (abs(v["energy"] - np.median(v["energy"][q])) < 6)
        same = like[post].mean()
    if b >= 0.39 and a <= 0.17:
        c = "real"
    elif b >= 0.39 and same >= 0.49:
        c = "lost"
    elif b >= 0.39 and a >= 0.49:
        c = "neighbor"
    elif b <= 0.21 and on[m < -30].any():
        c = "late"
    else:
        c = "cannot tell"
    return c, b, a, same, float(r["stop"]) - E


def eye(r, E, begin):
    """the reader of the pictures: real if the clicking stops within 150 s of the end, else what was seen"""
    if r["verdict"] != "stops":
        return r["verdict"].replace("_", " ")
    e = begin[r["window"]] + 60 * float(r["minute"]) - E
    return "real" if abs(e) <= 150 else "earlier" if e < 0 else "later"


def share(S, bad):
    """weighted share of ends of pairs in the classes named, and its upper 95% limit"""
    rng, f, draws = np.random.default_rng(0), 0.0, np.zeros(20000)
    for s, n in SHARE.items():
        u = {}
        for k, c in S[s]:
            u.setdefault(k, []).append(c in bad)
        q = np.array([sum(x) for x in u.values()])
        if s[0] == "N":
            d = rng.dirichlet(np.bincount(q, minlength=3) + 0.5, len(draws)) @ [0, 0.5, 1]
            m = q.mean() / 2
        else:
            d, m = rng.beta(q.sum() + 0.5, len(q) - q.sum() + 0.5, len(draws)), q.mean()
        f, draws = f + n / 2534 * m, draws + n / 2534 * d
    return f"{f:.1%} of the ends of pairs, upper 95% limit {np.percentile(draws, 95):.1%}"


if __name__ == "__main__":
    J, key = {r["target"]: r for r in (csv.DictReader(open(sys.argv[1])) if len(sys.argv) > 1 else read("judged"))}, {r["row"]: r["target"] for r in read("key") if r["row"]}
    ends = {(r["row"]): r for r in read("sample")}
    G = {i: judge(J[key[i]], float(r["last"])) for i, r in ends.items()}
    begin = {}
    for r in read("windows"):
        begin.setdefault(r["window"], float(r["begin"]))
    eyes = {r["target"]: r for r in read("reader")}
    V = {i: eye(eyes[key[i]], float(r["last"]), begin) for i, r in ends.items()}
    with open(os.devnull if len(sys.argv) > 1 else HERE + "/classes.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["stratum", "unit", "row", "date", "last", "delay", "flag", "class", "heard_before", "heard_after", "same_whale_after", "stop_minus_end", "reader"])
        for r in read("sample"):
            c, b, a, s, e = G[r["row"]]
            w.writerow([*(r[k] for k in ("stratum", "unit", "row", "date", "last", "delay", "flag")), c, f"{b:.2f}", f"{a:.2f}", f"{s:.2f}", f"{e:.0f}", V[r["row"]]])
    names = ["real", "lost", "late", "neighbor", "cannot tell"]
    S = {}
    for r in read("sample"):
        S.setdefault(r["stratum"], []).append((r["unit"], G[r["row"]][0]))
    for s, v in S.items():
        print(f"{s}: {len(v)} ends.", ", ".join(f"{n} {sum(c == n for _, c in v)}" for n in names))
    for text, bad in (("everything but real", names[1:]), ("lost or late", ["lost", "late"])):
        print(f"{text}: {share(S, bad)}")
    N = [[c != "real" for k, c in v if k == u] for s, v in S.items() if s[0] == "N" for u in {k for k, _ in v}]
    print("near pairs with 0, 1, 2 ends that are not real:", [sum(sum(x) == n for x in N) for n in range(3)])
    D = [r for r in J.values() if not next(k for k in read("key") if k["target"] == r["target"])["end"]]
    print("tracks that run through their window:", len(D), "called stopped:", sum(np.isfinite(float(r["stop"])) for r in D))
    Q = {}
    for r in read("sample"):
        Q.setdefault(r["stratum"], []).append((r["unit"], V[r["row"]]))
    print("the reader of the pictures. Not real:", share(Q, ["goes on", "unclear", "earlier", "later"]))
    print("the reader. Goes on, or stopped more than 150 s earlier or later:", share(Q, ["goes on", "earlier", "later"]))
    B = {}
    for r in read("sample"):
        B.setdefault(r["stratum"], []).append((r["unit"], G[r["row"]][0] != "real" and V[r["row"]] != "real"))
    print("not real for the program and not for the reader:", share(B, [True]))
    one = [i for i in ends]
    print(len(one), "different ends. Real for the program and the reader:", sum(G[i][0] == "real" and V[i] == "real" for i in one), "- for the program only:", sum(G[i][0] == "real" and V[i] != "real" for i in one),
          "- for the reader only:", sum(G[i][0] != "real" and V[i] == "real" for i in one), "- for neither:", sum(G[i][0] != "real" and V[i] != "real" for i in one))
