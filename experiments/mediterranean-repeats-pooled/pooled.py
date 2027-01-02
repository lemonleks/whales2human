"""The studies of plan.md, run again without the second copies. T-3340's again.py and tools/rerun.py do the work.

  python3 -I experiments/mediterranean-repeats-pooled/pooled.py list                       the commands
  python3 -I experiments/mediterranean-repeats-pooled/pooled.py layout SOURCES INPUTS      the five files under every name that a command uses
  python3 -I experiments/mediterranean-repeats-pooled/pooled.py tables INPUTS FIX          the copies of S782M
  python3 -I experiments/mediterranean-repeats-pooled/pooled.py run WORK INPUTS FIX [--limit 600] [--jobs 4] [--bare]
  python3 -I experiments/mediterranean-repeats-pooled/pooled.py collect OUT.csv WORK...
  python3 -I experiments/mediterranean-repeats-pooled/pooled.py show WORK NAME PART        the lines that differ on copy NAME
  python3 -I experiments/mediterranean-repeats-pooled/pooled.py test                       self-test, no data needed

Start it in the root of a checkout that lies outside your home folder, as for again.py. Numbers on pages: then run T-3340's moves.py on WORK.
New here: the list of folders, what to fill in for their placeholders, and that every copy runs wherever the first two change anything.
"""
import contextlib
import hashlib
import io
import re
import sys
import tempfile
import threading
from pathlib import Path

HERE = Path(__file__).resolve()
OLD = HERE.parents[1] / "mediterranean-repeats"
sys.path.insert(0, str(OLD))
import again  # noqa: E402
import repeats  # noqa: E402

rerun, names = again.rerun, again.names_again

FOLDERS = """coda-copies-recount coda-profile-transfer-cross-ocean coda-transition-irreversibility cross-ocean-coda-click-count-vs-tempo-cv
cross-ocean-coda-duration-cv cross-ocean-coda-duration-kurtosis cross-ocean-coda-duration-skewness cross-ocean-coda-final-lengthening
cross-ocean-coda-first-vs-second-ici cross-ocean-coda-interior-step-asymmetry cross-ocean-coda-max-ici-position
cross-ocean-coda-penultimate-vs-final-ici cross-ocean-even-coda-first-vs-last-var frequency-precision-law gap-entropy-scaling
marking-error-4click null-bench opening-tempo-cross-ocean recheck-interior-jitter-type recheck-s782m-shared-type-regional-rhythm-block-transfer
recheck-tempo-shape-architecture-transfer rhythm-ratio-quantization within-type-tempo-bimodality""".split()
# These open no table, or not S782M
LEFT_OUT = ("render_", "knn_sim.py", "duration-cv/shuffle.py", "duration-cv/variance_ratio.py", "contrast.py", "check-contrast.py", "null-bench/measure.py", "null-bench/recount.py", "null-bench/sweep.py")

SHAPE = "experiments/recheck-tempo-shape-architecture-transfer/"         # its commands stand in a block by indent, not by a fence
CASES = "/tmp/cases.json"
FILL = {"experiments/coda-copies-recount/": {"WORK": "/tmp/recount"},
        "experiments/recheck-interior-jitter-type/": {"/private/path/cases.json": CASES, "PRIVATE_CASES.json": CASES,
                                                        "/path/to/S782M.csv": "$D/S782M.csv"},
        "experiments/recheck-s782m-shared-type-regional-rhythm-block-transfer/": {"INPUT/med.csv": "$D/med.csv", "PRIVATE/cases.json": CASES},
        "experiments/rhythm-ratio-quantization/": {"INPUTS_DIR": "$D"},
        "experiments/frequency-precision-law/": {f"INPUTS_DIR/{x}": f"$D/{x}" for x in ("S01/DominicaCodas.csv", "S02/pacific_coda_data.csv",
                                                                                  "S782M/data_MedSpermWhales_AnalysedCodas.csv")},
        SHAPE: {"INPUT/pacific_coda_data.csv": "$D/pacific_coda_data.csv", "INPUT/DominicaCodas.csv": "$D/DominicaCodas.csv",
                "INPUT/S782M.csv": "$D/S782M.csv", "OUTPUT/cases.json": CASES}}

# source: (start of its SHA-256, the names under which the commands and programs ask for it)
SOURCES = {"S782M": ("67148f6e", ["med.csv", "S782M.csv", "data_MedSpermWhales_AnalysedCodas.csv", "S782M/data_MedSpermWhales_AnalysedCodas.csv"]),
           "S01": ("53dd44fb", ["DominicaCodas.csv", "S01/DominicaCodas.csv"]),
           "S02": ("96bbf264", ["pacific_coda_data.csv", "S02/pacific_coda_data.csv"]),
           "S03": ("7836c5e6", ["codasp.galapagos.20260423.csv", "S03/codasp.galapagos.20260423.csv"]),
           "S19A": ("17b37605", ["S19A.csv", "dswp-2014-2016-retagged-maor-2025.csv", "S19A/dswp-2014-2016-retagged-maor-2025.csv"])}
COPIES = ("once", "nothing", "sure", "first", "sham1", "sham2", "sham3")


def programs():
    found = (str(p.relative_to(again.ROOT)) for f in FOLDERS for p in (again.ROOT / "experiments" / f).glob("*.py"))
    return {p for p in found if not any(x in p for x in LEFT_OUT)}


def indented(text, _fenced=rerun.fenced):
    yield from _fenced(text)
    found = [(n, x.strip()) for n, x in enumerate(text.splitlines(), 1) if x.startswith("    ") and SHAPE in x and "contrast" not in x]
    if found:
        yield found[0][0], "\n".join(x for _, x in found)


def setup():
    rerun.fenced = indented
    again.FEW = programs()
    again.OWN.update(FILL)
    rerun.chosen, rerun.blocks, rerun.run_block = again.chosen, again.blocks, every


def changes(passes, name):
    """Does the copy `name` change the exit code or a line that two plain runs share?"""
    plain = passes["plain"]
    third = passes.get("again", [None] * len(plain))
    return any(a["code"] != b["code"] or rerun.moved(a, b, c) for a, b, c in zip(plain, passes.get(name, plain), third))


def every(home, work, names_, steps, changed, limit, passes):
    """`once` and `nothing` for every block. All other copies wherever one of the two changes anything."""
    now = again.first_run(home, work, names_, steps, {k: v for k, v in changed.items() if k in ("once", "nothing")}, limit, passes)
    if changes(passes, "once") or changes(passes, "nothing"):
        now = again.first_run(home, work, names_, steps, {k: v for k, v in changed.items() if k not in passes}, limit, passes)
    return now


def with_folder(base):
    """measure_types.py takes its folder from the variable D."""
    class Folder(base):
        def __init__(self, command, env=None, **k):
            if env and "--child" in command:
                hashes = Path(command[command.index("--child") + 2])
                env = {**env, "D": str(hashes.parent / "in" / hashes.stem)}
            super().__init__(command, env=env, **k)
    return Folder


def layout(sources, inputs):
    have = {hashlib.sha256(p.read_bytes()).hexdigest()[:8]: p for p in Path(sources).rglob("*") if p.is_file()}
    for source, (start, asked) in SOURCES.items():
        if start not in have:
            sys.exit(f"{source}: no file with a SHA-256 that starts {start}")
        for name in asked:
            to = Path(inputs, name)
            to.parent.mkdir(parents=True, exist_ok=True)
            to.write_bytes(have[start].read_bytes())
        print(source, len(asked), "names")


def clean(table):
    """T-3340's collect keeps the interpreter's path out of the notes but not out of the columns of the copies."""
    text = re.sub(r"(stops subprocess\.CalledProcessError)[^,\n\"]*(\"[^\"]*\")?[^,\n]*", r"\1", table.read_text())
    table.write_text(text)


def run(work, inputs, fix, bare, options):
    setup()
    rerun.HERE = again.HERE                                      # the programs are started by again.py, as in T-3340
    rerun.subprocess.Popen = with_folder(again.Bare if bare else names.OneCore)
    names.WORK = str(Path(work).resolve()) + "/"
    threading.Thread(target=names.guard, kwargs=dict(limit=900), daemon=True).start()
    sys.argv = [str(HERE), "run", work, inputs, *(f"{k}={Path(fix, k)}" for k in COPIES), "--limit", options["limit"], "--jobs", options["jobs"]]
    rerun.main()


def commands():
    setup()
    _, wanted, _ = rerun.chosen("", "")
    return rerun.blocks(wanted, set(rerun.tracked("*.py")))


def test():
    """On invented rows and on the code of this checkout. No data file is read."""
    import csv
    gone = {int(x) for x in "135 136 137 138 139 140 141 142 143 144 145 146 147 148 278 279 1029 1030 1032 1033 1034 1035 1036 1037 1038 "
                           "2976 3090 3091 3092 3095 3096 5917 6101".split()}
    assert len(gone) == 33 and {int(r["second"]) for r in repeats.listed()} == gone, "the list of plan.md is not that of repeats.csv"
    with tempfile.TemporaryDirectory() as t:
        table, out = Path(t, "in.csv"), Path(t, "out.csv")
        rows = [("codanum", "loc", "x"), ("134", "BAL", "a"), ("135", "BAL", "b"), ("135", "HEL", "c"), ("6101", "HEL", "d"), ("6102", "HEL", "e")]
        table.write_text("".join(",".join(r) + "\r\n" for r in rows), newline="")
        with contextlib.redirect_stdout(io.StringIO()):
            repeats.write(table, out)
        with open(out, newline="") as f:
            assert [r["x"] for r in csv.DictReader(f)] == ["a", "c", "e"], "wrong rows left out"

    def said(text, code=0):
        return [dict(out=text, code=code, files={})]
    plain = said("p=0.04 time 1.0")
    assert not changes({"plain": plain}, "once"), "a copy that did not run is no change"
    assert changes({"plain": plain, "once": said("p=0.06 time 1.0"), "again": plain}, "once")
    assert not changes({"plain": plain, "once": said("p=0.04 time 2.0"), "again": said("p=0.04 time 3.0")}, "once"), "clock readings are no change"
    assert changes({"plain": plain, "once": said("p=0.04 time 1.0", 1)}, "once")

    blocks, number = commands()
    assert (got := {k[0].split("/")[1] for k in number}) == set(FOLDERS), f"no command: {set(FOLDERS) - got}, unasked: {got - set(FOLDERS)}"
    silent = programs() - {k[0] for k in number}
    assert not silent, f"no command for: {sorted(silent)}"
    left = [k for k in number for a in k[1:] if a == "WORK" or a.startswith(("INPUT/", "OUTPUT/", "PRIVATE", "/private", "/tmp/PRIVATE"))]
    assert not left, f"placeholders left: {left}"
    print(f"PASS: 33 rows of the plan, copies of invented rows, the trigger, {len(number)} commands of {len(FOLDERS)} folders")


def main():
    words = sys.argv[1:]
    what, rest = (words[:1] or [""])[0], words[1:]
    bare, rest = "--bare" in rest, [w for w in rest if w != "--bare"]
    options = dict(limit="600", jobs="4")
    for k in options:
        if f"--{k}" in rest[:-1]:
            i = rest.index(f"--{k}")
            options[k], rest = rest[i + 1], rest[:i] + rest[i + 2:]
    if what == "list" and not rest:
        for k, n in commands()[1].items():
            print(n, *k)
    elif what == "layout" and len(rest) == 2:
        layout(*rest)
    elif what == "tables" and len(rest) == 2:
        again.tables(*rest)
    elif what == "run" and len(rest) == 3:
        run(*rest, bare, options)
    elif what == "collect" and len(rest) >= 2:
        setup()
        again.collect(rest[0], rest[1:])
        clean(Path(rest[0]))
    elif what == "show" and len(rest) == 3:
        setup()
        rerun.show(Path(rest[0]), *rest[1:])
    elif what == "test" and not rest:
        test()
    else:
        sys.exit(__doc__ if words != ["--help"] else print(__doc__))


if __name__ == "__main__":
    main()
