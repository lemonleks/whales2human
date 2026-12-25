"""Which published commands say something else when bands from few redrawn units are made fairer?

  python3 audit.py run INPUTS WORK [PART ...]    run every command that may take such a band, as published (0) and with wider.py (1)
  python3 audit.py table WORK[,WORK2] [OUT.csv]   sort the commands, the best run of each if there are several folders
  python3 audit.py show WORK PART                the lines in which a verdict word or a sign changes, or a number crosses 1

Start it in the root of a checkout of main that holds experiments/fault-audit (#2032 by @sergey-nechaev), whose reading and fenced running of
commands it uses. INPUTS holds the inputs under the names that the commands use, WORK is a new folder outside the checkout.
AUDIT_LIMIT is the time for one command in s, AUDIT_JOBS the number at a time. A command that misses a file which lies beside its program is
started once more in the folder of the program."""
import csv
import importlib.util
import json
import os
import queue
import re
import shutil
import subprocess
import sys
import threading
import time
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("fault_audit", Path.cwd() / "experiments/fault-audit/audit.py")
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
BAND = re.compile(r"(quantile|percentile)\(")
PLACE = re.compile(r"\[[^\[\]\n]*(?:\.0?25|\.975|\.0?5|\.95|// *(?:20|40|200))\b|\[-?[1-9]\d{1,3}\]|\* *len\(")
DRAW = re.compile(r"\b(choices?|randrange|randint|integers|multinomial)\(")
WORD = re.compile(r"(?i)\b(not shown|shown|not supported|supported|pass(?:es|ed)?|fail(?:s|ed)?|held|holds|retired?|inconclusive|undecided|unclear|open|true|false|yes|no|"
                  r"confirmed|refuted|transferred|repeated|advances?|rejected|not met|met|significant|mostly|nothing|excluded|ruled out|above|below|includes?|excludes?)\b")
NUMBER = re.compile(r"(?<![\w.])[-+−]?(?:\d+\.\d*|\.\d+|\d+)(?:[eE][-+]?\d+)?(?![\w])")
FEW = 40

where = threading.local()                                          # .folder, if a command is to start in the folder of its program


class Started:
    """subprocess for the merged runner, which starts every command in the root of the checkout."""

    def __getattr__(self, name):
        return getattr(subprocess, name)

    @staticmethod
    def Popen(command, cwd, **more):
        if folder := getattr(where, "folder", None):
            command = [str(cwd / c) if c.endswith(".py") and (cwd / c).exists() else c for c in command]
            cwd = cwd / folder
        return subprocess.Popen(command, cwd=cwd, **more)


base.subprocess = Started()


def once(s, mode, work, root, names, printed):
    """One command in the root, and if it misses a file that lies beside its program, there."""
    where.folder = None
    r, text = base.once(s, mode, work, root, names, printed)
    beside = Path(s["program"]).parent
    if r["code"] not in (0, "time") and any((work / "repo" / beside / Path(m).name).is_file() for m in re.findall(r"[\w./-]+\.(?:csv|tsv|json|txt|npz|gz)\b", r["err"])):
        where.folder = beside
        r, text = base.once(s, mode, work, root, names, printed)
        r["beside"] = True
        where.folder = None
    return r, text


def taking():
    """Programs that take a quantile, or an end by its place in a list and draw at random, themselves or through a program that they import or name."""
    text = {f: Path(f).read_text(errors="replace") for f in base.tracked("*.py")}
    near = {}
    for f in text:
        near.setdefault(Path(f).name, []).append(f)
    uses = {}
    for f, s in text.items():
        names = {n.split(".")[-1] + ".py" for m in re.finditer(r"^\s*(?:from\s+([\w.]+)\s+import|import\s+([\w., ]+))", s, re.M) for n in re.split(r"[, ]+", m[1] or m[2])}
        names |= {Path(n).name for n in re.findall(r"[\"']([\w./-]+\.py)[\"']", s)}
        uses[f] = {g for n in names for g in near.get(n, []) if len(near[n]) == 1 or Path(g).parent == Path(f).parent or Path(g).parent.name in s}
    found = {f for f, s in text.items() if BAND.search(s) or PLACE.search(s) and DRAW.search(s)}
    while more := {f for f in text if f not in found and uses[f] & found}:
        found |= more
    return found, set(text)


def blocks():
    """The blocks of the merged program, and after them those that rely on the `cd` of an earlier block of their page."""
    bands, programs = taking()
    out, number = base.blocks(bands, programs)
    for page in base.tracked("*.md"):
        folder = ""
        for start, text in base.fenced(Path(page).read_text(errors="replace")):
            env, all_steps = {}, []
            for line in re.sub(r"\|\s*\n", "| ", re.sub(r"\\\n\s*", " ", text)).splitlines():
                now, folder = base.steps(re.sub(r"^\s*\$ ", "", line).strip(), env, folder, page, bands, programs)
                all_steps += now
            new = [k for s in all_steps if s["program"] in bands and (k := (s["program"], *s["given"])) not in number]
            if new:
                number |= {k: f"{len(number) + n:04d}" for n, k in enumerate(dict.fromkeys(new))}
                for s in all_steps:
                    s["id"] = number[(s["program"], *s["given"])] if s["program"] in bands else None
                out.append((page, start, all_steps))
    return out, number


def few(r):
    """The sizes of the bands of one run that came from few units."""
    return sorted(int(m[1]) for k in r["opened"] if (m := re.match(r"\[band n=(\d+)", k)) and 0 < int(m[1]) <= FEW)


def run_block(work, root, names, all_steps):
    todo = []
    for s in reversed(all_steps):
        if s["id"] or any(base.tail(s) & base.tail(t) for t in todo if t["id"]) or any(t["stdin"] == "|" for t in todo[-1:]):
            todo.append(s)
    todo, passes = todo[::-1], {}
    for k in (0, 1):
        if k and not any(few(r) for r in passes["0"]):
            break
        shutil.rmtree(work / "OUT", ignore_errors=True)
        (work / "OUT").mkdir()
        done, printed = [], ""
        for n, s in enumerate(todo):
            if k and passes["0"][n]["code"] in ("time", "stdin"):
                done.append(passes["0"][n])
                continue
            try:
                r, printed = once(s, str(k), work, root, names, printed)
            except FileNotFoundError as e:
                r = dict(code="stdin", sec=0, out="", err=f"input missing: {Path(str(e.filename)).name}", files={}, opened={}, args="")
            done.append(r)
        passes[str(k)] = done
    return dict(steps=[dict(id=s["id"], program=s["program"], stdin=s["stdin"]) for s in todo], passes=passes)


def run(root, work, parts):
    root, work = Path(root).resolve(), Path(work).resolve()
    all_blocks, number = blocks()
    names = {}
    for f in sorted(root.rglob("*"), key=lambda p: (len(p.parts), p)):
        names.setdefault(f.name, f)
    (work / "runs").mkdir(parents=True, exist_ok=True)
    shutil.copy(HERE / "wider.py", work / "mended.py")             # the name under which the merged program starts its helper
    base.HERE = work
    if not (work / "repo").exists():
        (work / "repo").mkdir()
        tar = subprocess.run(["git", "archive", "HEAD"], capture_output=True, check=True).stdout
        subprocess.run(["tar", "-x", "-C", str(work / "repo")], input=tar, check=True)
    todo = queue.Queue()
    for n, (page, line, all_steps) in enumerate(all_blocks):
        f = work / "runs" / f"{n:04d}.json"
        if not f.exists() and any(s["id"] and (not parts or any(p in s["program"] for p in parts)) for s in all_steps):
            todo.put((f, page, line, all_steps))
    print(f"{len(number)} commands of {len({k[0] for k in number})} programs in {len(all_blocks)} blocks, {todo.qsize()} blocks to run", flush=True)

    def worker(i):
        w = work / f"w{i}"
        if not (w / "repo").exists():
            shutil.copytree(work / "repo", w / "repo")
            time.sleep(1)
        (w / "home").mkdir(exist_ok=True)
        while True:
            try:
                f, page, line, all_steps = todo.get_nowait()
            except queue.Empty:
                return
            try:
                f.write_text(json.dumps(dict(page=page, line=line, **run_block(w, root, names, all_steps))))
            except Exception as e:                                 # one odd block must not stop the others
                print("block", f.name, page, line, repr(e), flush=True)

    threads = [threading.Thread(target=worker, args=(i,)) for i in range(int(os.environ.get("AUDIT_JOBS", 4)))]
    for t in threads:
        t.start()
    for t in threads:
        t.join()


def crossings(a, b):
    """[(kind, line, line)] for the lines of two runs that differ: a verdict word, a sign, a number on the other side of 1, or only moved."""
    found, x, y = [], {"": a["out"], **a["files"]}, {"": b["out"], **b["files"]}
    value = lambda s: float(s.replace("−", "-"))
    for name in x:
        p, q = base.lines(x[name]), base.lines(y.get(name, ""))
        if len(p) != len(q):
            found.append(("length", f"[{name}] {len(p)} lines", f"{len(q)} lines"))
            continue
        for u, v in zip(p, q):
            if u == v:
                continue
            m, n = NUMBER.findall(u), NUMBER.findall(v)
            pairs = [(value(c), value(d)) for c, d in zip(m, n) if c != d] if len(m) == len(n) else []
            if [w.lower() for w in WORD.findall(u)] != [w.lower() for w in WORD.findall(v)]:
                found.append(("word", u, v))
            elif any((c > 0) != (d > 0) for c, d in pairs):
                found.append(("sign", u, v))
            elif any((c > 1) != (d > 1) for c, d in pairs):
                found.append(("one", u, v))
            else:
                found.append(("moved", u, v))
    return found


def results(work):
    """The best run of every command. WORK may be several folders, joined by commas."""
    rows, stopped = {}, ("error", "input missing", "too slow")
    for f in [f for w in str(work).split(",") for f in sorted((Path(w) / "runs").glob("*.json"))]:
        block = json.loads(f.read_text())
        for n, s in enumerate(block["steps"]):
            a = block["passes"]["0"][n]
            b = block["passes"].get("1", block["passes"]["0"])[n]
            key = s["program"], a["args"]
            if s["id"] is None or key in rows and rows[key]["result"] not in (*stopped, "no such band"):
                continue
            found = crossings(a, b) if a["code"] == b["code"] == 0 else []
            order = [k for k in ("word", "sign", "one", "length", "moved") if any(k == x[0] for x in found)]
            result = ("too slow" if "time" in (a["code"], b["code"]) else "input missing" if a["code"] == "stdin" or re.search(r"No such file|FileNotFound|input missing", a["err"]) and a["code"]
                      else "error" if a["code"] else "no such band" if not few(a) else "stops" if b["code"] else order[0] if order else "same")
            if key in rows and (result in stopped) and not (result == "too slow" and rows[key]["result"] in stopped):
                continue
            rows[key] = dict(page=block["page"], program=s["program"], arguments=a["args"], sec=a["sec"], units=" ".join(map(str, few(a))), result=result, found=found, error=a["err"][-200:])
    return list(rows.values())


def table(work, out=None):
    r = results(work)
    print(len(r), "commands", Counter(x["result"] for x in r).most_common())
    print(len({x["program"] for x in r if x["units"]}), "programs with a band from", FEW, "units or fewer")
    if out:
        with open(out, "w", newline="") as f:
            w = csv.DictWriter(f, ["page", "program", "arguments", "units", "result"], extrasaction="ignore", lineterminator="\n")
            w.writeheader()
            w.writerows(sorted((x for x in r if x["units"]), key=lambda x: (x["program"], x["arguments"])))


def show(work, part, most=14):
    for x in results(work):
        if part in x["program"] and x["found"]:
            print("==", x["program"], x["arguments"], "| n", x["units"], "|", x["page"])
            for kind, u, v in sorted(x["found"], key=lambda c: ("word", "sign", "one", "length", "moved").index(c[0]))[:most]:
                print(f"  {kind}\n    - {u[:260]}\n    + {v[:260]}")


if __name__ == "__main__":
    mode, *rest = sys.argv[1:]
    {"run": lambda: run(rest[0], rest[1], rest[2:]), "table": lambda: table(*rest), "show": lambda: show(*rest)}[mode]()
