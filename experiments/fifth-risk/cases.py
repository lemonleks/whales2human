"""Fifth-mark forecast, separating the four gaps available there from the tail."""
from dataclasses import dataclass
from decimal import Decimal as D


@dataclass(frozen=True)
class Case:
    group: str
    label: str
    sharp: bool
    quick: bool
    seven: bool


def prefix(a, b, c, d):
    if min(a, b) < D(".220") or not D(".015") <= c < D(".160"):
        return None
    return 6 * c < a + b, d < D(".130")


def eligible(rows, floor=0):
    out = []
    for row in rows:
        if len(row.gaps) < 4 or row.gaps[3] < floor:
            continue
        flags = prefix(*row.gaps[:4])
        if flags is not None:
            out.append(Case(row.group, row.label, *flags, len(row.gaps) >= 6))
    return out


def describe(rows):
    openings = [r for r in rows if len(r.gaps) >= 3 and
                prefix(*r.gaps[:3], D(0)) is not None]
    chosen = eligible(openings)
    print("kept", len(rows), "W04", len(openings), "no fifth", len(openings)-len(chosen),
          "cases", len(chosen), "groups", len({c.group for c in chosen}))
    return chosen
