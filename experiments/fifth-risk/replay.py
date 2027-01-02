"""One replay for both implementations. Run with Python -IB and a data root."""
from contextlib import redirect_stdout
import io
from math import isclose
from pathlib import Path
import subprocess
import sys
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import analysis
import independent
from forecast import by, train, score


def match(left, right):
    if not isclose(left, float(right), rel_tol=0, abs_tol=1e-13):
        raise ValueError(f"{left} != {right}")


def cross(primary, alternative):
    panels, _, _, legacy, _ = primary
    datasets = [panels[k] for k in ("train", "older", "later")] + [legacy]
    for rows, independent_rows in zip(datasets, alternative, strict=True):
        expected = [(c.label, c.group, 2*int(not c.sharp) + int(not c.quick),
                     int(c.seven)) for c in rows]
        if expected != independent_rows:
            raise ValueError("Disagreement on row locators, cell assignments or outcomes")
        print(len(expected), "complete case records agree")
    fit = train(datasets[0])
    for rows, other in zip(datasets[1:], alternative[1:], strict=True):
        grouped, pooled, profile = independent.gain(alternative[0], other)
        match(score(fit, rows)[2], grouped)
        match(score(fit, rows, pooled=True)[2], pooled)
        for group, part in by(rows).items():
            match(score(fit, part)[2], profile[group])
            reduced = [x for x in rows if x.group != group]
            match(score(fit, reduced)[2],
                  (sum(profile.values())-profile[group]) / (len(profile)-1))
        for day in analysis.influence.DAYS.values():
            fit_minus = train([x for x in datasets[0] if x.group != day])
            exact, _, _ = independent.gain([x for x in alternative[0] if x[1] != day], other)
            match(score(fit_minus, rows)[2], exact)
        print(len(profile), "group comparisons, omissions and all seven refits agree")


def verify(root):
    subprocess.run([sys.executable, "-IB", str(HERE / "test_forecast.py")], check=True)

    def record(name, function):
        with redirect_stdout(io.StringIO()) as buffer:
            result = function(root)
        if buffer.getvalue() != (HERE / name).read_text():
            raise ValueError(name + " differs")
        print(name, "matches")
        return result

    primary = record("scores.txt", analysis.main)
    other = record("independent.txt", independent.reproduce)
    cross(primary, other)


if __name__ == "__main__":
    verify(Path(sys.argv[1]))
