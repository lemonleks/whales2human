#!/usr/bin/env python3
"""Second count of experiments/onset-level/plan.md (T-5134).

Written from the text of that plan, of the plans of T-5080, T-5027, T-4582
and T-4217 and from the nine tables, by a second agent of the same model as
the first program (Claude Code, Fable 5.2).  No person recounted.  The first
program (experiments/onset-level/level.py), its tests, its output, the
programs it calls (experiments/onset-lean/lean.py, tools/onset_bench.py) and
the result pages were not opened.

Copied from the second program of T-5080, experiments/onset-lean/recount.py:
the loader, the tables of one listener, the sums of a recording, the making
of a study (shuffles, weeks, places), the responses, the least squares of H
and H2, the draws of weeks of P, check 1 and the fitted strengths.  A study
here makes no band, so it stops taking random numbers after the response.
Written here: the sums of a recording when a response was put in (only what H
and H2 read), the least squares by step with the number of its seconds, the
ways J and F, the p of Student's t, the checks 2 and 3, the level, the chosen
way, the rule "usable", the expectations and the reading of the tables.

    python3 -I experiments/onset-level/recount.py
    python3 -I experiments/onset-level/recount.py --own-seeds
    python3 -I experiments/onset-level/recount.py --beside-2023

These three commands gave recount.txt.

(no option)    the seeds of the plan: nothing there fresh 2,000,000 onward
               (4,000), old 0 onward (2,000), responses 10,000 onward (5,000)
--own-seeds    seeds of this program: nothing there fresh 3,000,000 onward,
               an old-sized set 700,000 onward, responses 800,000 onward.
               Check 2 is then made against recount.txt of T-5080, which has
               H and H2 with 700,000 and 800,000 onward.  The reading of the
               tables is not made: only the seeds of the plan may allow it.
--jobs N       processes, at most 6 (6 unless given).  The output does not
               depend on N.
--worlds       some of R,U,M-,M+,Q-,Q+,M-1,M+1 (all unless given)
--responses    some of silence10,silence5,exchange (all unless given)
--fresh N, --old N, --planted N   studies of a cell (4,000, 2,000 and 5,000)
--dump FILE    also write the numbers of every study to FILE (JSON); the
               output does not change
--beside-2023  no rule of the plan and no part of its verdicts: the worlds R
               and U made of the tables of 2023 in place of the test set,
               twice 4,000 studies with nothing there (seeds 4,000,000 and
               4,010,000 onward) and 5,000 with each silence (4,100,000
               onward).  The plan reads
               2023 and checks no level and no sight on it.

Standard library only.  Where the plans do not name a rule, the reading
chosen is named at its place below and in second-count.md.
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
import re
import sys
import time
from multiprocessing import Pool
from operator import add, mul

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
TABLES = os.path.join(ROOT, 'experiments', 'slow-listeners')
KEPT = os.path.join(ROOT, 'experiments', 'onset-lean', 'output.txt')
KEPT_OWN = os.path.join(ROOT, 'experiments', 'onset-lean', 'recount.txt')
TEST = (2022, 2024)                  # the test set: every world is made of it
DEV = (2023,)                        # read for the reading at the end only
NBOOT = 1000                         # draws of whole weeks of P
NFLIP = 999                          # sets of signs of F
NONE = 10 ** 6                       # stands for p = 1 where a study has no week
Z99 = 2.5758293035489004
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
ENDS = ('M-', 'M+', 'Q-', 'Q+')
RESPONSES = {'silence10': ('silence', 0.10), 'silence5': ('silence', 0.05),
             'exchange': ('exchange', 0.30)}
RESP_ORDER = ('silence10', 'silence5', 'exchange')
RESP_TEXT = {'silence10': 'silence at 10%', 'silence5': 'silence at 5%',
             'exchange': 'exchange at 30%'}
PLAN_STRENGTHS = {'M-': '-0.596', 'M+': '+0.511', 'Q-': '-0.396', 'Q+': '+0.411'}
COMPS = ('H', 'H2')
WAYS = ('P', 'C', 'J', 'F')
WAY_TEXT = {'P': 'range of weeks, p <= .05', 'C': 'range of weeks, p <= .030',
            'J': 'one week left out at a time, Student t, p <= .05',
            'F': 'signs of whole weeks flipped, p <= .05'}
PREFER = ('F', 'J', 'C')             # among equals F before J before C


def verify():
    """Stop unless all nine tables are the files of the plan."""
    for name, want in sorted(SHA.items()):
        with open(os.path.join(TABLES, name), 'rb') as f:
            if hashlib.sha256(f.read()).hexdigest() != want:
                sys.exit('%s is not the file of the plan. Nothing was run.' % name)


# ------------------------------------------------------------------ records
def light(clicks):
    """What H and H2 read of one listener, by step: the change that A reads
    (active steps among i..i+11 minus among i-12..i-1), the active steps among
    i-12..i-1 and among i-3..i-1.  Written here; Lis below has the same three
    columns, copied from the earlier second program, and selfcheck() holds
    the two against each other."""
    n = len(clicks)
    P = [0]
    P.extend(itertools.accumulate([1 if v >= 2 else 0 for v in clicks]))
    dA = [0] * 12 + [P[i + 12] - 2 * P[i] + P[i - 12] for i in range(12, n - 11)] + [0] * 12
    x12 = [0] * 12 + [P[i] - P[i - 12] for i in range(12, n + 1)]
    x3 = [0] * 3 + [P[i] - P[i - 3] for i in range(3, n + 1)]
    return dA, x12, x3


class Lis:
    """One listener: its clicks by step and what the comparisons read of them.
    Copied.  H and H2 read dA, x12 and x3; the rest is for check 1."""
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


def c_steps(b, g):
    """The two steps of comparison C and the gap in hundredths with the 2.7 s."""
    return math.ceil((b + g + 2.7) / 5), math.floor(b / 5), int(round(g * 100)) + 270


def week_of(name):
    stamp = name.split('.')[1]                 # 20220202T010110Z
    t = calendar.timegm((int(stamp[0:4]), int(stamp[4:6]), int(stamp[6:8]),
                         int(stamp[9:11]), int(stamp[11:13]), int(stamp[13:15])))
    return (t // 60) // 10080


def profile2(placed, length):
    """Beginnings of bouts (begin, end, gap) laid on a recording of this length,
    in the order of begin; of two with the same begin the one that ends first
    comes first.  Returns (begs, iA, iE): the beginnings, their steps
    round(begin / 5), and the steps floor(begin / 5) of those that count for E
    (check 1 only)."""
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


def beginnings(placed, length):
    """The rules of a beginning applied to bouts that were given new times:
    (begs, their steps round(begin / 5)).  As profile2 without E."""
    bs = placed if len(placed) == 1 else sorted(placed, key=lambda t: (t[0], t[1]))
    begs = []
    prev = None
    for t in bs:
        b = t[0]
        if (prev is None or b - prev > 90) and 60 <= b <= length - 60:
            begs.append(t)
        prev = b
    return begs, [round(t[0] / 5) for t in begs]


def vsum(cols):
    acc = cols[0]
    for c in cols[1:]:
        acc = list(map(add, acc, c))
    return acc


_SECSTEPS = {}
_STEPW = {}


def secsteps(length):
    """The step round(u / 5) of every whole second u = 60 .. length - 60."""
    s = _SECSTEPS.get(length)
    if s is None:
        s = _SECSTEPS[length] = [round(u / 5) for u in range(60, length - 60 + 1)]
    return s


def stepw(length):
    """(step, the number of its seconds) for the seconds of a recording, and
    their number N.  A sum over the seconds takes a step as often as it has
    seconds."""
    s = _STEPW.get(length)
    if s is None:
        ss = secsteps(length)
        cnt = {}
        for j in ss:
            cnt[j] = cnt.get(j, 0) + 1
        s = _STEPW[length] = (sorted(cnt.items()), len(ss))
    return s


def finish_fit(N, sB, sQ, sC, bb, qq, bq, bc, qc):
    """From the whole-number sums over the seconds: (mean of C, mean of B,
    mean of Q, slope of H, b of H2, q of H2, S_BB, D).  With S_BB = 0 the
    slope is 0, so the forecast of H is the mean of C.  With D = 0 (and so
    with S_BB = 0), b is the slope of H and q is 0: the forecast of H."""
    sBB = N * bb - sB * sB
    sQQ = N * qq - sQ * sQ
    sBQ = N * bq - sB * sQ
    sBC = N * bc - sB * sC
    sQC = N * qc - sQ * sC
    slope = sBC / sBB if sBB else 0.0
    D = sBB * sQQ - sBQ * sBQ
    if D > 0:
        b = (sBC * sQQ - sQC * sBQ) / D
        q = (sQC * sBB - sBC * sBQ) / D
    else:
        b, q = slope, 0.0
    return (sC / N, sB / N, sQ / N, slope, b, q, sBB, D)


def fit_lean(B, Q, C):
    """B, Q and C at every second, one entry a second."""
    return finish_fit(len(B), sum(B), sum(Q), sum(C), sum(v * v for v in B),
                      sum(v * v for v in Q), sum(map(mul, B, Q)), sum(map(mul, B, C)),
                      sum(map(mul, Q, C)))


def fit_steps(X12, X3, SA, length):
    """The same from the columns by step, each step with the number of its
    seconds.  The sums are whole numbers either way, so the result is the same
    to the last bit."""
    sw, N = stepw(length)
    sB = sQ = sC = bb = qq = bq = bc = qc = 0
    for j, w in sw:
        b, q, c = X12[j], X3[j], SA[j]
        wb, wq = w * b, w * q
        sB += wb
        sQ += wq
        sC += w * c
        bb += wb * b
        qq += wq * q
        bq += wb * q
        bc += wb * c
        qc += wq * c
    return finish_fit(N, sB, sQ, sC, bb, qq, bq, bc, qc)


class RX:
    """Sums over the listeners of one recording, by step.  B of the plan is
    X12, Q is X3 and C is SA."""
    __slots__ = ('name', 'length', 'lis', 'nL', 'n', 'secsteps', 'SA', 'GN', 'GK', 'SE',
                 'SE2', 'NE2', 'X12', 'X3', 'SW4', 'SB4', 'cB', 'cAc', 'pairs',
                 'c12', 'c3', 'tkey', 'tcum', 'lean_')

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
        self.tkey = None
        self.lean_ = None

    def cA(self, g100):
        v = self.cAc.get(g100)
        if v is None:
            v = self.cAc[g100] = sum(L.cA(g100) for L in self.lis)
        return v

    def lean(self):
        v = self.lean_
        if v is None:
            v = self.lean_ = fit_steps(self.X12, self.X3, self.SA, self.length)
        return v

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


class PX:
    """A recording of a study with a response in it: only what H and H2 read.
    new[li] is the changed list of clicks of listener li, or None."""
    __slots__ = ('nL', 'n', 'length', 'SA', 'X12', 'X3', 'lean_')

    def __init__(self, x, new):
        cols = [(L.dA, L.x12, L.x3) if new[li] is None else light(new[li])
                for li, L in enumerate(x.lis)]
        self.nL, self.n, self.length = x.nL, x.n, x.length
        self.SA = vsum([c[0] for c in cols])
        self.X12 = vsum([c[1] for c in cols])
        self.X3 = vsum([c[2] for c in cols])
        self.lean_ = None

    lean = RX.lean


class Rec:
    __slots__ = ('name', 'table', 'length', 'week', 'bouts', 'lis', 'begs', 'iA', 'iE')


class Set:
    """A set of records: the test set, 2022 with 2024, or 2023.  Copied."""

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
        self.nrec = len(recs)
        self.bweeks = sorted({r.week for r in recs.values() if r.bouts})
        self.allweeks = sorted({r.week for r in recs.values()})
        self.lweeks = sorted({r.week for r in recs.values() if r.lis})
        by_week = {}
        for r in recs.values():
            if r.lis:
                by_week.setdefault(r.week, []).append(r.name)
        self.by_week = {w: [(self.rx.get(nm), self.bidx.get(nm, -1)) for nm in sorted(names)]
                        for w, names in by_week.items()}


# ------------------------------------------------------- the four ways of a p
_BOOT = {}
_FLIP = {}


def boot_draws(n):
    """The plan of T-4217: random.Random(0), 1,000 lists of n numbers from randrange(n)."""
    d = _BOOT.get(n)
    if d is None:
        rng = random.Random(0)
        d = _BOOT[n] = [[rng.randrange(n) for _ in range(n)] for _ in range(NBOOT)]
    return d


def range_tol(rows, tol=1e-9):
    """P.  rows: the sums of residuals of the weeks.  Returns (draws at or
    below 0, draws at or above 0), None without a week.  A sum within 1e-9 of
    0 counts on both sides.  The sum is that of the residuals of the drawn
    weeks, in steps, before it is divided."""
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


def flip_sets(W):
    """F: 999 sets of W signs from one random.Random(0) for this W, set after
    set and in a set week after week, +1 where getrandbits(1) is 1.  Kept as
    the places of the weeks with +1 in each set."""
    s = _FLIP.get(W)
    if s is None:
        rng = random.Random(0)
        grb = rng.getrandbits
        s = _FLIP[W] = [[k for k in range(W) if grb(1)] for _ in range(NFLIP)]
    return s


def flip_count(ns, T):
    """F: the sets in which |sum of sign x n| >= |T| - 1e-9.  The sum with the
    signs is twice the sum of the weeks with +1 minus T."""
    get = ns.__getitem__
    lim = abs(T) - 1e-9
    k = 0
    for plus in flip_sets(len(ns)):
        s = 2 * sum(map(get, plus)) - T
        if s >= lim or -s >= lim:
            k += 1
    return k


def flip_count_plain(ns, T):
    """The same as the plan words it, sign by sign.  For selfcheck() only."""
    rng = random.Random(0)
    k = 0
    for _ in range(NFLIP):
        s = 0.0
        for n in ns:
            s += n if rng.getrandbits(1) == 1 else -n
        if abs(s) >= abs(T) - 1e-9:
            k += 1
    return k


def betacf(a, b, x):
    """The continued fraction of the incomplete beta function (modified Lentz)."""
    tiny = 1e-300
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c = 1.0
    d = 1.0 - qab * x / qap
    if abs(d) < tiny:
        d = tiny
    d = 1.0 / d
    h = d
    for m in range(1, 2000):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < tiny:
            d = tiny
        c = 1.0 + aa / c
        if abs(c) < tiny:
            c = tiny
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < tiny:
            d = tiny
        c = 1.0 + aa / c
        if abs(c) < tiny:
            c = tiny
        d = 1.0 / d
        de = d * c
        h *= de
        if abs(de - 1.0) < 1e-16:
            break
    return h


def betainc(a, b, x, y):
    """The regularized incomplete beta function I_x(a, b); y is 1 - x, given
    apart so that neither end loses digits."""
    if x <= 0.0:
        return 0.0
    if y <= 0.0:
        return 1.0
    bt = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
                  + a * math.log(x) + b * math.log(y))
    if x < (a + 1.0) / (a + b + 2.0):
        return bt * betacf(a, b, x) / a
    return 1.0 - bt * betacf(b, a, y) / b


def student_p(t, df):
    """Two-sided p of Student's t: I_x(df/2, 1/2) at x = df / (df + t^2)."""
    t2 = t * t
    return min(1.0, max(0.0, betainc(df / 2.0, 0.5, df / (df + t2), t2 / (df + t2))))


def jack(ns, cs):
    """J: (p, t, v, the theta of each week left out).  theta = T / K,
    theta_w = (T - n_w) / (K - c_w), m their mean,
    v = ((W - 1) / W) x sum (theta_w - m)^2, t = theta / sqrt(v), W - 1 degrees
    of freedom.  With W < 2 or v = 0, p = 1.  v = 0 is read as the number that
    the arithmetic gives being exactly 0."""
    W = len(ns)
    if W < 2:
        return 1.0, None, None, []
    T, K = sum(ns), sum(cs)
    th = [(T - n) / (K - c) for n, c in zip(ns, cs)]
    m = sum(th) / W
    v = (W - 1) / W * sum((x - m) * (x - m) for x in th)
    if v == 0:
        return 1.0, None, v, th
    t = (T / K) / math.sqrt(v)
    return student_p(t, W - 1), t, v, th


def ways(rows):
    """rows: for each week of the study with a beginning that has a listener,
    in the order of the weeks of the study, [sum of residuals of H, of H2,
    cases].  Returns (W, K, then for H and for H2: T, the smaller count of P,
    p of J, the count of F)."""
    W = len(rows)
    cs = [r[2] for r in rows]
    out = [W, sum(cs)]
    for col in (0, 1):
        ns = [r[col] for r in rows]
        T = sum(ns)
        if W == 0:
            out.extend([0.0, NONE, 1.0, NFLIP])
            continue
        le, ge = range_tol(ns)
        out.extend([T, min(le, ge), jack(ns, cs)[0], flip_count(ns, T)])
    return tuple(out)


# index of T of a comparison in the result of a study
OFF = {'H': 2, 'H2': 6}


def is_found(way, m, pj, kf):
    """P: p = 2m / 1000 <= .05 is m <= 25.  C: p <= .030 is m <= 15.
    J: p <= .05.  F: p = (k + 1) / 1000 <= .05 is k <= 49."""
    if way == 'P':
        return m <= 25
    if way == 'C':
        return m <= 15
    if way == 'J':
        return pj <= 0.05
    return kf <= 49


def found(results, comp, way):
    o = OFF[comp]
    return [is_found(way, r[o + 1], r[o + 2], r[o + 3]) for r in results]


def wilson(k, n, z):
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    den = 1 + z * z / n
    mid = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (mid - half, mid + half)


def level_word(k, n):
    """Too generous where the lower limit of the 99% Wilson interval is above
    5%, too strict where the upper limit is below.  Of 4,000 that is 236 or
    more and 164 or fewer, the counts of the plan; main() prints that it is."""
    lo, hi = wilson(k, n, Z99)
    return 'too generous' if lo > 0.05 else ('too strict' if hi < 0.05 else '-')


# ------------------------------------------------- check 1 and the strengths
def score_units(units, excess):
    """units: [pos, rx, begs, iA, iE, cinfo].  Per-week sums and totals.  Copied."""
    wk = {}
    tot = [0, 0, 0.0, 0.0, 0]
    for un in units:
        pos, x, iA, iE, cinfo = un[0], un[1], un[3], un[4], un[5]
        acc = wk.get(pos)
        if acc is None:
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
    sA, sB = sum(r[2] for r in rA), sum(r[3] for r in rA)
    scA, scB = sum(r[4] for r in rA), sum(r[5] for r in rA)
    res['C_score'] = (sA / sB) / (scA / scB) - 1 if sB and scA and scB else None
    res['D_n'] = tot[0]
    res['D_score'] = tot[1] / tot[0] if tot[0] else None
    rE = [r for r in rows if r[7] > 0]
    nE = res['E_cases'] = sum(r[7] for r in rE)
    res['E_weeks'] = len(rE)
    res['E_score'] = sum(r[6] for r in rE) / (12 * nE) if nE else None
    rE2 = [r for r in rows if r[9] > 0]
    nE2 = res['E2_cases'] = sum(r[9] for r in rE2)
    res['E2_score'] = sum(r[8] for r in rE2) / (12 * nE2) if nE2 else None
    return res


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
            units.append([pos_of[r.week], x, r.begs, r.iA, r.iE, S.cinfo[idx]])
    res = summarize(*score_units(units, True))
    res['beginnings_all'] = nbeg
    res['E_beginnings'] = nE_case
    return res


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
    print('   the plan of T-5027: %s' % (want,))
    print('   here:               %s' % (got,))
    ok = got == want
    print('   check 1 %s' % ('came out' if ok else 'DID NOT COME OUT'))
    return ok


def measure(S):
    """The excess of the minute and of the quarter before, their ranges and the
    four fitted strengths.  Returns (lines to print, {world: beta}).  Copied."""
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
    """Stop unless shuffle() above takes the numbers that random.shuffle takes."""
    for size in (1, 2, 3, 60, 281):
        a, b = random.Random(size), random.Random(size)
        x, y = list(range(size)), list(range(size))
        a.shuffle(x)
        shuffle(y, b.getrandbits)
        if x != y or a.random() != b.random():
            sys.exit('shuffle() is not random.shuffle on this Python. Nothing was run.')


def study(S, seed, world, resp):
    """world: ('R', None, None) or ('state', window, beta).
    resp: None, ('silence', share) or ('exchange', share).
    One random.Random(seed): the shuffle of every group, the weeks, one random()
    for each beginning that gets a new time, then the response.  Nothing after.
    The making and the response are copied from the second program of T-5080;
    the part after the response is written here."""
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
    units = []                              # [pos, rx, begs, iA]
    for pos, w in enumerate(drawn):
        m = seen.get(w, 0) + 1
        seen[w] = m
        for (x, idx) in S.by_week[w]:
            if idx < 0:
                continue                    # a recording with a listener and no bout
            o = orders[ring_of[idx]]
            n = len(o)
            if m % n == 0:
                continue                    # a ring of one, or m a multiple of the ring: no bouts
            r = brecs[o[(posn[idx] + m) % n]]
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
                begs, iA = beginnings(placed, x.length)
                units.append([pos, x, begs, iA])
            else:
                units.append([pos, x, r.begs, r.iA])

    # the response: the place was read before it, H and H2 read after it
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
                un[1] = PX(x, new)

    # H and H2: the residual of every beginning against the line and the plane
    # of its recording, fitted on the records with the response in them, summed
    # by week of the study (one draw of a week is one week).  Only weeks with a
    # beginning that has a listener get a row.
    hw = {}
    for un in units:
        iA = un[3]
        if not iA:
            continue
        x = un[1]
        mC, mB, mQ, slope, hb, hq, _sBB, _D = x.lean()
        acc = hw.get(un[0])
        if acc is None:
            acc = hw[un[0]] = [0.0, 0.0, 0]
        SA, X12, X3 = x.SA, x.X12, x.X3
        for i in iA:
            c, db = SA[i] - mC, X12[i] - mB
            acc[0] += c - slope * db
            acc[1] += c - hb * db - hq * (X3[i] - mQ)
        acc[2] += x.nL * len(iA)
    return ways([hw[p] for p in sorted(hw)])


# ----------------------------------------------------------------- printing
def pct(k, n):
    return 100 * k / n if n else 0.0


def cell_text(kind):
    return {'fresh': 'nothing there, fresh', 'old': 'nothing there, old',
            'fresh2': 'nothing there, a second set of seeds'}.get(kind) or RESP_TEXT[kind]


def mean_points(results, comp):
    """The mean score in points: 100 x T / (12 K), over the studies with a case."""
    o = OFF[comp]
    v = [100 * r[o] / (12 * r[1]) for r in results if r[1]]
    return sum(v) / len(v) if v else float('nan')


def below(results, comp, flags):
    o = OFF[comp]
    return sum(1 for r, f in zip(results, flags) if f and r[1] and r[o] < 0)


def report_cell(data, wname, kind, wtext, seeds):
    results = data[(wname, kind)]
    n = len(results)
    print('== %s, %s: %d studies, seeds %d to %d. %s'
          % (wname, cell_text(kind), n, seeds[0], seeds[-1], wtext))
    print('   mean cases %.1f in %.1f weeks; mean score in points H %+.3f, H2 %+.3f'
          % (sum(r[1] for r in results) / n, sum(r[0] for r in results) / n,
             mean_points(results, 'H'), mean_points(results, 'H2')))
    null = kind in ('fresh', 'old', 'fresh2')
    for comp in COMPS:
        for way in WAYS:
            f = found(results, comp, way)
            k = sum(f)
            line = '   %-2s %s  found %5d/%-5d %6.2f%%' % (comp, way, k, n, pct(k, n))
            if null:
                lo, hi = wilson(k, n, Z99)
                line += '  99%% Wilson %5.2f to %5.2f' % (100 * lo, 100 * hi)
                line += '  %-12s' % (level_word(k, n) if kind != 'old' else '')
            line += '  score below 0: %d of %d' % (below(results, comp, f), k)
            print(line.rstrip())
    sys.stdout.flush()


def pairs_count(here, there):
    """Study by study: (gained, lost, differ, side)."""
    g = sum(1 for a, b in zip(here, there) if a and not b)
    l = sum(1 for a, b in zip(here, there) if b and not a)
    differ = (g + l) > 0 and abs(g - l) > 3 * math.sqrt(g + l)
    return g, l, differ, ((1 if g > l else -1) if differ else 0)


def report_against_u(data, wname, kind):
    cell, ucell = data[(wname, kind)], data[('U', kind)]
    n = len(cell)
    print('== %s against U, %s: study by study, %d pairs of studies with the same seed'
          % (wname, cell_text(kind), n))
    print('   gained: found in %s and not in U; lost: the reverse; they differ if'
          ' |gained - lost| > 3 x sqrt(gained + lost)' % wname)
    for comp in COMPS:
        for way in WAYS:
            fh, fu = found(cell, comp, way), found(ucell, comp, way)
            g, l, differ, side = pairs_count(fh, fu)
            print('   %-2s %s  found %5d/%-5d in U %5d/%-5d gained %4d lost %4d  3 x sqrt %5.1f  %s'
                  % (comp, way, sum(fh), n, sum(fu), n, g, l, 3 * math.sqrt(g + l),
                     ('DIFFER, ' + ('more' if side > 0 else 'fewer')) if differ
                     else 'no difference'))
    sys.stdout.flush()


def report_agree(data):
    cell = data.get(('U', 'fresh'))
    if cell is None:
        return
    n = len(cell)
    print('== how the ways agree: U, nothing there, fresh, %d studies. For each pair of ways:'
          ' found by both, by the first alone, by the second alone' % n)
    for comp in COMPS:
        f = {w: found(cell, comp, w) for w in WAYS}
        for a, b in itertools.combinations(WAYS, 2):
            both = sum(1 for x, y in zip(f[a], f[b]) if x and y)
            print('   %-2s %s and %s  both %4d/%d  %s alone %4d/%d  %s alone %4d/%d'
                  % (comp, a, b, both, n, a, sum(f[a]) - both, n, b, sum(f[b]) - both, n))
    sys.stdout.flush()


# ------------------------------------------------------------------- checks
def kept_plan():
    """The studies found for H and H2 at p <= .05 in the kept output of the
    first program of T-5080, for every cell that the file has.  Nothing else
    of the file is used."""
    with open(KEPT) as f:
        lines = f.read().split('\n')
    out = {}
    hits = [k for k, ln in enumerate(lines)
            if ln.startswith('Nothing there. Studies at p <= .05 of 2000, seeds 0 to 1999')]
    if len(hits) == 1 and lines[hits[0] + 1].split()[:6] == ['A', 'B', 'D', 'G', 'H', 'H2']:
        for ln in lines[hits[0] + 2:hits[0] + 10]:
            parts = ln.split()
            if len(parts) >= 7 and parts[0] in WORLD_NAMES:
                out[(parts[0], 'old')] = (int(parts[5]), int(parts[6]))
    for rname, text in RESP_TEXT.items():
        for w in WORLD_NAMES:
            head = '%s, world %s: 5000 studies, seeds 10000 to 14999.' % (text, w)
            hits = [k for k, ln in enumerate(lines) if ln.startswith(head)]
            if len(hits) != 1:
                continue
            got = {}
            for ln in lines[hits[0] + 1:hits[0] + 11]:
                if '|' not in ln:
                    continue
                lead = ln.split()[0]
                if lead in ('H', 'H2') and lead not in got:
                    got[lead] = int(ln.split('|')[1].split()[0])
            if len(got) == 2:
                out[(w, rname)] = (got['H'], got['H2'])
    return out


def kept_own():
    """The same counts from recount.txt of T-5080, the run of its second
    program with 700,000 onward and 800,000 onward."""
    with open(KEPT_OWN) as f:
        lines = f.read().split('\n')
    kinds = {'nothing there': 'old'}
    kinds.update({v: k for k, v in RESP_TEXT.items()})
    want = {'old': ('2000', '700000', '701999'), 'resp': ('5000', '800000', '804999')}
    out = {}
    for k, ln in enumerate(lines):
        m = re.match(r'== (\S+), (.+?): (\d+) studies, seeds (\d+) to (\d+)\.', ln)
        if not m or m.group(1) not in WORLD_NAMES or m.group(2) not in kinds:
            continue
        kind = kinds[m.group(2)]
        if m.group(3, 4, 5) != want['old' if kind == 'old' else 'resp']:
            continue
        got = {}
        for row in lines[k + 1:k + 12]:
            parts = row.split()
            if row.startswith('== '):
                break
            if len(parts) >= 2 and parts[0] in ('H', 'H2') and '/' in parts[1]:
                got[parts[0]] = int(parts[1].split('/')[0])
        if len(got) == 2 and (m.group(1), kind) not in out:
            out[(m.group(1), kind)] = (got['H'], got['H2'])
    return out


def check_two(data, sized, plan_seeds):
    """True: all 32 cells are the same.  False: a cell that was run differs.
    None: not made, or made for some cells only and those are the same."""
    if plan_seeds:
        print('== check 2: the studies found for H and H2 with P at p <= .05 in the 32 cells of'
              ' T-5080, against its kept output.txt')
    else:
        print('== check 2, with the seeds of this program: the same against recount.txt of'
              ' T-5080 (its second program, 700,000 onward and 800,000 onward)')
    if not sized:
        print('   not made: it needs 2,000 old studies with nothing there and 5,000 with a'
              ' response in a cell')
        return None
    kept = kept_plan() if plan_seeds else kept_own()
    ok_all = True
    missing = ncells = ncounts = 0
    for kind in ('old',) + RESP_ORDER:
        for w in WORLD_NAMES:
            label = '%-4s %-15s' % (w, 'nothing there' if kind == 'old' else RESP_TEXT[kind])
            if (w, kind) not in data:
                print('   %s not run' % label)
                missing += 1
                continue
            if (w, kind) not in kept:
                print('   %s no such block in the kept file' % label)
                ok_all = False
                continue
            mine = tuple(sum(found(data[(w, kind)], c, 'P')) for c in COMPS)
            ok = mine == kept[(w, kind)]
            ok_all = ok_all and ok
            ncells += 1
            ncounts += sum(1 for a, b in zip(mine, kept[(w, kind)]) if a == b)
            print('   %s H %4d  H2 %4d   kept: H %4d  H2 %4d   %s'
                  % (label, mine[0], mine[1], kept[(w, kind)][0], kept[(w, kind)][1],
                     'the same' if ok else 'DIFFERENT'))
    print('   %d of %d counts in %d cells are the same' % (ncounts, 2 * ncells, ncells))
    if not ok_all:
        print('   check 2 DID NOT COME OUT')
        return False
    if missing:
        print('   check 2 is not made whole: %d of 32 cells were not run. The cells that were run'
              ' are the same' % missing)
        return None
    print('   check 2 came out')
    return True


def t_density_p(t, df, steps=20000):
    """Two-sided p of Student's t by Simpson's rule on its density from 0 to
    t.  Another way of arithmetic, for check 3 only."""
    lc = math.lgamma((df + 1) / 2) - math.lgamma(df / 2) - 0.5 * math.log(df * math.pi)
    h = t / steps

    def f(x):
        return math.exp(lc - (df + 1) / 2 * math.log1p(x * x / df))
    s = f(0.0) + f(t)
    for k in range(1, steps):
        s += (4 if k % 2 else 2) * f(k * h)
    return 1.0 - 2.0 * s * h / 3.0


# J by hand.  Three weeks with sums of residuals n = 3, -1, 4 and cases c = 2, 1, 3.
# T = 6, K = 6, theta = 1.
# theta_w: (6 - 3) / (6 - 2) = 3/4, (6 + 1) / (6 - 1) = 7/5, (6 - 4) / (6 - 3) = 2/3.
# In 180ths: 135, 252, 120.  m = 507 / 3 = 169 (169/180).
# Off m: -34, +83, -49.  Squares: 1156 + 6889 + 2401 = 10446, over 180^2 = 32400.
# v = (2/3) x 10446 / 32400 = 6964 / 32400 = 1741 / 8100 = 0.2149383...
# t = 1 / sqrt(1741 / 8100) = 90 / sqrt(1741) = 2.1569692...
# Two degrees of freedom, where p = 1 - t / sqrt(t^2 + 2):
# t^2 = 8100/1741, t^2 + 2 = 11582/1741, p = 1 - 90 / sqrt(11582) = 0.1637212...
JN, JC = [3.0, -1.0, 4.0], [2, 1, 3]
JTH = [3 / 4, 7 / 5, 2 / 3]
JV = 1741 / 8100
JT = 90 / math.sqrt(1741)
JP = 1 - 90 / math.sqrt(11582)


def check_three():
    """The p of Student's t at the four places of the plan, each .05 within
    1e-6, and J on a made-up set of weeks worked out by hand above."""
    print('== check 3: the p of Student\'s t, and J on a made-up set of weeks worked out by hand')
    ok = True
    for df, t in ((1, 12.7062047), (10, 2.2281389), (53, 2.0057460), (120, 1.9799304)):
        p = student_p(t, df)
        p2 = t_density_p(t, df)
        good = abs(p - 0.05) <= 1e-6
        ok = ok and good and abs(p - p2) <= 1e-9
        print('   %3d degrees of freedom, t = %.7f: p = %.9f (off .05 by %+.1e); by Simpson\'s'
              ' rule on the density %.9f' % (df, t, p, p - 0.05, p2))
    for t in (0.3, 1.0, 2.5, 30.0):          # closed forms with 1 and 2 degrees of freedom
        ok = ok and abs(student_p(t, 1) - (1 - 2 / math.pi * math.atan(t))) <= 1e-12
        ok = ok and abs(student_p(t, 2) - (1 - t / math.sqrt(t * t + 2))) <= 1e-12
    print('   with 1 and 2 degrees of freedom the p is that of the closed forms 1 - (2/pi) atan t'
          ' and 1 - t / sqrt(t^2 + 2) at t = 0.3, 1, 2.5 and 30, within 1e-12: %s'
          % ('yes' if ok else 'NO'))
    p, t, v, th = jack(JN, JC)
    good = (all(abs(a - b) <= 1e-12 for a, b in zip(th, JTH)) and abs(v - JV) <= 1e-12
            and abs(t - JT) <= 1e-12 and abs(p - JP) <= 1e-12)
    ok = ok and good
    print('   J on weeks with sums 3, -1, 4 and cases 2, 1, 3: theta_w %s, v %.10f, t %.10f,'
          ' p %.10f' % (' '.join('%.10f' % x for x in th), v, t, p))
    print('   by hand:                                         theta_w %s, v %.10f, t %.10f,'
          ' p %.10f' % (' '.join('%.10f' % x for x in JTH), JV, JT, JP))
    ok = ok and jack([2.0], [3])[0] == 1.0 and jack([1.0, 1.0, 1.0], [2, 2, 2])[0] == 1.0
    print('   one week, and three weeks that are the same (v = 0), give p = 1: %s'
          % ('yes' if jack([2.0], [3])[0] == 1.0 and jack([1.0, 1.0, 1.0], [2, 2, 2])[0] == 1.0
             else 'NO'))
    print('   check 3 %s' % ('came out' if ok else 'DID NOT COME OUT'))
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
    hand and in fractions, and unless the short ways written here give what
    the plain ones give."""
    bad = 'H or H2 is not the least squares of the plan on a made-up record. Nothing was run.'
    # By hand.  Four seconds with (B, Q, C) = (0,0,2) (1,0,2) (0,1,-3) (1,1,1):
    # S_BB = 4, S_QQ = 4, S_BQ = 0, S_BC = 8, S_QC = -12, D = 16.
    # H: slope 2, residuals 2.5 0.5 -2.5 -0.5.  H2: b = 2, q = -3, residuals 1 -1 -1 1.
    B, Q, C = [0, 1, 0, 1], [0, 0, 1, 1], [2, 2, -3, 1]
    mC, mB, mQ, slope, b, q, sBB, D = fit_lean(B, Q, C)
    r1 = [c - (mC + slope * (x - mB)) for x, c in zip(B, C)]
    r2 = [c - (mC + b * (x - mB) + q * (y - mQ)) for x, y, c in zip(B, Q, C)]
    if (sBB, D, slope, b, q) != (4, 16, 2.0, 2.0, -3.0) or r1 != [2.5, 0.5, -2.5, -0.5] \
            or r2 != [1.0, -1.0, -1.0, 1.0]:
        sys.exit(bad)
    # Q = B, so D = 0 and H2 is H; and B the same everywhere: the mean of C.
    if fit_lean([0, 1, 2], [0, 1, 2], [1, 1, 4])[:7] != (2.0, 1.0, 1.0, 1.5, 1.5, 0.0, 6):
        sys.exit(bad)
    if fit_lean([3, 3, 3], [0, 1, 2], [1, 2, 6])[:6] != (3.0, 3.0, 1.0, 0.0, 0.0, 0.0):
        sys.exit(bad)
    # A made-up recording of 293 s with three listeners: B, Q and C counted from
    # the clicks as the plan words them, the line and the plane in fractions.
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
    if len(secsteps(533)) != 414 or sum(w for _j, w in stepw(533)[0]) != 414:
        sys.exit(bad)
    fit = x.lean()
    if fit != fit_lean(Bs, Qs, Cs):
        sys.exit('The least squares by step is not that by second. Nothing was run.')
    mC, mB, mQ, slope, b, q, sBB, D = fit
    f1, f2 = fraction_fit(Bs, Qs, Cs, False), fraction_fit(Bs, Qs, Cs, True)
    if f1 is None or f2 is None or sBB == 0 or D == 0:
        sys.exit(bad)
    for s, j in enumerate(steps):
        if abs(mC + slope * (x.X12[j] - mB) - float(f1[s])) > 1e-9 \
                or abs(mC + b * (x.X12[j] - mB) + q * (x.X3[j] - mQ) - float(f2[s])) > 1e-9:
            sys.exit(bad)
    # a response in it: the light sums are those of the full ones
    new = [clicks[0][:], None, None]
    for k in range(40, 53):
        new[0][k] = 0
    px = PX(x, new)
    full = RX('made-up', 293, [Lis(0.0, row if nw is None else nw, 293)
                               for row, nw in zip(clicks, new)])
    if (px.SA, px.X12, px.X3) != (full.SA, full.X12, full.X3) or px.lean() != full.lean() \
            or px.lean() == x.lean():
        sys.exit('The sums of a recording with a response are not those of the plan. Nothing'
                 ' was run.')
    # F: the short way against the plan's words, and two sets by hand
    rng = random.Random(5)
    for W in (1, 2, 7, 54):
        ns = [rng.gauss(0.0, 3.0) for _ in range(W)]
        ns[0] = 0.0 if W == 7 else ns[0]
        T = sum(ns)
        if flip_count(ns, T) != flip_count_plain(ns, T):
            sys.exit('F by the short way is not F as the plan words it. Nothing was run.')
    # one week: every set gives |n| = |T|, so k = 999 and p = 1.  Weeks 5, 0, 0:
    # the same.  Weeks 10, 1 with T = 11: a set counts only with both signs the
    # same, so k is the number of the 999 sets with two equal bits.
    g = random.Random(0)
    same = sum(1 for _ in range(NFLIP) if g.getrandbits(1) == g.getrandbits(1))
    if flip_count([4.0], 4.0) != NFLIP or flip_count([5.0, 0.0, 0.0], 5.0) != NFLIP \
            or flip_count([10.0, 1.0], 11.0) != same:
        sys.exit('F does not give the counts worked out by hand. Nothing was run.')
    # P by hand: one week below 0 has all 1,000 draws below 0 and none at or above
    if range_tol([-2.0]) != (NBOOT, 0) or range_tol([0.0]) != (NBOOT, NBOOT):
        sys.exit('P does not give the counts worked out by hand. Nothing was run.')


# ---------------------------------------------- the reading of the tables as they are
def read_rows(S, short):
    """The tables as they are, every bout in its own recording.  For each week
    with a beginning that has a listener, in the order of the weeks:
    [sum of residuals of H, of H2, cases, beginnings].  short: None for the
    whole set, True for the recordings of 5 minutes, False for those of 9."""
    per_week = {}
    for r in S.brecs:
        x = S.rx.get(r.name)
        if x is None or not r.iA:
            continue
        if short is not None and (x.length < 400) != short:
            continue
        mC, mB, mQ, slope, b, q, _sBB, _D = x.lean()
        acc = per_week.setdefault(r.week, [0.0, 0.0, 0, 0])
        for i in r.iA:
            c, db = x.SA[i] - mC, x.X12[i] - mB
            acc[0] += c - slope * db
            acc[1] += c - b * db - q * (x.X3[i] - mQ)
        acc[2] += x.nL * len(r.iA)
        acc[3] += len(r.iA)
    return [per_week[w] for w in sorted(per_week)]


def read_line(rows, comp):
    """One line of the reading: the score, the p of every way, the 95% range
    of P (the 26th and the 975th of the sorted draws, each its sum over 12 x
    its own cases), cases, beginnings and weeks."""
    col = 0 if comp == 'H' else 1
    W = len(rows)
    ns = [r[col] for r in rows]
    cs = [r[2] for r in rows]
    T, K = sum(ns), sum(cs)
    le, ge = range_tol(ns)
    m = min(le, ge)
    gs, gc = ns.__getitem__, cs.__getitem__
    ds = sorted(sum(map(gs, d)) / (12 * sum(map(gc, d))) for d in boot_draws(W))
    pj, t, _v, _th = jack(ns, cs)
    kf = flip_count(ns, T)
    return {'score': T / (12 * K), 'T': T, 'K': K, 'W': W, 'begs': sum(r[3] for r in rows),
            'm': m, 'pP': min(1.0, 2 * m / 1000), 'lo': ds[25], 'hi': ds[974],
            'pJ': pj, 't': t, 'kF': kf, 'pF': (kf + 1) / 1000}


def way_p(ln, way):
    return {'P': ln['pP'], 'C': ln['pP'], 'J': ln['pJ'], 'F': ln['pF']}[way]


def way_found(ln, way):
    return is_found(way, ln['m'], ln['pJ'], ln['kF'])


def print_reading(way, S, S23, data):
    print('== the reading of the tables as they are, every bout in its own recording. The chosen'
          ' way of H2 is %s (%s)' % (way, WAY_TEXT[way]))
    print('   score in points; "p chosen" is the p of %s and decides; the p of the other ways are'
          ' beside the plan and decide nothing (C has the p of P and its cut-off .030)' % way)
    print('   %-9s %-10s %-3s %7s %9s %-10s %7s %-17s %7s %7s %6s %10s %6s'
          % ('set', 'part', '', 'score', 'p chosen', '', 'p of P', '95% range of P', 'p of J',
             'p of F', 'cases', 'beginnings', 'weeks'))
    lines = {}
    for comp in ('H2', 'H'):
        if comp == 'H':
            print('   beside it, deciding nothing: H with the same way')
        for label, s in (('test set', S), ('2023', S23)):
            for part, short in (('whole', None), ('5 minutes', True), ('9 minutes', False)):
                ln = lines[(comp, label, part)] = read_line(read_rows(s, short), comp)
                f = way_found(ln, way)
                print('   %-9s %-10s %-3s %+7.2f %9.4f %-10s %7.3f %+6.2f to %+6.2f  %7.4f %7.3f'
                      ' %6d %10d %6d'
                      % (label, part, comp, 100 * ln['score'], way_p(ln, way),
                         ('FOUND' if f else 'not found') if part == 'whole' else '',
                         ln['pP'], 100 * ln['lo'], 100 * ln['hi'], ln['pJ'], ln['pF'], ln['K'],
                         ln['begs'], ln['W']))
    print('   "found" is said of a whole set only. The four lines by length decide nothing.'
          ' Beginnings are those with a listener.')
    for comp in ('H2', 'H'):
        signs = [lines[(comp, label, part)]['score'] for label in ('test set', '2023')
                 for part in ('5 minutes', '9 minutes')]
        one = all(v < 0 for v in signs) or all(v > 0 for v in signs)
        print('   %-2s by length, test set 5 and 9 minutes, 2023 5 and 9 minutes: %s points. All'
              ' four have one sign: %s%s'
              % (comp, ', '.join('%+.2f' % (100 * v) for v in signs), 'yes' if one else 'NO',
                 ('. The two sets %s be called alike' % ('may' if one else 'may NOT'))
                 if comp == 'H2' else ''))
    n5 = len(data[('U', 'silence5')])
    print('   what it could have seen on the test set: the studies in which H2 with %s finds a'
          ' silence, of %d' % (way, n5))
    for rname in ('silence5', 'silence10'):
        parts = []
        for w in ('R', 'U') + ENDS:
            cell = data[(w, rname)]
            k = sum(found(cell, 'H2', way))
            parts.append('%s %d/%d (%.1f%%)' % (w, k, len(cell), pct(k, len(cell))))
        print('      %-15s %s' % (RESP_TEXT[rname], ', '.join(parts)))
    print('   no such number exists for 2023')
    t, d = lines[('H2', 'test set', 'whole')], lines[('H2', '2023', 'whole')]
    ft, fd = way_found(t, way), way_found(d, way)
    if not ft and not fd:
        print('   what follows: nothing is found in the test set and nothing in 2023. A reading'
              ' that holds against a state of the minute and of the last 15 s of the size the'
              ' tables allow, at a level that was checked, also finds nothing')
    elif not ft:
        print('   what follows: nothing is found in the test set, and something is found in 2023:'
              ' a pattern on record, to be tested on other recordings, read after every outcome'
              ' of these tables was known. 2023 is no test set here')
    else:
        print('   what follows: something is found in the test set%s: a pattern on record, to be'
              ' tested on other recordings, read after every outcome of these tables was known'
              % (' and in 2023' if fd else ''))
    return lines


# ----------------------------------------------------------------- verdicts
def verdicts(data, worlds, resps, plan_seeds, full, S, S23):
    def cnt(w, kind, comp, way):
        return sum(found(data[(w, kind)], comp, way))

    print('== the level, judged on the fresh studies with nothing there only. Too generous: the'
          ' lower limit of the 99% Wilson interval above 5%. Too strict: the upper limit below'
          ' 5%. A way keeps its level for a comparison if it is too generous in none of the'
          ' eight worlds')
    nfresh = len(data[(worlds[0], 'fresh')]) if (worlds[0], 'fresh') in data else 0
    if not nfresh:
        print('   no fresh study was run: no level, no chosen way, no reading')
        return
    lo = next(k for k in range(nfresh + 1) if level_word(k, nfresh) == 'too generous')
    hi = max([k for k in range(nfresh + 1) if level_word(k, nfresh) == 'too strict'] or [-1])
    print('   of %d studies that is %d or more, and %d or fewer%s'
          % (nfresh, lo, hi, ' (the plan: 236 and 164 of 4,000)' if nfresh == 4000 else ''))
    if len(worlds) < 8:
        print('   NOT ALL EIGHT WORLDS WERE RUN: what follows is judged on %s only and is no'
              ' verdict of the plan' % ' '.join(worlds))
    gen, keeps = {}, {}
    for comp in COMPS:
        for way in WAYS:
            ks = [(w, cnt(w, 'fresh', comp, way)) for w in worlds]
            g = [w for w, k in ks if level_word(k, nfresh) == 'too generous']
            s = [w for w, k in ks if level_word(k, nfresh) == 'too strict']
            gen[(comp, way)] = g
            keeps[(comp, way)] = not g
            print('   %-2s %s  %s  too generous in %d of %d worlds%s; too strict in %d%s: %s'
                  % (comp, way, ' '.join('%s %d/%d' % (w, k, nfresh) for w, k in ks), len(g),
                     len(worlds), (' (%s)' % ' '.join(g)) if g else '', len(s),
                     (' (%s)' % ' '.join(s)) if s else '',
                     'KEEPS its level' if not g else 'does NOT keep its level'))
    have5 = ('U', 'silence5') in data
    n5 = len(data[('U', 'silence5')]) if have5 else 0
    print('== which way is taken: among J, F and C, the ways that keep their level; of several'
          ' the one that finds the silence at 5% in U in the most studies; among equals F before'
          ' J before C')
    chosen = {}
    for comp in COMPS:
        cands = [w for w in PREFER if keeps[(comp, w)]]
        sight = {w: cnt('U', 'silence5', comp, w) for w in WAYS} if have5 else {}
        if not cands:
            chosen[comp] = None
        elif not have5:
            chosen[comp] = cands[0] if len(cands) == 1 else None
        else:
            chosen[comp] = max(cands, key=lambda w: (sight[w], -PREFER.index(w)))
        print('   %-2s  keep their level: %s. Silence at 5%% in U: %s. Chosen way: %s'
              % (comp, ' '.join(cands) or 'none',
                 ', '.join('%s %d/%d' % (w, sight[w], n5) for w in ('J', 'F', 'C', 'P'))
                 if have5 else 'not run', chosen[comp] or 'NONE'))
    print('   (P is printed beside and cannot be chosen. Choosing by sight among at most three'
          ' makes the sight of the chosen way look a little better than it is.)')

    def sight_rule(comp, ends):
        """(usable, the cells, the largest distance from U)."""
        way = chosen[comp]
        if way is None:
            return False, [], None
        cells = []
        okay = True
        for rname in ('silence5', 'silence10'):
            if ('U', rname) not in data:
                return None, [], None
            ku = cnt('U', rname, comp, way)
            n = len(data[('U', rname)])
            for w in ends:
                if (w, rname) not in data:
                    return None, [], None
                k = cnt(w, rname, comp, way)
                cells.append((rname, w, k, ku, n))
                if abs(k - ku) * 20 >= n:          # 250 of 5,000 or more apart
                    okay = False
        return okay, cells, max(abs(c[2] - c[3]) for c in cells)

    print('== usable: there is a chosen way and, with it, the studies found with the silence at'
          ' 5% and at 10% are fewer than 250 of 5,000 apart from those in U (H2: M- M+ Q- Q+,'
          ' eight cells. H: M- and M+, four cells, deciding nothing)')
    use = {}
    for comp, ends in (('H2', ENDS), ('H', ('M-', 'M+'))):
        ok, cells, far = sight_rule(comp, ends)
        use[comp] = ok
        if chosen[comp] is None:
            print('   %-2s  no chosen way: NOT usable' % comp)
            continue
        if ok is None:
            print('   %-2s  with %s: the cells with a silence were not all run' % (comp, chosen[comp]))
            continue
        for rname in ('silence5', 'silence10'):
            cs = [c for c in cells if c[0] == rname]
            print('   %-2s  with %s, %-15s U %d/%d; %s'
                  % (comp, chosen[comp], RESP_TEXT[rname], cs[0][3], cs[0][4],
                     ', '.join('%s %d/%d (%+d)' % (c[1], c[2], c[4], c[2] - c[3]) for c in cs)))
        print('   %-2s  the farthest cell is %d studies from U: %s'
              % (comp, far, 'USABLE' if ok else 'NOT usable'))

    # ------------------------------------------------ the reading, if allowed
    print('== the reading of the tables as they are: made only after the verdicts above, and only'
          ' if H2 is usable. H is not read in its place')
    lines = None
    if not full:
        print('   not made: this run is not the run of the plan (its seeds, every cell, 4,000,'
              ' 2,000 and 5,000 studies), and only that run may allow the reading.%s'
              % ('' if use['H2'] is None else ' With these seeds H2 %s.'
                 % ('would be usable with ' + chosen['H2'] if use['H2'] else 'is not usable')))
    elif not use['H2']:
        print('   H2 is not usable. Nothing is read.')
    else:
        lines = print_reading(chosen['H2'], S, S23, data)

    # -------------------------------------------------------- the expectations
    print('== the six expectations of the plan, on the fresh studies unless said')

    def say(no, ok, text):
        print('   %d  %s: %s' % (no, 'no expectation' if ok is None else
                                 ('came out' if ok else 'did not come out'), text))

    ok = all(len(gen[(c, 'P')]) >= 5 for c in COMPS)
    say(1, ok, 'P is too generous in at least five of the eight worlds. H in %d (%s), H2 in %d (%s)'
        % (len(gen[('H', 'P')]), ' '.join('%s %d' % (w, cnt(w, 'fresh', 'H', 'P')) for w in worlds),
           len(gen[('H2', 'P')]),
           ' '.join('%s %d' % (w, cnt(w, 'fresh', 'H2', 'P')) for w in worlds)))
    def level_text(way):
        return ('%s keeps its level for H and for H2. Too generous for H in %d worlds%s (%s),'
                ' for H2 in %d%s (%s)'
                % (way, len(gen[('H', way)]),
                   (' (%s)' % ' '.join(gen[('H', way)])) if gen[('H', way)] else '',
                   ' '.join('%s %d' % (w, cnt(w, 'fresh', 'H', way)) for w in worlds),
                   len(gen[('H2', way)]),
                   (' (%s)' % ' '.join(gen[('H2', way)])) if gen[('H2', way)] else '',
                   ' '.join('%s %d' % (w, cnt(w, 'fresh', 'H2', way)) for w in worlds)))

    say(2, all(keeps[(c, 'F')] for c in COMPS), level_text('F'))
    parts, halves = [], []
    for c in COMPS:
        notfewer = [w for w in worlds if cnt(w, 'fresh', c, 'J') >= cnt(w, 'fresh', c, 'P')]
        halves.append(not notfewer and len(gen[(c, 'J')]) >= 1)
        parts.append('%s: J and P %s; J not fewer than P in %d worlds%s; J too generous in %d%s'
                     % (c, ' '.join('%s %d and %d' % (w, cnt(w, 'fresh', c, 'J'),
                                                      cnt(w, 'fresh', c, 'P')) for w in worlds),
                        len(notfewer), (' (%s)' % ' '.join(notfewer)) if notfewer else '',
                        len(gen[(c, 'J')]),
                        (' (%s)' % ' '.join(gen[(c, 'J')])) if gen[(c, 'J')] else ''))
    say(3, all(halves), 'J lies between: found in fewer studies than P in every world, and still'
        ' too generous in at least one. ' + '. '.join(parts))
    say(4, all(keeps[(c, 'C')] for c in COMPS), level_text('C'))
    way = chosen['H2']
    if way is None or not have5:
        say(5, False if way is None else None,
            'the sight of H2 with the chosen way: %s' % ('there is no chosen way' if way is None
                                                         else 'the silence at 5% was not run'))
    else:
        k = cnt('U', 'silence5', 'H2', way)
        inside = 34 * n5 <= 100 * k <= 42 * n5
        ok5 = None if use['H2'] is None else (inside and use['H2'])
        say(5, ok5, 'the sight of H2 with the chosen way %s: the silence at 5%% in U in %d/%d,'
            ' %.2f%%, %s 34 to 42%%; H2 is %s'
            % (way, k, n5, pct(k, n5), 'inside' if inside else 'OUTSIDE',
               'usable' if use['H2'] else 'NOT usable'))
    if lines is None:
        say(6, None, 'the reading was not made')
    else:
        t, d = lines[('H2', 'test set', 'whole')], lines[('H2', '2023', 'whole')]
        nothing = not way_found(t, way) and not way_found(d, way)
        neg = t['score'] < 0 and d['score'] < 0
        say(6, nothing and neg, 'H2 with %s finds nothing in the test set and nothing in 2023,'
            ' with a score below 0 in both. Test set %+.2f points, p %.4f, %s; 2023 %+.2f points,'
            ' p %.4f, %s'
            % (way, 100 * t['score'], way_p(t, way),
               'found' if way_found(t, way) else 'not found', 100 * d['score'], way_p(d, way),
               'found' if way_found(d, way) else 'not found'))
        if way == 'C':
            above = t['pP'] > 0.05 and d['pP'] > 0.05
            print('      the plan also words 6 as "p above .05 in both". With C the cut-off is'
                  ' .030. By p above .05: %s' % ('the same' if above == nothing else 'THE OTHER'))
    sys.stdout.flush()


# ------------------------------------------------------------------ running
_S = None


def _init(years=TEST):
    global _S
    _S = Set(years)


def _run(task):
    world, resp, seed = task
    return study(_S, seed, world, resp)


def beside_2023(jobs):
    """No rule of the plan.  R and U made of the tables of 2023: the level of
    the four ways with about half as many weeks, and what they see of the two
    silences.  Nothing here enters a verdict."""
    print('== beside the plan, and no rule of it: the worlds R and U made of the tables of 2023'
          ' in place of the test set. The plan reads 2023 and checks no level and no sight on'
          ' it. Nothing here enters a verdict. No strength is fitted, so no other world')
    wdef = {'R': ('R', None, None), 'U': ('state', 'minute', 0.0)}
    wtext = {'R': 'Moved bouts at their own times, 2023.',
             'U': 'Every beginning at a second drawn evenly, 2023.'}
    seeds = {'fresh': [4_000_000 + k for k in range(4000)],
             'fresh2': [4_010_000 + k for k in range(4000)],
             'silence5': [4_100_000 + k for k in range(5000)],
             'silence10': [4_100_000 + k for k in range(5000)]}
    kinds = ('fresh', 'fresh2', 'silence5', 'silence10')
    data = {}
    with Pool(jobs, initializer=_init, initargs=(DEV,)) as pool:
        for kind in kinds:
            for w in ('R', 'U'):
                data[(w, kind)] = pool.map(
                    _run, [(wdef[w], RESPONSES.get(kind), s) for s in seeds[kind]], chunksize=20)
    for kind in kinds:
        for w in ('R', 'U'):
            report_cell(data, w, kind, wtext[w], seeds[kind])


def main():
    ap = argparse.ArgumentParser(description='Second count of T-5134.')
    ap.add_argument('--own-seeds', action='store_true')
    ap.add_argument('--jobs', type=int, default=6)
    ap.add_argument('--worlds', default=','.join(WORLD_NAMES))
    ap.add_argument('--responses', default=','.join(RESP_ORDER))
    ap.add_argument('--fresh', type=int, default=4000)
    ap.add_argument('--old', type=int, default=2000)
    ap.add_argument('--planted', type=int, default=5000)
    ap.add_argument('--dump', default=None)
    ap.add_argument('--beside-2023', action='store_true')
    a = ap.parse_args()
    worlds = [w for w in a.worlds.split(',') if w]
    resps = [r for r in a.responses.split(',') if r]
    if any(w not in WORLD_NAMES for w in worlds) or any(r not in RESPONSES for r in resps):
        sys.exit('Unknown world or response. Nothing was run.')
    worlds = [w for w in WORLD_NAMES if w in worlds]
    resps = [r for r in RESP_ORDER if r in resps]
    jobs = max(1, min(6, a.jobs))
    verify()
    same_as_library()
    selfcheck()
    S, S23 = Set(TEST), Set(DEV)
    plan_seeds = not a.own_seeds
    base = (2_000_000, 0, 10_000) if plan_seeds else (3_000_000, 700_000, 800_000)
    print('Second count of experiments/onset-level/plan.md (T-5134)')
    if a.beside_2023:
        print('beside the plan: R and U made of the tables of 2023, seeds of this program')
    else:
        print('seeds: %s: nothing there fresh %d onward (%d studies), old %d onward (%d), with a'
              ' response %d onward (%d)'
              % ('those of the plan' if plan_seeds else 'of this program', base[0], a.fresh,
                 base[1], a.old, base[2], a.planted))
        print('worlds %s; responses %s' % (' '.join(worlds), ' '.join(resps) or 'none'))
    print('the nine tables have the SHA-256 of the plan of T-4217')
    for label, s in (('test set', S), ('2023', S23)):
        print('%s: %d recordings in %d weeks; %d with a bout in %d weeks, in groups of %s; %d of'
              ' them with a listener; %d weeks hold a recording with a listener'
              % (label, s.nrec, len(s.allweeks), len(s.brecs), len(s.bweeks),
                 ', '.join(str(len(g)) for g in s.groups), len(s.rx), len(s.lweeks)))
    print('H and H2 on made-up records give the least squares done by hand and in fractions; F'
          ' and P give the counts done by hand')
    if not check_one(S):
        print('A check did not come out. By the plan no table is to be published.')
        sys.exit(1)
    if not check_three():
        print('A check did not come out. By the plan no table is to be published.')
        sys.exit(1)
    if a.beside_2023:
        beside_2023(jobs)
        return
    lines, betas = measure(S)
    print('== the fitted strengths, on the tables as they are')
    for ln in lines:
        print(ln)
    ok_fit = True
    for w in ENDS:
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
    seeds = {'fresh': [base[0] + k for k in range(a.fresh)],
             'old': [base[1] + k for k in range(a.old)]}
    for rn in resps:
        seeds[rn] = [base[2] + k for k in range(a.planted)]
    kinds = [k for k in ('fresh', 'old') if seeds[k]] + resps
    data = {}
    t0 = time.time()
    with Pool(jobs, initializer=_init) as pool:
        for kind in kinds:
            for w in worlds:
                data[(w, kind)] = pool.map(
                    _run, [(wdef[w], RESPONSES.get(kind), s) for s in seeds[kind]], chunksize=20)
                print('%s %s done at %.0f s' % (w, cell_text(kind), time.time() - t0),
                      file=sys.stderr)
                sys.stderr.flush()
    if a.dump:
        with open(a.dump, 'w') as f:
            json.dump({'%s|%s' % key: cell for key, cell in data.items()}, f)
    sized = a.old == 2000 and a.planted == 5000
    full = (plan_seeds and sized and a.fresh == 4000 and worlds == list(WORLD_NAMES)
            and len(resps) == 3)
    ok2 = check_two(data, sized, plan_seeds)
    if ok2 is False:
        print('A check did not come out. By the plan no table is to be published, and none is'
              ' printed.')
        sys.exit(1)
    print('== the checks that stop the program: check 1 came out, check 3 came out, check 2 %s'
          % ('came out' if ok2 else 'was not made, or not whole, in this run'))
    for kind in kinds:
        for w in worlds:
            report_cell(data, w, kind, wtext[w], seeds[kind])
            if kind in RESPONSES and w in STATE_WORLDS and ('U', kind) in data:
                report_against_u(data, w, kind)
    report_agree(data)
    verdicts(data, worlds, resps, plan_seeds, full, S, S23)


if __name__ == '__main__':
    main()
