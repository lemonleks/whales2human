"""Calculate finite-table response duration bounds on the pinned workbook."""
import hashlib
import json
import re
import sys
import zipfile
from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from xml.etree import ElementTree as ET

SHA = "f5f1451094315f0519454965832c8535d3676bf40f776fcb998fbc7641a0fb85"
ALLIANCES = {
    "KS": "CEB PAS PON DEE MOG DNG",
    "PD": "FRE RID BIG NAT WAB",
    "RR": "SMO COO URC",
}
TEAM = {male: team for team, males in ALLIANCES.items() for male in males.split()}
BOUND = F(60)
AMBIGUOUS = {"PB17", "PB37"}


@dataclass(frozen=True)
class Trial:
    id: str
    caller: str
    roster: tuple
    alliance: str
    order: int
    mate: bool
    female: bool
    visible: int | None
    duration: F | None


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Workbook digest differs from plan")
    with zipfile.ZipFile(path) as z:
        strings = ["".join(n.text or "" for n in s.iterfind(".//{*}t"))
                   for s in ET.fromstring(z.read("xl/sharedStrings.xml"))]
        rows = ET.fromstring(z.read("xl/worksheets/sheet1.xml")).findall(".//{*}row")
    trials = []
    for row in rows:
        c = {}
        for cell in row.findall("{*}c"):
            column = cell.attrib["r"].rstrip("0123456789")
            v = cell.findtext("{*}v")
            if v is not None and column in "ABDEFGILP":
                c[column] = (strings[int(v)] if cell.get("t") == "s" else v).strip()
        if row.get("r") == "1":
            if [c.get(k) for k in "AILP"] != [
                "Playback #", "Visual Response", "Response Duration (sec.)", "PB Type"
            ]:
                raise ValueError("Unexpected headers")
            continue
        id_ = c["A"]
        caller = c["B"].upper()
        roster = tuple(sorted(c["D"].upper().split()))
        team = c["F"]
        order = int(c["G"])
        mate = c["P"] == "second"
        visible = c.get("I", "").upper()
        duration = c.get("L", "").upper()
        if (not roster or len(set(roster)) != len(roster)
                or any(TEAM[male] != team for male in roster)
                or (TEAM[caller] == team) != mate
                or order not in (1, 2) or c["P"] not in ("second", "third")
                or visible not in ("", "NA", "0", "1")):
            raise ValueError(f"Unexpected metadata or visible flag at {id_}")
        raw = None if duration in ("", "NA") else F(duration)
        if raw is not None and raw < 0:
            raise ValueError(f"Negative duration at {id_}")
        trials.append(Trial(id_, caller, roster, team, order, mate,
                            bool(re.search(r"\bfemale\b", c["E"], re.I)) or id_ == "PB33",
                            None if visible in ("", "NA") else int(visible), raw))
    if sorted(t.id for t in trials) != sorted(f"PB{i}" for i in range(1, 41)):
        raise ValueError("Expected PB1–PB40 exactly once")
    return trials


def groups(trials, key):
    table = defaultdict(lambda: ([], []))
    for trial in trials:
        table[key(trial)][int(trial.mate)].append(trial)
    return {group: arms for group, arms in table.items() if all(arms)}


def stratum(sides, flags, high):
    items = []
    for arm, trials in enumerate(sides):
        available = []
        for t in trials:
            if flags[t.id]:
                largest = bool(arm) == high
                value = (BOUND if largest else F(0)) if t.duration is None else min(BOUND, t.duration)
                available.append((t.id, value, F(1, len(trials))))
        available.sort(key=lambda item: (item[1], item[0]), reverse=bool(arm) == high)
        items.append(available)
    common = min(sum((item[2] for item in arm), F(0)) for arm in items)
    return items, common


def trim(items, mass):
    selected = {}
    total = F(0)
    for id_, value, weight in items:
        take = min(weight, mass)
        if take == 0:
            break
        selected[id_] = take
        total += value * take
        mass -= take
    if mass:
        raise ValueError("Requested mass exceeds available response weight")
    return total, selected


def evaluate(cells, r):
    signed = F(0)
    retained = {}
    for (ally, mate), mass in cells:
        a, wa = trim(ally, mass * r)
        b, wb = trim(mate, mass * r)
        signed += b - a
        retained.update(wa)
        retained.update(wb)
    return signed, retained


def last_equality(low, high):
    knots = {F(0), F(1)}
    for cells in (low, high):
        for arms, mass in cells:
            if mass:
                for items in arms:
                    cumulative = F(0)
                    for _, _, weight in items:
                        cumulative += weight / mass
                        if cumulative < 1:
                            knots.add(cumulative)
    candidates = sorted(knots)
    lower = [evaluate(low, r)[0] for r in candidates]
    upper = [evaluate(high, r)[0] for r in candidates]
    feasible = []
    for i, (left, right) in enumerate(zip(candidates, candidates[1:])):
        start, end = left, right
        for a, b in ((lower[i], lower[i + 1]), (-upper[i], -upper[i + 1])):
            if min(a, b) > 0:
                break
            if (a > 0) != (b > 0):
                crossing = left + (right - left) * a / (a - b)
                if a > 0:
                    start = max(start, crossing)
                else:
                    end = min(end, crossing)
        else:
            if end >= start and end > 0:
                feasible.append(end)
    return max(feasible, default=None)


def describe(inputs):
    if not inputs:
        return None
    count = len(inputs)
    trials = [t for arms in inputs.values() for side in arms for t in side]
    uncertain = [t.id for t in trials if t.visible is None]
    fixed = {t.id: t.visible for t in trials}
    retention = (F(1), F(9, 10), F(3, 4), F(1, 2))
    durations = [[[], []] for _ in range(2)]
    for side in range(2):
        for capped in range(2):
            for arms in inputs.values():
                selected = [t.duration for t in arms[side] if t.visible == 1 and t.duration is not None]
                if selected:
                    values = [min(x, BOUND) if capped else x for x in selected]
                    durations[capped][side].append(sum(values) / len(values))
    naive = []
    for ally, mate in durations:
        naive.append(sum(mate) / len(mate) - sum(ally) / len(ally) if ally and mate else None)
    bounds = {r: [None, None] for r in retention}
    witnesses = {}
    masses = []
    responder = [[], []]
    all_opportunity = [[], []]
    equal = None
    zero = 0
    nonpositive = None
    for mask in product((0, 1), repeat=len(uncertain)):
        flags = fixed | dict(zip(uncertain, mask))
        low = [stratum(arms, flags, False) for arms in inputs.values()]
        high = [stratum(arms, flags, True) for arms in inputs.values()]
        common = sum(cell[1] for cell in low)
        masses.append(common / count)
        for side in range(2):
            responder[side].append(sum(sum(flags[t.id] for t in arms[side]) / F(len(arms[side]))
                                       for arms in inputs.values()) / count)
        for end, cells in enumerate((low, high)):
            signed, _ = evaluate(cells, F(1))
            # At full responder mass, no selection is used in the all-opportunity mean.
            full = sum(trim(mate, sum(item[2] for item in mate))[0]
                       - trim(ally, sum(item[2] for item in ally))[0]
                       for (ally, mate), _ in cells)
            all_opportunity[end].append(full / count)
        if common == 0:
            zero += 1
            continue
        for r in retention:
            for end, cells in enumerate((low, high)):
                signed, weights = evaluate(cells, r)
                value = signed / (common * r)
                old = bounds[r][end]
                if old is None or (value < old if end == 0 else value > old):
                    bounds[r][end] = value
                    witnesses[f"{r}-{end}"] = {"flags": flags, "weights": weights}
        r_equal = last_equality(low, high)
        if r_equal is not None and (equal is None or r_equal > equal):
            equal = r_equal
            v_low, w_low = evaluate(low, equal)
            v_high, w_high = evaluate(high, equal)
            witnesses["equal"] = {"flags": flags, "retention": equal,
                                  "upper_mix": -v_low / (v_high - v_low) if v_high != v_low else F(0),
                                  "lower_weights": w_low, "upper_weights": w_high}
        if r_equal is not None:
            nonpositive = max(r_equal, nonpositive or F(0))
        if evaluate(low, F(1))[0] <= 0:
            nonpositive = F(1)
    return {"count": count, "n": [sum(len(a[side]) for a in inputs.values()) for side in range(2)],
            "callers": len({t.caller for t in trials}), "males": len({m for t in trials for m in t.roster}),
            "alliances": len({t.alliance for t in trials}), "naive": naive,
            "responder": [[min(side), max(side)] for side in responder],
            "mass": [min(masses), max(masses)], "undefined": zero, "bounds": bounds,
            "all": [min(all_opportunity[0]), max(all_opportunity[1])],
            "equal": equal, "nonpositive": nonpositive, "witnesses": witnesses}


def views(trials):
    roster = lambda t: t.roster
    primary = groups(trials, roster)
    result = {
        "primary": primary,
        "pooled": groups(trials, lambda t: "*"),
        "alliance": groups(trials, lambda t: t.alliance),
        "first": groups([t for t in trials if t.order == 1], roster),
        "roster-order": groups(trials, lambda t: (t.roster, t.order)),
        "no-ambiguous": groups([t for t in trials if t.id not in AMBIGUOUS], roster),
        "no-female": groups([t for t in trials if not t.female], roster),
        "singleton": groups([t for t in trials if len(t.roster) == 1 and t.id not in AMBIGUOUS], roster),
    }
    unresolved = [Trial(t.id, t.caller, t.roster, t.alliance, t.order, t.mate, t.female, None, None)
                  if t.id in AMBIGUOUS else t for t in trials]
    result["unresolved-PB17-PB37"] = groups(unresolved, roster)
    for key, arms in primary.items():
        result["drop-" + "+".join(key)] = {k: a for k, a in primary.items() if k != key}
    for alliance in sorted(ALLIANCES):
        result["drop-" + alliance] = {k: a for k, a in primary.items() if a[0][0].alliance != alliance}
    return result


def main():
    trials = read(Path(sys.argv[1]))
    results = {}
    for label, data in views(trials).items():
        result = describe(data)
        if result is None:
            print(label, "unavailable")
            continue
        if label == "primary" and (result["n"] != [16, 14] or result["alliances"] != 3):
            raise ValueError("Primary metadata coverage differs from frozen plan")
        results[label] = result
        lo, hi = result["bounds"][F(1)]
        display = lambda v: "NA" if v is None else f"{float(v):.4f}"
        print(f"{label}: {result['count']} strata, {result['n'][1]}/{result['n'][0]} teammate/ally, "
              f"duration [{display(lo)}, {display(hi)}] s, equality retention {display(result['equal'])}")
    print("Primary roster counts (teammate/ally):", [tuple(map(len, a[::-1])) for a in views(trials)["primary"].values()])
    print("Known positive/negative/unknown visible:", *(sum(t.visible == v for t in trials) for v in (1, 0, None)))
    print("Missing durations:", sum(t.duration is None for t in trials))
    print("Positive duration with visible=0:", sum(t.visible == 0 and bool(t.duration) for t in trials))
    main_result = results["primary"]
    print("Primary capped responder-only contrast:", display(main_result["naive"][1]), "s")
    print("Primary capped all-opportunity bounds:", *(display(v) for v in main_result["all"]), "s")
    print("Primary responder fractions (teammate then ally):",
          *([display(v) for v in values] for values in reversed(main_result["responder"])))
    print("Primary common mass:", *(display(v) for v in main_result["mass"]))
    for r, limits in main_result["bounds"].items():
        print(f"Retention {r}:", *(display(v) for v in limits), "s")
    eligible = main_result["undefined"] == 0
    print("Primary verdict:", "positive at maximum common mass"
          if eligible and main_result["bounds"][F(1)][0] > 0 else "positive direction not established")
    if len(sys.argv) == 4 and sys.argv[2] == "--witness":
        public = lambda obj: str(obj) if isinstance(obj, F) else vars(obj)
        for result in results.values():
            result["bounds"] = {str(r): limits for r, limits in result["bounds"].items()}
        Path(sys.argv[3]).write_text(json.dumps({"trials": trials, "results": results},
                                               default=public, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
