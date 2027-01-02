"""Separate changes in timing tolerance from changes of population."""

from degree import decision
from fixed import nested
from free import profile, scan


def widen(primary, old, wide):
    assert set(primary) <= set(wide)
    all_arcs, reference = scan(wide, 36)
    common = {m: all_arcs[m] for m in primary}
    for m in primary:
        nested(old[m], common[m])
        assert wide[m].near <= primary[m].near
        if wide[m].far is not None:
            assert primary[m].far is not None and primary[m].far <= wide[m].far
    profile("w=0.6 original strict marks", {m: wide[m] for m in primary},
            common, {m: reference[m] for m in primary})
    lost = [m for m in primary if decision(old[m]) and not decision(common[m])]
    print("lost by widening boxes", len(lost), "first", lost[:1])
    profile("w=0.6 own strict marks", wide, all_arcs, reference)
