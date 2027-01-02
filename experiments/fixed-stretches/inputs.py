"""Reconstruct the T-4416 contrasts without changing the source tables."""
import ast
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
from runpy import run_path
as_published = run_path(str(Path(__file__).resolve().parents[2] / 'tools/as_published.py'))['as_published']

M = 10**6
G = 60*M
PAD = 4*M


def ticks(x):
    return int((Decimal(str(x or 0))*M).to_integral_value())


def text(path, digest):
    data = as_published(path, digest).read_bytes().replace(b"\r\n",b"\n")
    assert sha256(data).hexdigest()==digest
    return data.decode("utf-8-sig")


def inputs(marks, project):
    root = Path(project)
    folder = root/"experiments/galapagos-ocean/extensions/dominica"
    raw = Path(marks).read_bytes()
    assert sha256(raw).hexdigest()=="17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
    s = text(folder/"retag_context.csv","dbd6385981db117d575a95a392780383fd48b57b8f88bed53fe865ec57a45eda")
    d = text(folder/"deployments.csv","17cb8518603603691ff54dde4b3505e41c79c8f2ef67a47d6b1da7baaf3b6304")
    context = {int(r['row']):r for r in csv.DictReader(s.splitlines())}
    date = {r['tag']:r['date'] for r in csv.DictReader(d.splitlines())}
    # Read constants without executing code from the project.
    f = text(root/"tools/s06.py","092ecc707559ce7471744e7e39e3f0cae945d99e6a143a38789cec0ae9a5b225")
    source = ast.parse(f)
    def table(key):
        expr, = (n.value for n in source.body if isinstance(n,ast.Assign)
                 and isinstance(n.targets[0],ast.Name) and n.targets[0].id==key)
        return {k[:2]+k.split("_")[1]:v for k,v in ast.literal_eval(expr).items()}
    alerts = text(root/"tools/known-faults.csv","54864a47240eaf80df818539d0e5b7bc33b62a68853243b73a6e3b44582fd1fb")
    skipped, = (r["recordings"] for r in csv.DictReader(alerts.splitlines())
                if r['id']=="s06-skipped-seconds")
    skip = {k[:2]+k.split("_")[1] for k in skipped.split()}
    end,faults = table("END"),table("FAULTS")
    groups = defaultdict(list)
    for k,r in enumerate(csv.DictReader(raw.decode("utf-8-sig").splitlines()),2):
        c = context[k]
        tag = r["Tag"]
        assert tag==c["tag"]
        who = r["Name"].strip().upper()
        if who in ("","NAN","UNKNOWN","UNK","0"):
            who = "unknown "+tag
        label = int(Decimal(r['Focal'])) if r['Focal'] else -1
        t = ticks(r["TsTo"])
        n = int(Decimal(r["nClicks"]))
        spans = tuple(ticks(r[f"ICI{i}"]) for i in range(1,41))
        grade = None
        if label==1 and c["dual_credit"]=="0" and c["motion"]=="ok":
            grade = int(Decimal(c["vertical_ms"])>Decimal("0.2"))
        issue = any(t>=ticks(a) and t-6400000<=ticks(b) for a,b in faults.get(tag,()))
        groups[tag].append(Mark(t,n,spans,label,who,grade,issue))
    return groups,date,skip,end


@dataclass(frozen=True)
class Mark:
    t: int
    n: int
    gaps: tuple
    label: int
    wearer: str
    grade: object
    issue: bool

    def incomplete(self):
        return self.n<2 or self.n>41 or min(self.gaps[:self.n-1])<=0

    def clicks(self):
        when = self.t
        yield when
        for g in self.gaps[:self.n-1]:
            when += g
            yield when


def copy_like(x,y):
    if abs(x.t-y.t)<1000:
        return True
    return (abs(x.t-y.t)<2*M and x.n==y.n and
            all(abs(a-b)<10000 for a,b in zip(x.gaps,y.gaps)))


def panel(data, guarded, counts):
    groups,date,skip,end = data
    for tag,raw in groups.items():
        marks = raw
        if guarded:
            if tag in skip:
                counts["skipped rows"] += len(raw)
                continue
            marks = [m for m in raw if tag not in end or m.t<ticks(end[tag])]
            counts["late rows"] += len(raw)-len(marks)
        fixed = [m for m in marks if m.label==1]
        bouts = []
        last = None
        for m in sorted(marks,key=lambda x:x.t):
            if last is None or m.t-last>G:
                bouts.append([])
            bouts[-1].append(m)
            last = m.t
        for records in bouts:
            counts["stretches"] += 1
            if guarded and any(m.label>=0 and m.incomplete() for m in records):
                counts["incomplete stretches"] += 1
                counts["rows therein"] += len(records)
                continue
            a = records[0].t
            all_times = {m.t-a for m in records}
            cues,other,kept = [],set(),0
            for m in records:
                if m.label==0:
                    if any(copy_like(m,z) for z in fixed):
                        counts["copies"] += 1
                    elif guarded and any(abs(x-y)<=1000 for x in m.clicks()
                            for z in fixed if not z.incomplete() for y in z.clicks()):
                        counts["shared click"] += 1
                    else:
                        kept += 1
                        other.add(m.t-a)
                if m.grade is not None:
                    if guarded and m.issue:
                        counts["pressure"] += 1
                    else:
                        cues.append((m.wearer,m.grade,m.t-a))
            counts["collapsed"] += kept-len(other)
            counts["zero times"] += len(other)
            counts["eligible cues"] += len(cues)
            counts["sinking cues"] += sum(c[1] for c in cues)
            if cues:
                yield tag,date[tag],cues,sorted(all_times-other),sorted(other)
