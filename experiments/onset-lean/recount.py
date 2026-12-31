#!/usr/bin/env python3
"""Second count of experiments/onset-lean/plan.md (T-5080).

Written from the text of that plan, of the plans of T-5027, T-4582 and T-4217
and from the nine tables, by a second agent of the same model as the first
program (Claude Code, Fable 5.2).  No person recounted.  The first program
(experiments/onset-lean/lean.py with tools/onset_bench.py), its tests and any
output of it were not opened.  The loader, the tables of one listener, the
sums of a recording, the worlds, the responses and the comparisons A to G are
copied from the second program of T-5027,
experiments/onset-planted-state/recount.py, and changed in two places that
are named where they stand: the years of a set, and which of two bouts placed
on the same second comes first.  H, H2, G2 and G3, the three checks, the
verdicts, the rule "Usable" and the reading of the tables are written here.

    python3 -I experiments/onset-lean/recount.py --jobs 8
    python3 -I experiments/onset-lean/recount.py --own-seeds --jobs 8
    python3 -I experiments/onset-lean/recount.py --g2-by-name --responses "" --jobs 8

These three commands gave recount.txt.

(no option)    the seeds of the plan: 0 onward without a response, 10,000
               onward with one
--own-seeds    700,000 onward without a response and 800,000 onward with one.
               The second check and the reading of the tables are then not made.
--jobs N       processes, at most 8.  The output does not depend on N.
--worlds       some of R,U,M-,M+,Q-,Q+,M-1,M+1 (all unless given)
--responses    some of silence10,silence5,exchange (all unless given)
--null N, --planted N   studies of a cell (2,000 and 5,000 unless given)
--dump FILE    also write the numbers of every study to FILE (JSON); the
               output does not change
--g2-by-name   the other reading of "every beginning of that recording in the
               study" in G2: a recording in a week drawn twice keeps the
               seconds near the beginnings of both of its copies out.  Added
               after the two long runs.  G3 draws after G2, so its counts move
               seed for seed.  The reading of the tables is then not made.

Standard library only.  The order of random numbers in a study is that of the
plan with either seeds.  The draws of weeks of a range are random.Random(0),
as the plan of T-4217 fixes them.  Where the plans do not name a rule, the
reading chosen is named at its place below and in second-count.md.
"""
import argparse
import bisect
import calendar
import csv
import hashlib
import itertools
import json
import math
import os
import random
import sys
import time
from multiprocessing import Pool
from operator import add, mul

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
TABLES = os.path.join(ROOT, 'experiments', 'slow-listeners')
KEPT = os.path.join(ROOT, 'experiments', 'onset-planted-state', 'output.txt')
TEST = (2022, 2024)                  # the test set: every world is made of it
DEV = (2023,)                        # read for check 3 and for the reading at the end only
NBOOT = 1000
NSETS = 200
NONE = 10 ** 6                       # stands for p = 1 where a score has no case
G2_BY_NAME = False                   # see --g2-by-name
SHA = {
    '2022-bouts.csv': '878f60ef1afe452a83ef5816ed780e85558904712715928db47b3d4b824498c4',
    '2022-listeners.csv': '01e179d55243d1827a63ee76e056ce7fdfdd1058361b3facabc45f975d35ddc4',
    '2022-recordings.csv': '22ec33ad9579764df90b7f5d3177e659757175592b4c7417262e843241182fa0',
    '2023-bouts.csv': '173ab1419467840f841c5035e98b006350da9f2a594736bb25e9c401c1a4456b',
    '2023-listeners.csv': '43efac6587e6ae61284d1f19120b24bb905b542831c3fabddf20fc2ed9d9a919',
    '2023-recordings.csv': 'fdcc87b1291b2166dc0f486262f3da84774782bb155b7d290681914793d95c4d',
    '2024-bouts.csv': '65db8ffbea482673b53457f2f982d5a8b177654b8b3011293566818ab83c1c31',
    '2024-listeners.csv': '9c61016fb902dd0abf1f399e08a63284492d5b171a97932cc2da00efd3ee6e40',
    '2024-recordings.csv': '62cef8f0a606af10ee9e07f8a38aafa64662bd86eb1b370f0af50131019fa5e9',
}
WORLD_NAMES = ('R', 'U', 'M-', 'M+', 'Q-', 'Q+', 'M-1', 'M+1')
STATE_WORLDS = ('M-', 'M+', 'Q-', 'Q+', 'M-1', 'M+1')
RESPONSES = {'silence10': ('silence', 0.10), 'silence5': ('silence', 0.05),
             'exchange': ('exchange', 0.30)}
RESP_TEXT = {'silence10': 'silence at 10%', 'silence5': 'silence at 5%',
             'exchange': 'exchange at 30%'}
PLAN_STRENGTHS = {'M-': '-0.596', 'M+': '+0.511', 'Q-': '-0.396', 'Q+': '+0.411'}


def verify():
    """Stop unless all nine tables are the files of the plan."""
    for name, want in sorted(SHA.items()):
        with open(os.path.join(TABLES, name), 'rb') as f:
            if hashlib.sha256(f.read()).hexdigest() != want:
                sys.exit('%s is not the file of the plan. Nothing was run.' % name)


# ------------------------------------------------------------------ records
class Lis:
    """One listener: its clicks by step and what the comparisons read of them."""
    __slots__ = ('bearing', 'c', 'n', 'length', 'Q', 'dA', 'gate', 'gk', 'ev', 'ev2',
                 'ne2', 'x12', 'x3', 'W4', 'b4', 'cB', 'cAc')

    def __init__(self, bearing, clicks, length):
        self.bearing, self.c, self.length = bearing, clicks, length
        n = self.n = len(clicks)
        P = [0]
        P.extend(itertools.accumulate([1 if v >= 2 else 0 for v in clicks]))  # active before step k
        Q = [0]
        Q.extend(itertools.accumulate(clicks))                               # clicks before step k
        self.Q = Q
        # A: active steps among i..i+11 minus among i-12..i-1
        self.dA = ([0] * 12 + [P[i + 12] - 2 * P[i] + P[i - 12] for i in range(12, n - 11)]
                   + [0] * 12)
        self.x12 = [0] * 12 + [P[i] - P[i - 12] for i in range(12, n + 1)]
        x3 = self.x3 = [0] * 3 + [P[i] - P[i - 3] for i in range(3, n + 1)]
        # D: gate = two of i-3..i-1 active; outcome = one of i..i+2 active
        gate = self.gate = [0] * (n + 1)
        gk = self.gk = [0] * (n + 1)
        for i in range(3, n - 2):
            if x3[i] >= 2:
                gate[i] = 1
                if P[i + 3] > P[i]:
                    gk[i] = 1
        # E: |a - b| - |b - e|; E2: the same where 30 clicks or more lie before step i
        ev = self.ev = [0] * (n + 1)
        ev2 = self.ev2 = [0] * (n + 1)
        ne2 = self.ne2 = [0] * (n + 1)
        for i in range(25, n - 12):
            b = P[i] - P[i - 12]
            v = abs(P[i + 13] - P[i + 1] - b) - abs(b - P[i - 13] + P[i - 25])
            ev[i] = v
            if Q[i] >= 30:
                ev2[i] = v
                ne2[i] = 1
        # C: clicks in the four steps from k; clicks in the four steps that end before f
        self.W4 = [Q[min(k + 4, n)] - Q[k] for k in range(n + 1)]
        self.b4 = [0] * 4 + [Q[f] - Q[f - 4] for f in range(4, n + 1)]
        # cB: mean over u in [60, length-60] of the clicks in steps floor(u/5)-4 .. -1
        lo, hi = 6000, 100 * (length - 60)
        tot = 0
        k = lo // 500
        while 500 * k < hi:
            w = min(500 * k + 500, hi) - max(500 * k, lo)
            if w > 0:
                tot += w * (Q[k] - Q[k - 4])
            k += 1
        self.cB = tot / (hi - lo)
        self.cAc = {}

    def cA(self, g100):
        v = self.cAc.get(g100)
        if v is None:
            k0, ws = weights_after(g100, self.length)
            W4 = self.W4
            tot = 0
            for j, w in enumerate(ws):
                tot += w * W4[k0 + j]
            v = self.cAc[g100] = tot / (100 * (self.length - 120))
        return v


_WCACHE = {}


def weights_after(g100, length):
    """Hundredths of a second of u in [60, length-60] for which
    ceil((u + gap + 2.7) / 5) is k, for k from k0 on."""
    key = (g100, length)
    r = _WCACHE.get(key)
    if r is None:
        lo, hi = 6000, 100 * (length - 60)
        k0 = -((-(lo + g100)) // 500)
        k1 = -((-(hi + g100)) // 500)
        ws = []
        for k in range(k0, k1 + 1):
            a = max(500 * (k - 1) - g100, lo)
            b = min(500 * k - g100, hi)
            ws.append(max(0, b - a))
        r = _WCACHE[key] = (k0, ws)
    return r


def gap100(g):
    return int(round(g * 100)) + 270


def c_steps(b, g):
    """The two steps of comparison C and the gap in hundredths with the 2.7 s."""
    return math.ceil((b + g + 2.7) / 5), math.floor(b / 5), gap100(g)


def week_of(name):
    stamp = name.split('.')[1]                 # 20220202T010110Z
    t = calendar.timegm((int(stamp[0:4]), int(stamp[4:6]), int(stamp[6:8]),
                         int(stamp[9:11]), int(stamp[11:13]), int(stamp[13:15])))
    return (t // 60) // 10080


def profile2(placed, length):
    """Beginnings of bouts (begin, end, gap) laid on a recording of this length,
    in the order of begin.  Of two with the same begin the one that ends first
    comes first, as the plan of T-5027 names it under "Found after the run";
    the second program of T-5027 kept the order given.  Only C reads this,
    through the gap.  Two with the same begin and end stay in the order given.
    Returns (begs, iA, iE): the beginnings, their steps round(begin / 5), and
    the steps floor(begin / 5) of those that count for E."""
    bs = placed if len(placed) == 1 else sorted(placed, key=lambda t: (t[0], t[1]))
    counted = []
    prev = None
    for k, t in enumerate(bs):
        b = t[0]
        if (prev is None or b - prev > 90) and 60 <= b <= length - 60:
            counted.append(k)
        prev = b
    begs = [bs[k] for k in counted]
    iA = [round(t[0] / 5) for t in begs]
    iE = []
    for k in counted:
        i = math.floor(bs[k][0] / 5)
        if i < 37 or (i + 13) * 5 > length:
            continue
        for k2, (b2, e2, _g) in enumerate(bs):
            if k2 != k and math.floor(b2 / 5) <= i - 1 and math.floor(e2 / 5) >= i - 37:
                break
        else:
            iE.append(i)
    return begs, iA, iE


def vsum(cols):
    acc = cols[0]
    for c in cols[1:]:
        acc = list(map(add, acc, c))
    return acc


_SECSTEPS = {}


def secsteps(length):
    s = _SECSTEPS.get(length)
    if s is None:
        s = _SECSTEPS[length] = [round(u / 5) for u in range(60, length - 60 + 1)]
    return s


class RX:
    """Sums over the listeners of one recording, by step."""
    __slots__ = ('name', 'length', 'lis', 'nL', 'n', 'secsteps', 'SA', 'GN', 'GK', 'SE',
                 'SE2', 'NE2', 'X12', 'X3', 'SW4', 'SB4', 'cB', 'cAc', 'bucket', 'pairs',
                 'c12', 'c3', 'tkey', 'tcum', 'lean_', 'st12', 'bk3')

    def __init__(self, name, length, lis):
        self.name, self.length, self.lis = name, length, lis
        self.nL = len(lis)
        self.n = lis[0].n
        self.secsteps = secsteps(length)
        self.SA = vsum([L.dA for L in lis])
        self.GN = vsum([L.gate for L in lis])
        self.GK = vsum([L.gk for L in lis])
        self.SE = vsum([L.ev for L in lis])
        self.SE2 = vsum([L.ev2 for L in lis])
        self.NE2 = vsum([L.ne2 for L in lis])
        self.X12 = vsum([L.x12 for L in lis])
        self.X3 = vsum([L.x3 for L in lis])
        self.SW4 = vsum([L.W4 for L in lis])
        self.SB4 = vsum([L.b4 for L in lis])
        self.cB = sum(L.cB for L in lis)
        self.cAc = {}
        self.bucket = None
        self.tkey = None
        self.lean_ = None
        self.st12 = None
        self.bk3 = None

    def cA(self, g100):
        v = self.cAc.get(g100)
        if v is None:
            v = self.cAc[g100] = sum(L.cA(g100) for L in self.lis)
        return v

    def buckets(self):
        """G: for each sum of active steps in the minute before, the score of A
        at every whole second of the recording that has that sum."""
        b = self.bucket
        if b is None:
            b = self.bucket = {}
            X12, SA = self.X12, self.SA
            for j in self.secsteps:
                v = b.get(X12[j])
                if v is None:
                    b[X12[j]] = [SA[j]]
                else:
                    v.append(SA[j])
        return b

    def lean(self):
        """H and H2: the line and the plane through C against B, and against B
        and Q, over the whole seconds of the recording.  B is X12, Q is X3 and
        C is SA, each summed over the listeners."""
        v = self.lean_
        if v is None:
            ss = self.secsteps
            v = self.lean_ = fit_lean([self.X12[j] for j in ss], [self.X3[j] for j in ss],
                                      [self.SA[j] for j in ss])
        return v

    def steps12(self):
        """G2: for each B, the step of every whole second of the recording that
        has it, in the order of the second."""
        b = self.st12
        if b is None:
            b = self.st12 = {}
            X12 = self.X12
            for j in self.secsteps:
                v = b.get(X12[j])
                if v is None:
                    b[X12[j]] = [j]
                else:
                    v.append(j)
        return b

    def buckets3(self):
        """G3: for each pair (B, Q), C at every whole second of the recording
        that has both, in the order of the second."""
        b = self.bk3
        if b is None:
            b = self.bk3 = {}
            X12, X3, SA = self.X12, self.X3, self.SA
            for j in self.secsteps:
                key = (X12[j], X3[j])
                v = b.get(key)
                if v is None:
                    b[key] = [SA[j]]
                else:
                    v.append(SA[j])
        return b

    def window(self, name):
        """(sum of active steps of the window by step, its steps x listeners)."""
        if name == 'minute':
            return self.X12, 12 * self.nL
        if name == 'quarter':
            return self.X3, 3 * self.nL
        raise ValueError(name)

    def weights(self, name, beta):
        t, den = self.window(name)
        return [math.exp(beta * (t[j] / den)) for j in self.secsteps]

    def tilt(self, name, beta):
        """Running sums of the chances of the whole seconds 60 .. length-60."""
        key = (name, beta)
        if self.tkey != key:
            self.tcum = list(itertools.accumulate(self.weights(name, beta)))
            self.tkey = key
        return self.tcum


def fit_lean(B, Q, C):
    """B, Q and C at every second.  The sums of the plan as whole numbers, then
    (mean of C, mean of B, mean of Q, slope of H, b of H2, q of H2, S_BB, D).
    With S_BB = 0 the slope is 0, so the forecast of H is the mean of C.
    With D = 0, b is the slope of H and q is 0, so the forecast of H2 is that of H."""
    N = len(B)
    sB, sQ, sC = sum(B), sum(Q), sum(C)
    sBB = N * sum(v * v for v in B) - sB * sB
    sQQ = N * sum(v * v for v in Q) - sQ * sQ
    sBQ = N * sum(map(mul, B, Q)) - sB * sQ
    sBC = N * sum(map(mul, B, C)) - sB * sC
    sQC = N * sum(map(mul, Q, C)) - sQ * sC
    slope = sBC / sBB if sBB else 0.0
    D = sBB * sQQ - sBQ * sBQ
    if D > 0:
        b = (sBC * sQQ - sQC * sBQ) / D
        q = (sQC * sBB - sBC * sBQ) / D
    else:
        b, q = slope, 0.0
    return (sC / N, sB / N, sQ / N, slope, b, q, sBB, D)


def g2_values(x, i, onsets):
    """G2: C at the seconds of the recording that have the B of step i and whose
    step is 25 steps or more from every onset step given, in the order of the
    second."""
    SA = x.SA
    cand = x.steps12()[x.X12[i]]
    if len(onsets) == 1:
        return [SA[j] for j in cand if j - i >= 25 or i - j >= 25]
    return [SA[j] for j in cand if all(j - o >= 25 or o - j >= 25 for o in onsets)]


class Rec:
    __slots__ = ('name', 'table', 'length', 'week', 'bouts', 'lis', 'begs', 'iA', 'iE')


class Set:
    """A set of records: the test set, 2022 with 2024, or 2023."""

    def __init__(self, years):
        verify()
        self.years = years
        recs = self.recs = {}
        for year in years:
            with open(os.path.join(TABLES, '%d-recordings.csv' % year), newline='') as f:
                for row in csv.DictReader(f):
                    r = Rec()
                    r.name, r.table, r.length = row['recording'], year, int(row['seconds'])
                    r.week = week_of(r.name)
                    r.bouts, r.lis = [], []
                    assert r.name not in recs
                    recs[r.name] = r
            with open(os.path.join(TABLES, '%d-bouts.csv' % year), newline='') as f:
                for row in csv.DictReader(f):
                    recs[row['recording']].bouts.append(
                        (float(row['begin']), float(row['end']), float(row['gap'])))
            with open(os.path.join(TABLES, '%d-listeners.csv' % year), newline='') as f:
                for row in csv.DictReader(f):
                    if row['who'] != 'listener':
                        continue
                    r = recs[row['recording']]
                    r.lis.append(Lis(float(row['bearing']),
                                     [int(ch, 36) for ch in row['clicks_in_5s']], r.length))
        for r in recs.values():
            if r.bouts:
                assert r.length in (293, 533), r.name
                r.begs, r.iA, r.iE = profile2(sorted(r.bouts), r.length)
        # groups: table, short before long; each sorted by name
        self.groups = []
        for year in years:
            for short in (True, False):
                self.groups.append(sorted(r.name for r in recs.values() if r.table == year
                                          and r.bouts and (r.length < 400) == short))
        self.brecs, self.bidx = [], {}
        for g in self.groups:
            for nm in g:
                self.bidx[nm] = len(self.brecs)
                self.brecs.append(recs[nm])
        self.cinfo = [[c_steps(b, g) for (b, e, g) in r.begs] for r in self.brecs]
        self.rings = [[self.bidx[nm] for nm in g] for g in self.groups]
        self.ring_of = [None] * len(self.brecs)
        for ri, ring in enumerate(self.rings):
            for idx in ring:
                self.ring_of[idx] = ri
        self.rx = {}
        for r in recs.values():
            if r.lis and r.name in self.bidx:
                x = self.rx[r.name] = RX(r.name, r.length, r.lis)
                n = x.n
                assert all(L.n == n for L in r.lis), r.name
                assert x.secsteps[0] >= 12 and x.secsteps[-1] <= n - 12, r.name
                ns = len(x.secsteps)
                x.c12 = sum(x.X12[j] for j in x.secsteps) / ns      # summed over listeners
                x.c3 = sum(x.X3[j] for j in x.secsteps) / ns
                x.pairs = []
                for a in range(x.nL):
                    for b in range(a + 1, x.nL):
                        sep = abs(r.lis[a].bearing - r.lis[b].bearing) % 360.0
                        if sep > 180.0:
                            sep = 360.0 - sep
                        if sep >= 30.0:
                            x.pairs.append((a, b))
        self.lweeks = sorted({r.week for r in recs.values() if r.lis})
        by_week = {}
        for r in recs.values():
            if r.lis:
                by_week.setdefault(r.week, []).append(r.name)
        self.by_week = {w: [(self.rx.get(nm), self.bidx.get(nm, -1)) for nm in sorted(names)]
                        for w, names in by_week.items()}


# ----------------------------------------------------------------- p-values
_BOOT = {}


def boot_draws(n):
    """The plan of T-4217: random.Random(0), 1,000 lists of n numbers from randrange(n)."""
    d = _BOOT.get(n)
    if d is None:
        rng = random.Random(0)
        d = _BOOT[n] = [[rng.randrange(n) for _ in range(n)] for _ in range(NBOOT)]
    return d


def range_simple(rows):
    """rows: per-week sums of a score whose sign is the sign of the sum.
    Returns (draws at or below 0, draws at or above 0), None without a week."""
    n = len(rows)
    if n == 0:
        return None
    get = rows.__getitem__
    le = ge = 0
    for d in boot_draws(n):
        s = sum(map(get, d))
        if s <= 0:
            le += 1
        if s >= 0:
            ge += 1
    return le, ge


def range_tol(rows, tol=1e-9):
    """As range_simple for the residuals of H and H2: a sum within 1e-9 of 0
    counts on both sides.  The sum is that of the residuals of the drawn weeks,
    in steps, before it is divided by 12 times the cases."""
    n = len(rows)
    if n == 0:
        return None
    get = rows.__getitem__
    le = ge = 0
    for d in boot_draws(n):
        s = sum(map(get, d))
        if s <= tol:
            le += 1
        if s >= -tol:
            ge += 1
    return le, ge


def range_c(rows):
    """rows: per-week (A, B, cA, cB).  The score is <= 0 where A*cB <= B*cA."""
    n = len(rows)
    if n == 0:
        return None
    ga = [r[0] for r in rows].__getitem__
    gb = [r[1] for r in rows].__getitem__
    gca = [r[2] for r in rows].__getitem__
    gcb = [r[3] for r in rows].__getitem__
    le = ge = 0
    for d in boot_draws(n):
        x = sum(map(ga, d)) * sum(map(gcb, d))
        y = sum(map(gb, d)) * sum(map(gca, d))
        if x <= y:
            le += 1
        if x >= y:
            ge += 1
    return le, ge


def band(score, sets):
    """The smaller of (sets at or below the score, sets at or above it).
    A set without a case counts on both sides (note 4 of T-4217)."""
    if score is None:
        return NONE
    le = ge = 0
    for s in sets:
        if s is None:
            le += 1
            ge += 1
        else:
            if s <= score:
                le += 1
            if s >= score:
                ge += 1
    return min(le, ge)


def wilson(k, n, z=1.959963984540054):
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    den = 1 + z * z / n
    mid = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (mid - half, mid + half)


# ------------------------------------------------------------------ scoring
def score_units(units, excess):
    """units: [pos, rx, begs, iA, iE, cinfo, slot].  Per-week sums and totals."""
    wk = {}
    tot = [0, 0, 0.0, 0.0, 0]      # D listeners, D with the outcome, excess 12, excess 3, beginnings
    for un in units:
        pos, x, iA, iE, cinfo = un[0], un[1], un[3], un[4], un[5]
        acc = wk.get(pos)
        if acc is None:
            # 0 A sum, 1 A cases, 2 C A, 3 C B, 4 C cA, 5 C cB, 6 E sum, 7 E cases,
            # 8 E2 sum, 9 E2 cases
            acc = wk[pos] = [0, 0, 0, 0, 0.0, 0.0, 0, 0, 0, 0]
        nL = x.nL
        for k, i in enumerate(iA):
            s, f, g100 = cinfo[k]
            acc[0] += x.SA[i]
            acc[1] += nL
            acc[2] += x.SW4[s]
            acc[3] += x.SB4[f]
            acc[4] += x.cA(g100)
            acc[5] += x.cB
            tot[0] += x.GN[i]
            tot[1] += x.GK[i]
            if excess:
                tot[2] += x.X12[i] - x.c12
                tot[3] += x.X3[i] - x.c3
            tot[4] += 1
        for i in iE:
            acc[6] += x.SE[i]
            acc[7] += nL
            acc[8] += x.SE2[i]
            acc[9] += x.NE2[i]
    return wk, tot


def summarize(wk, tot):
    rows = [wk[p] for p in sorted(wk)]
    res = {}
    rA = [r for r in rows if r[1] > 0]
    nA = res['A_cases'] = sum(r[1] for r in rA)
    res['A_weeks'] = len(rA)
    res['A_sum'] = sum(r[0] for r in rA)
    res['A_score'] = res['A_sum'] / (12 * nA) if nA else None
    res['rA'] = range_simple([r[0] for r in rA])
    sA, sB = sum(r[2] for r in rA), sum(r[3] for r in rA)
    scA, scB = sum(r[4] for r in rA), sum(r[5] for r in rA)
    res['C_score'] = (sA / sB) / (scA / scB) - 1 if sB and scA and scB else None
    res['rC'] = range_c([(r[2], r[3], r[4], r[5]) for r in rA])
    res['D_n'] = tot[0]
    res['D_score'] = tot[1] / tot[0] if tot[0] else None
    rE = [r for r in rows if r[7] > 0]
    nE = res['E_cases'] = sum(r[7] for r in rE)
    res['E_weeks'] = len(rE)
    res['E_sum'] = sum(r[6] for r in rE)
    res['E_score'] = res['E_sum'] / (12 * nE) if nE else None
    res['rE'] = range_simple([r[6] for r in rE])
    rE2 = [r for r in rows if r[9] > 0]
    nE2 = res['E2_cases'] = sum(r[9] for r in rE2)
    res['E2_sum'] = sum(r[8] for r in rE2)
    res['E2_score'] = res['E2_sum'] / (12 * nE2) if nE2 else None
    res['rE2'] = range_simple([r[8] for r in rE2])
    res['ex12'] = tot[2] / (12 * nA) if nA else None
    res['ex3'] = tot[3] / (3 * nA) if nA else None
    res['beginnings'] = tot[4]
    return res


# ------------------------------------------------------- the tables as they are
def as_is(S):
    recs = S.recs
    weeks = sorted({r.week for r in recs.values()})
    pos_of = {w: k for k, w in enumerate(weeks)}
    units = []
    nbeg = nE_case = 0
    for idx, r in enumerate(S.brecs):
        nbeg += len(r.begs)
        x = S.rx.get(r.name)
        if x is not None:
            nE_case += len(r.iE)
            units.append([pos_of[r.week], x, r.begs, r.iA, r.iE, S.cinfo[idx], None])
    res = summarize(*score_units(units, True))
    res['beginnings_all'] = nbeg
    res['E_beginnings'] = nE_case
    return res


def measure(S):
    """The excess of the minute and of the quarter before, their ranges and the
    four fitted strengths.  Returns (lines to print, {world: beta})."""
    per_week = {}
    used = []                               # (rx, number of beginnings)
    for r in S.brecs:
        x = S.rx.get(r.name)
        if x is None or not r.begs:
            continue
        used.append((x, len(r.begs)))
        acc = per_week.setdefault(r.week, [0.0, 0.0, 0])
        for i in r.iA:
            acc[0] += x.X12[i] - x.c12
            acc[1] += x.X3[i] - x.c3
            acc[2] += x.nL
    rows = [per_week[w] for w in sorted(per_week)]
    n = len(rows)
    cases = sum(r[2] for r in rows)
    draws = boot_draws(n)
    gcase = [r[2] for r in rows].__getitem__
    dcases = [sum(map(gcase, d)) for d in draws]

    def stat(col, per):
        v = sum(r[col] for r in rows) / (per * cases)
        g = [r[col] for r in rows].__getitem__
        ds = sorted(sum(map(g, d)) / (per * dc) for d, dc in zip(draws, dcases))
        return v, ds[25], ds[974]

    def expect(name, width, beta):
        tot = 0.0
        for (x, nb) in used:
            w = x.weights(name, beta)
            t = x.X12 if width == 12 else x.X3
            c = x.c12 if width == 12 else x.c3
            tot += nb * (sum(wi * t[j] for wi, j in zip(w, x.secsteps)) / sum(w) - c)
        return tot / (width * cases)

    def fit(name, width, target):
        f_lo, f_hi = expect(name, width, -8.0), expect(name, width, 8.0)
        if not (f_lo <= target <= f_hi):
            sys.exit('An end of a range lies outside what -8 to +8 can give. Nothing was run.')
        lo, hi = -8.0, 8.0
        for _ in range(60):
            mid = (lo + hi) / 2
            if expect(name, width, mid) < target:
                lo = mid
            else:
                hi = mid
        return (lo + hi) / 2

    m12, m3 = stat(0, 12), stat(1, 3)
    betas = {'M-': fit('minute', 12, m12[1]), 'M+': fit('minute', 12, m12[2]),
             'Q-': fit('quarter', 3, m3[1]), 'Q+': fit('quarter', 3, m3[2])}
    out = ['   %d cases at %d beginnings in %d recordings and %d weeks with a case'
           % (cases, sum(nb for (_x, nb) in used), len(used), n),
           '   excess of the minute before   %+.4f   95%% range %+.4f to %+.4f' % m12,
           '   excess of the quarter before  %+.4f   95%% range %+.4f to %+.4f' % m3]
    return out, betas


# ------------------------------------------------------------------ a study
def shuffle(x, getrandbits):
    """random.shuffle of Python 3.13 written out: the same numbers, the same order."""
    for i in range(len(x) - 1, 0, -1):
        n = i + 1
        k = n.bit_length()
        j = getrandbits(k)
        while j >= n:
            j = getrandbits(k)
        x[i], x[j] = x[j], x[i]


def same_as_library():
    """Stop unless shuffle() above and the draw of G below take the numbers
    that random.shuffle and random.randrange take."""
    for size in (1, 2, 3, 60, 281):
        a, b = random.Random(size), random.Random(size)
        x, y = list(range(size)), list(range(size))
        a.shuffle(x)
        shuffle(y, b.getrandbits)
        if x != y or a.random() != b.random():
            sys.exit('shuffle() is not random.shuffle on this Python. Nothing was run.')
    a, b = random.Random(7), random.Random(7)
    for n in list(range(1, 420)) * 3:
        k = n.bit_length()
        j = b.getrandbits(k)
        while j >= n:
            j = b.getrandbits(k)
        if a.randrange(n) != j:
            sys.exit('The draw of G is not random.randrange on this Python. Nothing was run.')


def study(S, seed, world, resp):
    """world: ('R', None, None) or ('state', window, beta).
    resp: None, ('silence', share) or ('exchange', share).
    One random.Random(seed): the shuffle of every group, the weeks, one random()
    for each beginning that gets a new time, the response, 200 sets of random
    moments for B and D, 200 moves for F, 200 sets for G, then 200 sets for G2
    and 200 sets for G3.  H and H2 take no random number."""
    kind, window, beta = world
    rng = random.Random(seed)
    rnd = rng.random
    grb = rng.getrandbits
    rings, ring_of, brecs = S.rings, S.ring_of, S.brecs
    posn = [0] * len(brecs)
    orders = []
    for ring in rings:
        o = ring[:]
        shuffle(o, grb)
        orders.append(o)
        for k, idx in enumerate(o):
            posn[idx] = k
    nw = len(S.lweeks)
    drawn = [S.lweeks[rng.randrange(nw)] for _ in range(nw)]
    seen = {}
    slots = []                              # [pos, rx, idx, m]: recordings with a listener, in a group
    for pos, w in enumerate(drawn):
        m = seen.get(w, 0) + 1
        seen[w] = m
        for (x, idx) in S.by_week[w]:
            if idx >= 0:
                slots.append([pos, x, idx, m])
    units = []
    for sl in slots:
        pos, x, idx, m = sl
        o = orders[ring_of[idx]]
        n = len(o)
        if m % n == 0:
            continue                        # a ring of one, or m a multiple of the ring: no bouts
        d = o[(posn[idx] + m) % n]
        r = brecs[d]
        if not r.begs:
            continue
        if kind == 'state':
            cum = x.tilt(window, beta)
            last = len(cum) - 1
            total = cum[last]
            placed = []
            for (b, e, g) in r.begs:
                u = 60 + min(bisect.bisect_right(cum, rnd() * total), last)
                placed.append((u, u + e - b, g))
            begs, iA, iE = profile2(placed, x.length)
            units.append([pos, x, begs, iA, iE, [c_steps(b, g) for (b, e, g) in begs], sl])
        else:
            units.append([pos, x, r.begs, r.iA, r.iE, S.cinfo[d], sl])

    # the response: the state was read before it, every comparison reads after it
    if resp is not None:
        rkind, share = resp
        for un in units:
            x = un[1]
            lis = x.lis
            n = x.n
            new = None
            if rkind == 'silence':
                for (b, e, g) in un[2]:
                    f = math.floor(b / 5)
                    hi = min(f + 13, n)
                    for li in range(x.nL):
                        if rnd() < share:
                            if new is None:
                                new = [None] * x.nL
                            c = new[li]
                            if c is None:
                                c = new[li] = lis[li].c[:]
                            for k in range(f, hi):
                                c[k] = 0
            elif x.pairs:
                pairs = x.pairs
                for (b, e, g) in un[2]:
                    f = math.floor(b / 5)
                    hi = min(f + 13, n)
                    v = rnd()
                    pa, pb = pairs[rng.randrange(len(pairs))]
                    if v < share:
                        if new is None:
                            new = [None] * x.nL
                        if new[pa] is None:
                            new[pa] = lis[pa].c[:]
                        if new[pb] is None:
                            new[pb] = lis[pb].c[:]
                        ca, cb = new[pa], new[pb]
                        ca[f:hi], cb[f:hi] = cb[f:hi], ca[f:hi]
            if new is not None:
                px = RX(x.name, x.length,
                        [lis[li] if new[li] is None else Lis(lis[li].bearing, new[li], x.length)
                         for li in range(x.nL)])
                un[1] = px
                un[6][1] = px               # F reads the same records

    res = summarize(*score_units(units, resp is None))
    nA = res['A_cases']

    # H and H2: the residual of every beginning against the line and the plane
    # of its recording, fitted on the records with the response in them, summed
    # by week of the study.  The weeks are those with a case of A.
    hw = {}
    for un in units:
        iA = un[3]
        if not iA:
            continue
        x = un[1]
        mC, mB, mQ, slope, hb, hq, _sBB, _D = x.lean()
        acc = hw.get(un[0])
        if acc is None:
            acc = hw[un[0]] = [0.0, 0.0]
        SA, X12, X3 = x.SA, x.X12, x.X3
        for i in iA:
            c, db = SA[i] - mC, X12[i] - mB
            acc[0] += c - slope * db
            acc[1] += c - hb * db - hq * (X3[i] - mQ)
    hrows = [hw[p] for p in sorted(hw)]
    assert len(hrows) == res['A_weeks']
    rH = range_tol([r[0] for r in hrows])
    rH2 = range_tol([r[1] for r in hrows])
    H_score = sum(r[0] for r in hrows) / (12 * nA) if nA else None
    H2_score = sum(r[1] for r in hrows) / (12 * nA) if nA else None

    # B and D: 200 sets of random moments, one time for each beginning
    live = [(un[1].length - 120, un[1].SA, un[1].GN, un[1].GK, len(un[3])) for un in units]
    setsB, setsD = [], []
    for _ in range(NSETS):
        sB = n_ = k_ = 0
        for (span, SA, GN, GK, nb) in live:
            for _b in range(nb):
                i = round((60 + span * rnd()) / 5)
                sB += SA[i]
                n_ += GN[i]
                k_ += GK[i]
        setsB.append(sB)
        setsD.append(k_ / n_ if n_ else None)
    mB = band(res['A_sum'] if nA else None, setsB)
    mD = band(res['D_score'], setsD)

    # F: the bouts of the whole set moved anew, rings of the whole group, the
    # bouts at their own times, the weeks of the study kept
    posn2 = [0] * len(brecs)
    setsFA, setsFE, setsFE2 = [], [], []
    for _ in range(NSETS):
        orders2 = []
        for ring in rings:
            o = ring[:]
            shuffle(o, grb)
            orders2.append(o)
            for k, idx in enumerate(o):
                posn2[idx] = k
        sa = na = se = ne = s2 = n2 = 0
        for (pos, x, idx, m) in slots:
            o = orders2[ring_of[idx]]
            n = len(o)
            if m % n == 0:
                continue
            r = brecs[o[(posn2[idx] + m) % n]]
            nL = x.nL
            if r.iA:
                SA = x.SA
                for i in r.iA:
                    sa += SA[i]
                na += nL * len(r.iA)
            if r.iE:
                SE, SE2, NE2 = x.SE, x.SE2, x.NE2
                for i in r.iE:
                    se += SE[i]
                    s2 += SE2[i]
                    n2 += NE2[i]
                ne += nL * len(r.iE)
        setsFA.append(sa / na if na else None)
        setsFE.append(se / ne if ne else None)
        setsFE2.append(s2 / n2 if n2 else None)
    mFA = band(res['A_sum'] / nA if nA else None, setsFA)
    mFE = band(res['E_sum'] / res['E_cases'] if res['E_cases'] else None, setsFE)
    mFE2 = band(res['E2_sum'] / res['E2_cases'] if res['E2_cases'] else None, setsFE2)

    # G: the score of A at moments that the listeners left equally busy.  Each
    # beginning takes one randrange over its whole seconds in their order.
    gl = []
    for un in units:
        x = un[1]
        bk = x.buckets()
        X12 = x.X12
        for i in un[3]:
            vals = bk[X12[i]]
            gl.append((vals, len(vals), len(vals).bit_length()))
    setsG = []
    for _ in range(NSETS):
        s = 0
        for (vals, n, k) in gl:         # randrange(n) written out, see same_as_library
            j = grb(k)
            while j >= n:
                j = grb(k)
            s += vals[j]
        setsG.append(s)
    mG = band(res['A_sum'] if nA else None, setsG)

    # G2: as G, from the seconds whose step is 25 steps or more from the onset
    # step of every beginning of the recording in the study.  "The recording in
    # the study" is the unit: a recording in a week drawn twice is two units,
    # each with its own bouts and its own response.  A beginning without such a
    # second is left out of the score and of every set and takes no number.
    gl = []
    g2_sum = g2_cases = g2_begs = 0
    by_name = None
    if G2_BY_NAME:                      # the other reading: every copy of the recording
        by_name = {}
        for un in units:
            by_name.setdefault(un[1].name, []).extend(un[3])
    for un in units:
        x = un[1]
        iA = un[3]
        ons = iA if by_name is None else by_name[x.name]
        for i in iA:
            vals = g2_values(x, i, ons)
            if vals:
                gl.append((vals, len(vals), len(vals).bit_length()))
                g2_sum += x.SA[i]
                g2_cases += x.nL
                g2_begs += 1
    setsG2 = []
    for _ in range(NSETS):
        s = 0
        for (vals, n, k) in gl:         # randrange(n) written out
            j = grb(k)
            while j >= n:
                j = grb(k)
            s += vals[j]
        setsG2.append(s)
    mG2 = band(g2_sum if gl else None, setsG2)      # no beginning left: p = 1

    # G3: as G, from the seconds with the B and the Q of the onset step
    gl = []
    for un in units:
        x = un[1]
        bk = x.buckets3()
        X12, X3 = x.X12, x.X3
        for i in un[3]:
            vals = bk[(X12[i], X3[i])]
            gl.append((vals, len(vals), len(vals).bit_length()))
    setsG3 = []
    for _ in range(NSETS):
        s = 0
        for (vals, n, k) in gl:
            j = grb(k)
            while j >= n:
                j = grb(k)
            s += vals[j]
        setsG3.append(s)
    mG3 = band(res['A_sum'] if nA else None, setsG3)

    def mrange(r):
        return NONE if r is None else min(r)

    mA, mC = mrange(res['rA']), mrange(res['rC'])
    rule_reaction = mA <= 25 and mB <= 5              # p of A <= .05, p of B <= .05 as T-4217 counted
    rule_drop = (res['rC'] is not None and res['C_score'] is not None
                 and res['rC'][1] <= 25 and res['C_score'] <= -0.094)
    return (mA, mB, mC, mD, mrange(res['rE']), mrange(res['rE2']), mFA, mFE, mFE2, mG,
            rule_reaction, rule_drop,
            res['A_score'], res['C_score'], res['D_score'], res['E_score'], res['E2_score'],
            nA, res['beginnings'], res['E_cases'], res['ex12'], res['ex3'],
            mrange(rH), mrange(rH2), mG2, mG3, H_score, H2_score, g2_cases, g2_begs)


# ------------------------------------------------------------------- lines
# name, index in the result of a study, how its number becomes p, index of its mean score
#   'range': p = 2m / 1000         found at p <= .05 where m <= 25
#   'band':  p = 2(m + 1) / 201    found where m <= 4   (the score as one more set)
#   'rule':  a rule of a page, true or false
LINES = [('A', 0, 'range', 12), ('B', 1, 'band', None), ('C', 2, 'range', 13),
         ('D', 3, 'band', 14), ('E', 4, 'range', 15), ('E2', 5, 'range', 16),
         ('F score of A', 6, 'band', None), ('F score of E', 7, 'band', None),
         ('F score of E2', 8, 'band', None), ('G', 9, 'band', None),
         ('rule "a reaction"', 10, 'rule', None), ('rule "a drop is seen"', 11, 'rule', None),
         ('H', 22, 'range', 26), ('H2', 23, 'range', 27), ('G2', 24, 'band', None),
         ('G3', 25, 'band', None)]
LINE = {ln[0]: ln for ln in LINES}
TWELVE = [ln[0] for ln in LINES[:12]]            # the twelve lines of T-5027, in its order
NEW = ['H', 'H2', 'G2', 'G3']
SHOWN = ['H', 'H2', 'G2', 'G3', 'A', 'B', 'D', 'G']
AT05 = {'range': 25, 'band': 4}


def p_of(how, m):
    if how == 'range':
        return min(1.0, 2 * m / 1000)
    return min(1.0, 2 * (m + 1) / 201)


def found05(results, name):
    """For every study: found as a page would call it, p <= .05."""
    _n, idx, how, _s = LINE[name]
    if how == 'rule':
        return [bool(r[idx]) for r in results]
    lim = AT05[how]
    return [r[idx] <= lim for r in results]


def cutoff(nulls, name):
    """The largest p among the studies of the world with nothing there at which
    at most 5% of them are found.  As the number m behind p; None where the
    smallest p already holds more than 5%."""
    idx = LINE[name][1]
    vals = sorted(r[idx] for r in nulls)
    n0 = len(vals)
    cut = None
    for v in sorted(set(vals)):
        if 20 * bisect.bisect_right(vals, v) <= n0:
            cut = v
        else:
            break
    return cut


def mean(results, idx):
    v = [r[idx] for r in results if r[idx] is not None]
    return sum(v) / len(v) if v else float('nan')


def pct(k, n):
    return 100 * k / n


def pairs_count(here, there):
    """Study by study: (found here, found there, gained, lost, differ, side).
    Nothing gained and nothing lost is no difference."""
    g = sum(1 for a, b in zip(here, there) if a and not b)
    l = sum(1 for a, b in zip(here, there) if b and not a)
    differ = (g + l) > 0 and abs(g - l) > 3 * math.sqrt(g + l)
    return sum(here), sum(there), g, l, differ, ((1 if g > l else -1) if differ else 0)


def word(differ, side):
    return ('DIFFER, ' + ('more' if side > 0 else 'fewer')) if differ else 'no difference'


def cell_text(rname):
    return 'nothing there' if rname is None else RESP_TEXT[rname]


def report_cell(data, wname, rname, wtext, seeds):
    results = data[(wname, rname)]
    nulls = data.get((wname, None))
    n = len(results)
    print('== %s, %s: %d studies, seeds %d to %d. %s'
          % (wname, cell_text(rname), n, seeds[0], seeds[-1], wtext))
    cases = sum(r[17] for r in results)
    begs = sum(r[18] for r in results)
    print('   mean cases of A %.1f at %.1f beginnings. G2 keeps %.1f%% of the cases and %.1f%% of'
          ' the beginnings (all studies together); %d studies leave it none'
          % (cases / n, begs / n, pct(sum(r[28] for r in results), cases) if cases else 0.0,
             pct(sum(r[29] for r in results), begs) if begs else 0.0,
             sum(1 for r in results if r[29] == 0)))
    print('   %-4s %11s %7s %-16s %-10s  %-34s %s'
          % ('', 'p <= .05', 'share', 'Wilson 95%', 'mean score',
             "at the world's own 5%: cut-off, found", 'found with the score below 0'))
    for name in SHOWN:
        _n, idx, how, sc = LINE[name]
        f = found05(results, name)
        k = sum(f)
        lo, hi = wilson(k, n)
        line = '   %-4s %5d/%-5d %6.2f%% (%5.2f to %5.2f)' % (name, k, n, pct(k, n), 100 * lo,
                                                             100 * hi)
        line += ' %-10s ' % ('%+.4f' % mean(results, sc) if sc is not None else '')
        if name in ('H', 'H2'):
            cut = cutoff(nulls, name) if nulls is not None else None
            if cut is None:
                own = '-'
            else:
                kt = sum(1 for r in results if r[idx] <= cut)
                own = 'p <= %.3f, %d/%d, %.2f%%' % (p_of(how, cut), kt, n, pct(kt, n))
            below = sum(1 for r, ff in zip(results, f) if ff and r[sc] is not None and r[sc] < 0)
            line += ' %-34s %d of %d' % (own, below, k)
        print(line.rstrip())
    sys.stdout.flush()


def report_against_u(data, wname, rname):
    cell, ucell = data[(wname, rname)], data[('U', rname)]
    print('== %s against U, %s: study by study, %d pairs of studies with the same seed'
          % (wname, cell_text(rname), len(cell)))
    print('   gained: found in %s and not in U; lost: the reverse; they differ if'
          ' |gained - lost| > 3 x sqrt(gained + lost)' % wname)
    print('   %-4s %6s %6s %7s %6s %9s  %s' % ('', 'here', 'in U', 'gained', 'lost', '3 x sqrt',
                                             'study by study'))
    for name in SHOWN:
        kh, ku, g, l, differ, side = pairs_count(found05(cell, name), found05(ucell, name))
        print('   %-4s %6d %6d %7d %6d %9.1f  %s' % (name, kh, ku, g, l, 3 * math.sqrt(g + l),
                                                    word(differ, side)))
    sys.stdout.flush()


# ------------------------------------------------------------------ checks
def check_one(S):
    r = as_is(S)
    print('== check 1: the tables as they are, every bout in its own recording (test set)')
    print('   A  %d cases at %d beginnings in %d weeks, score %+.4f'
          % (r['A_cases'], r['beginnings_all'], r['A_weeks'], r['A_score']))
    print('   C  %+.4f' % r['C_score'])
    print('   D  %d listeners, %.4f' % (r['D_n'], r['D_score']))
    print('   E  %d cases at %d beginnings in %d weeks, score %+.4f'
          % (r['E_cases'], r['E_beginnings'], r['E_weeks'], r['E_score']))
    print('   E2 %d cases, score %+.4f' % (r['E2_cases'], r['E2_score']))
    got = (r['A_cases'], r['beginnings_all'], r['A_weeks'], round(r['A_score'], 3),
           round(r['C_score'], 3), r['D_n'], round(r['D_score'], 3), r['E_cases'],
           r['E_beginnings'], r['E_weeks'], round(r['E_score'], 4), r['E2_cases'],
           round(r['E2_score'], 4))
    want = (1047, 512, 54, -0.010, -0.103, 275, 0.713, 611, 246, 47, -0.0124, 514, -0.0292)
    print('   the plan: %s' % (want,))
    print('   here:     %s' % (got,))
    ok = got == want
    print('   check 1 %s' % ('came out' if ok else 'DID NOT COME OUT'))
    return ok


KEPT_LEADS = ['A ', 'B ', 'C ', 'D ', 'E ', 'E2 ', 'F   score of A ', 'F   score of E ',
              'F   score of E2 ', 'G ', '    rule of T-2038', '    rule of T-3274']


def kept_counts():
    """The studies at p <= .05 of the twelve lines of T-5027 in its kept output,
    for every cell that the file has.  Nothing else of the file is used."""
    with open(KEPT) as f:
        lines = f.read().split('\n')
    out = {}
    hits = [k for k, ln in enumerate(lines)
            if ln.startswith('Nothing there. Studies at p <= .05 of 2000, seeds 0 to 1999')]
    if len(hits) == 1:
        for ln in lines[hits[0] + 2:hits[0] + 18]:
            parts = ln.split()
            if parts and parts[0] in WORLD_NAMES and len(parts) >= 13:
                out[(parts[0], None)] = [int(v) for v in parts[1:13]]
    for rname, text in RESP_TEXT.items():
        for w in WORLD_NAMES:
            head = '%s, world %s: 5000 studies, seeds 10000 to 14999' % (text, w)
            hits = [k for k, ln in enumerate(lines) if ln == head]
            if len(hits) != 1:
                continue
            rows = lines[hits[0] + 2:hits[0] + 14]
            if len(rows) != 12 or not all(r.startswith(lead) for r, lead in zip(rows, KEPT_LEADS)):
                continue
            out[(w, rname)] = [int(r.split('|')[1].split()[0]) for r in rows]
    return out


def check_two(data, sized):
    """True: all 32 cells are the same.  False: a cell that was run differs.
    None: not made, or made for some cells only and those are the same."""
    print('== check 2: the studies at p <= .05 of the twelve lines of T-5027 in every cell,'
          ' against its kept output.txt')
    if not sized:
        print('   not made: it needs the seeds of the plan, 2,000 studies without a response and'
              ' 5,000 with one in a cell')
        return None
    kept = kept_counts()
    ok_all = True
    missing = 0
    ncells = ncounts = 0
    print('   order of the numbers: A B C D E E2 F:A F:E F:E2 G "a reaction" "a drop is seen"')
    for rname in (None, 'silence10', 'silence5', 'exchange'):
        for w in WORLD_NAMES:
            label = '%-4s %-15s' % (w, cell_text(rname))
            if (w, rname) not in data:
                print('   %s not run' % label)
                missing += 1
                continue
            if (w, rname) not in kept:
                print('   %s no such block in the kept output' % label)
                ok_all = False
                continue
            mine = [sum(found05(data[(w, rname)], name)) for name in TWELVE]
            ok = mine == kept[(w, rname)]
            ok_all = ok_all and ok
            ncells += 1
            ncounts += sum(1 for a, b in zip(mine, kept[(w, rname)]) if a == b)
            print('   %s %s   here: %s' % (label, 'the same ' if ok else 'DIFFERENT',
                                           ' '.join('%4d' % v for v in mine)))
            if not ok:
                print('   %s %s   kept: %s' % ('', ' ' * 24, ' '.join('%4d' % v
                                                                    for v in kept[(w, rname)])))
    print('   %d of %d counts in %d cells are the same' % (ncounts, 12 * ncells, ncells))
    if not ok_all:
        print('   check 2 DID NOT COME OUT')
        return False
    if missing:
        print('   check 2 is not made whole: %d of 32 cells were not run. The cells that were run'
              ' are the same' % missing)
        return None
    print('   check 2 came out')
    return True


def check_three(sets):
    """Every recording with a listener, of all three years, the records as they
    are: the residuals of H over the seconds sum to 0, and so do the residuals
    times B; for H2 also the residuals times Q.  Reads no beginning."""
    print('== check 3: the residuals of H and of H2 over the seconds of every recording, the'
          ' tables as they are, all three years')
    worst = [0.0] * 5
    nrec = flat = flat2 = 0
    for S in sets:
        for name in sorted(S.rx):
            x = S.rx[name]
            mC, mB, mQ, slope, b, q, sBB, D = x.lean()
            nrec += 1
            flat += sBB == 0
            flat2 += D == 0
            t = [0.0] * 5
            for j in x.secsteps:
                Bj, Qj, Cj = x.X12[j], x.X3[j], x.SA[j]
                r1 = Cj - (mC + slope * (Bj - mB))
                r2 = Cj - (mC + b * (Bj - mB) + q * (Qj - mQ))
                t[0] += r1
                t[1] += r1 * Bj
                t[2] += r2
                t[3] += r2 * Bj
                t[4] += r2 * Qj
            worst = [max(a, abs(v)) for a, v in zip(worst, t)]
    print('   %d recordings with a listener (a recording without one has no B and no C);'
          ' S_BB = 0 in %d of them, D = 0 in %d' % (nrec, flat, flat2))
    print('   the largest sum, without its sign: H residuals %.2e, times B %.2e; H2 residuals'
          ' %.2e, times B %.2e, times Q %.2e' % tuple(worst))
    ok = all(v <= 1e-6 for v in worst)
    print('   check 3 %s (each within 1e-6)' % ('came out' if ok else 'DID NOT COME OUT'))
    return ok


def fraction_fit(B, Q, C, use_q):
    """Least squares of C on (1, B) or on (1, B, Q), by the normal equations in
    whole fractions.  Returns the list of forecasts, None where the equations
    have no single answer.  Used by selfcheck() only."""
    from fractions import Fraction
    cols = [[Fraction(1)] * len(B), [Fraction(v) for v in B]]
    if use_q:
        cols.append([Fraction(v) for v in Q])
    k = len(cols)
    M = [[sum(a * b for a, b in zip(cols[r], cols[c])) for c in range(k)]
         + [sum(a * Fraction(y) for a, y in zip(cols[r], C))] for r in range(k)]
    for c in range(k):
        piv = next((r for r in range(c, k) if M[r][c] != 0), None)
        if piv is None:
            return None
        M[c], M[piv] = M[piv], M[c]
        M[c] = [v / M[c][c] for v in M[c]]
        for r in range(k):
            if r != c and M[r][c] != 0:
                M[r] = [a - M[r][c] * b for a, b in zip(M[r], M[c])]
    coef = [M[r][k] for r in range(k)]
    return [sum(coef[c] * cols[c][s] for c in range(k)) for s in range(len(B))]


def selfcheck():
    """Stop unless H and H2 give, on made-up records, the least squares done by
    hand and by another way of arithmetic."""
    bad = 'H or H2 is not the least squares of the plan on a made-up record. Nothing was run.'
    # By hand.  Four seconds with (B, Q, C) = (0,0,2) (1,0,2) (0,1,-3) (1,1,1):
    # N = 4, sums: B 2, Q 2, C 2, BB 2, QQ 2, BQ 1, BC 3, QC -2.
    # S_BB = 4, S_QQ = 4, S_BQ = 0, S_BC = 8, S_QC = -12, D = 16.
    # H: slope 8/4 = 2, forecasts 0.5 + 2(B - 0.5) = -0.5 1.5 -0.5 1.5,
    #    residuals 2.5 0.5 -2.5 -0.5.
    # H2: b = 32/16 = 2, q = -48/16 = -3, forecasts 1 3 -2 0, residuals 1 -1 -1 1.
    B, Q, C = [0, 1, 0, 1], [0, 0, 1, 1], [2, 2, -3, 1]
    mC, mB, mQ, slope, b, q, sBB, D = fit_lean(B, Q, C)
    r1 = [c - (mC + slope * (x - mB)) for x, c in zip(B, C)]
    r2 = [c - (mC + b * (x - mB) + q * (y - mQ)) for x, y, c in zip(B, Q, C)]
    if (sBB, D, slope, b, q) != (4, 16, 2.0, 2.0, -3.0) or r1 != [2.5, 0.5, -2.5, -0.5] \
            or r2 != [1.0, -1.0, -1.0, 1.0]:
        sys.exit(bad)
    # By hand.  Q = B, so D = 0 and H2 is H: (0,0,1) (1,1,1) (2,2,4), S_BB = 6,
    # S_BC = 9, slope 1.5, forecasts 0.5 2 3.5, residuals 0.5 -1 0.5.
    B, Q, C = [0, 1, 2], [0, 1, 2], [1, 1, 4]
    mC, mB, mQ, slope, b, q, sBB, D = fit_lean(B, Q, C)
    if (sBB, D, slope, b, q, mC, mB) != (6, 0, 1.5, 1.5, 0.0, 2.0, 1.0):
        sys.exit(bad)
    # By hand.  B the same everywhere: the forecast is the mean of C.
    if fit_lean([3, 3, 3], [0, 1, 2], [1, 2, 6])[:6] != (3.0, 3.0, 1.0, 0.0, 0.0, 0.0):
        sys.exit(bad)
    # A made-up recording of 293 s with three listeners.  B, Q and C counted
    # from the clicks as the plan words them, the seconds as the plan words
    # them, and the line and the plane from the normal equations in fractions.
    rng = random.Random(20261230)
    clicks = []
    for _l in range(3):
        row, on = [], False
        for _k in range(59):
            if rng.random() < 0.2:
                on = not on
            row.append(rng.randrange(2, 9) if on and rng.random() < 0.8 else rng.randrange(0, 2))
        clicks.append(row)
    x = RX('made-up', 293, [Lis(0.0, row, 293) for row in clicks])

    def act(lo, hi):
        return sum(1 for row in clicks for k in range(lo, hi + 1) if row[k] >= 2)

    steps = [round(u / 5) for u in range(60, 293 - 60 + 1)]
    Bs = [act(j - 12, j - 1) for j in steps]
    Qs = [act(j - 3, j - 1) for j in steps]
    Cs = [act(j, j + 11) - act(j - 12, j - 1) for j in steps]
    if len(steps) != 174 or steps != x.secsteps or Bs != [x.X12[j] for j in steps] \
            or Qs != [x.X3[j] for j in steps] or Cs != [x.SA[j] for j in steps]:
        sys.exit(bad)
    mC, mB, mQ, slope, b, q, sBB, D = x.lean()
    f1, f2 = fraction_fit(Bs, Qs, Cs, False), fraction_fit(Bs, Qs, Cs, True)
    if f1 is None or f2 is None or sBB == 0 or D == 0:
        sys.exit(bad)
    for s, j in enumerate(steps):
        if abs(mC + slope * (x.X12[j] - mB) - float(f1[s])) > 1e-9 \
                or abs(mC + b * (x.X12[j] - mB) + q * (x.X3[j] - mQ) - float(f2[s])) > 1e-9:
            sys.exit(bad)
    # the two bands on the same record, with beginnings at steps 14 and 40
    onsets = [14, 40]
    for i in onsets:
        want2 = [x.SA[j] for j in steps
                 if act(j - 12, j - 1) == act(i - 12, i - 1) and all(abs(j - o) >= 25 for o in onsets)]
        want3 = [x.SA[j] for j in steps if act(j - 12, j - 1) == act(i - 12, i - 1)
                 and act(j - 3, j - 1) == act(i - 3, i - 1)]
        if g2_values(x, i, onsets) != want2 or x.buckets3()[(x.X12[i], x.X3[i])] != want3 \
                or x.SA[i] not in want3:
            sys.exit('G2 or G3 does not draw from the seconds of the plan on a made-up record.'
                     ' Nothing was run.')


# ----------------------------------------------------- the seconds of G2 and G3
def plan_counts(S, label, want=None):
    """How many seconds G2 and G3 can draw from on the tables as they are.
    Reads no score."""
    cases = left_cases = begs = left_begs = short = short_left = 0
    n2, n3, nG, own3, near3, ownG, nearG = [], [], [], [], [], [], []
    for r in S.brecs:
        x = S.rx.get(r.name)
        if x is None:
            continue
        for i in r.iA:
            begs += 1
            cases += x.nL
            short += x.length < 400
            v2 = g2_values(x, i, r.iA)
            n2.append(len(v2))
            if v2:
                left_begs += 1
                left_cases += x.nL
                short_left += x.length < 400
            cG = [j for j in x.secsteps if x.X12[j] == x.X12[i]]
            c3 = [j for j in cG if x.X3[j] == x.X3[i]]
            nG.append(len(cG))
            n3.append(len(c3))
            ownG.append(sum(1 for j in cG if j == i) / len(cG))
            nearG.append(sum(1 for j in cG if abs(j - i) <= 12) / len(cG))
            own3.append(sum(1 for j in c3 if j == i) / len(c3))
            near3.append(sum(1 for j in c3 if abs(j - i) <= 12) / len(c3))
    s3, s2, sG = sorted(n3), sorted(n2), sorted(nG)

    def med(s):
        return '%d' % s[len(s) // 2] if len(s) % 2 else '%d and %d' % (s[len(s) // 2 - 1],
                                                                   s[len(s) // 2])

    print('   %s: %d cases at %d beginnings with a listener, %d of them in the short recordings'
          % (label, cases, begs, short))
    print('      G2 keeps %d of %d cases at %d of %d beginnings, %d of the %d in the short'
          ' recordings; the middle beginning that it keeps has %s seconds to draw from'
          % (left_cases, cases, left_begs, begs, short_left, short,
             med([v for v in s2 if v])))
    print('      G3: the middle beginning has %s seconds to draw from, %d of %d have 5 or fewer;'
          ' on average %.1f%% of the seconds of a beginning lie in its own step and %.1f%% within'
          ' 12 steps of it' % (med(s3), sum(1 for v in s3 if v <= 5), begs,
                               100 * sum(own3) / begs, 100 * sum(near3) / begs))
    print('      G:  the middle beginning has %s seconds; %.1f%% in its own step, %.1f%% within'
          ' 12 steps' % (med(sG), 100 * sum(ownG) / begs, 100 * sum(nearG) / begs))
    if want is not None:
        got = (left_cases, cases, left_begs, begs, short_left, short, s3[len(s3) // 2 - 1],
               s3[len(s3) // 2], sum(1 for v in s3 if v <= 5))
        same = got[:6] == want[:6] and want[6] in got[6:8] and got[8] == want[7]
        print('      the plan prints 299 of 559 cases at 119 of 210 beginnings, 7 of 40, a median'
              ' of 15 and 60 of 210: %s' % ('the same' if same else 'DIFFERENT'))
        return same
    return None


def every_second(S):
    """No rule of the plan.  Every whole second of every recording with a
    listener is taken in turn as the only beginning of its recording, the
    records as they are.  For each band: C at that second minus the mean of C
    over the seconds that the band may draw for it.  For H and H2: the
    residual.  A comparison that takes a beginning placed evenly for one more
    of its own moments gives 0 here.  Reads no beginning."""
    tot = {c: 0.0 for c in ('G', 'G2', 'G3', 'H', 'H2')}
    cases = cases2 = secs = secs2 = 0
    below = above = 0
    for name in sorted(S.rx):
        x = S.rx[name]
        mC, mB, mQ, slope, b, q, _sBB, _D = x.lean()
        bk, bk3 = x.buckets(), x.buckets3()
        for i in x.secsteps:
            c = x.SA[i]
            secs += 1
            cases += x.nL
            v = bk[x.X12[i]]
            tot['G'] += c - sum(v) / len(v)
            v = bk3[(x.X12[i], x.X3[i])]
            tot['G3'] += c - sum(v) / len(v)
            tot['H'] += c - (mC + slope * (x.X12[i] - mB))
            tot['H2'] += c - (mC + b * (x.X12[i] - mB) + q * (x.X3[i] - mQ))
            v = g2_values(x, i, [i])
            if v:
                d = c - sum(v) / len(v)
                tot['G2'] += d
                secs2 += 1
                cases2 += x.nL
                below += d < 0
                above += d > 0
    print('== beside the plan, and no rule of it: every whole second of every recording taken in'
          ' turn as the only beginning of its recording')
    print('   The test set, the records as they are; no beginning is read. %d seconds in %d'
          ' recordings with a listener.' % (secs, len(S.rx)))
    print('   C at the second minus the mean of C over the seconds that the band may draw for it,'
          ' summed and divided by 12 x the cases, which is the unit of the score of A:')
    print('      G  %+.4f    G3 %+.4f    (residuals of H %+.4f, of H2 %+.4f)'
          % (tot['G'] / (12 * cases), tot['G3'] / (12 * cases), tot['H'] / (12 * cases),
             tot['H2'] / (12 * cases)))
    print('      G2 %+.4f over the %d seconds (%.1f%%) that it keeps; C is below the mean of its'
          ' moments at %d of them and above at %d'
          % (tot['G2'] / (12 * cases2), secs2, pct(secs2, secs), below, above))
    print('   So G2 expects a beginning placed evenly, with nothing there, to lie below its own'
          ' moments by that much.')
    sys.stdout.flush()


# ---------------------------------------------------------------- verdicts
def verdicts(data):
    """The six expectations by the rules of the plan.  Returns for each of the
    four comparisons whether it came out in 1, 2 and 3 as far as they name it,
    and where it did not."""
    print('== the expectations of the plan, by its rules')
    print('   ("found" is p <= .05; "differs" is the count study by study against the same cell'
          ' in U; a cell that was not run counts against)')
    fails = {c: [] for c in NEW}          # (expectation, world) that count against

    def count(w, rname, c):
        cell = data.get((w, rname))
        return None if cell is None else sum(found05(cell, c))

    def versus_u(w, rname, c):
        cell, ucell = data.get((w, rname)), data.get(('U', rname))
        if cell is None or ucell is None:
            return None
        return pairs_count(found05(cell, c), found05(ucell, c))

    def size(w, rname):
        cell = data.get((w, rname))
        return len(cell) if cell is not None else 0

    def level_ok(k, n):                   # 80 to 140 of 2,000
        return k is not None and 25 * k >= n and 100 * k <= 7 * n

    def high_ok(k, n):                    # at most 140 of 2,000
        return k is not None and 100 * k <= 7 * n

    # 1
    ok1, rows = True, []
    for c in NEW:
        for w in ('R', 'U'):
            k, n = count(w, None, c), size(w, None)
            good = level_ok(k, n)
            ok1 = ok1 and good
            if not good:
                fails[c].append(('1', w))
            rows.append('%s in %s: %s of %d%s' % (c, w, k, n, '' if good else ' (AGAINST)'))
    print('   1. The level. With nothing there each of the four is found in 80 to 140 of 2,000'
          ' studies in R and in U: %s' % ('COMES OUT' if ok1 else 'DOES NOT COME OUT'))
    for r in rows:
        print('        ' + r)

    def keeps_rate(n_exp, cells):
        ok, rows = True, []
        for (c, w) in cells:
            got, n = versus_u(w, None, c), size(w, None)
            if got is None:
                ok = False
                fails[c].append((n_exp, w))
                rows.append('%s in %s: not run (AGAINST)' % (c, w))
                continue
            kh, ku, g, l, differ, side = got
            good = (not differ) and high_ok(kh, n)
            ok = ok and good
            if not good:
                fails[c].append((n_exp, w))
            rows.append('%s in %s: %d of %d against %d in U, gained %d lost %d, %s%s%s'
                        % (c, w, kh, n, ku, g, l,
                           'differs' if differ else 'does not differ',
                           '' if high_ok(kh, n) else ', above 140 of 2,000',
                           '' if good else ' (AGAINST)'))
        return ok, rows

    # 2
    ends = ['M-', 'M+', 'Q-', 'Q+']
    cells2 = ([('H', w) for w in ends[:2]] + [('H2', w) for w in ends]
              + [('G2', w) for w in ends[:2]] + [('G3', w) for w in ends])
    ok2, rows = keeps_rate('2', cells2)
    print('   2. The rate under a state, nothing there: H in M- and M+, H2 in all four ends, G2'
          ' in M- and M+, G3 in all four do not differ from U and have at most 140 of 2,000: %s'
          % ('COMES OUT' if ok2 else 'DOES NOT COME OUT'))
    for r in rows:
        print('        ' + r)

    # 3
    ok3, rows = True, []
    for rname in ('silence5', 'silence10'):
        for (c, ws) in (('H', ends[:2]), ('H2', ends)):
            for w in ws:
                k, ku, n = count(w, rname, c), count('U', rname, c), size(w, rname)
                good = k is not None and ku is not None and 20 * abs(k - ku) < n
                ok3 = ok3 and good
                if not good:
                    fails[c].append(('3', w))
                if k is None or ku is None:
                    rows.append('%s, %s in %s: not run (AGAINST)' % (RESP_TEXT[rname], c, w))
                else:
                    rows.append('%s, %s in %s: %d against %d in U, %+d studies, %+.2f points%s'
                                % (RESP_TEXT[rname], c, w, k, ku, k - ku, pct(k - ku, n),
                                   '' if good else ' (AGAINST)'))
    print('   3. The sight at the ends: with either silence, H in M- and M+ and H2 in all four'
          ' ends are fewer than 250 of 5,000 studies from U: %s'
          % ('COMES OUT' if ok3 else 'DOES NOT COME OUT'))
    for r in rows:
        print('        ' + r)

    # 4
    ok4, rows = True, []
    ucell = data.get(('U', 'silence5'))
    for c in ('H', 'H2'):
        for other in ('G', 'D'):
            if ucell is None:
                ok4 = False
                rows.append('%s against %s: not run (AGAINST)' % (c, other))
                continue
            kh, ko, g, l, differ, side = pairs_count(found05(ucell, c), found05(ucell, other))
            good = kh > ko and differ
            ok4 = ok4 and good
            rows.append('%s %d (%.2f%%) against %s %d (%.2f%%): found by %s alone %d, by %s'
                        ' alone %d, %s%s' % (c, kh, pct(kh, len(ucell)), other, ko,
                                             pct(ko, len(ucell)), c, g, other, l,
                                             'differs' if differ else 'does not differ',
                                             '' if good else ' (AGAINST)'))
    print('   4. In U, H and H2 each find the silence at 5%% in more studies than G and than D,'
          ' and differ from each in the same studies: %s'
          % ('COMES OUT' if ok4 else 'DOES NOT COME OUT'))
    for r in rows:
        print('        ' + r)

    # 5
    ok5, rows = True, []
    for c in NEW:
        ks = []
        for w in WORLD_NAMES:
            k, n = count(w, 'exchange', c), size(w, 'exchange')
            good = k is not None and 25 * k <= 2 * n
            ok5 = ok5 and good
            ks.append('%s %s%s' % (w, k, '' if good else ' (AGAINST)'))
        rows.append('%s: %s' % (c, ', '.join(ks)))
    print('   5. None of the four finds the exchange in more than 400 of 5,000 studies in any'
          ' world: %s' % ('COMES OUT' if ok5 else 'DOES NOT COME OUT'))
    for r in rows:
        print('        ' + r)

    # 6
    ok6, rows = keeps_rate('6', [(c, w) for c in ('G2', 'G3') for w in ('M-1', 'M+1')])
    print('   6. Beyond what the tables allow, nothing there: G2 and G3 in M-1 and M+1 do not'
          ' differ from U and have at most 140 of 2,000: %s'
          % ('COMES OUT' if ok6 else 'DOES NOT COME OUT'))
    for r in rows:
        print('        ' + r)
    return fails


def usable_rule(fails):
    """The rule "Usable" of the plan.  Returns the comparison to read, or None."""
    print('== the rule "Usable": a comparison is usable if it comes out in 1, 2 and 3 as far as'
          ' they name it')
    print('   (1 names all four; 2 names H in M- and M+, H2 in the four ends, G2 in M- and M+, G3'
          ' in the four ends; 3 names H in M- and M+ and H2 in the four ends; 4, 5 and 6 are not'
          ' in the rule)')
    usable = {}
    for c in NEW:
        mine = [f for f in fails[c] if f[0] in ('1', '2', '3')]
        usable[c] = not mine
        if mine:
            seen = []
            for f in mine:
                t = 'expectation %s in %s' % f
                if t not in seen:
                    seen.append(t)
            print('   %-3s NOT usable: against it %s' % (c, ', '.join(seen)))
        else:
            print('   %-3s usable' % c)
    h2_bad = [f for f in fails['H2'] if f[0] in ('1', '2', '3')]
    if h2_bad and all(f[0] in ('2', '3') and f[1] in ('Q-', 'Q+') for f in h2_bad):
        if usable['H']:
            print('   2 or 3 fails for H2 in `quarter` only and both hold for H in `minute`: H is'
                  ' usable against a state of the minute, and it was not shown against one of'
                  ' the 15 s')
        else:
            print('   2 or 3 fails for H2 in `quarter` only, and H is not usable either')
    if usable['H2']:
        return 'H2'
    if usable['H']:
        return 'H'
    return None


# ------------------------------------------- the reading of the tables as they are
def read_tables(S, which):
    """The tables as they are, every bout in its own recording.  which: 'A',
    'H' or 'H2'.  The score, its range from the 1,000 draws of weeks (the 26th
    and the 975th of the sorted draws, each draw its sum over 12 times its own
    cases, as T-4582 took a range), p, cases, beginnings and weeks."""
    per_week = {}
    for r in S.brecs:
        x = S.rx.get(r.name)
        if x is None or not r.iA:
            continue
        mC, mB, mQ, slope, b, q, _sBB, _D = x.lean()
        acc = per_week.setdefault(r.week, [0.0, 0, 0])
        for i in r.iA:
            if which == 'A':
                v = x.SA[i]
            elif which == 'H':
                v = x.SA[i] - (mC + slope * (x.X12[i] - mB))
            else:
                v = x.SA[i] - (mC + b * (x.X12[i] - mB) + q * (x.X3[i] - mQ))
            acc[0] += v
            acc[1] += x.nL
            acc[2] += 1
    rows = [per_week[w] for w in sorted(per_week)]
    n = len(rows)
    cases = sum(r[1] for r in rows)
    sums = [r[0] for r in rows]
    gs, gc = sums.__getitem__, [r[1] for r in rows].__getitem__
    ds = sorted(sum(map(gs, d)) / (12 * sum(map(gc, d))) for d in boot_draws(n))
    le, ge = range_tol(sums)
    return (sum(sums) / (12 * cases), ds[25], ds[974], min(1.0, 2 * min(le, ge) / 1000), cases,
            sum(r[2] for r in rows), n)


def print_reading(which, S, S23, data):
    print('== the reading of the tables as they are, every bout in its own recording: %s' % which)
    print('   %-9s %-3s %8s  %-22s %6s %6s %10s %6s'
          % ('', '', 'score', '95% range of weeks', 'p', 'cases', 'beginnings', 'weeks'))
    for label, s in (('test set', S), ('2023', S23)):
        for c in ('A', which):
            sc, lo, hi, p, cases, begs, weeks = read_tables(s, c)
            print('   %-9s %-3s %+8.4f  %+.4f to %+.4f %8.3f %6d %10d %6d%s'
                  % (label, c, sc, lo, hi, p, cases, begs, weeks,
                     '   (A by the same lines of the program, to show that they give the'
                     ' published score)' if c == 'A' else ''))
    print('   beginnings are those with a listener; the 512 of check 1 count those without one'
          ' too')
    print('   what it could have seen on the test set: the studies in which %s finds a silence,'
          ' of %d' % (which, len(data[('U', 'silence5')])))
    for rname in ('silence5', 'silence10'):
        parts = []
        for w in ('U', 'M-', 'M+', 'Q-', 'Q+'):
            cell = data[(w, rname)]
            k = sum(found05(cell, which))
            parts.append('%s %d (%.1f%%)' % (w, k, pct(k, len(cell))))
        print('      %-15s %s' % (RESP_TEXT[rname], ', '.join(parts)))
    print('   no such number exists for 2023')
    p_test = read_tables(S, which)[3]
    if p_test > 0.05:
        print('   p is above .05 on the test set: a reading that a state of the size the tables'
              ' allow does not move also finds nothing')
    else:
        print('   p is at or below .05 on the test set: a pattern on record, to be tested on other'
              ' recordings, read after every outcome of these tables was known')


# ------------------------------------------------------------------ running
_S = None


def _init(by_name):
    global _S, G2_BY_NAME
    G2_BY_NAME = by_name
    _S = Set(TEST)


def _run(task):
    world, resp, seed = task
    return study(_S, seed, world, resp)


def main():
    ap = argparse.ArgumentParser(description='Second count of T-5080.')
    ap.add_argument('--own-seeds', action='store_true')
    ap.add_argument('--jobs', type=int, default=8)
    ap.add_argument('--worlds', default=','.join(WORLD_NAMES))
    ap.add_argument('--responses', default='silence10,silence5,exchange')
    ap.add_argument('--null', type=int, default=2000)
    ap.add_argument('--planted', type=int, default=5000)
    ap.add_argument('--dump', default=None)
    ap.add_argument('--g2-by-name', action='store_true')
    a = ap.parse_args()
    worlds = [w for w in a.worlds.split(',') if w]
    resps = [r for r in a.responses.split(',') if r]
    if any(w not in WORLD_NAMES for w in worlds) or any(r not in RESPONSES for r in resps):
        sys.exit('Unknown world or response. Nothing was run.')
    worlds = [w for w in WORLD_NAMES if w in worlds]
    resps = [r for r in ('silence10', 'silence5', 'exchange') if r in resps]
    jobs = max(1, min(8, a.jobs))
    verify()
    same_as_library()
    selfcheck()
    S, S23 = Set(TEST), Set(DEV)
    plan_seeds = not a.own_seeds
    print('Second count of experiments/onset-lean/plan.md (T-5080)')
    print('seeds: %s; worlds %s; responses %s; %d studies without a response and %d with one'
          ' in a cell' % ('those of the plan (0 onward and 10,000 onward)' if plan_seeds else
                          'of this program (700,000 onward and 800,000 onward)',
                          ' '.join(worlds), ' '.join(resps) or 'none', a.null, a.planted))
    if a.g2_by_name:
        print('G2 in its other reading: a second is kept out if it is near a beginning of any'
              ' copy of its recording in the study. G3 draws after G2 and moves seed for seed.')
    print('test set: %d recordings with a bout in groups of %s; %d of them with a listener;'
          ' %d weeks hold a recording with a listener'
          % (len(S.brecs), ', '.join(str(len(g)) for g in S.groups), len(S.rx), len(S.lweeks)))
    print('H and H2 on made-up records give the least squares done by hand and in fractions;'
          ' G2 and G3 draw there from the seconds of the plan')
    if not check_one(S):
        print('A check did not come out. By the plan no table is to be published.')
        sys.exit(1)
    if not check_three([S, S23]):
        print('A check did not come out. By the plan no table is to be published.')
        sys.exit(1)
    print('== the seconds that the bands can draw from, on the tables as they are (no score is'
          ' read; no check of the plan)')
    plan_counts(S23, '2023', (299, 559, 119, 210, 7, 40, 15, 60))
    plan_counts(S, 'test set')
    every_second(S)
    lines, betas = measure(S)
    print('== the fitted strengths, on the tables as they are')
    for ln in lines:
        print(ln)
    ok_fit = True
    for w in ('M-', 'M+', 'Q-', 'Q+'):
        same = '%+.3f' % betas[w] == PLAN_STRENGTHS[w]
        ok_fit = ok_fit and same
        print('   %-3s %+.3f   the plan prints %s: %s'
              % (w, betas[w], PLAN_STRENGTHS[w], 'the same' if same else 'DIFFERENT'))
    if not ok_fit:
        print('The fitted strengths are not those of the plan. Nothing was run.')
        sys.exit(1)
    sys.stdout.flush()
    wdef = {'R': ('R', None, None), 'U': ('state', 'minute', 0.0),
            'M-': ('state', 'minute', betas['M-']), 'M+': ('state', 'minute', betas['M+']),
            'Q-': ('state', 'quarter', betas['Q-']), 'Q+': ('state', 'quarter', betas['Q+']),
            'M-1': ('state', 'minute', -1.0), 'M+1': ('state', 'minute', 1.0)}
    wtext = {'R': 'Moved bouts at their own times.',
             'U': 'Every beginning at a second drawn evenly.',
             'M-': '`minute`, low end, strength %+.3f.' % betas['M-'],
             'M+': '`minute`, high end, strength %+.3f.' % betas['M+'],
             'Q-': '`quarter`, low end, strength %+.3f.' % betas['Q-'],
             'Q+': '`quarter`, high end, strength %+.3f.' % betas['Q+'],
             'M-1': '`minute`, strength -1.', 'M+1': '`minute`, strength +1.'}
    base0, base1 = (0, 10_000) if plan_seeds else (700_000, 800_000)
    seeds0 = [base0 + k for k in range(a.null)]
    seeds1 = [base1 + k for k in range(a.planted)]
    data = {}
    t0 = time.time()
    with Pool(jobs, initializer=_init, initargs=(a.g2_by_name,)) as pool:
        for rn in [None] + resps:
            for w in worlds:
                data[(w, rn)] = pool.map(_run, [(wdef[w], RESPONSES[rn] if rn else None, s)
                                                for s in (seeds1 if rn else seeds0)], chunksize=10)
                print('%s %s done at %.0f s' % (w, cell_text(rn), time.time() - t0),
                      file=sys.stderr)
                sys.stderr.flush()
    if a.dump:
        with open(a.dump, 'w') as f:
            json.dump({'%s|%s' % (w, rn or 'none'): cell for (w, rn), cell in data.items()}, f)
    sized = plan_seeds and a.null == 2000 and a.planted == 5000
    full = sized and worlds == list(WORLD_NAMES) and len(resps) == 3 and not a.g2_by_name
    ok2 = check_two(data, sized)
    if ok2 is False:
        print('A check did not come out. By the plan no table is to be published, and none is'
              ' printed.')
        sys.exit(1)
    print('== the checks that stop the program: check 1 came out, check 3 came out, check 2 %s'
          % ('came out' if ok2 else 'was not made, or not whole, in this run'))
    for rn in [None] + resps:
        for w in worlds:
            report_cell(data, w, rn, wtext[w], seeds1 if rn else seeds0)
            if w in STATE_WORLDS and ('U', rn) in data:
                report_against_u(data, w, rn)
    fails = verdicts(data)
    which = usable_rule(fails)
    print('== the reading of the tables as they are: made only after the verdicts, and only if'
          ' H2 is usable, or H in its place')
    if not full:
        print('   not made: this run is not the run of the plan (its seeds, every cell, 2,000 and'
              ' 5,000 studies), and only that run may allow the reading')
    elif which is None:
        print('   neither H2 nor H is usable. Nothing is read.')
    else:
        print('   %s is usable%s' % (which, '' if which == 'H2' else ' and H2 is not: H is read in'
                                                                     ' its place'))
        print_reading(which, S, S23, data)


if __name__ == '__main__':
    main()
