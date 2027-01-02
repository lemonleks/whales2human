"""A second route, without tools/rerun.py and without T-3340's programs.

  python3 -I experiments/mediterranean-repeats-pooled/check.py run INPUTS FIX STUDY ...    the named studies and three others (seed 1)
  python3 -I experiments/mediterranean-repeats-pooled/check.py test                        self-test on invented rows

INPUTS and FIX are the folders of pooled.py. It writes the copy from the list of plan.md with its own code, compares it byte for byte with
FIX/once/med.csv, and starts the main program of each study directly, once on the published table and once on the copy.
Start it in the root of a checkout. The programs run with your rights: nothing fences them in.
"""
import csv
import difflib
import hashlib
import os
import random
import runpy
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SECOND = {*range(135, 149), 278, 279, 1029, 1030, *range(1032, 1039), 2976, 3090, 3091, 3092, 3095, 3096, 5917, 6101}
TABLE = "S782M/data_MedSpermWhales_AnalysedCodas.csv"
NAMES = ("med.csv", "S782M.csv", "data_MedSpermWhales_AnalysedCodas.csv", TABLE)
S01, S02, S03 = "{D}/S01/DominicaCodas.csv", "{D}/S02/pacific_coda_data.csv", "{D}/S03/codasp.galapagos.20260423.csv"
MED = "{D}/" + TABLE
BY_FOLDER = ["cross-ocean-coda-" + x for x in ("click-count-vs-tempo-cv", "duration-cv", "duration-kurtosis", "duration-skewness",
             "final-lengthening", "first-vs-second-ici", "interior-step-asymmetry", "max-ici-position", "penultimate-vs-final-ici")]
# study: its main program and the words for it. {D} is a folder of inputs, {O} an output of this run
MAIN = {s: ("score.py", "--data-dir", "{D}", "--json-out", "{O}") for s in [*BY_FOLDER, "cross-ocean-even-coda-first-vs-last-var"]}
MAIN |= {
    "coda-copies-recount": ("recount.py", "run", "--inputs-dir", "{D}", "--work", "{O}"),
    "coda-profile-transfer-cross-ocean": ("score.py", "--s782m", MED, "--s01", S01, "--out", "{O}"),
    "coda-transition-irreversibility": ("score.py", "--inputs-dir", "{D}", "--json-out", "{O}"),
    "frequency-precision-law": ("score.py", "--s02", S02, "--s782m", MED, "--s01", S01, "--out", "{O}"),
    "gap-entropy-scaling": ("score.py", "--inputs-dir", "{D}", "--out", "{O}"),
    "marking-error-4click": ("score.py", MED, S02),
    "null-bench": ("measure_types.py",),
    "opening-tempo-cross-ocean": ("score.py", "--s782m", MED, "--s03", S03, "--out", "{O}"),
    "recheck-interior-jitter-type": ("score.py", MED),
    "recheck-s782m-shared-type-regional-rhythm-block-transfer": ("score.py", MED),
    "recheck-tempo-shape-architecture-transfer": ("score.py", "{D}/pacific_coda_data.csv", "{D}/DominicaCodas.csv", MED),
    "rhythm-ratio-quantization": ("score.py", "--inputs-dir", "{D}", "--out", "{O}"),
    "within-type-tempo-bimodality": ("score.py", "--s02", S02, "--s782m", MED, "--s01", S01, "--out", "{O}"),
}


def without(source, to):
    """The table without the second rows. Lines that stay are copied as they are."""
    lines = Path(source).read_bytes().splitlines(keepends=True)
    at = next(csv.reader([lines[0].decode("utf-8-sig")])).index("codanum")
    kept = lines[:1] + [x for x in lines[1:] if int(next(csv.reader([x.decode()]))[at]) not in SECOND]
    Path(to).write_bytes(b"".join(kept))
    return len(lines) - len(kept)


def child(published, changed, program, *words):
    """Run a program. Its check of the SHA-256 of the table gets the published value for the copy."""
    real = hashlib.sha256

    class Hash:
        def __init__(self, *a, **k): self.h = real(*a, **k)
        def hexdigest(self): return published if self.h.hexdigest() == changed else self.h.hexdigest()
        def digest(self): return bytes.fromhex(self.hexdigest())
        def __getattr__(self, name): return getattr(self.h, name)
    hashlib.sha256 = Hash
    sys.argv, sys.path[0] = [program, *words], str(Path(program).resolve().parent)
    sys.dont_write_bytecode = True
    runpy.run_path(program, run_name="__main__")


def start(study, folder, out, hashes):
    program, *words = MAIN[study]
    words = [w.replace("{D}", str(folder)).replace("{O}", str(out)) for w in words]
    command = [sys.executable, "-I", "-B", __file__, "--child", *hashes, f"experiments/{study}/{program}", *words]
    try:
        r = subprocess.run(command, capture_output=True, text=True, timeout=600, env={**os.environ, "D": str(folder)})
    except subprocess.TimeoutExpired:
        return None, ["stopped after 600 seconds"]
    made = [p for p in ([out] if out.is_file() else sorted(out.rglob("*")) if out.is_dir() else []) if p.is_file()]
    text = r.stdout + "".join(p.read_text(errors="replace") for p in made) + (r.stderr.strip().splitlines() or [""])[-1] * (r.returncode != 0)
    return r.returncode, text.replace(str(folder), "$D").replace(str(out), "$O").splitlines()


def drawn(named):
    return sorted(named) + sorted(random.Random(1).sample(sorted(set(MAIN) - set(named)), 3))


def run(inputs, fix, *named):
    if extra := set(named) - set(MAIN):
        sys.exit(f"not a study of this check: {sorted(extra)}")
    with tempfile.TemporaryDirectory() as t:
        copy = Path(t, "copy")
        shutil.copytree(inputs, copy)
        print(without(Path(inputs, TABLE), copy / TABLE), "rows left out")
        same = (copy / TABLE).read_bytes() == Path(fix, "once", "med.csv").read_bytes()
        print("the copy equals that of T-3340's repeats.py:", same)
        for name in NAMES[:-1]:
            shutil.copyfile(copy / TABLE, copy / name)
        hashes = [hashlib.sha256(Path(f, TABLE).read_bytes()).hexdigest() for f in (inputs, copy)]
        for study in drawn(named):
            (a, x), (b, y) = (start(study, Path(f).resolve(), Path(t, f"{study}-{k}"), hashes) for k, f in enumerate((inputs, copy)))
            lines = [d for d in difflib.unified_diff(x, y, n=0, lineterm="") if not d.startswith(("---", "+++", "@@"))]
            print(f"## {study}: exit {a} and {b}, {len(lines)} lines differ", *lines[:60], sep="\n", flush=True)


def test():
    with tempfile.TemporaryDirectory() as t:
        table, out = Path(t, "in.csv"), Path(t, "out.csv")
        table.write_bytes(b"codanum,loc\r\n134,BAL\r\n135,BAL\r\n1031,BAL\r\n1032,BAL\r\n6101,HEL\r\n6102,HEL\r\n")
        assert without(table, out) == 3 and out.read_bytes() == b"codanum,loc\r\n134,BAL\r\n1031,BAL\r\n6102,HEL\r\n"
        data, program = Path(t, "data"), Path(t, "p.py")
        data.write_text("invented\n")
        program.write_text("import hashlib, sys\nprint(hashlib.sha256(open(sys.argv[1], 'rb').read()).hexdigest())\n")
        seen = subprocess.run([sys.executable, "-I", "-B", __file__, "--child", "0" * 64, hashlib.sha256(data.read_bytes()).hexdigest(),
                               str(program), str(data)], capture_output=True, text=True, check=True).stdout
        assert seen == "0" * 64 + "\n", "the hash of the copy was not answered"
    assert len(SECOND) == 33 and len(MAIN) == 23 and len(drawn(["null-bench"])) == 4
    assert all(Path("experiments", s, MAIN[s][0]).is_file() for s in MAIN), "a main program is missing"
    print("PASS: rows left out, the answered hash, 23 main programs")


if __name__ == "__main__":
    if sys.argv[1:2] == ["--child"]:
        child(*sys.argv[2:])
    elif sys.argv[1:2] == ["run"] and len(sys.argv) > 3:
        run(*sys.argv[2:])
    elif sys.argv[1:] == ["test"]:
        test()
    else:
        sys.exit(__doc__ if sys.argv[1:] != ["--help"] else print(__doc__))
