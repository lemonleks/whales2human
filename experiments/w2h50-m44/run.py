"""M44. Local March replay. Only aggregates go to standard output."""
import csv
import hashlib
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path
from statistics import median, mean
from typing import NamedTuple

BASE = Path(__file__).resolve().parent
PUBLIC = BASE.parent / "inputs" / "public" / "experiments"
TAGS = (4400837, 4405841, 4405843, 4405963)
OMIT = 4405963


def utc(s):
    stamp = datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()
    if not stamp.is_integer():
        raise ValueError("fractional timestamp")
    return int(stamp)


class Dive(NamedTuple):
    tag: int
    index: int
    start: int
    end: int

    @property
    def key(self):
        return f"{self.tag}:{self.index}"

    @property
    def length(self):
        return self.end - self.start


class Decision(NamedTuple):
    b: Dive
    a: Dive
    gap: str
    own: float
    peer: float

    def errors(self):
        return abs(self.own-self.b.end)/60, abs(self.peer-self.b.end)/60


def read():
    folder = PUBLIC / "recheck-companion-return-at-departure"
    code = (folder / "score.py").read_bytes()
    if hashlib.sha256(code).hexdigest() != "d25ab9048f8fd946a5742e6fcaae034285f39557fccba4016f0b2fbf2ca88f08":
        raise ValueError("source mismatch")
    digest, = re.findall(r'^DIGEST = "([a-f0-9]{64})"$', code.decode(), re.M)
    data = (PUBLIC / "up-together" / "dives.csv").read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("DIGEST mismatch")
    reader = csv.DictReader(data.decode().splitlines())
    if reader.fieldnames != "whale leaves turns back deepest_m".split():
        raise ValueError("header mismatch")
    rows = list(reader)
    if len(rows) != 2106:
        raise ValueError("manifest size")
    spans = defaultdict(list)
    for row in rows:
        tag = int(row["whale"])
        if tag in TAGS:
            spans[tag].append((utc(row["leaves"]), utc(row["back"])))
    records = {}
    for tag in TAGS:
        seq = sorted(spans[tag])
        if not seq or any(x >= y for x,y in seq) or any(p[1] > q[0] for p,q in zip(seq,seq[1:])):
            raise ValueError("invalid timeline")
        records[tag] = [Dive(tag,i,x,y) for i,(x,y) in enumerate(seq,1)]
    return records


def classify(x,y,u,v):
    if x+120 < v and y-120 > u:
        return "overlap"
    if y+120 <= u or v <= x-120:
        return "disjoint"
    return "ambiguous"


def choose(pool,t):
    return max((a for a in pool if a.start+300 <= t < a.end),
               key=lambda a: (a.start,-a.tag), default=None)


def issue(rows,b,pool):
    t = b.start
    a = choose(pool,t)
    if a is None:
        return "no_A", None
    if min(a.index,b.index) == 1:
        return "no_gap", None
    ar, br = rows[a.tag][:a.index-1], rows[b.tag][:b.index-1]
    if ar[-1].end >= a.start or br[-1].end >= t:
        return "no_gap", None
    gap = classify(ar[-1].end,a.start,br[-1].end,t)
    if gap == "ambiguous":
        return gap, None
    candidates = []
    for p,d in zip(br,br[1:]):
        if d.start >= t-43200 and p.end < d.start and d.end < t:
            distance = abs(d.start-p.end-(t-br[-1].end)) + abs(p.length-br[-1].length)
            candidates.append((distance,-d.start,d.length))
    if len(candidates) < 3:
        return "no_B_history", None
    own = t + median(z for _,_,z in sorted(candidates[-8:])[:3])
    recent = [d.length for d in ar if d.start >= a.start-43200 and d.end < a.start][-5:]
    compatible = [z for z in recent if z > t-a.start]
    if len(compatible) < 2:
        return "no_A_history", None
    peer = (own + a.start + median(compatible))/2
    return "scored", Decision(b,a,gap,own,peer)


def collect(rows,omit=None):
    counts = Counter()
    out = []
    lo, hi = utc("2007-03-27T21:50:00Z"), utc("2007-03-30T00:00:00Z")
    tags = set(rows)-{omit}
    for tag in sorted(tags):
        pool = [d for k in tags-{tag} for d in rows[k]]
        for b in rows[tag]:
            if lo <= b.start < hi:
                counts["indexed"] += 1
                status, value = issue(rows,b,pool)
                counts[status] += 1
                if value:
                    out.append(value)
    return counts,out


def index(values):
    out = {i.b.key:i for i in values}
    if len(out) != len(values):
        raise ValueError("unresolved: duplicate receiver")
    return out


def audit(before,after):
    x,y = index(before),index(after)
    joined = {k:(x.get(k),y.get(k)) for k in sorted(x.keys() | y.keys())}
    stats = Counter()
    for i,j in joined.values():
        label = (i.gap if i else "missing")+"_to_"+(j.gap if j else "missing")
        stats[label] += 1
        if i and j:
            if i.b != j.b or i.own != j.own:
                raise ValueError("receiver mismatch")
            p,g = i.a.key != j.a.key, i.gap != j.gap
            stats["matched"] += 1
            stats["switch"] += p
            stats["category"] += g
            stats["both"] += p and g
            stats["either"] += p or g
            stats[label+"_switch"] += p
            stats[label+"_forecast"] += i.peer != j.peer
    a = {k for k,(i,j) in joined.items() if i and i.gap=="overlap"}
    b = {k for k,(i,j) in joined.items() if j and j.gap=="overlap"}
    c = a & b
    if not c:
        raise ValueError("unresolved: no common overlap")
    def group(name,roster,keys):
        stats[name+"_n"] = len(keys)
        if keys:
            errors = [roster[k].errors() for k in keys]
            stats[name+"_own"],stats[name+"_peer"] = map(mean,zip(*errors))
            stats[name+"_gain"] = mean(u-v for u,v in errors)
            stats[name+"_worse"] = sum(u<v for u,v in errors)
            return stats[name+"_gain"]
    m0 = group("original",x,a)
    m1 = group("reduced",y,b)
    u = group("common0",x,c)
    v = group("common1",y,c)
    group("removed",x,a-b)
    group("added",y,b-a)
    group("removed_receiver",x,[k for k in a-b if x[k].b.tag==OMIT])
    group("removed_companion",x,[k for k in a-b if x[k].a.tag==OMIT])
    stats.update(dict(removal=u-m0,change=v-u,addition=m1-v,delta=m1-m0))
    stats["residual"] = stats["delta"]-sum(stats[k] for k in ("removal","change","addition"))
    return dict(stats),joined


def replay():
    rows = read()
    first,x = collect(rows)
    last,y = collect(rows,OMIT)
    stats,joined = audit(x,y)
    for name,gates in (("before",first),("after",last)):
        for gate in "indexed no_A no_gap ambiguous no_B_history no_A_history scored".split():
            stats[name+"_"+gate] = gates[gate]
    return stats,joined


if __name__ == "__main__":
    summary,_ = replay()
    writer = csv.writer(sys.stdout,lineterminator="\n")
    writer.writerow(["metric","value"])
    writer.writerows(sorted(summary.items()))
