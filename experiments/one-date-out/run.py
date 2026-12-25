"""Run chosen commands of published programs on copies of the coda tables without some codas.

  python3 run.py WORK INPUTS JOBS.json NAME [NAME ...] [--only PAGE] [--limit 120]

Start it in the root of a checkout, outside -I: it uses tools/rerun.py (T-2643), so the programs have no network, cannot write outside WORK,
and their hash and size checks pass. Adapted from experiments/planted-answer/run.py. JOBS.json: {page: [[program, argument, ...], ...]}, written
by rules.py. NAME is plain or a name of less.py. A result goes to WORK/out/PAGE/NAME.json. What is there is not run again.
"""
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = ["tools", str(HERE)]
import rerun as R  # noqa: E402
import less  # noqa: E402

S01, DOM, S19 = less.S01, less.DOM, less.S19
ALIAS = {**{n: S01 for n in ("sperm-whale-dialogues.csv", "dialogues.csv")}, "DominicaCodas.csv": DOM,
         **{n: S19 for n in ("retagged.csv", "retag.csv", "S19A.csv", "S19A/retag.csv", "S19A/retagged.csv", "S19A/roles.csv", "roles.csv",
                             "S01/retag.csv", "dswp-2014-2016-retagged-maor-2025.csv", "retagged/codas.csv")}}


# Programs that stop unless the counts are the published ones. In the copy of the repository that is run, each of these lines does nothing.
CHECKS = {
    "coda_order.py": ["assert sum(map(len, streams.values())) == 1430 and len(streams) == 23", "assert (len(runs), len(symbols), len(edges)) == (161, 1169, 1008)"],
    "alternating_voices.py": ['raise ValueError("Scored row IDs differ from the pinned #24 sample")'],
    "tempoalias.py": ["assert len(out['S01'])==4374 and len(out['S19A'])==980"],
    "role_arrival.py": ['raise SystemExit("The derived table no longer matches the source rows")'],
    "opening-pulse-pair/run.py": ['raise ValueError(f"Check T-737 counts {baseline}")', 'raise ValueError("Check T-2616 overlap")'],
    "w04_tail_repeat.py": ['raise SystemExit("Baseline differs from W04. Stop.")'],
}
# Programs that fall over a tag or a day without any coda. Added after the first copies had stopped on this, before any result was read.
MENDS = {
    "next-move/next_move.py": [("C, P = codas(sys.argv[2], S), {}", "C, P = {**{t[:8]: np.array([]) for t in S}, **codas(sys.argv[2], S)}, {}")],
    "hush-then-call/hush.py": [("        c = codas[tag]\n        w =", "        c = codas[tag]\n        if not len(c):\n            continue\n        w =")],
    "opening-pulse-pair/run.py": [('ctx["sw061b"]', 'ctx.get("sw061b")')],
}
TRIPS = "experiments/dive-events.csv"                              # dive.py reads its 45 trips from here, each with its line in S01
DEPTHS = "experiments/galapagos-ocean/extensions/dominica/retag_context.csv"   # caller-depth reads the depth of each line of S19A from here


class Popen(subprocess.Popen):
    """More libraries from another folder, one worker for each program, and rerun.py's child mended for Python 3.14 (see child below)."""
    def __init__(self, command, env=None, **k):
        if env is not None:
            env = env | dict(PYTHON_CPU_COUNT="1", PYTHONPATH="/dev/null:" + os.environ.get("MORE_LIBRARIES", "/dev/null"))
        super().__init__([str(Path(__file__).resolve()) if x == str(R.HERE) else x for x in command], env=env, **k)


def child():
    """rerun.child on Python 3.14, where os.stat_result refuses a name that its first ten values already hold."""
    real, held = os.stat_result, ("st_mode", "st_ino", "st_dev", "st_nlink", "st_uid", "st_gid", "st_size")
    os.stat_result = lambda ten, names: real(ten, {k: v for k, v in names.items() if k not in held})
    R.child(*sys.argv[2:])


def tree(work, inputs, name):
    """The input folder of one copy, and the hashes and sizes that its programs will be told."""
    root = work / "in" / name
    if (work / f"{name}.hashes").exists():
        return
    shutil.rmtree(root, ignore_errors=True)
    for d, _, fs in os.walk(inputs, followlinks=True):
        for f in fs:
            p = Path(d, f)
            to = root / p.relative_to(inputs)
            if str(p.relative_to(inputs)) in (S01, DOM, S19, *ALIAS):
                continue
            to.parent.mkdir(parents=True, exist_ok=True)
            try:
                os.link(p.resolve(), to)
            except OSError:
                shutil.copyfile(p, to)
    told, pairs = "", {}
    alias = {**ALIAS, **{str(p.relative_to(inputs)): f for f in (S01, DOM, S19) for p in inputs.rglob("*") if p.is_file()   # by content: a program
                         and p.stat().st_size == (inputs / f).stat().st_size and p.read_bytes() == (inputs / f).read_bytes()}}   # found one more name
    alias = {a: b for a, b in alias.items() if a not in (S01, DOM, S19)}
    if name == "plain":
        for f in (S01, DOM, S19):
            (root / f).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(inputs / f, root / f)
    else:
        told = subprocess.run([sys.executable, "-I", HERE / "less.py", inputs, root, name], check=True, capture_output=True, text=True).stdout
    for f in (S01, DOM, S19):
        if name != "plain":
            pairs.update(zip(R.digests(root / f), R.digests(inputs / f)))
        for other in [f] + [a for a, b in alias.items() if b == f]:
            if other != f:
                (root / other).unlink(missing_ok=True)
                (root / other).parent.mkdir(parents=True, exist_ok=True)
                os.link(root / f, root / other)
            if name != "plain":
                pairs[str(root / other)] = (inputs / f).stat().st_size
    (work / f"{name}.dropped").write_text(told)
    (work / f"{name}.hashes").write_text(json.dumps(pairs))


def main():
    words, limit, only = sys.argv[1:], 120.0, ""
    for flag in ("--limit", "--only"):
        if flag in words:
            i = words.index(flag)
            value, words = words[i + 1], words[:i] + words[i + 2:]
            limit, only = (float(value), only) if flag == "--limit" else (limit, value)
    work, inputs, jobs, names = Path(words[0]).resolve(), Path(words[1]).resolve(), json.loads(Path(words[2]).read_text()), words[3:]
    if subprocess.run(["/usr/bin/sandbox-exec", "-p", R.FENCE % "/tmp", "/usr/bin/true"], capture_output=True).returncode:
        sys.exit("nothing fences the programs in")
    R.subprocess.Popen = Popen
    home = work / "w0"
    if not (work / "repo").exists():
        tar = subprocess.run(["git", "archive", "HEAD", "experiments", "tools"], capture_output=True, check=True).stdout
        for to in (work / "repo", home / "repo"):
            to.mkdir(parents=True)
            subprocess.run(["tar", "-x", "-C", str(to)], input=tar, check=True)
        del tar
    published = lambda f: subprocess.run(["git", "show", "HEAD:" + f], capture_output=True, check=True, text=True).stdout
    for f in {*CHECKS, *MENDS}:
        text = published("experiments/" + f)
        for old, new in [(x, "pass") for x in CHECKS.get(f, [])] + MENDS.get(f, []):
            assert text.count(old) == 1, (f, old)
            text = text.replace(old, new)
        for to in (work / "repo", home / "repo"):
            (to / "experiments" / f).write_text(text)
    (home / "home").mkdir(exist_ok=True)
    for name in names:
        tree(work, inputs, name)
        gone = {t: set() for t in ("s01", "s19a")}
        for t in gone:
            f = work / "in" / name / f"dropped-{t}-lines.txt"
            gone[t] = set(f.read_text().split()) if f.exists() else set()
        head, *trips = published(TRIPS).splitlines(keepends=True)
        trips = head + "".join(x for x in trips if x.split(",")[2] not in gone["s01"])
        head, *depths = published(DEPTHS).splitlines(keepends=True)
        assert head.startswith("row,")
        depths = [x.split(",", 1) for x in depths]
        depths = head + "".join(f"{k},{x}" for k, x in enumerate((x for row, x in depths if row not in gone["s19a"]), 2))
        for to in (work / "repo", home / "repo"):
            (to / TRIPS).write_text(trips)
            (to / DEPTHS).write_text(depths)
        files = {}
        for f in sorted((work / "in" / name).rglob("*"), key=lambda p: (len(p.parts), p)):
            files.setdefault(f.name, str(f.relative_to(work / "in" / name)))
        for page, steps in jobs.items():
            to = work / "out" / page.replace("/", "_") / f"{name}.json"
            if to.exists() or only not in page:
                continue
            shutil.rmtree(home / "OUT", ignore_errors=True)
            (home / "OUT").mkdir()
            done, printed = [], ""
            for program, *given in steps:
                r, printed = R.once(dict(program=program, given=given, stdin=None, stdout=None), name, home, work, files, printed, limit)
                done.append(r | dict(program=program))
            to.parent.mkdir(parents=True, exist_ok=True)
            to.write_text(json.dumps(done))
            print(name, page, *[f"{r['code']}:{r['sec']}s" for r in done], flush=True)


if __name__ == "__main__":
    child() if sys.argv[1:2] == ["--child"] else main()
