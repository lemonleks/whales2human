"""Run chosen commands of published programs on planted copies of the coda tables.

  python3 run.py WORK INPUTS JOBS.json NAME [NAME ...] [--only PAGE] [--limit 120]

Start it in the root of a checkout, outside -I, because it uses tools/rerun.py (T-2643): no network, no writing outside WORK, and
the hash checks of the programs pass. JOBS.json: {page: [[program, argument, ...], ...]}. NAME is plain, or KIND-SHARE-SEED or
KIND-SHARE-SEED-sham as in plant.py, for example time-0.1-1-sham. A page gets only the plants of its kind, as many as score.py asks for,
and none if it says yes on the real tables by both readings. --hopeful: only pages with a yes at size 1 or 0.3. Each result goes to WORK/out/PAGE/NAME.json. What is there is not run again.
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
import rules  # noqa: E402
import score  # noqa: E402

S01, DOM, S19 = "S01/sperm-whale-dialogues.csv", "S01/DominicaCodas.csv", "S19A/dswp-2014-2016-retagged-maor-2025.csv"
ALIAS = {"sperm-whale-dialogues.csv": S01, "dialogues.csv": S01, "DominicaCodas.csv": DOM,
         **{n: S19 for n in ("retagged.csv", "retag.csv", "s19a.csv", "S19A/retag.csv", "S19A/retagged.csv", "S14/dswp-2014-2016-retagged-maor-2025.csv",
                             "dswp-2014-2016-retagged-maor-2025.csv", "retagged/codas.csv", "roles.csv", "S19A/roles.csv", "Assayag/roles.csv",
                             "S19A/sw103a.csv")}}


class Popen(subprocess.Popen):
    """The programs find xlrd, which lies in another folder of libraries."""
    def __init__(self, command, env=None, **k):
        if env is not None and os.environ.get("MORE_LIBRARIES"):
            env = env | dict(PYTHONPATH="/dev/null:" + os.environ["MORE_LIBRARIES"])   # the runner overwrites the first entry
        super().__init__(command, env=env, **k)


def tree(work, inputs, name):
    """The input folder of one planted copy, and the hashes that its programs will be told."""
    root = work / "in" / name
    if (work / f"{name}.hashes").exists():
        return
    shutil.rmtree(root, ignore_errors=True)
    for d, _, fs in os.walk(inputs, followlinks=True):
        for f in fs:
            p = Path(d, f)
            to = root / p.relative_to(inputs)
            if str(to.relative_to(root)) in (S01, DOM, S19):
                continue
            to.parent.mkdir(parents=True, exist_ok=True)
            try:
                os.link(p.resolve(), to)
            except OSError:
                shutil.copyfile(p, to)
    if name == "plain":
        for f in (S01, DOM, S19):
            (root / f).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(inputs / f, root / f)
        told = ""
    else:
        kind, share, seed, *sham = name.split("-")
        told = subprocess.run([sys.executable, "-I", HERE / "plant.py", inputs, root, kind, share, seed, *["--sham"][:len(sham)]],
                              check=True, capture_output=True, text=True).stdout
    pairs = {}
    for f in (S01, DOM, S19):
        for alias in [f] + [a for a, b in ALIAS.items() if b == f]:
            if alias != f:
                (root / alias).parent.mkdir(parents=True, exist_ok=True)
                os.link(root / f, root / alias)
            pairs[str(root / alias)] = (inputs / f).stat().st_size
        if name != "plain":
            pairs.update(zip(R.digests(root / f), R.digests(inputs / f)))
    (work / f"{name}.planted").write_text(told)
    (work / f"{name}.hashes").write_text(json.dumps(pairs))


def wanted(work, page, name, hopeful):
    if name == "plain" or page not in rules.PAGES:
        return True
    kind, _, seed, *_ = name.split("-")
    plain = score.got(work, page, "plain")
    if kind in ("soon", "heard"):                        # after the score, for the pages that ask for the planted answer
        kind = dict(soon="time", heard="type")[kind] if rules.PAGES[page][1] == "this" else ""
    if kind != rules.PAGES[page][0] or int(seed) > score.DRAWS[rules.PAGES[page][1]][0] or not isinstance(plain, tuple) or plain[0] and plain[1]:
        return False
    seen = [score.got(work, page, f"{kind}-{s}-{n}") for s in ("1", "0.3") for n in range(1, 6)] if hopeful else [(True, True)]
    return any(isinstance(r, tuple) and (r[0] or r[1] and not plain[1]) for r in seen)


def main():
    words, limit, only = sys.argv[1:], 120.0, None
    hopeful = "--hopeful" in words
    words = [w for w in words if w != "--hopeful"]
    if "--limit" in words:
        i = words.index("--limit")
        limit, words = float(words[i + 1]), words[:i] + words[i + 2:]
    if "--only" in words:
        i = words.index("--only")
        only, words = words[i + 1], words[:i] + words[i + 2:]
    work, inputs, jobs, names = Path(words[0]).resolve(), Path(words[1]).resolve(), json.loads(Path(words[2]).read_text()), words[3:]
    if subprocess.run(["/usr/bin/sandbox-exec", "-p", R.FENCE % "/tmp", "/usr/bin/true"], capture_output=True).returncode:
        sys.exit("nothing fences the programs in")
    R.subprocess.Popen = Popen
    work.mkdir(parents=True, exist_ok=True)
    home = work / "w0"
    if not (work / "repo").exists():
        tar = subprocess.run(["git", "archive", "HEAD"], capture_output=True, check=True).stdout
        for to in (work / "repo", home / "repo"):
            to.mkdir(parents=True)
            subprocess.run(["tar", "-x", "-C", str(to)], input=tar, check=True)
        del tar
    (home / "home").mkdir(exist_ok=True)
    for name in names:
        tree(work, inputs, name)
        files = {}
        for f in sorted((work / "in" / name).rglob("*"), key=lambda p: (len(p.parts), p)):
            files.setdefault(f.name, str(f.relative_to(work / "in" / name)))
        for page, steps in jobs.items():
            to = work / "out" / page.replace("/", "_") / f"{name}.json"
            if to.exists() or only and only not in page or not wanted(work, page, name, hopeful):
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
    main()
