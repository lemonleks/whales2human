"""Change the view and timing screens, retaining fixed model definitions."""
from decimal import Decimal
from forecast import by, score, train
from cases import eligible
from remote import first_views


def variants(panels, base, raw, legacy):
    first = {date: min(r.view for r in group) for date, group in by(raw["train"]).items()}
    kept = [r for r in raw["train"] if first[r.group] == r.view]
    yield "one tag", dict(panels, train=eligible(kept))
    yield "all views", {k: eligible(v) for k, v in raw.items()}
    yield "gap four >=15 ms", {k: eligible(v, Decimal(".015")) for k, v in base.items()}
    yield "historical remote", dict(panels, later=legacy)


def run(panels, base, raw, legacy):
    for name, panel in variants(panels, base, raw, legacy):
        model = train(panel["train"])
        print(name, "training", len(panel["train"]))
        for tag in ("older", "later"):
            rows = panel[tag]
            print(tag, len(rows), "gains by group %+.8f by row %+.8f" %
                  (score(model, rows)[2], score(model, rows, True)[2]))


def diagnose(raw, local, legacy):
    """Post-score audit of the remote mild-slow denominator mismatch."""
    for name, source, other in [("local only", local, legacy), ("legacy only", legacy, local)]:
        print(name, sorted(c.label for c in set(source) - set(other)))
    for r in raw:
        if r.label not in {c.label for c in set(legacy) - set(local)}:
            continue
        earlier = raw[:raw.index(r)]
        for old in first_views([x for x in earlier if x.group == r.group], "local"):
            if len(old.gaps) != len(r.gaps):
                continue
            distance = max(abs(a - b) for a, b in zip(old.gaps, r.gaps))
            if distance <= Decimal(".002"):
                print("excluded", r.label, "by", old.label, "max ms", float(1000*distance))
                break
