"""Runs a command of commands.csv on S19A as published and on the repaired tables, and prints the lines that differ.

  python3 experiments/s19a-rows/replay.py ORIGINALS WORK experiments/masked.py             all listed commands of a program
  python3 experiments/s19a-rows/replay.py ORIGINALS WORK --page theories/failed/masked.md  the programs behind the listed sentences of a page
  python3 experiments/s19a-rows/replay.py ORIGINALS WORK --lot 40 --seed 1                 40 commands by lot: do they still do what the list says?

ORIGINALS holds the published input files under any names. names.csv knows them by SHA-256 and says which source they belong to.
WORK is a new folder outside the checkout. It takes about 2 GB for two copies of the repository, links the inputs, is kept and can be
used again. Options: --tables clicks,both,exact,without,linked   --most 20 (lines to print for each table)   --limit 60 (seconds for each
run, or five times what the run took us if that is more, and 300 where we have no time)

The tables come from mend.py: clicks = every click once. both = the joined codas cut apart too. exact = both, with every cut-off part
at its time in S01 (--s01). without = no row that the repair changes. linked = both in the order of time, with the columns that point
from one coda to others worked out again by links.py. commands.csv has no results for linked, README.md says what came of it. A program that
reads a list by line, such as tools/coda-pairs.csv, finds other rows there.
A star in commands.csv: the program stops because a count is no longer the published one, so its own checks are left out. Such a run
counts only if the program then still prints the published output on the published table.
Commands run one after another through tools/rerun.py, with its fence on macOS. Python 3.11 or later with the packages of tools/rerun.md."""
import argparse, ast, csv, functools, hashlib, importlib.machinery, importlib.util, multiprocessing, os, random, re, runpy, shutil, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve()


def load(path):
    spec = importlib.util.spec_from_file_location("rerun", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


# ---- in the process of a program that runs past its own checks

def ends(n):
    call = n.value.func if isinstance(n, ast.Expr) and isinstance(n.value, ast.Call) else None
    return isinstance(n, ast.Raise) and n.exc is not None or getattr(call, "id", getattr(call, "attr", "")) in ("exit", "quit", "_exit")


class Free(ast.NodeTransformer):
    """Leaves out assert, `if …: raise …`, `if …: sys.exit(…)` and the assert_… functions of numpy."""
    def visit_Assert(self, n): return ast.copy_location(ast.Pass(), n)

    def visit_Expr(self, n):
        named = isinstance(n.value, ast.Call) and getattr(n.value.func, "attr", getattr(n.value.func, "id", "")).startswith("assert")
        return ast.copy_location(ast.Pass(), n) if named else n

    def visit_If(self, n):
        self.generic_visit(n)
        for part in (n.body, n.orelse if len(n.orelse) == 1 else []):
            if part and ends(part[-1]):
                part[-1] = ast.copy_location(ast.Pass(), part[-1])
        return n


def free(log, hashes, program, *arguments):
    top, real = Path.cwd().resolve(), importlib.machinery.SourceFileLoader.source_to_code
    code = lambda text, name: compile(ast.fix_missing_locations(Free().visit(ast.parse(text, str(name)))), str(name), "exec", dont_inherit=True, optimize=0)

    def source_to_code(self, data, path, *a, **k):
        try:
            if Path(str(path)).resolve().is_relative_to(top / "experiments"):
                return code(data, path)
        except (SyntaxError, ValueError):
            pass
        return real(self, data, path, *a, **k)
    importlib.machinery.SourceFileLoader.source_to_code = source_to_code
    runpy._get_code_from_file = lambda name, *a: code(Path(name).read_bytes(), name)
    load(top / "tools/rerun.py").child(log, hashes, program, *arguments)


STARTS = b"multiprocessing.set_start_method("


def again(log, hashes, program, *arguments):
    """for a program that says itself how its worker processes start: the runner has said so already, and Python allows it once"""
    real = multiprocessing.set_start_method
    multiprocessing.set_start_method = lambda method, force=False: real(method, force=True)
    load(Path.cwd() / "tools/rerun.py").child(log, hashes, program, *arguments)


# ---- the tables, the commands

def rows(name):
    with open(HERE.with_name(name), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def prepare(tool, originals, work):
    """The inputs under all names that the pages use, once with each table, and two copies of the repository."""
    if (work / "made-by-replay").exists():
        return
    if work.exists() and any(work.iterdir()):
        sys.exit("WORK is not empty and was not made by this program. Take a new folder.")
    found, missing = {}, set()
    for f in sorted(p for p in originals.rglob("*") if p.is_file()):
        with open(f, "rb") as b:
            found.setdefault(hashlib.file_digest(b, "sha256").hexdigest(), f.resolve())
    for r in rows("names.csv"):
        to = work / "names" / r["name"]
        if ":" in r["source"] and r["sha256"] not in found:        # an earlier version of a file of this repository
            found[r["sha256"]] = earlier(r["source"], work)
        if r["sha256"] not in found:
            missing.add(r["name"])
        elif not to.exists():                                      # on a Mac two names can differ in the case of a letter only
            to.parent.mkdir(parents=True, exist_ok=True)
            to.symlink_to(found[r["sha256"]])
    s19a, s01 = (found.get(h) or sys.exit(f"ORIGINALS lacks {n}") for n, h in tables().items())
    for name, more in dict(clicks=["--clicks"], both=[], exact=["--s01", str(s01)]).items():
        (work / "fix" / name).mkdir(parents=True)
        subprocess.run([sys.executable, "-I", "-B", str(HERE.with_name("mend.py")), str(s19a), str(work / "fix" / name / "S19A.csv"), *more], check=True)
    (work / "fix/linked").mkdir()
    subprocess.run([sys.executable, "-I", "-B", str(HERE.with_name("links.py")), str(work / "fix/both/S19A.csv"), str(work / "fix/linked/S19A.csv")], check=True)
    old, new = (Path(p).read_text(encoding="utf-8").splitlines(keepends=True) for p in (s19a, work / "fix/both/S19A.csv"))
    (work / "fix/without").mkdir()
    (work / "fix/without/S19A.csv").write_text("".join(a for a, b in zip(old, new) if a == b), encoding="utf-8")
    (work / "names/S19A.csv").exists() or (work / "names/S19A.csv").symlink_to(s19a)
    tool.trees(work / "names", {n: work / "fix" / n for n in ("clicks", "both", "exact", "without", "linked")}, work)
    git = subprocess.run(["git", "rev-parse", "--absolute-git-dir"], cwd=HERE.parents[2], capture_output=True, check=True, text=True).stdout.strip()
    for to in (work / "repo", work / "w/repo"):
        to.mkdir(parents=True)
        (to / ".git").write_text(f"gitdir: {git}\n")        # some programs read an older file with git show or git cat-file
        with subprocess.Popen(["git", "archive", "HEAD"], cwd=HERE.parents[2], stdout=subprocess.PIPE) as head:        # 0.9 GB, straight on to tar
            subprocess.run(["tar", "-x", "-C", str(to)], stdin=head.stdout, check=True)
        if head.returncode:
            sys.exit("git archive failed")
    (work / "w/home").mkdir()
    (work / "made-by-replay").write_text("\n".join(sorted(missing)))
    print(f"inputs under {len(rows('names.csv')) - len(missing)} names" + (f", {len(missing)} names lack their file, see {work / 'made-by-replay'}" if missing else ""))


@functools.cache
def files(commit):
    return sorted(subprocess.run(["git", "ls-tree", "-r", "--name-only", commit], cwd=HERE.parents[2], capture_output=True, check=True, text=True).stdout.splitlines())


@functools.cache
def shown(source):
    return subprocess.run(["git", "show", source], cwd=HERE.parents[2], capture_output=True, check=True).stdout


def earlier(source, work, also=b""):
    """A file of this repository as it was at a commit. A program brings its folder, and the files and folders that are named in it or in the program it is given to."""
    commit, path = source.split(":"); top, seen, todo = work / "earlier" / commit, set(), [path]
    under = lambda q: [f for f in files(commit) if f == q or f.startswith(q + "/")] if "/" in q else []
    if path.endswith(".py") and path.count("/") > 1:
        todo += under(path.rsplit("/", 1)[0])
    while todo:
        p = todo.pop(); to = top / p
        if p in seen:
            continue
        seen.add(p)
        if not to.exists():
            to.parent.mkdir(parents=True, exist_ok=True)
            to.write_bytes(shown(f"{commit}:{p}"))
        if p.endswith(".py"):
            text = (to.read_bytes() + (also if p == path else b"")).decode(errors="replace")
            joined = [re.sub(r"['\"\s]", "", m) for m in re.findall(r"(?:['\"][\w./-]+['\"]\s*/\s*)+['\"][\w./-]+['\"]", text)]      # "a" / "b.csv"
            for name in {*re.findall(r"['\"]([\w./-]+)['\"]", text), *joined}:
                places = [Path(p).parent / name, name] + ([Path(p).parent.parent / name] if "/" in name else [])
                todo += next((f for q in places if (f := under(os.path.normpath(q)))), [])
    return top / path


def tables():
    return {"S19A": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856", "S01's dialogues": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"}


def run(tool, work, commands, c, table, limit, past):
    """What the command gives on a table, after the commands whose files or print it needs."""
    shutil.rmtree(work / "w/OUT", ignore_errors=True)
    (work / "w/OUT").mkdir()
    tool.put = lambda given, root, out, names: [re.sub(r"\{(\w{12}:.+?)\}", lambda m: str(earlier(m[1], work, text)), a).replace("$D", str(root)).replace("$O", str(out)).replace("{REPO}", str(work / "w/repo")) for a in given]
    before, printed = [commands[i] for i in c["needs"].split() + c["reads"].split()], ""
    limit = max(limit, 5 * int(c["seconds"] or 60))
    for s in (*before, c):
        own = (HERE.parents[2] / s["program"]).read_bytes()
        text = b"\n".join([own] + [shown(m) for m in re.findall(r"\{(\w{12}:[^}]+\.py)\}", s["arguments"])])      # one older program may read what stands beside another
        tool.HERE = HERE if past or STARTS in own else Path(tool.__file__).resolve()
        step = dict(program=s["program"], given=s["arguments"].split(), stdin="|" if s is c and c["reads"] else None, stdout=f"$O/{s['prints_to']}" if s["prints_to"] else None)
        r, printed = tool.once(step, table, work / "w", work, {}, printed, limit)
    return r


def result(tool, a, b):
    if "time" in (a["code"], b["code"]):
        return "slow"
    return "stops" if b["code"] != a["code"] and tool.crashed(b) else "other" if tool.moved(a, b, None) else "same"


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("originals", type=Path); p.add_argument("work", type=Path); p.add_argument("program", nargs="?")
    p.add_argument("--page"); p.add_argument("--lot", type=int); p.add_argument("--seed", type=int, default=1)
    p.add_argument("--tables", default="clicks,both"); p.add_argument("--most", type=int, default=20); p.add_argument("--limit", type=int, default=60)
    a = p.parse_args()
    tool, work, all_rows = load(HERE.parents[2] / "tools/rerun.py"), a.work.resolve(), rows("commands.csv")
    prepare(tool, a.originals.resolve(), work)
    commands, named = {c["id"]: c for c in all_rows}, a.tables.split(",")
    programs = {r["program"].split()[0] for r in rows("sentences.csv") if r["page"] == a.page} if a.page else {a.program}
    todo = random.Random(a.seed).sample([c for c in all_rows if any(c.get(t) for t in named)], a.lot) if a.lot else [c for c in all_rows if c["program"] in programs]
    if not todo:
        sys.exit("no such command in commands.csv")
    wrong = 0
    for c in todo:
        plain, first = run(tool, work, commands, c, "plain", a.limit, False), None
        print(f"\n{c['id']}  {c['program']} {c['arguments']}", flush=True)
        for t in named:
            said = c.get(t, "")
            past = (said or c["both"]).endswith("*")
            if past and first is None:
                first = run(tool, work, commands, c, "plain", a.limit, True)
                if tool.lines(first["out"]) != tool.lines(plain["out"]):
                    print("  without its checks this program prints something else on the published table too")
            b = run(tool, work, commands, c, t, a.limit, past)
            got = result(tool, first if past else plain, b) + "*" * past
            wrong += bool(said) and got != said
            print(f"  {t}: {got}" + (f", the list says {said}" if said and got != said else ""), "" if a.lot else b["err"].strip().splitlines()[-1:] if b["code"] else "", flush=True)
            if not a.lot:
                x, y = tool.lines((first if past else plain)["out"]), tool.lines(b["out"])
                pairs = [(p, q) for p, q in zip(x, y) if p != q] if len(x) == len(y) else [(l, "") for l in tool.difflib.unified_diff(x, y, n=0, lineterm="")][2:]
                word = lambda l: [w.lower() for w in tool.WORD.findall(l)]
                pairs.sort(key=lambda x: word(x[0]) == word(x[1]))   # lines with another word of verdict come first
                for q, r in pairs[:a.most]:
                    print("    " + q, *(["    " + r] if r else []), sep="\n")
                if len(pairs) > a.most:
                    print(f"    … {len(pairs) - a.most} more")
    if a.lot:
        print(f"\n{len(todo)} commands, {wrong} results that are not those of commands.csv")


if __name__ == "__main__":
    if sys.argv[1:2] == ["--child"]:
        (again if STARTS in Path(sys.argv[4]).read_bytes() else free)(*sys.argv[2:])
    else:
        main()
