#!/usr/bin/env python3
"""Which programs of the repository could a changed row of S19A reach?

    python3 choose.py [OUT.csv [INPUTS]]        run it at the top of a checkout

INPUTS is the folder that tools/rerun.py reads. Without it "another route" keeps commands that cannot open the table.
OUT.csv gets one row for each program with its group. The first seven are those of the plan. They take the programs
that tools/rerun.py lists and that name S19A (or whose command does):

    sample            random 240 of those that name nClicks or guy_coda_type
    sample of others  random 41 of those that name only a gap, Duration or TsTo
    likely            most likely touched: behind a page that names S19A and speaks of a number of clicks
                      or of the types 6i, 7i, 10i, 7C, 8R, 10R, or it puts codas into classes by their clicks
    rest              all others that name a column
    added             name no column themselves, most of them load a file that does
    on the way        the same, but they stand in a shell block that runs anyway
    not run           also loads the 417 MB click list of S429C

The last two groups are all other programs of experiments/ that can get at the table: by its checksum, by a column that
only this table has, through a list of files, or through a program that does one of these.

    another route     a command of a page can open the table (loops over plain words are unrolled)
    no such command   no command of a page can

programs.csv holds more programs in the group "another route". A command hands them the table, or an older program that
reads it, under a name of its own, and this program does not see that.

The audit used main at c311eadb09. Another commit gives other lists."""
import collections
import csv
import hashlib
import importlib.util
import random
import re
import subprocess
import sys
from pathlib import Path

PROGRAM = re.compile(r"((?:experiments|discoveries|theories|tools)/[\w./-]+\.py)")
TABLE = re.compile(r"retagged-maor|S19A|retag\.csv|retagged\.csv|labels\.csv|roles\.csv", re.I)
COUNT, GAP, HEAVY = re.compile(r"nClicks|guy_coda_type"), re.compile(r"ICI|Duration|TsTo"), re.compile(r"clall|S429C")
TYPES = re.compile(r"(?<![\w.])(?:6i|7i|10i|8R|10R|7C)(?![\w])")
SPEAKS = re.compile(r"number of clicks|click count|clicks? (?:more|fewer)|same length|longer coda|"
                    r"length of (?:the|a) (?:coda|call|answer|reply)|six[- ]click|seven[- ]click", re.I)
CLASSES = re.compile(r"min\([a-z_.\[\]\"']*n[a-zA-Z_\"'\]]*, ?6\)|\"6\+\"|6\+|count class|n_?[cC]licks\"\]\) *(==|>=|>|!=)")
SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
ANY = re.compile(rf"retagged-maor|S19A|retag|labels\.csv|roles\.csv|{SHA[:8]}|dswp|Assayag|guy_coda_type|TagOnTime|"
                 r"[\"']Focal[\"']|2025\.csv", re.I)
SEED, SAMPLE, SMALL = 2026, 240, 41
GROUPS = "sample", "sample of others", "likely", "rest", "added", "on the way", "not run", "another route", "no such command"


def text(path, cache={}):
    if path not in cache:
        try:
            cache[path] = Path(path).read_text(errors="replace")
        except OSError:
            cache[path] = ""
    return cache[path]


def programs():
    """Programs that name the table, by themselves or in their command: by count or type, by the other columns only, by none."""
    first, second = set(), set()
    out = subprocess.run([sys.executable, "tools/rerun.py", "list"], capture_output=True, text=True, check=True).stdout
    for line in out.splitlines():
        found = PROGRAM.search(line)
        if found and (TABLE.search(text(found[1])) or TABLE.search(line)):
            (first if COUNT.search(text(found[1])) else second).add(found[1])
    gaps = {p for p in second - first if GAP.search(text(p))}
    return first, gaps, second - first - gaps


def linked():
    """Programs that a page names, if the page names S19A and speaks of these types or of a number of clicks."""
    root, found = Path.cwd().resolve(), {}
    listed = subprocess.run(["git", "ls-files", "theories/*.md", "discoveries/*.md"], capture_output=True, text=True, check=True)
    for page in listed.stdout.split():
        t = "" if page.endswith("README.md") else text(page)
        if not re.search(r"S19A|retagged", t) or not (TYPES.search(t) or SPEAKS.search(t)):
            continue
        for target in re.findall(r"\(([^)\s]+)\)", t):
            target = target.split("#")[0]
            if not target or "://" in target:
                continue
            try:
                f = (Path(page).parent / target).resolve().relative_to(root)
            except ValueError:
                continue
            many = f if "experiments/" in str(f) and f.is_dir() else \
                f.parent if "experiments/" in str(f) and f.name in ("README.md", "plan.md") and str(f.parent) != "experiments" else None
            for g in many.glob("*.py") if many else [f] if f.suffix == ".py" else []:
                found.setdefault(str(g), set()).add(page)
    return found


def runner(loops=False):
    """tools/rerun.py, and with loops its reader of shell blocks gets them unrolled."""
    spec = importlib.util.spec_from_file_location("rerun", "tools/rerun.py")
    tool = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(tool)
    if loops:
        fenced = tool.fenced
        tool.fenced = lambda t: ((line, unroll(code)) for line, code in fenced(t))
    return tool


def on_the_way(chosen):
    """Programs that stand in a shell block with one of the chosen ones. tools/rerun.py runs whole blocks."""
    tool = runner()
    every = set(tool.tracked("*.py"))
    return {s["program"] for b in tool.blocks(chosen & every, every)[0] for s in b[2] if s["program"]}


LOOP = re.compile(r"\bfor\s+(\w+)\s+in\s+([^\n;]+?)\s*(?:;[ \t]*|\n\s*)do\b((?:(?!\bfor\s+\w+\s+in\b).)*?)\bdone\b", re.S)


def words(t):
    """The words of a loop, or None if the shell would have to work them out."""
    t = re.sub(r"\{(\d+)\.\.(\d+)\}", lambda m: " ".join(map(str, range(int(m[1]), int(m[2]) + 1))), t)
    t = re.sub(r"([\w./-]*)\{([\w./-]+(?:,[\w./-]+)+)\}([\w./-]*)", lambda m: " ".join(m[1] + x + m[3] for x in m[2].split(",")), t)
    return None if re.search(r"[*?`\"'\\]|\$", t) else t.split()


def unroll(code):
    """A loop over plain words, written out as one command after the other."""
    code = re.sub(r"\\\n\s*", " ", code)
    while True:
        m = next((x for x in LOOP.finditer(code) if words(x[2]) is not None), None)
        if m is None:
            return code
        name = re.compile(r"\$\{" + m[1] + r"\}|\$" + m[1] + r"(?!\w)")
        code = code[:m.start()] + "\n".join(name.sub(lambda _: w, m[3]).strip().strip(";") for w in words(m[2])) + code[m.end():]


def other_routes(known, inputs):
    """All other programs of experiments/ that can get at the table, and those of them that a page tells how to start on it."""
    tool = runner(loops=True)
    files = set(tool.tracked("*.py"))
    listed = subprocess.run(["git", "ls-files", "experiments"], capture_output=True, text=True, check=True).stdout.splitlines()
    lists = {Path(f).name for f in listed if f.endswith((".sha256", ".json", ".toml", ".txt", ".tsv")) and SHA[:8] in text(f)}
    reach = {f for f in files if ANY.search(text(f)) or any(n in text(f) for n in lists)}
    named = collections.defaultdict(list)
    for f in files:
        named[Path(f).stem].append(f)
    uses = collections.defaultdict(set)
    for f in files:
        t = text(f)
        names = {g.split(".")[-1] for g in re.findall(r"^\s*(?:from|import)\s+([\w.]+)", t, re.M)}
        names |= set(re.findall(r"([\w-]+)\.py", t)) | set(re.findall(r"(?:import_module|__import__)\(\s*[\"']([\w.-]+)[\"']", t))
        for n in names:
            for g in named.get(n, ()):
                folder = Path(g).parent.name
                if g != f and (len(named[n]) == 1 or Path(g).parent == Path(f).parent or folder in t and folder not in ("experiments", "tools")):
                    uses[f].add(g)
    more = reach
    while more:
        more = {f for f in files - reach if uses[f] & reach}
        reach = reach | more
    others = {f for f in reach - known if f.startswith("experiments/")}
    can = opens(tool, inputs) if inputs else lambda given: True
    return others, {s["program"] for b in tool.blocks(others, files)[0] for s in b[2] if s["id"] is not None and can(s["given"])}


def opens(tool, inputs):
    """A test for the arguments of a command: do they name a copy of the table in INPUTS, or a folder that holds one?"""
    inputs = Path(inputs).resolve()
    names, tables = {}, set()
    for f in sorted(inputs.rglob("*"), key=lambda p: (len(p.parts), p)):
        names.setdefault(f.name, str(f.relative_to(inputs)))
        if f.suffix == ".csv" and f.stat().st_size == 2258170 and hashlib.sha256(f.read_bytes()).hexdigest() == SHA:
            tables |= {str(f)} | {str(q) for q in f.parents if q == inputs or inputs in q.parents}

    def can(given):
        args = tool.put(list(given), inputs, Path("/nowhere"), names)
        return any(w.rstrip("/") in tables for a in args for w in [a, *a.split("=", 1)[1:], *a.split(",")])
    return can


def groups(inputs=None):
    first, second, third = programs()
    heavy = {p for p in first | second if HEAVY.search(text(p))}
    a, b, group = sorted(first - heavy), sorted(second - heavy), dict.fromkeys(heavy, "not run")
    random.Random(SEED).shuffle(a)
    random.seed(SEED)
    random.shuffle(b)
    group.update({p: "sample" for p in a[:SAMPLE]} | {p: "sample of others" for p in b[:SMALL]})
    pages = linked()
    for p in a[SAMPLE:] + b[SMALL:]:
        t = text(p)
        classes = p in first and "S19A" in t and "nClicks" in t and CLASSES.search(t)
        group[p] = "likely" if p in first and (p in pages or classes) else "rest"
    way = on_the_way({p for p in group if group[p] != "not run"})
    group.update({p: "on the way" if p in way else "not run" if HEAVY.search(text(p)) else "added" for p in third})
    others, able = other_routes(set(group), inputs)
    group.update({p: "another route" if p in able else "no such command" for p in others})
    return group, pages


def main():
    if "--help" in sys.argv[1:]:
        print(__doc__)
        return
    group, pages = groups(*sys.argv[2:3])
    if len(sys.argv) > 1:
        with open(sys.argv[1], "w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["program", "group", "pages"])
            w.writerows([p, group[p], " ".join(sorted(pages.get(p, ())))] for p in sorted(group))
    count = collections.Counter(group.values())
    for g in GROUPS:
        print(f"{count[g]:5}  {g}")


if __name__ == "__main__":
    main()
