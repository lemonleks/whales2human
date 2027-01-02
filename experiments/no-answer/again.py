"""Run the published commands that read who called when in the Dominica exchanges again, on tables in which the partner's calls have been moved.

  python3 -I experiments/no-answer/again.py list                                 the commands
  python3 -I experiments/no-answer/again.py inputs ORIGINALS INPUTS              the inputs under the names of inputs.csv, found in ORIGINALS by their SHA-256
  python3 -I experiments/no-answer/again.py lay TABLES INPUTS OUT                the tables of tools/no_answer.py under every name that INPUTS gives to them
  python3 -I experiments/no-answer/again.py run STAGE WORK INPUTS LAID [--jobs 4] [--limit 60] [--only FILE]

Start it in the root of a checkout. INPUTS holds the inputs under the names that the commands use, LAID what `lay` wrote. WORK is a new
folder outside the checkout, or one that this program has made: it writes and removes files there. tools/rerun.py (T-2643) runs the
commands, the file of experiments/one-day-two-names (T-2793) reads from the pages what to fill in for a variable. The stages, one after the
other in the same WORK:

  plain    the published tables only
  screen   also the first eight tables of `family` and `turned`. Only the first of each if no p and no range of a difference moves on them
  fresh    the next twenty tables of `family` and `turned`, for the commands whose numbers stand in FILE
  all      twenty tables of `all`, for the commands whose numbers stand in FILE

Only the commands whose numbers stand in FILE run on other tables, with those that make something for them. If one of these needs over
25 s, `fresh` and `all` take ten tables of each world.
"""
import csv
import gzip
import hashlib
import importlib.util
import json
import os
import queue
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

HERE = Path(__file__).resolve()
ROOT = Path(os.environ.get("NO_ANSWER_ROOT", HERE.parents[2]))
sys.path.insert(0, str(ROOT / "tools"))
import rerun  # noqa: E402

spec = importlib.util.spec_from_file_location("names_again", ROOT / "experiments/one-day-two-names/again.py")
names_again = importlib.util.module_from_spec(spec)
spec.loader.exec_module(names_again)

DIALOG, RETAG, SOURCES = "$D/S01/sperm-whale-dialogues.csv", "$D/retag.csv", {"S01": "$D/S01/sperm-whale-dialogues.csv", "S02": "$D/pacific_coda_data.csv", "S03": "$D/S03.csv",
                                                                                "S04": "$D/S04", "S05": "$D/Haifa_annotations.csv", "S782M": "$D/med.csv", "S28V": names_again.BOOK}
WORN, PHOTOS = "experiments/behaviour-labels/deployments.csv", "$D/Konrad_Sperm_Whale_PhotoID_Dominica_2005_2016.xlsx"
# what a reader has to fill in for a variable or a word, read by hand from the pages of commands that had not found their files
names_again.OWN.update({"experiments/fifth-uncertainty/": {"CSV": DIALOG}, "experiments/tempo-before-onset/": {"CSV": DIALOG}, "experiments/sixth-after-six/": {"CSV": RETAG},
                        "experiments/coda_1485": {"DIALOG": DIALOG, "MAY": "$D/S04"}, "experiments/role_position_rank": {"DIALOG": DIALOG}, "experiments/offset-effort/": {"$D/S01/$f": DIALOG},
                        "experiments/w01_count_hazard": SOURCES, "experiments/w01_birth_rival": SOURCES, "experiments/w02_conditional_return": {"FILE": DIALOG, "DIR": "$D/S06"},
                        "experiments/recheck-exclusive-double-mark-order/": {"RETAG_CSV": RETAG, "DOMINICA_CODAS_CSV": "$D/DominicaCodas.csv"}, "experiments/third_pull": {"$(mktemp)": DIALOG},
                        "experiments/called-over/": {"DIR": "$D"}, "experiments/known-callers/": {"INPUTS": "$D"}, "experiments/approval-notes/": {"INPUTS": "$D"}, "experiments/reinforcement": {"data": "$D"},
                        "experiments/rhythm_specificity": {"INPUT": "$D"}, "experiments/paired_response": {"ROOT": "$D"}, "experiments/mismatch-risk/": {"ROOT": "$D"}, "experiments/receiver-listing/": {"S06": "$D/S06"},
                        "experiments/compass-audit/companions_check": {"CODAS.csv": RETAG},
                        "experiments/recheck-": {
                            "RETAG": RETAG, "RETAG_CSV": RETAG, "DOMINICA_CODAS_CSV": "$D/DominicaCodas.csv", "CODAMD_CSV": "$D/codamd.csv", "S148M.Rd": "$D/S148M/Manuscript_mtab_etab.Rd", "S300F.pdf": "$D/PLOTS.pdf", "PHOTOGRAPHS": PHOTOS, "WEAR.csv": WORN,
                            "DEPLOYMENTS": WORN, "DIVES": "experiments/labels-use/dives.csv", "BOUTS": "experiments/behaviour-labels/bouts.csv", "../private": "$D", "../private/surface-run": "/tmp/surface-run",
                            **{x: "$D/S06" for x in ("S06", "S06_DIR", "MAT_DIR", "DATA/S06", "D/S06", "../private/S06")}, **{x: "$D/S04" for x in ("OTHER_MAT_DIR", "[S06_DIR", "...]")},   # S04 holds no record of a tag
                            **{f"MAT{x}": f"$D/S06/sw15_{x.lower()}prh10.mat" for x in ("078A", "078C", "090A", "090B", "091A", "091B")}}})
names_again.WORDS.update({"DIALOGUES.csv": DIALOG, "DIALOGUES_CSV": DIALOG, "S01_CSV": DIALOG, "PATH_TO_S01": DIALOG, "../s01.csv": DIALOG, "INPUT_DIR/s19a.csv": RETAG, "../overlap-s19a.csv": RETAG,
                          "../s19a-audit.csv": RETAG, "../S04": "$D/S04", "~/whales-data/S04": "$D/S04", "../behaviour-labels/deployments.csv": WORN,
                          **{x: "$D/clall.txt" for x in ("../private/clall.txt", "D/clall.txt", "DATA/clall.txt")}})
NEW = re.compile(r"(?:\.\./private|/private|PRIVATE)/.+|(?:PRIVATE|LOCAL)_CASES[._]\w+")   # a file that the program makes itself
HASHES = {"17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856": "retag.csv", "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2": "sperm-whale-dialogues.csv",
          "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45": "DominicaCodas.csv"}
TABLE = r"S19A|s19a|[Rr]etag|RETAG|dswp-2014|sperm-whale-dialogues|\bS01\b|DIALOG|dialogues"
TIME = r"TsTo"
OWN = "tools/rerun.py", "one-day-two-names", "pacific-steps", "no-answer", "no_answer", "slow-click-rest", "slow-click-surfacing", "slow-click-hunt-over"  # the last three belong to tests on other tables that wait


def chosen():
    """Programs that name one of the two tables and the column with the time of a coda, themselves or in a program that they use."""
    programs, a, _ = rerun.chosen(TABLE, "")
    _, b, _ = rerun.chosen(TIME, "")
    return programs, {f for f in a & b if not any(x in f for x in OWN)}


def give(originals, out):
    """Every input under each name that the commands use for it. What inputs.csv has from the repository or its history is taken from there."""
    have, missing = {}, 0
    for d, _, files in os.walk(originals, followlinks=True):
        for f in files:
            digest = hashlib.sha256()
            with open(Path(d, f), "rb") as g:
                for part in iter(lambda: g.read(1 << 22), b""):
                    digest.update(part)
            have[digest.hexdigest()] = Path(d, f)
    for r in csv.DictReader(open(HERE.parent / "inputs.csv", newline="")):
        to = Path(out, r["name"])
        to.parent.mkdir(parents=True, exist_ok=True)
        path, _, commit = r["from"].partition(" at ")
        if to.exists():
            continue
        if r["sha256"] in have:
            try:
                os.link(have[r["sha256"]].resolve(), to)           # takes no space. No program can write there, see rerun.FENCE
            except OSError:
                shutil.copyfile(have[r["sha256"]], to)
        elif commit or (ROOT / path).is_file():
            to.write_bytes(subprocess.run(["git", "show", f"{commit or 'HEAD'}:{path}"], cwd=ROOT, capture_output=True, check=True).stdout)
            if hashlib.sha256(to.read_bytes()).hexdigest() != r["sha256"]:
                sys.exit(f"{path} is another file now. Take the checkout at bd0fae9077.")
        else:
            missing += 1
            print("missing:", r["name"], r["from"], r["sha256"])
    print(missing, "missing")


def lay(tables, inputs, out):
    for d, _, files in os.walk(inputs, followlinks=True):
        for f in files:
            path = Path(d, f)
            if path.suffix == ".csv" and path.stat().st_size < 5e6:
                kind = HASHES.get(hashlib.sha256(path.read_bytes()).hexdigest())
                for table in sorted(Path(tables).iterdir()) if kind else ():
                    to = Path(out, table.name, path.relative_to(inputs))
                    to.parent.mkdir(parents=True, exist_ok=True)
                    os.link(table / kind, to)


def says(passes, name):
    """Does a p or a range of a difference, or a line beside it, differ between the published tables and this one?"""
    spec = importlib.util.spec_from_file_location("values_of_runs", HERE.parent / "values.py")
    values = importlib.util.module_from_spec(spec)                 # not at the top: a published program can have a module of the same name
    spec.loader.exec_module(values)
    for a, b in zip(passes["plain"], passes[name]):
        old, new = (values.of({"": r["out"], **r["files"]})[0] for r in (a, b))
        if a["code"] == b["code"] == 0 and any(k not in new or new[k][3] != v[3] for k, v in old.items()):
            return True
    return False


class Bare(names_again.OneCore):
    """The same program without its assert statements, where one of them only says that this is not the published table."""
    on = threading.local()

    def __init__(self, command, env=None, **k):
        super().__init__(command, env={**env, "NO_ASSERTS": "1"} if env and getattr(self.on, "now", False) else env, **k)


def drop_asserts():
    """Leave the assert statements out when a program of this checkout is compiled. `python -O` does the same, but two dozen programs refuse it."""
    import ast
    import builtins
    real, here = builtins.compile, os.path.realpath(os.getcwd()) + os.sep

    class Drop(ast.NodeTransformer):
        def visit_Assert(self, node):
            return ast.copy_location(ast.Pass(), node)

    def without(source, filename, mode, flags=0, dont_inherit=False, optimize=-1, **k):
        name = os.fsdecode(filename) if isinstance(filename, (str, bytes, os.PathLike)) else ""
        if mode == "exec" and not flags and name.endswith(".py") and os.path.realpath(name).startswith(here) and not isinstance(source, ast.AST):
            source = Drop().visit(real(source, filename, mode, ast.PyCF_ONLY_AST, dont_inherit))
        return real(source, filename, mode, flags, dont_inherit, optimize, **k)

    builtins.compile = without


SCREEN = [f"{world}{n:02d}" for n in range(1, 9) for world in ("family", "turned")]
LATER = {"fresh": [f"{world}{n:02d}" for n in range(9, 29) for world in ("family", "turned")], "all": [f"all{n:02d}" for n in range(1, 21)]}


def taken(steps):
    """The steps that rerun.run_block runs, in its order."""
    todo = []
    for s in reversed(steps):
        if s["id"] is not None or any(rerun.tail(s) & rerun.tail(t) for t in todo if t["id"] is not None) or any(t["stdin"] == "|" for t in todo[-1:]):
            todo.append(s)
    return todo[::-1]


def needed(todo, plain, wanted):
    """The wanted steps, and those that wrote a file or a line that one of them reads. A step that is given the whole folder can read all that is in it."""
    keep = {k for k, s in enumerate(todo) if s["id"] in wanted}
    for k in reversed(range(len(todo))):
        if k in keep:
            folder = any(a.startswith("$O") and not Path(a).suffix for a in re.sub(r"--[\w-]+=", "", plain[k]["args"]).split())
            keep |= set(plain[k]["first"]) | {j for j in range(k) if folder and plain[j]["files"] or rerun.tail(todo[k]) & {Path(f).name for f in plain[j]["files"]}}
    return keep


def find(base, *what):
    return subprocess.run(["/usr/bin/find", str(base), *what], capture_output=True, text=True, check=True).stdout.splitlines()


class Quick:
    """The module os for rerun.py. It looks for the files that a step has written with `find`: eight threads of one Python wait for each other."""
    def __getattr__(self, name):
        return getattr(os, name)

    @staticmethod
    def walk(base, **k):
        start = getattr(Spare.on, "start", None)
        if k or start is None:
            return os.walk(base, **k)
        new = find(base, "!", "-type", "d", "-newerct", time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(start - 2)))
        return [(os.path.dirname(f), [], [os.path.basename(f)]) for f in new if not os.path.isdir(f)]


def tidy(repo, first, known={}):
    """rerun.once takes away the files that a program has left in the checkout. This takes away the folders: a later program could stop at them."""
    if first not in known:
        known[first] = {f[len(str(first)):] for f in find(first, "-type", "d")}
    for f in find(repo, "-type", "d"):
        if f[len(str(repo)):] not in known[first]:
            shutil.rmtree(f, ignore_errors=True)


class Spare:
    """Steps that no wanted command needs are not run again on other tables."""
    on, once = threading.local(), staticmethod(rerun.once)

    @classmethod
    def step(cls, s, name, home, work, *a):
        old = getattr(cls.on, "steps", {}).get(id(s))
        if old is None:
            cls.on.start = time.time()
            try:
                return cls.once(s, name, home, work, *a)
            finally:
                tidy(home / "repo", work / "repo")
        if set(cls.on.passes) == {"plain"}:                        # the published table again, without assert statements
            return dict(old), ""
        return dict(code="spared", sec=0, out="", err="", files={}, opened=[], other=False, args=old["args"]), ""


rerun.once = Spare.step


def block(home, work, names, steps, changed, limit, before, stage, wanted):
    """The runs of one block that a stage asks for. A program whose assert statement refuses another table is run without its assert statements,
    on the published table too."""
    passes = before["passes"]

    def go(which):
        had = set(passes)
        now = rerun.run_block(home, work, names, steps, {k: changed[k] for k in which}, limit, passes)
        lost = [r for name in passes if name not in had for k, r in enumerate(passes[name]) if passes["plain"][k]["code"] == 0 != r["code"]
                and (name == "again" and r["code"] != "spared" or r["code"] == "stdin" or re.search(r"No such file|FileNotFound|\$O/", r["err"]))]
        if lost and getattr(Spare.on, "steps", None):              # it needs something of a spared step after all: then all steps
            Spare.on.steps = {}
            for name in set(passes) - had:
                del passes[name]
            now = rerun.run_block(home, work, names, steps, {k: changed[k] for k in which}, limit, passes)
        return now

    Spare.on.steps, Spare.on.passes = {}, passes
    now, files = go([]), set(changed[SCREEN[0]])
    if stage == "plain" or not any(rerun.reached(passes["plain"], k, files) for k in range(len(passes["plain"]))):
        return now
    todo, plain = taken(steps), passes["plain"]
    if [s["program"] for s in todo] != [s["program"] for s in now["steps"]]:
        raise ValueError("other steps than those of rerun.run_block")
    keep = needed(todo, plain, wanted)
    Spare.on.steps = {id(s): plain[k] for k, s in enumerate(todo) if k not in keep}
    try:
        Bare.on.now = before.get("bare", False)
        if stage in LATER:
            now = go(LATER[stage][:len(LATER[stage]) // 2] if any(plain[k]["sec"] > 25 for k in keep) else LATER[stage])
            return now
        now = go(SCREEN[:2])
        if any(r["code"] == 0 != q["code"] and "AssertionError" in q["err"] for k in SCREEN[:2] for r, q in zip(passes["plain"], passes[k])):
            first, Bare.on.now = dict(passes), True
            passes.clear()
            now = go(SCREEN[:2])
            if any(first["plain"][k]["code"] == 0 != passes["plain"][k]["code"] for k in keep):       # it does not run without them
                Bare.on.now = False
                passes.clear()
                passes.update(first)
        if any(says(passes, k) for k in SCREEN[:2]):
            now = go(SCREEN)
        return now
    finally:                                                       # `now` is what is returned: the later stages read from it that this block runs without them
        now["bare"], Bare.on.now, Spare.on.steps = getattr(Bare.on, "now", False), False, {}


def results(s, k, a):
    """A new temporary folder or file after another argument is for the results. rerun.put takes it for the inputs."""
    before = s["given"][k - 1] if k else "-"
    if a in ("$(mktemp", "$(mktemp -d)") and (before[:1] != "-" or before[:5] == "--out" or s["program"].startswith("experiments/closing-support/")):
        return "@OUT"
    return "/tmp/made.txt" if a == "$(mktemp)" and before[:1] != "-" else a


put = rerun.put
rerun.put = lambda given, root, out, names: [str(out) if a == "@OUT" else a for a in put(given, root, out, names)]


def blocks():
    """The blocks with a chosen command, and the commands. A block gets the earlier steps of its page that make a file which it reads."""
    programs, wanted = chosen()
    every, number = names_again.filled(wanted, programs)
    before, page_now = [], None
    for page, line, steps in every:
        if page != page_now:
            before, page_now = [], page
        for s in steps:
            s["given"] = [f"/tmp/{Path(a).name}" if NEW.fullmatch(a) else results(s, k, a) for k, a in enumerate(s["given"])]
        kept = {s["stdout"] for s in steps if re.fullmatch(r"[\w-]+\.\w+", s["stdout"] or "")}   # "> score.json", read by the next command
        for s in steps:
            s["stdout"] = f"/tmp/{s['stdout']}" if s["stdout"] in kept else s["stdout"]
            s["given"] = [f"/tmp/{a}" if a in kept else a for a in s["given"]]
        reads = set().union(*(rerun.tail(s) for s in steps if s["id"] is not None))
        made = [{**s, "id": None} for s in before if s["stdout"] and Path(s["stdout"]).name in reads or any(Path(w).name in reads for k, w in zip(s["given"], s["given"][1:]) if k.startswith("-") and "out" in k)]
        before += [{**s} for s in steps]
        steps[:0] = made
    return every, number


MARK, MADE = "made-by.txt", "experiments/no-answer/again.py of whales2human made this folder. It writes and removes files in it.\n"


def ours(work):
    """Did this program make the folder? Then MARK says so. A WORK from before #5414 has no MARK and is refused like any other folder."""
    try:
        return (work / MARK).read_text() == MADE
    except (OSError, ValueError):
        return False


def whole(repo, fill):
    """A copy of the repository gets its name only when it is whole. Until then it lies in a new folder `part-…` of its own. That one is removed
    at the end, also if something fails, and no other. If the program is killed, it stays."""
    with tempfile.TemporaryDirectory(prefix="part-", dir=repo.parent) as new:
        fill(Path(new, "repo"))
        Path(new, "repo").rename(repo)


def unpack(to, work):
    to.mkdir()
    with subprocess.Popen(["git", "archive", "HEAD"], stdout=subprocess.PIPE) as head:     # more than 1 GB: straight on to tar, not into our memory
        subprocess.run(["tar", "-x", "-C", str(to)], stdin=head.stdout, check=True)
    if head.returncode:
        sys.exit("git archive HEAD failed")
    rerun.history(to, work)                                        # some programs read an older revision with git


def run(work, inputs, tables, jobs, limit, stage, only):
    if work.is_dir() and any(work.iterdir()) and not ours(work):
        sys.exit("WORK is not empty and was not made by this program. Take a new folder.")
    every, number = blocks()
    work.mkdir(parents=True, exist_ok=True)
    (work / MARK).write_text(MADE)
    rerun.os = Quick()                                             # here and not at the top: rerun.child changes os.stat
    place, changed = rerun.trees(inputs, {t.name: t for t in sorted(tables.iterdir())}, work)
    names = {}
    for f in sorted(place["plain"].rglob("*"), key=lambda p: (len(p.parts), p)):
        names.setdefault(f.name, str(f.relative_to(place["plain"])))
    names.pop("may", None)                                         # a folder of S04, but the only command with this word means a sample by it
    (work / "runs").mkdir(exist_ok=True)
    if not (work / "repo").exists():
        whole(work / "repo", lambda to: unpack(to, work))
    todo, ran = queue.Queue(), {}
    for n, (page, line, steps) in enumerate(every):
        f = work / "runs" / f"{n:04d}.gz"
        before = json.load(gzip.open(f, "rt")) if f.exists() else dict(passes={}, done="", steps=[], page=page, line=line)
        if (before["page"], before["line"]) != (page, line):
            sys.exit("WORK holds runs of another revision. Take a new folder.")
        for s, r in zip(before["steps"], before["passes"].get("plain", ())):
            if s["id"] is not None and r["code"] == 0:
                ran.setdefault(s["id"], n)                         # the first block in which a command ends well
        ids = {s["id"] for s in steps} - {None}
        if stage not in before["done"].split() and (only is None or ids & only):
            todo.put((n, page, line, steps, before))
    print(f"{len(number)} commands in {len(every)} blocks, {todo.qsize()} to look at", flush=True)

    def worker(i):
        home = work / f"w{i}"
        (home / "home").mkdir(parents=True, exist_ok=True)
        if not (home / "repo").exists():
            whole(home / "repo", lambda to: shutil.copytree(work / "repo", to))
        while True:
            try:
                n, page, line, steps, before = todo.get_nowait()
            except queue.Empty:
                return
            ids = {s["id"] for s in steps} - {None}
            if only is not None:
                ids &= only
            if all(ran.get(k, n) != n for k in ids):               # each command once is enough
                continue
            start = time.time()
            try:
                now = block(home, work, names, steps, changed, limit, before, stage, {k for k in ids if ran.get(k, n) == n})
            except Exception as e:                                 # one odd block must not stop the others
                print("block", n, page, line, repr(e)[:300], flush=True)
                continue
            for s, r in zip(now["steps"], now["passes"]["plain"]):
                if s["id"] is not None and r["code"] == 0:
                    ran.setdefault(s["id"], n)
            for p in now["passes"].values():
                for r in p:
                    for k, t in [*r["files"].items()]:
                        if len(t) > 2000000:
                            r["files"][k] = "sha256 " + hashlib.sha256(t.encode()).hexdigest()
                    r["out"] = r["out"] if len(r["out"]) <= 2000000 else "sha256 " + hashlib.sha256(r["out"].encode()).hexdigest()
            with gzip.open(work / "runs" / f"{n:04d}.gz", "wt") as f:
                json.dump(dict(bare=before.get("bare", False), page=page, line=line, done=f"{before['done']} {stage}".strip()) | now, f)
            print(n, f"{time.time() - start:.0f} s", len(now["passes"]), "passes", " ".join(str(r["code"]) for r in now["passes"]["plain"]), flush=True)

    threads = [threading.Thread(target=worker, args=(i,)) for i in range(jobs)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()


def main():
    if sys.argv[1:2] == ["--child"]:
        if os.environ.pop("NO_ASSERTS", ""):
            drop_asserts()
        return names_again.child()
    words, option = sys.argv[1:], {"--jobs": "4", "--limit": "60", "--only": ""}
    if words == ["--help"]:
        return print(__doc__)
    for k in option:
        if k in words[:-1]:
            i = words.index(k)
            option[k], words = words[i + 1], words[:i] + words[i + 2:]
    if words == ["list"]:
        for n, k in enumerate(blocks()[1]):
            print(n, *k)
    elif words[:1] == ["inputs"] and len(words) == 3:
        give(*words[1:])
    elif words[:1] == ["lay"] and len(words) == 4:
        lay(*words[1:])
    elif words[:1] == ["run"] and len(words) == 5 and words[1] in ("plain", "screen", "fresh", "all"):
        rerun.HERE = HERE
        rerun.subprocess.Popen = Bare
        names_again.WORK = str(Path(words[2]).resolve()) + "/"
        threading.Thread(target=names_again.guard, kwargs=dict(limit=900), daemon=True).start()
        only = {int(x) for x in Path(option["--only"]).read_text().split()} if option["--only"] else None
        run(*(Path(w).resolve() for w in words[2:]), int(option["--jobs"]), float(option["--limit"]), words[1], only)
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
