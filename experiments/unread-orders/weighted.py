"""When do the weights of missing outcomes stop being enough?

30 December 2026. T-5044, @eugeneasib with OpenAI Codex. Synthetic audit.
Commit this specification before scoring. Preserve it when adding the code.
Parent https://github.com/DenisSergeevitch/whales2human/pull/5044
at 1678ec180ffa06965bbcb9f21fba2d82663ea6eb uses a shared error limit
but has complete follow-up, another rhythm and a window after the last click.
Reuse the fictional comparison and already seen A/B results from
https://github.com/DenisSergeevitch/whales2human/pull/5115
at 06e55fdbd9c2c385ac724edc90cb12d5bc70ab8e by @eugeneasib with Codex,
experiments/one-outcome-rhythm/weighted-gaps.md and weighted-gaps-plan.md.
The known-sign minima at weight 3/4 are +6.25 and -6.25 points. This is
exploratory. No new encounters, external data, training, split or field test.

Two independent fictional groups H and L each have four pairs of distinct
encounters in order quiet/level, quiet/down, active/level and active/down.
The second term is prior motion. Caller and recipient are distinct and known.
The recipient is at the surface with no dive in progress. At first arrival
the sender's assigned gaps are 100,200,300,400 ms (+) or reversed (-).
Score a new dive start in (0,10] seconds from FIRST arrival, including starts
during the train. This is a retrospective contrast. No live prediction.
Retain all 16 encounters. Each pair truly contains one of each sign.
Withhold if this balance, clocks, group membership, weights or pairing are
unverified. Do not equate an absent pair with a missing binary outcome.

In each pair list reported movements in nominal (+,-) slot order. Use 0,1
or ? (unknown). For the baseline grid vary H1+,H1-,L1+,L1- over {0,1,?}^4.
H2,H3,H4,L4 are (0,0). L2,L3 are (1,0). A uses (?,0,0,?) and B (0,?,?,0).
Add X and Y. Both have H1=L1=(?,0), H4=(0,0), L2=L3=L4=(1,0).
In X take H2=(1,0), H3=(0,1). In Y take H2=(1,1), H3=(0,0).
Compare the nominal weighted known contribution C (missing set to zero),
missing weights M+ and M- by sign and counts of 0,1,? by group and sign.
We suspect these summaries can agree while the concentration of opposite
outcomes within pairs changes which sign errors are most damaging.

Use h = 1/2, 2/3, 3/4, 4/5, 9/10 for H and 1-h for L, fixed in advance.
Within a group give each pair 1/4. Compute the weighted mean of true
plus minus true minus outcomes. Each missing movement can be filled freely.
Each wrong known movement costs one. Keep movements attached to encounters.
True signs either agree with the slots or reverse together. A reversal costs
one per reported sign contradicted. Missing signs are free. Slot names alone
provide no evidence. Check budgets b=0..4, including two full pair reversals,
with at most b errors TOTAL in both groups, allowing arbitrary dependence.
A wrong order and wrong movement on the same encounter cost separately.

Modes in every pair:
fixed  trusted signs, fallible movements
two    both opposite signs reported, fallible movements
one    only the nominal + sign reported, fallible movements
blind  neither sign reported, fallible movements
order  only nominal + reported, known movements trusted
loose  same as one but allow b separately in EACH group as a deliberately
       overgenerous comparison.

Report attainable extrema, no sampling inference. Also bound the weighted
mean causal difference over both members per pair by consistency alone,
letting every unobserved binary potential outcome vary independently.
A shared cause remains possible. Require zero to be feasible for causation.
Primary challenge: compare X and Y at h=2/3, b=1 in one. If summaries differ
or both lower endpoints give the same strict sign decision (>0), the proposed
counterexample fails. Also check >1/20 (illustrative, one in twenty).
Keep ties as failures. Tabulate A/B and X/Y sensitivities including b=0,
the cost of doubling the allowance and the first failures of both decisions.
Test whether two always agrees with fixed. Report any mismatch.

Check the full grid against an independent implementation, the known-sign
formula [C-M-, C+M+] at zero errors with at least one reported sign per pair,
outcome complementation, monotonicity and a wholly missing control [-1,1].
Stop on unexplained differences. No discovery, translation or absence claim.
Repeat from the repository root with Python 3.11+ and standard library:
python3 -IB experiments/unread-orders/weighted.py
python3 -IB experiments/unread-orders/weighted.py --json
"""

from fractions import Fraction as F
from functools import lru_cache
from itertools import product
import json
import sys

if not __debug__:
    raise RuntimeError("Run without -O")

WEIGHTS = (F(1, 2), F(2, 3), F(3, 4), F(4, 5), F(9, 10))
BUDGETS = range(5)
MODES = ("fixed", "two", "one", "blind", "order", "loose")
A, B = "?00?", "0??0"


def pairs(key):
    if key in ("X", "Y"):
        middle = ("10", "01") if key == "X" else ("11", "00")
        return ("?0", *middle, "00", "?0", "10", "10", "10")
    return (key[:2], "00", "00", "00", key[2:], "10", "10", "00")


def summary(rows, h):
    # C, M+, M- and nominal counts within group and reported slot.
    c, missing, counts = 0, [0, 0], []
    for group, w in ((rows[:4], h), (rows[4:], 1-h)):
        for side in (0, 1):
            values = [r[side] for r in group]
            counts.append(tuple(values.count(x) for x in "01?"))
            c += (1-2*side) * w * values.count("1") / 4
            missing[side] += w * values.count("?") / 4
    return c, *missing, counts


@lru_cache(None)
def options(row, mode):
    """Minimum cost of each true pair difference, retaining the two slots."""
    # Five is beyond every tested budget, so fixed forbids a reversal.
    reversal = dict(fixed=5, two=2, one=1, blind=0, order=1, loose=1)[mode]
    out = {}
    for swap, p, q in product((0, 1), repeat=3):
        edits = sum(x != "?" and int(x) != y for x, y in zip(row, (p, q)))
        if mode == "order" and edits:
            continue
        cost = swap * reversal + edits
        delta = (1-2*swap) * (p-q)
        if cost <= 4:
            out[delta] = min(out.get(delta, 5), cost)
    return tuple(out.items())


def endpoints(rows, mode, weights):
    """Convolve the attainable integer scores. Drop dominated higher costs."""
    states = {0: 0}
    for r, w in zip(rows, weights, strict=True):
        new = {}
        for total, paid in states.items():
            for d, price in options(r, mode):
                score = total + w*d
                if paid + price <= 4:
                    new[score] = min(new.get(score, 5), paid+price)
        states = new
    curve = []
    for cap in BUDGETS:
        feasible = [s for s, cost in states.items() if cost <= cap]
        curve.append((min(feasible), max(feasible)))
    return curve


def bounds(rows, mode, h):
    if len(rows) != 8 or any(len(r) != 2 or set(r) - set("01?") for r in rows):
        raise ValueError("Need eight intact pairs, each with two movement fields")
    if not 0 < h < 1:
        raise ValueError("Both groups need positive weight")
    n, d = h.numerator, h.denominator
    weights = (n,)*4 + (d-n,)*4
    if mode == "loose":
        high = endpoints(rows[:4], mode, weights[:4])
        low = endpoints(rows[4:], mode, weights[4:])
        scores = [(a+c, b+e) for (a, b), (c, e) in zip(high, low)]
    else:
        scores = endpoints(rows, mode, weights)
    # Each pair has two binary counterfactuals free, hence (delta +/- 1)/2.
    return [(F(a, 4*d), F(b, 4*d), F(a-4*d, 8*d), F(b+4*d, 8*d))
            for a, b in scores]


def orientation_check(rows, mode, h):
    """Choose all true signs first. Then spend dive edits by decreasing weight."""
    H, D = h.numerator, 4*h.denominator
    L = h.denominator - H
    lo, hi = [D]*5, [-D]*5
    for flips in product((0, 1), repeat=8):
        if mode == "fixed" and any(flips):
            continue
        rate = 0 if mode == "blind" else 2 if mode == "two" else 1
        used = [sum(flips[:4])*rate, sum(flips[4:])*rate]
        if mode != "loose":
            used = [sum(used)]
        if max(used) > 4:
            continue
        down, up = [[] for _ in used], [[] for _ in used]
        a = b = 0
        for i, row in enumerate(rows):
            w = H if i < 4 else L
            bucket = int(mode == "loose" and i >= 4)
            for x, v in zip(row[::-1] if flips[i] else row, (w, -w)):
                if x == "?":
                    a += min(v, 0)
                    b += max(v, 0)
                else:
                    if x == "1":
                        a += v
                        b += v
                    if mode != "order":
                        gain = v if x == "0" else -v
                        (up if gain > 0 else down)[bucket].append(w)
        for candidates in down + up:
            candidates.sort(reverse=True)
        for cap in range(max(used), 5):
            drop = sum(sum(t[:cap-u]) for t, u in zip(down, used))
            rise = sum(sum(t[:cap-u]) for t, u in zip(up, used))
            lo[cap] = min(lo[cap], a-drop)
            hi[cap] = max(hi[cap], b+rise)
    return [(F(x, D), F(y, D)) for x, y in zip(lo, hi)]


def aggregate_check(rows, h, budget):
    """Derived after seeing X/Y. Valid for one readable sign per intact pair."""
    c, plus, minus, counts = summary(rows, h)
    down, up = [], []
    for group, mass in enumerate((h/4, (1-h)/4)):
        first, second = counts[group*2:group*2+2]
        block = rows[group*4:group*4+4]
        for moves, target in ((down, "10"), (up, "01")):
            doubles = block.count(target)
            singles = first[int(target[0])] + second[int(target[1])] - 2*doubles
            moves.extend([2*mass]*doubles + [mass]*singles)
    return (c - minus - sum(sorted(down, reverse=True)[:budget]),
            c + plus + sum(sorted(up, reverse=True)[:budget]))


def run():
    output = {}
    for h in WEIGHTS:
        assert summary(pairs("X"), h) == summary(pairs("Y"), h)
        for key in ["".join(t) for t in product("01?", repeat=4)] + ["X", "Y"]:
            rows = pairs(key)
            mirror = tuple(r.translate(str.maketrans("01", "10")) for r in rows)
            c, plus, minus, _ = summary(rows, h)
            for mode in MODES:
                curve = bounds(rows, mode, h)
                assert [z[:2] for z in curve] == orientation_check(rows, mode, h)
                assert bounds(mirror, mode, h) == [(-r, -l, -v, -u) for l, r, u, v in curve]
                if mode != "blind":
                    assert curve[0][:2] == (c-minus, c+plus)
                if mode == "fixed":
                    fixed = curve
                if mode == "two":
                    assert curve == fixed
                for b, z in enumerate(curve):
                    l, r, u, v = z
                    if mode == "one":
                        assert (l, r) == aggregate_check(rows, h, b)
                    assert -1 <= l <= r <= 1 and -1 <= u <= 0 <= v <= 1
                    if b:
                        assert l <= curve[b-1][0] and r >= curve[b-1][1]
                    output[f"{key}|{h}|{mode}|{b}"] = z
        for mode in MODES:
            assert bounds(("??",)*8, mode, h) == [(-1, 1, -1, 1)]*5
    assert len(output) == 12450
    assert output[A+"|3/4|fixed|0"][:2] == (F(1, 16), F(5, 16))
    assert output[B+"|3/4|fixed|0"][:2] == (-F(1, 16), F(3, 16))
    return output


MIXED_PLAN = """Which pairs lost their signs? Follow-up fixed before scoring.
30 December 2026. T-5044, @eugeneasib with OpenAI Codex. Synthetic sensitivity.
Use the paired specification at the top of this file, through the budgets,
from faf554665649a66c389d18b9c04f9abc03333e9f in #5044.
We saw its uniform-mode results and the post-score one-sign shortcut.
Reuse #5115, 06e55fdbd9c2c385ac724edc90cb12d5bc70ab8e, credited above.
No new recordings, split, fit, exclusions or animal claim. A shared cause
remains possible. Only the mix of readable signs and its summary are new.

Keep all eight intact pairs, two independent groups, four equal settings,
one true + and one true - per pair, the first-arrival (0,10] s outcome,
all five h values and caps b=0..4. Each wrong known order or movement field
costs one against a SINGLE total. Missing fields are free. The first and
second encounter slots are fixed before inspecting outcomes. A mask lists
H1..H4 then L1..L4. Digit 0 reports no signs, 1 reports only + in slot one,
2 reports + then -. Without a reported sign either orientation is free.
A single reported - in slot two gives the same costs as 1. Reindex slots
to this convention when needed. Neither identity nor timing is inferred.

Use all 81 four-field variations and X,Y above. Add J and K with L as in X,
H3=H4=(0,0), and H1,H2 equal to (0,0),(?,?) in J and (?,0),(0,?) in K.
Enumerate every mask in {0,1,2}^8. Count masks containing every digit
separately. Use exact extrema of the weighted paired contrast. Report
strict lower >0 and >1/20 (pilot only, ties fail), plus causal limits
under consistency alone. Counts across masks are combinatorial, not odds.

Primary: in X at h=2/3 and b=1 compare 21201111 with 22101111. Each group
has the same numbers of 0,1,2 reads and the same movements. We expect
different strict sign decisions despite these matching separate summaries.
Second: J versus K at h=2/3, b=0, mask 00121111. Even within weight and
read-count classes compare movement margins by slot and counts of (1,0)
and (0,1) pairs. We expect agreement in those summaries but different
strict sign decisions. A mismatch of the designated inputs or equal sign
decisions defeats the respective counterexample. Show the budget paths
and compare giving each group its own full cap for the primary example.

Proposed sufficient information within each weight class:
0 signs: number of pairs and number of completely observed equal movements.
1 sign: counts of 0,1,? per slot and of paired (1,0),(0,1).
2 opposite signs: counts of 0,1,? per slot. Also test two like signs
(++ or --), outside the digit grid. Charge one mandatory error per such
pair and then treat it as unread. Withhold if the cap cannot pay for all.
Test + + and - - on H2 separately in X with mask 22101111 and both H2,H3
in X with mask 22201111 (both ++). Include budgets below the required cost.

Use the free minimum and maximum of each class and rank adverse or favorable
changes by weight across groups. An unread observed tie costs one to break.
Other unread pairs can differ freely. For one sign use the shortcut above.
With two opposite signs allow movement edits at unit cost. Compare against
independent enumeration of true movements and orientations under the shared
cap. A single discrepancy rejects the shortcut. Check the three uniform
masks against the earlier method, complementing movements, all movements
missing, monotonicity and zero causal compatibility. Stop on discrepancies.
Report counts clearing each threshold for mixed masks by weight and budget.
Repeat with Python 3.11+ standard library from the repository root:
python3 -IB experiments/unread-orders/weighted.py --mixed
"""


# Mixed coverage. All scores are integers until the final division by 4*d.
READS = {"0": "??", "1": "+?", "2": "+-", "p": "++", "m": "--"}


def mixed_rows(key):
    if key in ("J", "K"):
        first = ("00", "??") if key == "J" else ("?0", "0?")
        return (*first, "00", "00", "?0", "10", "10", "10")
    return pairs(key)


@lru_cache(None)
def direct_group(rows, mask):
    """Enumerate both orders and all completed movements. Index by cap."""
    states = {0: 0}
    for movement, code in zip(rows, mask, strict=True):
        report = READS[code] + movement
        new = {}
        for signs, a, b in product(("+-", "-+"), "01", "01"):
            cost = sum(x != "?" and x != y for x, y in zip(report, signs+a+b))
            delta = (int(a)-int(b)) * (1 if signs == "+-" else -1)
            for score, paid in states.items():
                target = score + delta
                new[target] = min(new.get(target, 99), cost+paid)
        states = new
    curve = []
    for cap in BUDGETS:
        feasible = [s for s, price in states.items() if price <= cap]
        curve.append((min(feasible), max(feasible)) if feasible else None)
    return tuple(curve)


@lru_cache(None)
def profile(rows, mask):
    """One weight class. Like signs cost one and leave both orders possible."""
    if len(rows) != 4 or len(mask) != 4 or set(mask) - READS.keys():
        raise ValueError("Need four intact pairs and four read codes")
    if any(len(r) != 2 or set(r) - set("01?") for r in rows):
        raise ValueError("Invalid movement fields")
    paid = mask.count("p") + mask.count("m")
    unread = [r for r, q in zip(rows, mask) if q in "0pm"]
    one = [r for r, q in zip(rows, mask) if q == "1"]
    signed = [r for r, q in zip(rows, mask) if q in "12"]
    ties = unread.count("00") + unread.count("11")
    # Distance of the free minimum from -4 and of the free maximum from +4.
    down = ties + sum((a == "1") + (b == "0") for a, b in signed)
    up = ties + sum((a == "0") + (b == "1") for a, b in signed)
    return paid, down, up, one.count("10"), one.count("01")


def changes(total, doubles, weight):
    return [2*weight]*doubles + [weight]*(total-2*doubles)


@lru_cache(None)
def ranked(H, L, h):
    """Pool the available changes across classes before spending any budget."""
    x, y = h.numerator, h.denominator-h.numerator
    down, up = [], []
    for (_, a, b, p, q), w in ((H, x), (L, y)):
        down += changes(a, p, w)
        up += changes(b, q, w)
    down.sort(reverse=True)
    up.sort(reverse=True)
    full = 4*(x+y)
    cost = H[0]+L[0]
    return tuple(None if cap < cost else
                 (sum(down[cap-cost:])-full, full-sum(up[cap-cost:]))
                 for cap in BUDGETS)


@lru_cache(None)
def split_budget(high, low, h, loose=False):
    """Alternative calculation from group score sets, trying all budget splits."""
    x, y = h.numerator, h.denominator-h.numerator
    result = []
    for cap in BUDGETS:
        splits = [(cap, cap)] if loose else [(i, cap-i) for i in range(cap+1)]
        choices = [(high[i], low[j]) for i, j in splits if high[i] and low[j]]
        result.append((min(x*a[0]+y*b[0] for a, b in choices),
                       max(x*a[1]+y*b[1] for a, b in choices)) if choices else None)
    return tuple(result)


@lru_cache(None)
def checked(H, L, h):
    curve = ranked(H[0], L[0], h)
    assert curve == split_budget(H[1], L[1], h)
    full = 4*h.denominator
    previous = None
    for z in curve:
        if z is None:
            assert previous is None
            continue
        a, b = z
        assert -full <= a <= b <= full and a-full <= 0 <= b+full
        if previous:
            assert a <= previous[0] and b >= previous[1]
        previous = z
    return curve


def group_data(rows, mask):
    p = profile(rows, mask)
    direct = direct_group(rows, mask)
    complement = tuple(r.translate(str.maketrans("01", "10")) for r in rows)
    assert direct_group(complement, mask) == tuple(
        (-z[1], -z[0]) if z else None for z in direct)
    assert profile(complement, mask) == (p[0], p[2], p[1], p[4], p[3])
    return p, direct


def fractions(curve, h):
    d = 4*h.denominator
    return [None if z is None else (F(z[0], d), F(z[1], d),
                                    F(z[0]-d, 2*d), F(z[1]+d, 2*d)) for z in curve]


def examples():
    h = F(2, 3)
    cases = {}
    for key, mask in (("X", "21201111"), ("X", "22101111"),
                      ("J", "00121111"), ("K", "00121111"),
                      ("X", "2p101111"), ("X", "2m101111"), ("X", "2pp01111")):
        rows = mixed_rows(key)
        H = group_data(rows[:4], mask[:4])
        L = group_data(rows[4:], mask[4:])
        name = key+" "+mask
        cases[name] = fractions(checked(H, L, h), h)
        if key == "X" and mask.isdigit():
            cases[name+" per group"] = fractions(split_budget(H[1], L[1], h, True), h)
    assert sorted("2120") == sorted("2210")
    j, k = mixed_rows("J"), mixed_rows("K")
    assert j[2:] == k[2:]
    for side in (0, 1):
        assert sorted(r[side] for r in j[:2]) == sorted(r[side] for r in k[:2])
    for pattern in ("10", "01"):
        assert j[:2].count(pattern) == k[:2].count(pattern)
    return cases


def mixed_run():
    from collections import Counter
    from hashlib import sha256

    codes = ["".join(s) for s in product("012", repeat=4)]
    genuinely_mixed = [len(set(i+j)) == 3 for i in codes for j in codes]
    tables = ["".join(s) for s in product("01?", repeat=4)] + ["X", "Y", "J", "K"]
    counts = {str(h): [[0, 0] for _ in BUDGETS] for h in WEIGHTS}
    digests = {}
    for mask in codes:
        empty = group_data(("??",)*4, mask)
        assert checked(empty, empty, F(1, 2)) == ((-8, 8),)*5
    for key in tables:
        rows = mixed_rows(key)
        H = [group_data(rows[:4], m) for m in codes]
        L = [group_data(rows[4:], m) for m in codes]
        for h in WEIGHTS:
            curves = [checked(a, b, h) for a in H for b in L]
            for digit, mode in zip("012", ("blind", "one", "two")):
                idx = codes.index(digit*4) * (len(codes)+1)
                assert fractions(curves[idx], h) == bounds(rows, mode, h)
            freq = Counter(c for c, keep in zip(curves, genuinely_mixed) if keep)
            for curve, n in freq.items():
                for cap, (a, _) in enumerate(curve):
                    counts[str(h)][cap][0] += n*(a > 0)
                    counts[str(h)][cap][1] += n*(20*a > 4*h.denominator)
            # Lexical mask order, b=0..4, (min,max) in ticks offset by 40.
            pack = {c: bytes(x+40 for z in c for x in z) for c in set(curves)}
            digests[f"{key}|{h}"] = sha256(b"".join(map(pack.get, curves))).hexdigest()
    return dict(cases=examples(), counts=counts, digests=digests,
                total=len(tables)*len(codes)**2*len(WEIGHTS)*len(BUDGETS),
                mixed_per_cell=len(tables)*sum(genuinely_mixed))


def show_mixed():
    data = mixed_run()
    if sys.argv[2:] == ["--json"]:
        print(json.dumps(data, default=str, sort_keys=True))
        return
    print("All settings", data["total"], "mixed denominator per h and b", data["mixed_per_cell"])
    print("h b lower>0 lower>1/20")
    for h, counts in data["counts"].items():
        for b, (positive, above) in enumerate(counts):
            print(h, b, positive, above)
    print("h=2/3, pairs H1..H4 L1..L4. RD and causal bounds across b=0..4.")
    for name, curve in data["cases"].items():
        print(name)
        for b, z in enumerate(curve):
            print(b, *(z or ("incompatible",)))


SHARED_PLAN = """Can a single group error erase a positive comparison?
30 December 2026. @eugeneasib with OpenAI Codex. T-5044 synthetic sensitivity.
Use all the paired rules and the mixed grid above, previously scored at
03ddc8235b079a48f36c1351fda342faa706a79c. No recordings, split, fit,
new exclusions or forecast. Keep known distinct A and B and the assigned
five clicks (+ increasing vs - reversed, same gaps and duration), new dive
start in (0,10] s from first arrival, even during the train. Unknown
movements stay unknown. Keep all eight intact one-of-each pairs. No causal
design is inferred. A shared cause can still explain an apparent response.

Previously, one wrong field cost one. A reversed sign convention could
instead affect every report from one group. For each of H and L allow one
optional inversion of ALL known order reports in that group for cost one.
Keep movements and missing fields in place. Each remaining mismatch of a
known order or binary movement field costs one. Use the same single cap b
over all choices, b=0..4, including inversions of both groups if affordable.
Protecting a group rules out its common inversion only. Compare neither,
only H, only L and both protected. The last is the old field model.
Weights, 85 tables, all 3^8 masks, strict cutoffs 0 and 1/20 (pilot)
and the subset with all three digits are unchanged. Report sharp endpoints,
not a confidence interval. Under consistency alone retain the causal
limits above. Count combinations, not probabilities.

Primary: X 22101111 at h=2/3 and b=1 previously cleared 1/20. We expect
that a shared error can remove the guarantee even with every sign read.
Test whether either direction can be guaranteed with two exposed groups
and one spare error. Also test X 21201111 and perfect concordance (eight
10 pairs, mask 22222222). For each weight and cap count mixed rows above
1/20 by protection policy. Check the extremes of the prior mixed design,
including the three conflict examples, all movements unknown and b=0.
Test for shared errors hidden by pooling equal weights: at h=1/2, b=1
and mask 22222222, use four 10 pairs and four 00 pairs. Compare 4+0 vs
2+2 allocation of the 10 pairs across H and L with neither protected.
Try a different implementation from complete movement and sign assignments.
Reject on any different endpoint, loss of a field-only possibility, budget
reuse, or treating a mandatory conflict as a free correction. Withhold
if pairing, source, times or the one-of-each design are unsupported.
Repeat: python3 -IB experiments/unread-orders/weighted.py --shared
"""


POLICIES = ("neither", "H", "L", "both")  # protected against common errors


def turn(p):
    """Reverse the order convention in a whole group and pay one."""
    paid, down, up, positive, negative = p
    return paid+1, up, down, negative, positive


def envelope(options):
    return tuple((min(z[0] for z in col if z), max(z[1] for z in col if z))
                 if any(col) else None for col in zip(*options, strict=True))


def exposed(curve):
    """For the assignment check: a reversal negates every attainable score."""
    inverted = (None,) + tuple((-z[1], -z[0]) if z else None for z in curve[:-1])
    return envelope([curve, inverted])


@lru_cache(None)
def shared_curves(H, L, h):
    """Two routes: pay before ranking edits, or split the cap over groups."""
    a, b = H[0], L[0]
    base = checked(H, L, h)
    flip_h, flip_l = ranked(turn(a), b, h), ranked(a, turn(b), h)
    both = ranked(turn(a), turn(b), h)
    curves = (envelope([base, flip_h, flip_l, both]),
              envelope([base, flip_l]), envelope([base, flip_h]), base)
    high, low = exposed(H[1]), exposed(L[1])
    assert curves == (split_budget(high, low, h), split_budget(H[1], low, h),
                      split_budget(high, L[1], h), split_budget(H[1], L[1], h))
    mandatory = a[0]+b[0]
    for cap, (free, keep_h, keep_l, old) in enumerate(zip(*curves)):
        if cap < mandatory:
            assert free is keep_h is keep_l is old is None
            continue
        for z in (keep_h, keep_l):
            assert free[0] <= z[0] <= old[0] <= old[1] <= z[1] <= free[1]
        if cap == mandatory:
            assert free == keep_h == keep_l == old
        else:
            assert free[0] <= 0 <= free[1]
            for curve in curves:
                assert curve[cap][0] <= curve[cap-1][0] <= curve[cap-1][1] <= curve[cap][1]
    return curves


def shared_cases():
    perfect = ("10",)*8
    results = {}
    for key, rows, mask, h in (
        *(("X", mixed_rows("X"), m, F(2, 3)) for m in
          ("22101111", "21201111", "2p101111", "2m101111", "2pp01111")),
        ("perfect", perfect, "22222222", F(2, 3)),
        ("4+0", ("10",)*4+("00",)*4, "22222222", F(1, 2)),
        ("2+2", ("10", "10", "00", "00")*2, "22222222", F(1, 2)),
        ("unknown", ("??",)*8, "21201111", F(2, 3)),
    ):
        curves = shared_curves(group_data(rows[:4], mask[:4]),
                               group_data(rows[4:], mask[4:]), h)
        results[key+" "+mask] = {p: fractions(c, h) for p, c in zip(POLICIES, curves)}
    return results


def shared_run():
    from collections import Counter
    from hashlib import sha256

    codes = ["".join(s) for s in product("012", repeat=4)]
    mixed = [len(set(i+j)) == 3 for i in codes for j in codes]
    tables = ["".join(s) for s in product("01?", repeat=4)] + ["X", "Y", "J", "K"]
    counts = {str(h): [[0]*5 for _ in POLICIES] for h in WEIGHTS}
    digests = {}
    for key in tables:
        rows = mixed_rows(key)
        H = [group_data(rows[:4], m) for m in codes]
        L = [group_data(rows[4:], m) for m in codes]
        for h in WEIGHTS:
            curves = [shared_curves(a, b, h) for a in H for b in L]
            for item, n in Counter(c for c, keep in zip(curves, mixed) if keep).items():
                for j, curve in enumerate(item):
                    for cap, (lo, hi) in enumerate(curve):
                        if 20*lo > 4*h.denominator:
                            counts[str(h)][j][cap] += n
            # H then L mask (lexical), policy, cap, low/high in ticks + 40.
            pack = {c: bytes(x+40 for curve in c for z in curve for x in z)
                    for c in set(curves)}
            digests[f"{key}|{h}"] = sha256(b"".join(map(pack.get, curves))).hexdigest()
    return dict(cases=shared_cases(), counts=counts, digests=digests,
                total=len(tables)*len(codes)**2*len(WEIGHTS)*len(BUDGETS),
                mixed_per_cell=len(tables)*sum(mixed))


def show_shared():
    data = shared_run()
    if sys.argv[2:] == ["--json"]:
        print(json.dumps(data, default=str, sort_keys=True))
        return
    print("Settings before protection policies", data["total"])
    print("Lower > 1/20 out of", data["mixed_per_cell"], "mixed cases per weight and cap")
    print("h protected b=0 1 2 3 4")
    for h, matrix in data["counts"].items():
        for policy, counts in zip(POLICIES, matrix):
            print(h, policy, *counts)
    print("b=1. RD and consistency-only causal bounds")
    for name, conditions in data["cases"].items():
        for policy, curve in conditions.items():
            print(name, policy, *(curve[1] or ("incompatible",)))


if __name__ == "__main__":
    if sys.argv[1:2] == ["--shared"]:
        show_shared()
        sys.exit(0)
    if sys.argv[1:2] == ["--mixed"]:
        show_mixed()
        sys.exit(0)
    result = run()
    if sys.argv[1:] == ["--json"]:
        print(json.dumps(result, default=str, sort_keys=True))
    else:
        print("12,450 settings. Each row gives the b=1 bounds and first failures in b=0..4.")
        print("table h mode RD_min RD_max causal_min causal_max first<=0 first<=1/20")
        for label, key in zip("ABXY", (A, B, "X", "Y")):
            for h in WEIGHTS:
                for mode in MODES:
                    curve = [result[f"{key}|{h}|{mode}|{b}"] for b in BUDGETS]
                    fails = [next((b for b in BUDGETS if curve[b][0] <= cut), "-")
                             for cut in (0, F(1, 20))]
                    print(label, h, mode, *curve[1], *fails)
