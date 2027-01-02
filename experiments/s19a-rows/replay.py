"""Runs a command of commands.csv on S19A as published and on the repaired tables, and prints the lines that differ.

  python3 experiments/s19a-rows/replay.py ORIGINALS WORK experiments/masked.py             all listed commands of a program
  python3 experiments/s19a-rows/replay.py ORIGINALS WORK --page theories/failed/masked.md  the programs behind the listed sentences of a page
  python3 experiments/s19a-rows/replay.py ORIGINALS WORK --lot 40 --seed 1                 40 commands by lot: do they still do what the list says?

ORIGINALS holds the published input files under any names. names.csv knows them by SHA-256 and says which source they belong to.
WORK is a new folder outside the checkout. It takes about 4 GB for two copies of the repository and its history, links the inputs, is kept
and can be used again. Options: --tables clicks,both,exact,without,linked   --most 20 (lines to print for each table)   --limit 60 (seconds for each
run, or five times what the run took us if that is more, and 300 where we have no time)

The tables come from mend.py: clicks = every click once. both = the joined codas cut apart too. exact = both, with every cut-off part
at its time in S01 (--s01). without = no row that the repair changes. linked = both in the order of time, with the columns that point
from one coda to others worked out again by links.py. commands.csv has no results for linked, README.md says what came of it. A program that
reads a list by line, such as tools/coda-pairs.csv, finds other rows there.
The words: other = another output or another exit code, also where the program gives up with a message of its own. stops = it breaks off with
an error of Python or a signal. slow = out of time. same = none of these.
A star in commands.csv: the program stops because a count is no longer the published one, so its own checks are left out. Such a run
counts only if the program then gives some text, and the published output, in print and in files, on the published table. Else the result is
left out.
A command is compared only if it ends with exit code 0 on the published table, for a star also without its own checks, and so does every
earlier command that it needs. Else it is named as one that does not run here. Most often an input is missing. If an earlier command fails
on a repaired table only, the word there is `stops`.
If two outputs differ, a second run on the published table shows what changes by itself, such as a running time. It has to end as well as the
first, and for the word `same` a line has to be the same in both. Else there is no word. Nor is there a `same` if the command and those that it
needs opened no repaired file in that run: a program can keep what it read before.
Commands run one after another through tools/rerun.py, with its fence on macOS. Python 3.11 or later with the packages of tools/rerun.md."""
import argparse, ast, collections, csv, functools, hashlib, importlib.machinery, importlib.util, multiprocessing, os, random, re, runpy, shlex, shutil, subprocess, sys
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


def starts(n, own):
    """Is n an exit that calls a function of the program itself? sys.exit(main()) is no check, it does the work."""
    call = n.exc if isinstance(n, ast.Raise) else n.value
    name = getattr(call.func, "id", getattr(call.func, "attr", "")) if isinstance(call, ast.Call) else ""
    return name in ("SystemExit", "exit", "quit", "_exit") and any(isinstance(x, ast.Call) and getattr(x.func, "id", "") in own for a in call.args for x in ast.walk(a))


class Free(ast.NodeTransformer):
    """Leaves out assert, `if …: raise …`, `if …: sys.exit(…)` and the assert_… functions of numpy."""
    def visit_Module(self, n):
        self.own = {x.name for x in ast.walk(n) if isinstance(x, (ast.FunctionDef, ast.AsyncFunctionDef))}
        return self.generic_visit(n)

    def visit_Assert(self, n): return ast.copy_location(ast.Pass(), n)

    def visit_Expr(self, n):
        named = isinstance(n.value, ast.Call) and getattr(n.value.func, "attr", getattr(n.value.func, "id", "")).startswith("assert")
        return ast.copy_location(ast.Pass(), n) if named else n

    def visit_If(self, n):
        self.generic_visit(n)
        for part in (n.body, n.orelse if len(n.orelse) == 1 else []):
            if part and ends(part[-1]) and not starts(part[-1], self.own):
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
    """The inputs under all names that the pages use, once with each table, and two copies of the repository. Returns the names of the repaired files of
    each table."""
    top, copies = HERE.parents[2], (work / "repo", work / "w/repo")
    trees = lambda: tool.trees(work / "names", {t: work / "fix" / t for t in ("clicks", "both", "exact", "without", "linked") if (work / "fix" / t).exists()}, work)[1]
    if (work / "made-by-replay").exists():
        for to in copies:
            if (to / ".git").is_file():                            # until 1 January 2027 it led to the checkout, which the fence of tools/rerun.py had closed
                (to / ".git").unlink()
                tool.history(to, work, top)
        return trees()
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
    repaired = trees()
    for to in copies:
        to.mkdir(parents=True)
        with subprocess.Popen(["git", "archive", "HEAD"], cwd=top, stdout=subprocess.PIPE) as head:        # 0.9 GB, straight on to tar
            subprocess.run(["tar", "-x", "-C", str(to)], stdin=head.stdout, check=True)
        if head.returncode:
            sys.exit("git archive failed")
        tool.history(to, work, top)                                # some programs read an older file with git show or git cat-file
    (work / "w/home").mkdir()
    (work / "made-by-replay").write_text("\n".join(sorted(missing)))
    print(f"inputs under {len(rows('names.csv')) - len(missing)} names" + (f", {len(missing)} names lack their file, see {work / 'made-by-replay'}" if missing else ""))
    return repaired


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


INTENDED = {}                                                      # id: exit code, for a command that ends with another code than 0 on purpose. None of the list does


def broken(tool, r, c, where="on the published table"):
    """Why r, a run on the published table, is nothing to compare command c with. "" if it is. The exit code decides and not the text: a program
    that gives up with sys.exit("missing input") leaves no error text of Python. A run that is out of time is no result either."""
    if r["code"] == INTENDED.get(r["id"], 0):
        return ""
    how = "is out of time" if r["code"] == "time" else f"ends with {r['code']}"
    return f"{'it' if r['id'] == c['id'] else 'the earlier command ' + r['id']} {how} {where}: {tool.last(r) or 'no message'}"


def run(tool, work, commands, c, table, limit, past):
    """What the command gives on a table, after the commands whose files or print it needs. If one of these fails, nothing more runs and its run is
    given back in place of the other. The files that they opened count with those of the command."""
    shutil.rmtree(work / "w/OUT", ignore_errors=True)
    (work / "w/OUT").mkdir()
    tool.put = lambda given, root, out, names: [re.sub(r"\{(\w{12}:.+?)\}", lambda m: str(earlier(m[1], work, text)), a).replace("$D", str(root)).replace("$O", str(out)).replace("{REPO}", str(work / "w/repo")) for a in given]
    before, printed, opened = [commands[i] for i in c["needs"].split() + c["reads"].split()], "", set()
    for s in (*before, c):
        own = (HERE.parents[2] / s["program"]).read_bytes()
        text = b"\n".join([own] + [shown(m) for m in re.findall(r"\{(\w{12}:[^}]+\.py)\}", s["arguments"])])      # one older program may read what stands beside another
        tool.HERE = HERE if past or STARTS in own else Path(tool.__file__).resolve()
        step = dict(program=s["program"], given=shlex.split(s["arguments"]), stdin="|" if s is c and c["reads"] else None, stdout=f"$O/{s['prints_to']}" if s["prints_to"] else None)
        r, printed = tool.once(step, table, work / "w", work, {}, printed, max(limit, 5 * int(s["seconds"] or 60)))
        opened.update(r["opened"])
        r.update(id=s["id"], opened=sorted(opened))
        if broken(tool, r, c):
            break
    return r


def compared(tool, c, a, b, second):
    """(word, why): does b give what a gives, a run of command c on the published table? What differs can change in every run, as a running time does, and
    only a second run like a can tell. If it does not end as well as the first there is no word, and no "same" if no line is the same in both."""
    if b["code"] == a["code"] and not tool.moved(a, b, None):
        return "same", ""
    again = second()
    if why := broken(tool, again, c, "in a second run"):
        return "", why
    change = tool.moved(a, b, again)
    if b["code"] != a["code"] or change:
        return "other", ""
    if change is None:
        return "", "two runs do not have as many lines"
    return ("same", "what changes between two runs on the published table is not compared") if tool.share(a, again) else ("", "no line is the same in two runs")


def result(tool, a, b, c, second, repaired):
    """(word, why) for b, the run of command c on a repaired table, beside a, the one on the published table. `repaired` has the names of the files that
    are others there."""
    if b["code"] == "time":
        return "slow", ""
    word, why = compared(tool, c, a, b, second)
    if word and (b["id"] != c["id"] or b["code"] == "stdin" or b["code"] < 0 or tool.crashed(b)):      # an earlier command failed, or this one was broken off
        return "stops", ""
    if word == "same" and not set(repaired) & set(b["opened"]):    # it may have kept what it read before
        return "", "It opened no repaired file"
    return word, why if word else "On the published table " + why


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("originals", type=Path); p.add_argument("work", type=Path); p.add_argument("program", nargs="?")
    p.add_argument("--page"); p.add_argument("--lot", type=int); p.add_argument("--seed", type=int, default=1)
    p.add_argument("--tables", default="clicks,both"); p.add_argument("--most", type=int, default=20); p.add_argument("--limit", type=int, default=60)
    a = p.parse_args()
    tool, work, all_rows = load(HERE.parents[2] / "tools/rerun.py"), a.work.resolve(), rows("commands.csv")
    originals = a.originals.resolve()
    os.chdir(HERE.parents[2])                                      # there the tool asks git which folders of the reader it has to close
    repaired = prepare(tool, originals, work)
    commands, named = {c["id"]: c for c in all_rows}, a.tables.split(",")
    programs = {r["program"].split()[0] for r in rows("sentences.csv") if r["page"] == a.page} if a.page else {a.program}
    todo = random.Random(a.seed).sample([c for c in all_rows if any(c.get(t) for t in named)], a.lot) if a.lot else [c for c in all_rows if c["program"] in programs]
    if not todo:
        sys.exit("no such command in commands.csv")
    count, idle = collections.Counter(), set()                     # results of the list: given again, not given again, and without a run to compare with
    for c in todo:
        @functools.cache
        def published(past, second=False):                         # the run on the published table, and a second one if something differs
            return run(tool, work, commands, c, "plain", a.limit, past)

        @functools.cache
        def unfit(past):
            """(why, remark): why there is nothing to compare this command with, or what of it could not be compared. Without its checks it has to give the
            published output, in print and in files, and some text at all: a program that only checks ends with 0 on any table then."""
            r = published(past)
            if broken(tool, r, c) or not past:
                return broken(tool, r, c), ""
            word, why = compared(tool, c, published(False), r, lambda: published(False, True))
            if word != "same":
                return "it gives another output on the published table" + f", and with them {why}" * bool(why), ""
            return ("", why) if tool.gave(r) else ("it gives no text", "")
        print(f"\n{c['id']}  {c['program']} {c['arguments']}", flush=True)
        if unfit(False)[0]:                                        # two runs that fail alike are not "same"
            print(f"  does not run here, {unfit(False)[0]}", flush=True)
            idle.add(c["id"])
            count["none"] += sum(bool(c.get(t)) for t in named)
            continue
        for t in named:
            said = c.get(t, "")
            past = (said or c["both"]).endswith("*")
            if unfit(past)[0]:                                     # what it gives on a repaired table can then come from the missing checks
                print(f"  {t}: not compared. Without its checks {unfit(past)[0]}", flush=True)
                count["none"] += bool(said)
                continue
            plain, b = published(past), run(tool, work, commands, c, t, a.limit, past)
            got, why = result(tool, plain, b, c, lambda: published(past, True), repaired[t])
            if not got:
                print(f"  {t}: not compared. {why}", flush=True)
                count["none"] += bool(said)
                continue
            if b["id"] != c["id"] or b["code"] and not a.lot:
                why = broken(tool, b, c, "on this table") if b["id"] != c["id"] else tool.last(b)
            if got == "same":
                why = why or unfit(past)[1]
            if got == "same" and not tool.gave(plain):
                why = "it gives no text, only its exit code and last words are compared"
            got += "*" * past
            count["right" if got == said else "wrong"] += bool(said)
            print(f"  {t}: {got}" + f", the list says {said}" * bool(said and got != said) + f"  {why}" * bool(why), flush=True)
            if not a.lot and b["id"] == c["id"]:
                x, y = tool.lines(plain["out"]), tool.lines(b["out"])
                pairs = [(p, q) for p, q in zip(x, y) if p != q] if len(x) == len(y) else [(l, "") for l in tool.difflib.unified_diff(x, y, n=0, lineterm="")][2:]
                word = lambda l: [w.lower() for w in tool.WORD.findall(l)]
                pairs.sort(key=lambda x: word(x[0]) == word(x[1]))   # lines with another word of verdict come first
                for q, r in pairs[:a.most]:
                    print("    " + q, *(["    " + r] if r else []), sep="\n")
                if len(pairs) > a.most:
                    print(f"    … {len(pairs) - a.most} more")
    if a.lot:
        print(f"\n{len(todo)} commands, {sum(count.values())} results in commands.csv: {count['right']} given again, {count['wrong']} not, {count['none']} without a run to compare with"
              + f". {len(idle)} commands do not run here" * bool(idle))


if __name__ == "__main__":
    if sys.argv[1:2] == ["--child"]:
        (again if STARTS in Path(sys.argv[4]).read_bytes() else free)(*sys.argv[2:])
    else:
        main()
