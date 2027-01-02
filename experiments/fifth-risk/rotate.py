"""Expected loss under all within-group nonidentity cyclic shifts."""
from dataclasses import replace
from statistics import mean
from forecast import by, errors


def contrast(fit, rows):
    def delta(unit):
        shifts = list(range(1, len(unit))) or [0]
        real = mean(errors(fit, r)[1] for r in unit)
        fake = mean(errors(fit, replace(r, quick=unit[(j+s) % len(unit)].quick))[1]
                    for s in shifts for j, r in enumerate(unit))
        return len(unit) * (fake - real)

    strata = by(rows, key=lambda c: (c.group, c.sharp))
    changed = [v for v in strata.values() if len({c.quick for c in v}) > 1]
    margins = []
    for sample in by(rows).values():
        parts = by(sample, key=lambda c: c.sharp)
        margins.append(sum(delta(unit) for unit in parts.values()) / len(sample))
    return len(changed), len(strata), sum(map(len, changed)), mean(margins)
