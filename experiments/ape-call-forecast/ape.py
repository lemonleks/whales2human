"""Does a bonobo's yelp foretell that the others change what they do, more than a peep does?

  python3 -I ape.py xdata.txt rebuild     published test statistic, no look at outcomes by call
  python3 -I ape.py xdata.txt counts      rows, days, callers, follow times
  python3 -I ape.py xdata.txt trials N    whole rule on made-up outcomes (real calls, days, follow times)
  python3 -I ape.py xdata.txt score       the planned score
"""
import collections
import csv
import sys

import numpy as np
from scipy import stats

AS, AK, AP = ("Behaviour_audience_2_min_%s_" % w for w in ("Starts", "Keeps", "Stops"))
CT, CS, EX = "Behaviour_caller_time_voca__", "Behaviour_caller_2_min_Starts_", "External_event_time_call_"
KINDS = ["ye", "py", "hh", "gr", "wi", "other"]  # peep is the reference
LIMIT = 0.19  # half the 71.4% - 33.7% gap of the chimpanzee travel hoo (Gruber & Zuberbuehler 2013)


def load(path):
    rows = list(csv.reader(open(path, encoding="latin1"), delimiter="\t"))
    head, rows = rows[0], rows[1:]
    return head, [dict(zip(head, r)) for r in rows]


def minute(x):
    s = x["Recording"].split("-")[1]
    return int(s[:2]) * 60 + int(s[2:4])


class Table:
    def __init__(self, path):
        self.head, R = load(path)
        R.sort(key=lambda x: (x["Recording"][:8], x["Caller"], minute(x), x["Recording"].split("-")[1]))
        self.R = R
        yes = lambda cols: np.array([any(x[c] == "yes" for c in cols) for x in R], float)
        starts = [c for c in self.head if c.startswith(AS) and c[len(AS):] not in ("Starts", "Vocalization")]
        own = [c for c in self.head if c.startswith(CS) and c[len(CS):] not in ("Starts", "Vocalization")]
        self.day = np.array([x["Recording"][:8] for x in R])
        self.caller = np.array([x["Caller"] for x in R])
        self.kind = np.array([x["Combination"] if x["Combination"] in ("pe", "ye", "py", "hh", "gr", "wi")
                              else "other" for x in R])
        self.T = np.array([float(x["Duration_focal_sec"]) for x in R])
        self.min = np.array([minute(x) for x in R])
        self.out = {
            "change": yes(starts),
            "move": yes([AS + "Any_movement"]),
            "voice": yes([AS + "Vocalization"]),
            "own change": yes(own),
            "own move": yes([CS + "Any_movement"]),
        }
        self.ok = yes([AK + "Keeps", AP + "Stops"]) > 0  # others seen doing something at the call
        # what is known at the moment of the call
        was = lambda *n: yes([p + a for p in (AK, AP) for a in n])
        aud = [was("Any_movement"), was("Feeding"), was("Resting"), was("Builds_nest", "Resting_nest"),
               was("Grooming"), was("Playing"), was("Mother.infant")]
        kinds = np.sum(aud, 0)
        me = lambda *n: yes([CT + a for a in n])
        cal = [me("Any_movement"), me("Feeding"), me("Resting"), me("Builds_nest"), me("Involved_grooming"),
               me("Any_display"), me("Receives_agonism", "Gives_agonism", "Gives_affiliation_F", "Gives_affiliation_M",
                                     "Plays", "Mother.infant", "GG.rubbing_F", "Sex", "Mounting", "Approaches_F")]
        ev = [yes([EX + a]) for a in ("Soft_call_same_party", "Loud_call_same_party", "Loud_call_other_party", "Food",
                                      "Encounter", "Disturbance", "Thunder_rain", "Play_other_ind", "display_other_ind")]
        hour = (self.min - 660) / 180.0
        self.context = np.column_stack(aud + [kinds] + cal + ev + [
            hour, hour ** 2, hour ** 3, self._is("Group", "KKL"), self._is("Group", "FKK"), self._is("Sex", "F")])
        n = collections.Counter(self.caller)
        self.who = np.column_stack([self.caller == c for c in sorted(n) if n[c] >= 10]).astype(float)
        # the follow just before, when it was this call that ended it
        self.prev = np.full(len(R), -1)
        for i in range(1, len(R)):
            if self.day[i] == self.day[i - 1] and self.caller[i] == self.caller[i - 1] and self.T[i - 1] < 120 \
                    and abs((self.min[i] - self.min[i - 1]) * 60 - self.T[i - 1]) < 60:
                self.prev[i] = i - 1

    def _is(self, col, v):
        return np.array([x[col] == v for x in self.R], float)

    def dummies(self, kind):
        return np.column_stack([kind == k for k in KINDS]).astype(float)

    def exposure(self, rows):
        l = np.log(self.T[rows])
        return np.column_stack([l, l ** 2, self.T[rows] == 120])

    def after(self):
        """kinds, context for the follow after each call"""
        r = np.flatnonzero(self.ok)
        return r, self.dummies(self.kind[r]), np.column_stack([self.exposure(r), self.context[r], self.who[r]]), self.day[r]

    def before(self):
        """mirror: does the kind of THIS call tell what the others did in the follow that it ended?"""
        r = np.array([i for i in np.flatnonzero(self.prev >= 0) if self.ok[self.prev[i]]])
        p = self.prev[r]
        Z = np.column_stack([self.exposure(p), self.context[p], self.dummies(self.kind[p])])
        return r, p, self.dummies(self.kind[r]), Z, self.day[r]


class Fit:
    """Least squares with the days left out one at a time (jackknife) for the errors."""

    def __init__(self, X, Z, day):
        self.X = np.column_stack([X, Z, np.ones(len(X))])
        sd = self.X.std(0)
        self.k = X.shape[1]
        self.keep = np.r_[np.arange(self.k), self.k + np.flatnonzero(sd[self.k:-1] > 0), self.X.shape[1] - 1]
        self.X = self.X[:, self.keep]
        days = sorted(set(day))
        self.G = len(days)
        self.full = np.linalg.pinv(self.X)[:self.k]
        self.less = []
        for d in days:
            a = np.flatnonzero(day != d)
            self.less.append((a, np.linalg.pinv(self.X[a])[:self.k]))

    def __call__(self, y):
        b = self.full @ y
        J = np.array([P @ y[a] for a, P in self.less])
        D = J - b
        V = (self.G - 1) / self.G * D.T @ D
        se = np.sqrt(np.diag(V))
        q = stats.t.ppf(0.975, self.G - 1)
        W = b @ np.linalg.pinv(V) @ b
        k, g = self.k, self.G
        F = W * (g - k) / (k * (g - 1))
        return dict(b=b, se=se, lo=b - q * se, hi=b + q * se, p=2 * stats.t.sf(np.abs(b / se), self.G - 1),
                    omnibus=stats.f.sf(F, k, g - k))


def verdict(after, before):
    b, lo, hi, p = (after[k][0] for k in ("b", "lo", "hi", "p"))
    if p < 0.05 and b > 0:
        if before["p"][0] < 0.05 and before["b"][0] > 0:  # it tells as well what came before
            return "ECHO"
        return "YES"
    return "NO" if hi < LIMIT else "UNDECIDED"


def bouts(t, gap=10):
    g = np.zeros(len(t.R), int)
    order = sorted(range(len(t.R)), key=lambda i: (t.day[i], t.min[i]))
    n = 0
    for a, b in zip(order, order[1:]):
        n += t.day[a] != t.day[b] or t.min[b] - t.min[a] > gap
        g[b] = n
    return g


def world(t, rng, bout, effect=0.0, both=False, mood=False, context=0.5, rate=0.46):
    """Made-up outcomes. The real calls, callers, days, follow times and circumstances stay as they are."""
    Z = np.column_stack([t.context, t.who])
    Z = (Z - Z.mean(0)) / np.where(Z.std(0) > 0, Z.std(0), 1)
    nc = t.context.shape[1]
    b = np.r_[rng.normal(0, context / np.sqrt(3), nc), rng.normal(0, 0.1, Z.shape[1] - nc)]
    eta = Z @ b
    for _ in range(4):  # pairs of circumstances that work only together
        i, j = rng.integers(0, nc, 2)
        eta += rng.normal(0, context / 2) * Z[:, i] * Z[:, j]
    eta = np.clip(eta, -3, 3)
    eta += rng.normal(0, 0.6, 61)[np.unique(t.day, return_inverse=True)[1]]
    eta += rng.normal(0, 0.6, bout.max() + 1)[bout]
    if mood:  # a hidden stir, twice as common at yelps as at peeps, doubles the rate of change
        eta += np.log(2) * (rng.random(len(eta)) < np.where(t.kind == "ye", 0.5, 0.25))
    grow = rng.uniform(0.3, 1.0)
    f = lambda a, e: 1 - np.exp(-np.exp(a + e) * (t.T / 30) ** grow)
    ok = t.ok

    def solve(fun, target):
        lo, hi = -12.0, 12.0
        for _ in range(50):
            m = (lo + hi) / 2
            lo, hi = (m, hi) if fun(m) < target else (lo, m)
        return (lo + hi) / 2
    a = solve(lambda m: f(m, eta)[ok].mean(), rate)
    P = f(a, eta)
    if effect:
        ye = t.kind == "ye"
        s = ye & ok
        extra = solve(lambda m: f(a + m, eta)[s].mean(), min(0.97, P[s].mean() + effect))
        if both:  # the stir runs through: the follow that a yelp ended is raised as much as the one after it
            ye = ye.copy()
            ye[t.prev[(t.prev >= 0) & (t.kind == "ye")]] = True
        P = np.where(ye, f(a + extra, eta), P)
    return (rng.random(len(P)) < P).astype(float)


def trials(t, n):
    r, X, Z, day = t.after()
    fit = Fit(X, Z, day)
    rb, pb, Xb, Zb, dayb = t.before()
    fitb = Fit(Xb, Zb, dayb)
    bout = bouts(t)
    raw = (t.kind[r] == "ye"), (t.kind[r] == "pe")
    print("%-44s %6s %6s %6s %6s | %5s %5s %6s | raw p<.05" % ("world", "YES", "ECHO", "NO", "UNDEC", "omni", "befor", "mean"))
    for name, kw in [("no link", {}), ("no link, circumstances count double", dict(context=1.0)),
                     ("no link, rarer change (35%)", dict(rate=0.35)),
                     ("hidden stir (artefact it cannot see)", dict(mood=True)),
                     ("change around a yelp, before and after, +19", dict(effect=0.19, both=True)),
                     ("yelp +10 points", dict(effect=0.10)), ("yelp +15 points", dict(effect=0.15)),
                     ("yelp +19 points", dict(effect=0.19)), ("yelp +25 points", dict(effect=0.25))]:
        rng = np.random.default_rng(20261224)
        c = collections.Counter()
        om = be = rw = 0
        m = []
        for _ in range(n):
            y = world(t, rng, bout, **kw)
            a, b = fit(y[r]), fitb(y[pb])
            c[verdict(a, b)] += 1
            om += a["omnibus"] < 0.05
            be += b["p"][0] < 0.05
            m.append(a["b"][0])
            u, v = y[r][raw[0]], y[r][raw[1]]
            rw += stats.fisher_exact([[u.sum(), len(u) - u.sum()], [v.sum(), len(v) - v.sum()]])[1] < 0.05
        print("%-44s %6.3f %6.3f %6.3f %6.3f | %5.3f %5.3f %+6.3f | %.3f" % (
            name, *(c[k] / n for k in ("YES", "ECHO", "NO", "UNDECIDED")), om / n, be / n, np.mean(m), rw / n), flush=True)


def counts(t):
    r, X, Z, day = t.after()
    rb, pb, Xb, Zb, dayb = t.before()
    print("calls", len(t.R), "eligible", len(r), "left out (others not seen doing anything at the call)", (~t.ok).sum())
    print("days", len(set(day)), "callers", len(set(t.caller[r])), "columns of context", Z.shape[1])
    for k in ["pe"] + KINDS:
        s = r[t.kind[r] == k]
        print("  %-6s calls %3d days %2d callers %2d median follow %5.1f s, full 120 s %2d | ended a follow %3d" % (
            k, len(s), len(set(t.day[s])), len(set(t.caller[s])), np.median(t.T[s]), (t.T[s] == 120).sum(), (t.kind[rb] == k).sum()))
    print("mirror rows", len(rb), "days", len(set(dayb)))
    for k, y in t.out.items():
        print("  %-11s after the eligible calls: %3d of %d" % (k, y[r].sum(), len(r)))


def logit_ridge(X, y, lam=5.0):
    b = np.zeros(X.shape[1])
    pen = np.full(X.shape[1], lam)
    pen[-1] = 1e-6
    for _ in range(30):
        p = 1 / (1 + np.exp(-np.clip(X @ b, -30, 30)))
        w = p * (1 - p) + 1e-9
        step = np.linalg.solve((X * w[:, None]).T @ X + np.diag(pen), X.T @ (y - p) - pen * b)
        b += step
        if np.abs(step).max() < 1e-7:
            break
    return b


def forecast(X, y, day):
    """mean log loss (bits) and Brier score on days that the fit has not seen"""
    X = np.column_stack([X, np.ones(len(X))]) if X.size else np.ones((len(y), 1))
    P = np.zeros(len(y))
    for d in sorted(set(day)):
        a = day != d
        m, s = X[a].mean(0), X[a].std(0)
        m[-1], s[-1] = 0, 1
        s[s == 0] = 1
        b = logit_ridge((X[a] - m) / s, y[a])
        P[~a] = 1 / (1 + np.exp(-((X[~a] - m) / s) @ b))
    loss = -np.log2(np.where(y > 0, P, 1 - P))
    return loss, (y - P) ** 2


def line(name, f, i=0):
    print("  %-46s %+.3f (%+.3f to %+.3f) p %.3f | all kinds p %.3f" % (
        name, f["b"][i], f["lo"][i], f["hi"][i], f["p"][i], f["omnibus"]))


def score(t):
    r, X, Z, day = t.after()
    rb, pb, Xb, Zb, dayb = t.before()
    fit, fitb = Fit(X, Z, day), Fit(Xb, Zb, dayb)
    print("PRIMARY: yelp minus peep, share of follows in which the others change what they do")
    ye, pe = t.kind[r] == "ye", t.kind[r] == "pe"
    y = t.out["change"][r]
    print("  raw: yelp %d of %d, peep %d of %d" % (y[ye].sum(), ye.sum(), y[pe].sum(), pe.sum()))
    a, b = fit(y), fitb(t.out["change"][pb])
    line("after the call", a)
    line("before the call (mirror)", b)
    print("  VERDICT", verdict(a, b))
    print("PLANNED, steps from raw to full comparison (change)")
    ex = t.exposure(r)
    line("raw", Fit(X, np.zeros((len(r), 0)), day)(y))
    line("+ length of the follow", Fit(X, ex, day)(y))
    line("+ circumstances", Fit(X, np.column_stack([ex, t.context[r]]), day)(y))
    line("+ caller (= primary)", a)
    line("+ the caller's own next act", Fit(X, np.column_stack([Z, t.out["own change"][r], t.out["own move"][r]]), day)(y))
    print("PLANNED, other outcomes, full comparison")
    for k in t.out:
        if k != "change":
            line(k + ", after", fit(t.out[k][r]))
            line(k + ", before", fitb(t.out[k][pb]))
    print("PLANNED, each kind against the peep (change, move)")
    for k in ("change", "move"):
        f = fit(t.out[k][r])
        for i, n in enumerate(KINDS):
            print("  %-7s %-6s %+.3f (%+.3f to %+.3f) p %.3f" % (k, n, f["b"][i], f["lo"][i], f["hi"][i], f["p"][i]))
    print("PLANNED, forecast on unseen days (bits per call; lower is better)")
    for k in ("change", "move", "voice"):
        y = t.out[k][r]
        L = {n: forecast(M, y, day)[0] for n, M in [("nothing", np.zeros((len(r), 0))), ("kind", X), ("follow length", ex),
                                                    ("situation", Z), ("situation + kind", np.column_stack([Z, X]))]}
        g = L["situation"] - L["situation + kind"]
        D = np.array([g[day == d].sum() for d in sorted(set(day))])
        se = np.sqrt(len(D) * D.var(ddof=1)) / len(g)
        print("  %-7s" % k, ", ".join("%s %.3f" % (n, v.mean()) for n, v in L.items()),
              "| gain from kind %+.4f (se %.4f)" % (g.mean(), se))


def rebuild(path):
    head, R = load(path)
    Z = np.array([[x[c] == v for x in R] for c in head[7:] for v in sorted({x[c] for x in R})], float).T
    P = Z / Z.sum()
    r, c = P.sum(1), P.sum(0)
    U, s, _ = np.linalg.svd((P - np.outer(r, c)) / np.sqrt(np.outer(r, c)), full_matrices=False)
    F = (U * s / np.sqrt(r)[:, None])[:, :5] / s[:5]
    kind = np.array([x["Combination"] for x in R])
    mid = {k: F[kind == k].mean(0) for k in sorted(set(kind))}
    pairs = [k for k in mid if "-" in k]
    d, A, B = [], [], []
    for i, k in enumerate(pairs):
        for q in (k for k in mid if "-" not in k):
            e = np.eye(len(pairs))[i]
            d.append(np.linalg.norm(mid[k] - mid[q]))
            A.append(e)
            B.append(np.r_[e, e * (q in k.split("-"))])
    d = np.array(d)
    rs = lambda M: ((d - M @ np.linalg.lstsq(M, d, rcond=None)[0]) ** 2).sum()
    a, b = rs(np.array(A)), rs(np.array(B))
    print("five axes, %% of the variation: %s (paper 15.00, 3.12, 2.46, 2.18, 2.14)" % np.round(100 * s[:5] ** 2 / (s ** 2).sum(), 2))
    print("F(19,95) = %.2f (paper 2.13)" % (((a - b) / 19) / (b / 95)))


if __name__ == "__main__":
    path, what = sys.argv[1:3]
    if what == "rebuild":
        rebuild(path)
    else:
        t = Table(path)
        if what == "counts":
            counts(t)
        elif what == "trials":
            trials(t, int(sys.argv[3]))
        elif what == "score":
            score(t)
