"""Independent Map Task recount using DOM XML and rational timestamps."""

from collections import Counter, defaultdict
from fractions import Fraction as F
import hashlib
import json
from pathlib import Path
import re
from statistics import mean
import sys
from xml.dom import minidom
from zipfile import ZipFile


PIN = "d6126b417d111233806c6319b0c3fbddf58fa0ccb9c80405ba87f760b9504416"
Q = ("query_yn", "query_w", "check")
R = ("clarify", "reply_w", "reply_y", "reply_n")
TENTH = F(1, 10)
BASE = "maptaskv2-2/Data/"


def nodes(root):
    return [n for n in root.childNodes if n.nodeType == n.ELEMENT_NODE]


def text(node):
    return "".join(x.data if x.nodeType in (x.TEXT_NODE, x.CDATA_SECTION_NODE) else text(x)
                   for x in node.childNodes)


def attr(node, key):
    return node.getAttribute(key)


def read(z, name):
    return minidom.parseString(z.read(BASE + name)).documentElement


def flagged(node):
    return attr(node, "meta") == "true_meta" or attr(node, "aban") == "true_aban"


def table(elements):
    rows = {attr(n, "id"): n for n in elements}
    if len(rows) != len(elements):
        raise ValueError("Duplicate XML ID")
    return rows


def resolve(node, streams):
    output = set()
    for child in nodes(node):
        if child.localName != "child":
            continue
        filename, span = attr(child, "href").split("#")
        keys = list(streams[filename])
        match = re.fullmatch(r"id\(([^)]+)\)(?:\.\.id\(([^)]+)\))?", span)
        if match is None:
            raise ValueError("Unexpected pointer")
        first, last = match.groups()
        lo, hi = keys.index(first), keys.index(last or first)
        if hi < lo:
            raise ValueError("Reversed stand-off range")
        output.update(keys[lo:hi+1])
    return output


def corpus(z):
    roots = {}
    edges = []
    valid_people = table(list(read(z, "corpus-resources/maptask-participants.xml").getElementsByTagName("speaker")))
    valid_maps = table(list(read(z, "corpus-resources/maptask-landmarks.xml").getElementsByTagName("map")))
    for d in read(z, "corpus-resources/maptask-corpus.xml").getElementsByTagName("conv"):
        people = {}
        for n in nodes(d):
            ref = re.fullmatch(r"maptask-participants\.xml#id\(([^)]+)\)", attr(n, "href"))
            if ref is None or ref[1] not in valid_people:
                raise ValueError("Bad participant")
            people[attr(n, "role")] = ref[1]
        if set(people) != {"g", "f"} or attr(d, "map") not in valid_maps:
            raise ValueError("Bad map or role")
        edges.append(tuple(people.values()))
        roots[attr(d, "id")] = people["g"]
    groups = [{a, b} for a, b in edges]
    merged = []
    for group in groups:
        touching = [values for values in merged if group & values]
        merged = [values for values in merged if values not in touching]
        merged.append(group.union(*touching))
    group_ids = {person: min(group) for group in merged for person in group}
    if len(roots) != 128 or len(merged) != 16 or {len(g) for g in merged} != {4}:
        raise ValueError("Bad quartet inventory")
    return [(d, group_ids[p]) for d, p in sorted(roots.items())]


def covered(ranges, left, right):
    reach = None
    for lo, hi in sorted(ranges):
        if reach is None or lo > reach + TENTH:
            if lo > left:
                return False
            reach = hi
        else:
            reach = max(reach, hi)
        if reach >= right:
            return True
    return False


def dialogue(z, key, shift, vocabulary):
    times, words, lexemes = {}, {}, {}
    ranges, orders = {}, {}
    movetables, moves, owners = {}, {}, Counter()
    for role in ("g", "f"):
        prefix = f"{key}.{role}"
        offset = shift if role == "f" else F(0)
        tf, mf = prefix + ".timed-units.xml", prefix + ".moves.xml"
        timeline = table(nodes(read(z, "timed-units/" + tf)))
        ranges[role], orders[role] = [], []
        for uid, n in timeline.items():
            if n.tagName not in {"tu", "noi", "sil"}:
                continue
            lo, hi = (F(attr(n, name)) for name in ("start", "end"))
            if lo < 0 or hi < lo:
                raise ValueError("Invalid raw time")
            lo += offset
            hi += offset
            if hi > lo:
                ranges[role].append((lo, hi))
            if n.tagName == "tu":
                if uid in times:
                    raise ValueError("Untagged duplicate unit ID")
                words[uid] = n
                times[uid] = (lo, hi)
                lexemes[uid] = bool(re.search(r"[a-z]", text(n), re.ASCII | re.I))
                if hi > lo and lexemes[uid]:
                    orders[role].append(lo)
        movetables[mf] = table(nodes(read(z, "moves/" + mf)))
        for mid, m in movetables[mf].items():
            if mid in moves:
                raise ValueError("Untagged duplicate move ID")
            units = resolve(m, {tf: timeline}) & words.keys()
            moves[mid] = (m, role, units)
            owners.update(units)
    items = [
        (min(times[u][0] for u in us), max(times[u][1] for u in us), m_id)
        for m_id, (_, _, us) in moves.items() if us
    ]
    items.extend((*times[u], None) for u in words if not owners[u])
    items.sort(key=lambda row: row[0])
    counts = Counter(row[0] for row in items)
    games = table(list(read(z, "games/" + key + ".games.xml").getElementsByTagName("game")))
    member_to_games = defaultdict(set)
    game_members = {}
    for gid, game in games.items():
        members = {m for m in resolve(game, movetables) if moves[m][0].tagName == "move"}
        game_members[gid] = members
        for m in members:
            member_to_games[m].add(gid)

    def label(mid):
        return attr(moves[mid][0], "label")

    link_counts = Counter()
    for left, middle, right in zip(items, items[1:], items[2:]):
        chain = (left, middle, right)
        mids = tuple(row[2] for row in chain)
        if None in mids or any(counts[row[0]] > 1 for row in chain):
            continue
        a, b, c = (moves[mid] for mid in mids)
        if not (a[1] == c[1] != b[1]) or any(item[0].tagName != "move" for item in (a, b, c)):
            continue
        at, bt, ct = map(label, mids)
        if bt not in Q or ct not in R:
            continue
        positive = ct == "clarify"
        shared = member_to_games[mids[1]] & member_to_games[mids[2]]
        if shared:
            link_counts["linked", positive] += 1
        if len(shared) != 1 or any(len(member_to_games[m]) != 1 for m in mids):
            continue
        gid = next(iter(shared))
        game = games[gid]
        game_labels = [label(m) for m in game_members[gid]]
        if flagged(game) or attr(game, "type") != bt or sum(t in Q for t in game_labels) != 1 or sum(
            t in R for t in game_labels
        ) != 1:
            continue
        if not positive and ((bt == "query_w") != (ct == "reply_w")):
            continue
        parent = game.parentNode
        strict = (parent.localName == "game" and not flagged(parent)
                  and member_to_games[mids[0]] == {attr(parent, "id")})
        link_counts["before parent", positive] += 1
        if not strict:
            link_counts["parent excluded", positive] += 1
        if any(t not in vocabulary or t == "uncodable" for t in (at, bt, ct)) or any(
            flagged(item[0]) for item in (a, b, c)
        ):
            continue
        all_units = a[2] | b[2] | c[2]
        if any(owners[u] > 1 for u in all_units):
            continue
        lexical = [sorted(times[u] for u in item[2] if lexemes[u]) for item in (a, b, c)]
        if any(len(lst) < k for lst, k in zip(lexical, (3, 1, 3))) or any(
            hi <= lo for lst in lexical for lo, hi in lst
        ) or any(lo2 < hi or lo2 <= lo for lst in lexical for (lo, hi), (lo2, _) in zip(lst, lst[1:])):
            continue
        if any(not TENTH <= v <= 10 for v in (middle[0]-left[1], right[0]-middle[1])):
            continue
        before = left[0] - 10
        if before < 0 or any(not covered(intervals, before, right[1]) for intervals in ranges.values()):
            continue
        if any(lo < right[1] and hi > left[0] and hi > lo for u, (lo, hi) in times.items() if u not in all_units):
            continue
        start_a, start_b, start_c = ([lo for lo, _ in lst] for lst in lexical)
        gaps = [[v-u for u, v in zip(starts, starts[1:])] for starts in (start_a, start_c)]
        total_a, total_c = (sum(g) for g in gaps)
        repeat = (len(start_a) == len(start_c) and total_c >= F(11, 10)*total_a and min(gaps[1]) >= min(gaps[0])
                  and sum(abs(u/total_a-v/total_c) for u, v in zip(*gaps)) <= F(1, 5))
        pace = sum(before <= t < left[0] for t in orders[a[1]])
        yield (a[1], bt, len(start_a) >= 6, total_a, middle[1], pace >= 10, left[0], mids,
               positive, repeat, repeat and len(start_b) < len(start_a), strict)
    yield link_counts


def matching(rows, funnel):
    positives = sorted((x for x in rows if x[8]), key=lambda x: (x[4], x[6], x[7]))
    available = [x for x in rows if not x[8]]
    for a in positives:
        compatible = [b for b in available if a[:2] == b[:2]]
        if compatible:
            funnel["same_cell"] += 1
        screens = (
            ("count_band", lambda b: a[2] == b[2]),
            ("duration", lambda b: a[3] / 2 <= b[3] <= a[3] * 2),
            ("local_time", lambda b: abs(a[4]-b[4]) <= 120),
            ("prior_pace", lambda b: a[5] == b[5]),
            ("disjoint", lambda b: set(a[7]).isdisjoint(b[7])),
        )
        for name, screen in screens:
            compatible = [b for b in compatible if screen(b)]
            if compatible:
                funnel[name] += 1
        if compatible:
            b = sorted(compatible, key=lambda x: (abs(a[4]-x[4]), x[4], x[6], x[7][0]))[0]
            available.remove(b)
            yield a, b


def main(path, compare=None):
    if hashlib.sha256(path.read_bytes()).hexdigest() != PIN:
        raise ValueError("Archive hash mismatch")
    reference = json.loads(compare.read_text(encoding="utf-8")) if compare else None
    with ZipFile(path) as z:
        sample = corpus(z)
        scheme = read(z, "maptask.xml")
        vocabulary = {
            text(value).strip() for code in scheme.getElementsByTagName("code") if attr(code, "name") == "move"
            for field in nodes(code) if attr(field, "name") == "label" for value in nodes(field)
        }
        print(f"Independent inventory: {len(sample)} dialogues, {len(set(q for _, q in sample))} quartets")
        for shift in (F(0), -TENTH, TENTH):
            speaker_rows = defaultdict(list)
            linked = Counter()
            for key, quartet in sample:
                cases = list(dialogue(z, key, shift, vocabulary))
                linked.update(cases.pop())
                speaker_rows[quartet].append((key, cases))
            for stage in ("linked", "before parent", "parent excluded"):
                print(f"Independent {stage} {float(shift):+.2f}: clarify={linked[stage, True]} "
                      f"plain={linked[stage, False]}")
            for strict in (True, False):
                results = []
                counts = Counter()
                funnel = Counter()
                for group, conversations in speaker_rows.items():
                    for key, cases in conversations:
                        keep = [x for x in cases if x[11] or not strict]
                        counts.update(x[8] for x in keep)
                        results.extend((group, key, a, b) for a, b in matching(keep, funnel))
                prefix = f"{'strict' if strict else 'no-parent'} {float(shift):+.2f}"
                dialogues = len({key for _, key, _, _ in results})
                quartets = len({group for group, _, _, _ in results})
                print(f"Independent {prefix}: pairs={len(results)} dialogues={dialogues} quartets={quartets} "
                      f"eligible_clarify={counts[True]} eligible_plain={counts[False]}")
                print(f"  Unmatched clarify={counts[True] - len(results)} plain={counts[False] - len(results)}")
                print("  Independent clarify matching " + " ".join(
                    f"{name}={funnel[name]}"
                    for name in ("same_cell", "count_band", "duration", "local_time", "prior_pace", "disjoint")
                ))
                by_dialogue = defaultdict(list)
                for group, key, a, b in results:
                    by_dialogue[group, key].append((a[9], b[9], a[10], b[10]))
                dialogue_rows = defaultdict(list)
                for (group, _), pairs in by_dialogue.items():
                    dialogue_rows[group].append([F(sum(column), len(column)) for column in zip(*pairs)])
                if results:
                    values = [tuple(mean(col) for col in zip(*r)) for r in dialogue_rows.values()]
                    a, b, c, d = (mean(column) for column in zip(*values))
                    raw = [sum(column) for column in zip(*[x for pairs in by_dialogue.values() for x in pairs])]
                    print(f"  Raw hits/alarms recurrence={raw[0]}/{raw[1]} joint={raw[2]}/{raw[3]}")
                    print(f"  Independent J_full={float(c-d):+.6f} D={float((c-d-a+b)/2):+.6f}")
                if reference is not None:
                    keys = {(key, tuple(a[7]), tuple(b[7])): (a[9], b[9], a[10], b[10])
                            for _, key, a, b in results}
                    expected = {(x["dialogue"], tuple(x["clarify"]), tuple(x["ordinary"])):
                                tuple(x["recurrence"] + x["full"]) for x in reference[prefix]["pairs"]}
                    if keys != expected:
                        raise ValueError(f"Independent pair/sample mismatch for {prefix}")
                    print(f"  Pair IDs and detector values agree for {len(keys)} pairs")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv) == 3 else None)
