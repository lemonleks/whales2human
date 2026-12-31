"""Which known faults come along with borrowed code? Optional. Reads programs as text, runs none, uses no network, writes nothing.

    python3 -I tools/borrowed_faults.py experiments/mine/score.py                               the closest programs as leads
    python3 -I tools/borrowed_faults.py experiments/mine/score.py --parent experiments/x.py     you know the parent
    python3 -I tools/borrowed_faults.py experiments/mine/score.py --parent 1a2b3c4d:experiments/x.py    in that version
    python3 -I tools/borrowed_faults.py experiments/mine/score.py --source S19A                 the table is known, but the code does not name it
    python3 -I tools/borrowed_faults.py ../draft/score.py --folder ../draft                     modules outside the repository, only where you allow it

Every known fault of the tables is shown, those that touch what the code reads first. A shared line is a lead and no proof
that a mistake was copied. No fault shown does not mean that the program is right.
What your code names is opened only inside this repository or a --folder, links followed.
Standard library only, Python 3.9 or later. What it cannot see: tools/borrowed-faults.md."""
from __future__ import annotations

import argparse
import difflib
import io
import re
import subprocess
import sys
import tokenize
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prior_work_scan as pws  # noqa: E402
from answer_faults import tables  # noqa: E402
from known_faults import ROOT, load  # noqa: E402

LEAST = 3                   # equal lines in a row that count as borrowed
LEAD = 0.1                  # least share of equal runs of five lines for a lead
ANSWER = re.compile(r"^\s*#\s*fault ([\w-]+):(.*)$", re.M)
FRAME = re.compile(r"(import|from|if __name__|def main|parser|ap|args|a)\b.*|\w+ = argparse.*|(raise SystemExit|sys\.exit|return)\b.*|main\(.*|[\])}]+")
# words of the column "field" that are no column names, with the columns they stand for
WORDS = {"time": ("TsTo", "Time", "TagOnTime", "tagondt", "codadt", "datetime"), "clicks": ("ICI", "nClicks", "Duration")}
LOWER = {"tagondt", "codadt", "codaenddt", "pitch", "roll", "head", "p", "fs", "enso", "pdo", "npgo", "dep", "date", "year"}   # names of columns
SAME = {"Focal": "Whale"}   # whale 1 is the wearer in the tables of Dominica, so a program that reads Whale has the label too
FILLER = {"to", "and", "of", "or", "the", "in"}


class Program:
    """The code of a file by line, with comments and descriptions kept apart."""

    def __init__(self, text: str):
        self.text, self.lines = text, text.splitlines()
        self.code, self.said = {}, []
        try:
            tokens = [t for t in tokenize.generate_tokens(io.StringIO(text).readline) if t.type != tokenize.NL]
        except (tokenize.TokenError, SyntaxError):
            self.code = dict(enumerate(self.lines, 1))           # not Python as we know it: everything counts as code
            return
        quiet = (tokenize.NEWLINE, tokenize.INDENT, tokenize.DEDENT, tokenize.COMMENT, tokenize.ENCODING)
        before = tokenize.NEWLINE
        for i, t in enumerate(tokens):
            after = tokens[i + 1].type if i + 1 < len(tokens) else tokenize.NEWLINE
            if t.type == tokenize.COMMENT or t.type == tokenize.STRING and before in quiet and after in (tokenize.NEWLINE, tokenize.ENDMARKER, tokenize.COMMENT):
                self.said.append(t.string)
            else:
                for n, part in enumerate(t.string.split("\n")):
                    self.code[t.start[0] + n] = self.code.get(t.start[0] + n, "") + " " + part
            before = t.type

    def reads(self, columns) -> list[int]:
        """Lines whose code names one of the columns. ICI stands for ICI1, ICI2 and so on."""
        some = re.compile("|".join(rf"(?<![A-Za-z0-9_]){re.escape(c)}(?![A-Za-z_])" if c == "ICI" else rf"(?<![A-Za-z0-9_]){re.escape(c)}(?![A-Za-z0-9_])" for c in columns))
        return [n for n, line in sorted(self.code.items()) if some.search(line)]

    def names(self, known: dict[str, set[str]]) -> tuple[dict[str, set[str]], dict[str, set[str]]]:
        """Tables that the code names, and tables that only a comment names."""
        code, said = "\n".join(self.code.values()), "\n".join(self.said)
        inside = {k: s for k, s in known.items() if k in code}
        return inside, {k: s for k, s in known.items() if k in said and k not in inside}


def columns(field: str) -> tuple[str, ...]:
    """The columns that a fault is about. None at all means whole rows, or that we cannot tell: then it is always asked."""
    out = []
    for word in re.findall(r"\w+", field):
        if re.fullmatch(r"ICI\d+", word):
            out.append("ICI")
        elif word in WORDS:
            out += WORDS[word]
        elif word in FILLER or word.isdigit():
            continue
        elif re.search(r"[A-Z_]", word) or word in LOWER:
            out += [word, SAME[word]] if word in SAME else [word]
        else:
            return ()
    return tuple(dict.fromkeys(out))


def within(path: Path, places) -> Path | None:
    """The real path, links followed, if it lies in one of the places. Otherwise nothing, not even whether the file exists."""
    try:
        real = path.resolve()
    except (OSError, RuntimeError):         # links in a ring
        return None
    return real if any(real.is_relative_to(p) for p in places) else None


def modules(path: Path, root: Path, folders=(), outside: set[str] | None = None) -> dict[Path, Program]:
    """Programs that a program imports or names, and those that they import. The code decides which, so only inside the
    repository and the folders that the user allows. Names of programs that point elsewhere are put into outside."""
    places = [p.resolve() for p in (root, *folders)]
    found, todo = {}, [path]
    while todo:
        here = todo.pop()
        if here in found or not here.is_file():
            continue
        found[here] = Program(here.read_text(encoding="utf-8", errors="replace"))
        code = "\n".join(found[here].code.values())
        wanted = {m + ".py" for line in re.findall(r"(?m)^\s*(?:import|from)\s+([\w. ,]+)", code) for m in re.findall(r"\w+", line)}
        wanted |= set(re.findall(r"[\w./-]+\.py\b", code))
        bases = [here.parent, root / "experiments", root / "tools", root]
        for name in sorted(set(re.findall(r"""["']([\w./-]+)["']""", code))):       # sys.path.insert(0, … / "closing-word")
            if name.strip("./"):
                bases += [f for f in (here.parent / name, here.parent.parent / name, root / name, root / "experiments" / name) if is_kind(within(f, places), Path.is_dir)]
        for name in sorted(wanted):
            real = next((r for r in (within(b / name, places) for b in bases) if is_kind(r, Path.is_file)), None)
            if real:
                todo.append(real)
            elif outside is not None and "/" in name and not name.startswith("//") and within(here.parent / name, places) is None:
                outside.add(name)
    found.pop(path, None)
    return found


def is_kind(path: Path | None, test) -> bool:
    try:
        return path is not None and test(path)
    except OSError:                         # a string too long for a name
        return False


def shared(mine: list[str], parent: list[str]) -> list[tuple[int, int, int]]:
    """Runs of equal lines as (first line here, first line there, last line here). Blank lines, comments and indents do not count."""
    def plain(lines):
        kept = [(n, re.sub(r"\s+", " ", x.strip())) for n, x in enumerate(lines, 1)]
        return [(n, x) for n, x in kept if x and not x.startswith("#")]
    a, b = plain(mine), plain(parent)
    blocks = difflib.SequenceMatcher(None, [x for _, x in a], [x for _, x in b], autojunk=False).get_matching_blocks()
    return [(a[m.a][0], b[m.b][0], a[m.a + m.size - 1][0]) for m in blocks if m.size >= LEAST]


def version(name: str, root: Path) -> tuple[str, str | None]:
    """The text of the parent, and for COMMIT:FILE also the text that the file has now."""
    path = Path(name)
    if path.is_file():
        return path.read_text(encoding="utf-8", errors="replace"), None
    commit, colon, file = name.partition(":")
    if not colon or commit.startswith("-"):
        raise SystemExit(f"Error: there is no file {name}. For an older version write COMMIT:FILE.")
    done = subprocess.run(["git", "-C", str(root), "show", f"{commit}:{file}"], capture_output=True, text=True, encoding="utf-8", errors="replace", check=False)
    if done.returncode:
        raise SystemExit(f"Error: git does not have {name} ({done.stderr.strip()[:200]})")
    now = within(root / file, [root.resolve()])
    return done.stdout, now.read_text(encoding="utf-8", errors="replace") if is_kind(now, Path.is_file) else ""


def spans(numbers) -> str:
    out = []
    for n in sorted(numbers):
        if out and n == out[-1][1] + 1:
            out[-1][1] = n
        else:
            out.append([n, n])
    return ", ".join(str(a) if a == b else f"{a}-{b}" for a, b in out[:8]) + (" and more" if len(out) > 8 else "")


def sort_faults(rows, sources, mine: Program, others: dict[Path, Program], root: Path = ROOT):
    """Faults of these sources: read here, read by a module only, whole rows, and not named."""
    read, rest = [], []
    for r in rows:
        if not sources & set(r["sources"].split()):
            continue
        cols = columns(r["field"])
        lines = mine.reads(cols) if cols else []
        via = [p for p, m in others.items() if cols and m.reads(cols)]
        (read if lines or via or not cols else rest).append((r, lines, via, cols))
    return read, rest


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("program", type=Path)
    ap.add_argument("--parent", metavar="FILE|COMMIT:FILE")
    ap.add_argument("--source", action="append", default=[], help="an ID of SOURCES.md, if the code does not name the table")
    ap.add_argument("--folder", action="append", default=[], type=Path, help="a folder outside the repository whose modules may be read too")
    ap.add_argument("--against", type=Path, default=ROOT / "experiments", help="where to look for a parent")
    args = ap.parse_args(argv)
    if not args.program.is_file():
        ap.error(f"there is no program {args.program}")
    for f in args.folder:
        if not f.is_dir():
            ap.error(f"there is no folder {f}")
    path = args.program.resolve()
    mine = Program(path.read_text(encoding="utf-8", errors="replace"))
    print("\n".join(report(path, mine, args)))
    return 0


def report(path: Path, mine: Program, args) -> list[str]:
    known = tables((ROOT / "experiments/inputs.sha256").read_text(encoding="utf-8"))
    out, parents = [], []
    if args.parent:
        text, now = version(args.parent, ROOT)
        parents = [(args.parent, Program(text), now)]
        out.append(f"Parent: {args.parent}, named by you.")
    else:
        if args.against.is_dir():
            out += pws.not_here({"programs": pws.absent(args.against, lambda n: n.endswith(".py"))})
        for hit in pws.stdlib_clone_scan(path, args.against, LEAD, 3):          # opens no link that leads out of there
            parents.append((hit["file"], Program(Path(hit["file"]).read_text(encoding="utf-8", errors="replace")), None))
        out.append("Parent: unknown. No program shares enough lines. If you had one in mind, name it with --parent." if not parents else
                   "Parent: not named. These programs share lines with yours. That is a lead and no proof that you copied from them:")
    borrowed = set()
    for name, parent, now in parents:
        runs = shared(mine.lines, parent.lines)
        own = {n for a, _, z in runs for n in range(a, z + 1)}
        borrowed |= own
        kept = [mine.lines[n - 1].strip() for n in own if mine.lines[n - 1].strip()]
        frame = bool(kept) and all(FRAME.fullmatch(x) for x in kept)
        out.append(f"  {name}: " + ("no three equal lines in a row" if not runs else f"your lines {spans(own)} are its lines {spans({b for _, b, _ in runs})} and on" + (", only imports and reading of arguments" if frame else "")))
        if now is not None:
            gone = [n for n, x in enumerate(parent.lines, 1) if x.strip() and x.strip() not in {y.strip() for y in now.splitlines()}
                    and x.strip() in {mine.lines[m - 1].strip() for m in own}]
            out.append(f"    These lines have changed in the parent since: {spans(gone)}. Look why." if gone else "    The parent still has these lines.")
        copied = {a for a in map(tuple, ANSWER.findall(mine.text)) if a in set(map(tuple, ANSWER.findall(parent.text)))}
        if copied:
            out.append("    Answers taken over word for word, no evidence for your program: " + ", ".join(sorted(a for a, _ in copied)))
    outside: set[str] = set()
    others = modules(path, ROOT, args.folder, outside)
    if within(path, [p.resolve() for p in (ROOT, *args.folder)]) is None:
        out.append("Modules beside your program were NOT read, because it lies outside the repository. Allow its folder with --folder.")
    if outside:
        out.append("NOT read, outside the repository: " + ", ".join(sorted(outside)) + ". Allow a folder with --folder.")
    sources, notes = set(args.source), [f"{s}: named by you" for s in args.source]
    listed = {s for r in load() for s in r["sources"].split()}

    def add(found, where, lead=""):
        for key, some in sorted(found.items()):
            notes.append(f"{' or '.join(sorted(some))}: {where} names {key if len(key) < 64 else key[:8] + '…'}{lead}" + (". The name fits several sources, look which it is" if len(some) > 1 else ""))
            sources.update(some)
    code, said = mine.names(known)
    add(code, "your code")
    add(said, "only a comment", ". Look whether the program opens it")
    for p, m in others.items():
        add({k: s for k, s in m.names(known)[0].items() if k not in code}, f"the module {p.relative_to(ROOT) if ROOT in p.parents else p.name}")
    if args.parent:
        add({k: s for k, s in parents[0][1].names(known)[0].items() if k not in code and k not in said}, "only the parent", ". Look whether yours reads it too")
    if not sources:
        return out + ["Tables: unknown. The code names no file of experiments/inputs.sha256. Ask with --source ID, or see python3 -I tools/known_faults.py ID."]
    out += ["Tables:"] + [f"  {n}" for n in dict.fromkeys(notes)]
    for s in sorted(sources - listed):
        out.append(f"  {s}: no known fault on the list. Nobody may have looked.")
    answers = dict(ANSWER.findall(mine.text))
    read, rest = sort_faults(load(), sources, mine, others)
    for title, some in (("Known faults in columns that your code reads", [x for x in read if x[3]]),
                        ("Known faults in whole rows, or in something that is no column", [x for x in read if not x[3]]),
                        ("Your code does not name the columns of these. They can still matter, so look at them last and not never", rest)):
        if some:
            out.append(f"\n{title}:")
        for r, lines, via, _ in some:
            where = f", line {spans(lines)}" if lines else ""
            if set(lines) & borrowed:
                where += f" ({'borrowed' if set(lines) <= borrowed else 'borrowed: ' + spans(set(lines) & borrowed)})"
            if via and not lines:
                where = f", through {via[0].name}"
            out += [f"  {r['id']}{where}", f"    {r['fault']}", f"    Do: {r['do']}", f"    See: {r['evidence']}"]
            if r["id"] in answers:
                out.append(f"    Your answer:{answers[r['id']]}")
    out.append("\nFor each fault that touches your numbers, try a few invented rows that have it and look at the result. A comment is no evidence.")
    return out


if __name__ == "__main__":
    sys.exit(main())
