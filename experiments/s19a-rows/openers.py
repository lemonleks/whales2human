"""What T-2937, T-3113 and T-3263 say about the openers of S19A on any version of the table.

  python3 -I experiments/s19a-rows/openers.py S19A.csv                             the published table: the numbers of the three pages
  python3 -I experiments/s19a-rows/openers.py clicks.csv                           every click once (mend.py --clicks)
  python3 -I experiments/s19a-rows/openers.py S19A.csv --line 3462 clicks.csv      the published table with this line alone taken from clicks.csv

The cases, features, fits and scores come from the authors' own opener_bounds.py (@hey-dmitri) and study.py (@astandrik). Their programs stop
on another table because they compare it with the published counts, so this one builds the cases without these counts and calls the rest.
An opener is a coda of another whale after a gap of at least 5 s. The question is whether the wearer calls next, within 5 s."""
import argparse, hashlib, importlib.util, runpy, sys, tempfile, types
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent.parent
SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
real = hashlib.sha256


def cases(study, table):
    """The openers of the table, in the form that study.py works on."""
    data = table.read_bytes()
    hashlib.sha256 = lambda x=b"", **k: types.SimpleNamespace(hexdigest=lambda: SHA) if x == data else real(x, **k)
    parent = runpy.run_path(str(HERE / "dialogue-seven-forecast/opener_bounds.py"))
    train, rows = parent["collect"](str(table))
    hashlib.sha256 = real
    d = object.__new__(study.Cases)
    status = np.array([r["status"] for r in rows])
    d.rows, d.ids, d.date = rows, np.array([r["anchor"] for r in rows]), np.array([r["date"] for r in rows])
    d.days, d.kept, d.eight = sorted(set(d.date.tolist())), status == "retained", status == "excluded_recorded"
    d.ref = np.array([r["y"] or 0 for r in rows])
    d.x = [np.array([r["base"] for r in rows]), np.array([r["base"] + r["extra"] for r in rows])]
    n = int((~d.kept).sum())                                            # every way to complete the openers that were left out
    d.y = np.tile(d.ref, (2 ** n, 1))
    d.y[:, ~d.kept] = (np.arange(2 ** n)[:, None] >> np.arange(n - 1, -1, -1)) & 1
    d.known = np.all(d.y[:, d.eight] == d.ref[d.eight], axis=1)         # those that keep the labels which can be read
    return d, parent, train


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("table", type=Path); p.add_argument("repaired", type=Path, nargs="?"); p.add_argument("--line", type=int)
    a = p.parse_args()
    if (a.line is None) != (a.repaired is None):
        p.error("--line and the repaired table go together")
    spec = importlib.util.spec_from_file_location("study", HERE / "opener-stability/study.py")
    study = sys.modules["study"] = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(study)
    with tempfile.TemporaryDirectory() as folder:
        table = Path(folder) / "table.csv"
        lines = a.table.read_bytes().split(b"\n")
        if a.line:
            lines[a.line - 1] = a.repaired.read_bytes().split(b"\n")[a.line - 1]
        table.write_bytes(b"\n".join(lines))
        d, parent, train = cases(study, table)
    kept = [r for r in d.rows if r["status"] == "retained"]
    y, w = np.array([r["y"] for r in kept]), parent["weights"](kept)
    history, shape = (2 * (parent["predict"](train, kept, more)[0] - y) ** 2 @ w for more in (False, True))
    study.replay_retained = lambda *x: None                             # compares with the published scores
    panels, _ = study.calculate(d)
    full, march = study.FULL, study.HUGE

    def gains(name, omitted, use):
        s = panels[name][omitted].take(use)
        return f"{(s.gain / s.b).min():+.2%} to {(s.gain / s.b).max():+.2%}, {int((s.gain < 0).sum())} of {int(use.sum())} negative"
    every = np.ones(len(d.y), bool)
    print(f"{len(d.rows)} openers on {len(d.days)} dates. {len(kept)} kept, the wearer calls after {y.sum()}. {d.eight.sum()} left out but readable, {len(d.rows) - len(kept) - d.eight.sum()} without a next mark")
    print(f"T-2937  the {len(kept)} kept: error {history:.4f} with history, {shape:.4f} with the shape, gain {1 - shape / history:+.2%}")
    print(f"T-2937  forecasts fixed, every completion: gain {gains('retained_eval', full, every)}")
    print(f"T-3113  fitted again, every completion: gain {gains('refit_eval', full, every)}")
    print(f"T-3113  the same without 2 March 2015 in the score: gain {gains('refit_eval', march, every)}")
    print(f"T-3113  fitted again, readable labels kept: gain {gains('refit_eval', full, d.known)}")
    for name, what in (("refit_eval", "in the score only"), ("refit_both", "in the score and the fit"), ("linked_both", "the same, 31 March and 1 April 2015 as one")):
        passed = [np.logical_and.reduce([s.margin(rate)[d.known] > study.EPS for s in panels[name].values()]).sum() for rate in study.RATES]
        print(f"T-3263  leave out any date, {what}: {passed[1]} of {d.known.sum()} completions gain more than 2%, {passed[0]} gain at all")


if __name__ == "__main__":
    main()
