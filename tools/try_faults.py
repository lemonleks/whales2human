#!/usr/bin/env python3
"""Which known faults of S19A change what your program says? Put this in front of the command that runs it.

    python3 tools/try_faults.py experiments/mine/score.py S19A.csv out.json
    python3 tools/try_faults.py experiments/mine/score.py S19A.csv {out}/result.json      each run gets an empty folder in place of {out}
    python3 tools/try_faults.py --only coda-two-dates,coda-second-tag experiments/mine/score.py S19A.csv out.json
    python3 tools/try_faults.py --list               what it can try, and what you have to read yourself

It runs your program twice on the published table and once on a table with one row, where it has to say something else. Then come one or two runs for
each fault with that fault put right, up to 24 runs in all, and it prints what changed. Neither your program nor the table is touched: when the program
opens the table it is handed a repaired copy. Run only what you would run anyway. A file that your program writes outside {out} is written again in each
run, the last time from the published table. The tool then compares it with the first run, without what differs from run to run, and ends with status 1
if it is not the same. It deletes nothing outside its own temporary folder.

What it cannot see and how it was tested: tools/try-faults.md. Python 3.11 or later on macOS or Linux, standard library only."""
import argparse
import atexit
import builtins
import collections
import csv
import datetime
import difflib
import hashlib
import importlib.util
import io
import itertools
import json
import os
import re
import shutil
import signal
import site
import subprocess
import sys
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve()
ROOT = HERE.parents[1]
SHA, SIZE = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856", 2258170      # the published table
KINDS = ("md5", "sha1", "sha256", "sha512")
RIGHT = ("s19a-click-twice", "s19a-joined-codas", "dialogue-lost-clicks", "coda-two-dates", "coda-second-tag", "s19a-hour-early")
CALLED = ("coda-two-wearers", "coda-after-tag-off", "coda-numbers-restart")                                  # these concern who called
DOUBT = ("s19a-133b-focal", "coda-loudness-label", "coda-ipi-of-others", "coda-shared-click", "s06-skipped-seconds")    # nobody knows the right value
OTHERWISE = {                                                      # a second way, for a program that deals with the fault itself and does it like this
    "s19a-joined-codas": "if the rows are left out",
    "coda-second-tag": "if of the two rows the one from the tag with fewer rows is left out",
    "coda-two-wearers": "if the rows stay and only their caller changes",
    "coda-after-tag-off": "if the rows stay and only their caller changes",
    "s19a-133b-focal": "if the tag is left out",
}
EITHER = tuple(f for f in OTHERWISE if f != "s19a-joined-codas")   # both ways are right, so the fault is settled if one of them changes nothing
LISTS = {                                                          # lists in this repository that name lines of the table
    "tools/coda-pairs.csv": ("line", "other_line", "click_twice"),
    "tools/shared-clicks.csv": ("line", "other_line"),
    "experiments/s19a-rows/rows.csv": ("line",),
}


KEPT = "[kept] "                                                   # in the log of a run, before a file of an earlier run that it reads
ENGINE = "[engine] "                                               # the same, before a module that opens files past Python
ENGINES = ("duckdb", "polars", "h5py", "tables.hdf5extension", "netCDF4", "pyarrow.csv", "pyarrow.dataset", "pyarrow.feather", "pyarrow.parquet")
STARTS = ("os.system", "os.exec", "os.posix_spawn", "pty.spawn")   # tools/rerun.py notes subprocess, these start another program as well
NO_DATA = ("/dev", "/etc", "/private/etc", "/lib", "/proc", "/sys", "/usr", "/System", "/Library", "~/Library/Fonts", "~/.matplotlib", "~/.cache/matplotlib",
           "~/.cache/fontconfig", "~/.config/matplotlib", "/var/db/timezone")      # what Python and Matplotlib read there is no data


def module(path):
    spec = importlib.util.spec_from_file_location(Path(path).stem, ROOT / path)
    loaded = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(loaded)
    return loaded


def faster(clock):
    """This clock at ten times its speed"""
    start = clock()
    return lambda: start + (clock() - start) * 10


def child(log, hashes, swap, program, *arguments):
    """Runs in the process of the program: whoever opens the table to read it gets the copy, and one of the LISTS also if another program prints it, as git show
    does. A file of an earlier run that the program reads before it writes it again is noted. The rest is what tools/rerun.py does for a repaired input"""
    import multiprocessing
    fork = multiprocessing.get_context("fork")                     # a worker that starts afresh would open the published table
    multiprocessing.set_start_method("fork")
    multiprocessing.set_start_method, multiprocessing.get_context = lambda *a, **k: None, lambda method=None: fork
    given, plain, low = json.loads(Path(swap).read_text(encoding="utf-8")), io.open, os.open
    copies, earlier = given["copies"], {*given["written"]}
    for name in ("time", "perf_counter", "monotonic", "process_time", "thread_time") if given["fast"] else ():
        for clock in (name, name + "_ns"):
            setattr(time, clock, faster(getattr(time, clock)))

    def copy(path):
        return copies.get(os.path.realpath(os.fsdecode(path)), path) if isinstance(path, (str, bytes, os.PathLike)) else path

    def opened(file, mode="r", *a, **k):
        return plain(file if set(mode) & set("wax+") else copy(file), mode, *a, **k)
    printed = {(ROOT / name).read_bytes(): Path(copies[path]).read_bytes() for name in LISTS if (path := os.path.realpath(ROOT / name)) in copies}
    printed |= {old.decode("utf-8"): new.decode("utf-8") for old, new in printed.items()}
    ended = subprocess.Popen.communicate

    def communicate(self, *a, **k):
        out, err = ended(self, *a, **k)
        return printed.get(out, out), err
    if copies:
        subprocess.Popen.communicate = communicate                 # subprocess.run and check_output read through it
        builtins.open = io.open = opened
        os.open = lambda path, *a, **k: low(copy(path), *a, **k)
    log_to = low(log, os.O_WRONLY | os.O_APPEND)
    atexit.register(lambda: [os.write(log_to, f"{ENGINE}{name.split('.')[0]}\n".encode()) for name in ENGINES if name in sys.modules])

    def hook(event, args):
        if event in STARTS:
            os.write(log_to, b"[another program]\n")
        elif event == "socket.connect" and isinstance(args[1], tuple):                         # a socket on this computer has a path instead
            os.write(log_to, b"[network]\n")
        elif event == "sqlite3.connect" and (base := os.fsdecode(args[0]).removeprefix("file:").split("?")[0]) not in ("", ":memory:"):
            os.write(log_to, os.fsencode(os.path.abspath(base)) + b"\n")
        path = args[1] if event == "os.rename" else args[0] if event == "open" else None
        if isinstance(path, (str, bytes, os.PathLike)):
            name = os.path.abspath(os.fsdecode(path))
            if event == "os.rename":
                os.write(log_to, os.fsencode(name) + b"\n")       # a file that gets its name at the end is a result as well
            elif name in earlier and not args[2] & (os.O_WRONLY | os.O_RDWR):
                os.write(log_to, KEPT.encode() + os.fsencode(name) + b"\n")
            if event == "os.rename" or args[2] & (os.O_WRONLY | os.O_RDWR):
                earlier.discard(name)
    sys.addaudithook(hook)
    module("tools/rerun.py").child(log, hashes, program, *arguments)


# ---- what puts a fault right: a function that changes the rows, or returns those that stay.
#      "#" is the line of a row in the published table, "from" is the line that it was cut from

def two_dates(rows):
    for r in rows:
        r["Date"] = r["Date"].replace("מרץ", "03").replace("מאי", "05")


def hour_early(rows):
    hour = module("experiments/hour-early/hour.py")
    for r in rows:
        if r["Tag"] in hour.LATE:
            r["TagOnTime"] = hour.later(r["TagOnTime"])


def numbers_restart(rows):
    """a number of its own for each other whale of each conversation"""
    for r in rows:
        if r["Whale"] != "1":
            r["Whale"] = f"{int(r['Bout'])}{int(r['Whale']):02d}"


def lost_clicks(rows):
    """line 52: a click inside the gap of 205 ms, after 93 ms. Line 129: one more click after 172 ms (T-2698)"""
    for r in rows:
        if r["#"] not in (52, 129):
            continue
        gaps = [float(r[f"ICI{k}"]) for k in range(1, int(r["nClicks"]))]
        if r["#"] == 52:
            wide = max(range(len(gaps)), key=gaps.__getitem__)
            gaps[wide:wide + 1] = [.093, gaps[wide] - .093]
        else:
            gaps.append(.172)
            r["Duration"] = str(float(r["Duration"]) + .172)
        r["nClicks"] = str(len(gaps) + 1)
        r.update({f"ICI{k}": repr(g) for k, g in enumerate(gaps, 1)})


def mended(original, joined):
    """the rows with a click entered twice, or those that hold more than one coda, as experiments/s19a-rows/mend.py repairs them"""
    mend = module("experiments/s19a-rows/mend.py")
    with open(ROOT / "experiments/s19a-rows/rows.csv", encoding="utf-8", newline="") as f:
        cuts = {int(r["line"]): [int(n) for n in r["clicks"].split()] for r in csv.DictReader(f) if " " in r["clicks"]}
    touched = ["nClicks", "Duration", "guy_coda_type", "TsTo", "codaNUM2018", *(f"{name}{k}" for name in ("ICI", "IPI") for k in range(1, 41))]
    new = {line: [{k: str(part[k]) for k in touched} for part in parts]
           for line, parts in mend.mend(original, cuts, "both" if joined else "clicks").items() if not joined or line in cuts}
    return lambda rows: [{**r, **part, "#": r["#"] if k == 0 else None} for r in rows for k, part in enumerate(new.get(r["#"], [{}]))]


def without(lines):
    return lambda rows: [r for r in rows if r["from"] not in lines]


# ---- what only asks whether a program uses a field that is in doubt

def fewer(rows, links):
    """of two rows of one coda the one from the tag with fewer rows"""
    size, tag = collections.Counter(r["Tag"] for r in rows), {r["#"]: r["Tag"] for r in rows}
    return {min(two, key=lambda n: (size[tag[n]], -n)) for two in links}


def next_one(rows, group, names):
    """each row takes these fields from the next row of its group"""
    groups = collections.defaultdict(list)
    for r in rows:
        if (g := group(r)) is not None:
            groups[g].append(r)
    for g in groups.values():
        old = [{n: r[n] for n in names} for r in g]
        for r, new in zip(g, old[1:] + old[:1]):
            r.update(new)


def wearer(rows):
    """In each conversation whale 1 becomes 2, whale 2 becomes 3 and so on, and the last one becomes the wearer. The voices stay apart as they were"""
    own, most = {r["Tag"]: r["IDN"] for r in rows if r["Whale"] == "1"}, collections.defaultdict(lambda: 2)
    talk = lambda r: (r["Tag"], r["Bout"])
    for r in rows:
        most[talk(r)] = max(most[talk(r)], int(r["Whale"]))
    for r in rows:
        if r["Focal"]:
            last_one = int(r["Whale"]) == most[talk(r)]
            r.update(dict(Focal="1.0", Whale="1", IDN=own.get(r["Tag"], "0")) if last_one else dict(Focal="0.0", Whale=str(int(r["Whale"]) + 1), IDN="0"))


def a_wearer(rows):
    """the tag whose field is empty: whale 2 becomes the wearer. The voices stay apart as they were"""
    name = next((r["IDN"] for r in rows if r["Whale"] == "1"), "0")
    for r in rows:
        if not r["Focal"]:
            r.update(dict(Focal="1.0", Whale="1", IDN=name) if r["Whale"] == "2" else dict(Focal="0.0"))


def pulses(rows):
    """the pulse intervals of other whales move by one row and are a tenth longer"""
    names = [f"IPI{k}" for k in range(1, 41)]
    next_one(rows, lambda r: None if r["Whale"] == "1" else (r["Tag"], r["nClicks"]), names)
    for r in rows:
        r.update({n: repr(float(r[n]) * 1.1) for n in names if r["Whale"] != "1" and r[n] not in ("", "0", "0.0")})


def another_caller(lines):
    """these codas get another caller: whale 2 in place of the wearer, and the wearer in place of any other whale"""
    def change(rows):
        own = {r["Tag"]: r["IDN"] for r in rows if r["Whale"] == "1"}
        for r in rows:
            if r["from"] in lines:
                r.update(dict(Whale="2", Focal="0.0", IDN="0") if r["Whale"] == "1" else dict(Whale="1", Focal="1.0", IDN=own.get(r["Tag"], "0")))
    return change


def skipped_seconds(rows):
    for r in rows:
        if r["Tag"] == "sw091a" and float(r["TsTo"]) > 6432:
            r["TsTo"] = f"{float(r['TsTo']) + 11.23:.7f}"


def shared_clicks(rows):
    """the mark that two codas share comes 4 ms earlier in the first of them and 4 ms later in the second"""
    with open(ROOT / "tools/shared-clicks.csv", encoding="utf-8", newline="") as f:
        shared = [(int(r[line]), int(r[click]), by) for r in csv.DictReader(f) if r["table"] == "S19A"
                  for line, click, by in (("line", "click", -.004), ("other_line", "other_click", .004))]
    at = {r["#"]: r for r in rows}
    for line, click, by in shared:
        r, last = at[line], int(at[line]["nClicks"])
        for k, change in ((click - 1, by), (click, -by)):
            if 1 <= k < last:
                r[f"ICI{k}"] = repr(float(r[f"ICI{k}"]) + change)
        if click == 1:
            r["TsTo"] = f"{float(r['TsTo']) + by:.7f}"
        if click in (1, last):
            r["Duration"] = repr(float(r["Duration"]) + (by if click == last else -by))


def changes(rows):
    """{fault: what it does to the rows, and the second way where there is one}"""
    pairs, at = module("tools/coda_pairs.py"), {r["#"]: r for r in rows}
    links = [(r["line"], r["other_line"]) for r in pairs.listed("S19A")]
    both = {n for two in links if all(at[n]["Whale"] == "1" for n in two) for n in two}
    late = {r["#"] for r in rows if r["Tag"] == "sw106a" and float(r["TsTo"]) > 30625}
    joined = mended(rows, True)
    return {
        "s19a-click-twice": [mended(rows, False)],
        "s19a-joined-codas": [joined, without({r["from"] for r in joined(rows) if not r["#"]})],
        "dialogue-lost-clicks": [lost_clicks],
        "coda-two-dates": [two_dates],
        "coda-second-tag": [without(pairs.second("S19A")), without(fewer(rows, links))],
        "s19a-hour-early": [hour_early],
        "coda-two-wearers": [without(both), another_caller(both)],
        "coda-after-tag-off": [without(late), another_caller(late)],
        "coda-numbers-restart": [numbers_restart],
        "s19a-133b-focal": [a_wearer, lambda rows: [r for r in rows if r["Focal"]]],
        "coda-loudness-label": [wearer],
        "coda-ipi-of-others": [pulses],
        "coda-shared-click": [shared_clicks],
        "s06-skipped-seconds": [skipped_seconds],
    }


def blob(data):
    """The name that git gives to a file with this content"""
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


class Table:
    def __init__(self, paths, opened=()):
        """paths: the published table. opened: what else the program opens, as one of the LISTS may be there under another name"""
        self.paths, self.data = paths, Path(paths[0]).read_bytes()
        lists = {(ROOT / name).read_bytes(): name for name in LISTS}
        self.lists = {os.path.realpath(ROOT / name): name for name in LISTS} | {
            os.path.realpath(n): lists[data] for n in opened if os.path.isfile(n) and os.path.getsize(n) in {*map(len, lists)} and (data := Path(n).read_bytes()) in lists}
        self.text = self.data.decode("utf-8").splitlines()
        reader = csv.DictReader(io.StringIO(self.data.decode("utf-8"), newline=""))
        self.rows = [{**r, "#": n, "from": n} for n, r in enumerate(reader, 2)]
        self.fields, self.links = reader.fieldnames, module("experiments/s19a-rows/links.py")

    def write(self, changes, folder):
        """A copy of the table with these changes and with its links from coda to coda worked out again. Lists of lines follow the rows.
        Returns {opened path: copy} and {hash of a copy: published hash}"""
        rows = [dict(r) for r in self.rows]
        for change in changes:
            rows = change(rows) or rows
        order = {tag: n for n, tag in enumerate(dict.fromkeys(r["Tag"] for r in self.rows))}
        rows.sort(key=lambda r: (order[r["Tag"]], float(r["TsTo"])))
        old, text = {r["#"]: r for r in self.rows}, self.text[:1]
        for r, new in zip(rows, self.links.links(rows)):
            r.update({k: str(v) for k, v in new.items() if not self.links.same(r[k], v)})
            line = io.StringIO()
            csv.DictWriter(line, self.fields, lineterminator="", extrasaction="ignore").writerow(r)
            text.append(self.text[r["#"] - 1] if r == old.get(r["#"]) else line.getvalue())
        copy, data = Path(folder) / Path(self.paths[0]).name, ("\n".join(text) + "\n").encode("utf-8")
        if changes and data == self.data:
            raise ValueError("this repair leaves the table as it is, so tools/try_faults.py has a fault of its own")
        copy.write_bytes(data)
        swap = dict.fromkeys(self.paths, str(copy))
        place = {r["#"]: n for n, r in enumerate(rows, 2) if r["#"]}
        if place != {n: n for n in old}:
            new = {name: self.follow(name, columns, place, folder) for name, columns in LISTS.items()}
            swap |= {path: new[name] for path, name in self.lists.items()}
        texts = [(Path(old).read_bytes(), Path(new).read_bytes()) for old, new in swap.items()]
        return swap, {hashlib.new(k, now).hexdigest(): hashlib.new(k, was).hexdigest() for was, now in texts for k in KINDS} | {blob(now): blob(was) for was, now in texts}

    def follow(self, name, columns, place, folder):
        """A copy of a list with the new line numbers, without the rows that are gone"""
        with open(ROOT / name, encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            listed = []
            for r in reader:
                named = {c: int(r[c]) for c in columns if r[c]} if r.get("table", "S19A") == "S19A" else {}
                if all(n in place for n in named.values()):
                    listed.append(r | {c: place[n] for c, n in named.items()})
        to = Path(folder) / Path(name).name
        with open(to, "w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, reader.fieldnames, lineterminator="\n")
            w.writeheader()
            w.writerows(listed)
        return str(to)


# ---- the runs

class Runs:
    """Runs the program again and again. {out} in its arguments is a folder of this tool that is empty at the start of every run. Nothing else is removed"""
    def __init__(self, command, folder, limit):
        self.folder, self.limit, self.n, self.written, self.varies = Path(folder), limit, 0, set(), []
        self.out = self.folder / "out"
        self.command = [command[0], *(x.replace("{out}", str(self.out)) for x in command[1:])]

    def __call__(self, swap=None, hashes=None, fast=False, limit=None):
        """How the run ended, what the program printed, the files that it opened and the text of those that it wrote, with what it says on stderr among them.
        With a fast clock a running time that the program prints is another one, also if the run takes as long as the one before"""
        if self.out.exists():
            shutil.rmtree(self.out)
        self.out.mkdir()
        for name, text in (("log", ""), ("hashes.json", json.dumps(hashes or {})), ("swap.json", json.dumps(dict(copies=swap or {}, fast=fast, written=sorted(self.written))))):
            (self.folder / name).write_text(text, encoding="utf-8")
        stamp, start, isolated = (self.folder / "swap.json").stat().st_mtime_ns, time.monotonic(), ["-I"] if sys.flags.isolated else []
        call = [sys.executable, *isolated, "-B", str(HERE), "--child", *(str(self.folder / n) for n in ("log", "hashes.json", "swap.json")), *self.command]
        with subprocess.Popen(call, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE, encoding="utf-8", errors="replace",
                              env={"PYTHONHASHSEED": "0"} | os.environ, start_new_session=True) as p:     # a set then has the same order in every run
            try:
                out, err = p.communicate(timeout=limit or self.limit)
            except BaseException as stopped:                       # the program may have started others
                os.killpg(p.pid, signal.SIGKILL)
                p.communicate()
                if not isinstance(stopped, subprocess.TimeoutExpired):
                    raise
                out, err = "", f"no end after {limit or self.limit:g} s"
        self.n += 1
        opened, files = {*(self.folder / "log").read_text(encoding="utf-8", errors="surrogateescape").splitlines()}, {"stderr": err}
        for path in (Path(n) for n in sorted(opened) if n.startswith(os.sep) and not n.startswith("/dev/")):
            own = self.folder in path.parents
            if (not own or self.out in path.parents) and path.suffix != ".pyc" and path.is_file() and path.stat().st_mtime_ns > stamp:
                files[str(path)] = content(path.read_bytes())
                self.written |= set() if own else {str(path)}
        return dict(code=p.returncode, out=out, err=err, opened=opened, files=files, seconds=time.monotonic() - start)

    def put_back(self, rerun, plain, again):
        """One more run on the published table, so that the files outside {out} hold those numbers again. Returns what is wrong afterwards: whether that run
        stopped, and each file that is not as the first run left it. A file that this run did not write has to be the very same. In one that it wrote, what
        differs between the first two runs is left out, and self.varies names these files. A temporary file with another name in every run is passed over"""
        r = self()
        wrong = [f"the last run on the published table stopped: {last(r)}"] if r["code"] != 0 else []
        for path in sorted(self.written):
            first, now = plain["files"].get(path), content(Path(path).read_bytes()) if os.path.isfile(path) else None
            if first is None:
                if now is not None and rerun.TEMP.sub("tmp", path) not in {rerun.TEMP.sub("tmp", n) for n in plain["files"]}:
                    wrong.append(f"{path}: the first run did not write it")
            elif now is None:
                wrong.append(f"{path}: gone")
            elif now != first and path not in r["files"]:
                wrong.append(f"{path}: not as after the first run, and the last run did not write it")
            elif not back(rerun, first, again["files"].get(path, first), now):
                wrong.append(f"{path}: not as after the first run")
            elif now != first:
                self.varies.append(path)
        return wrong


def shown(path):
    """The path inside the repository. Of a file elsewhere only its name and its folder, as a report is often passed on"""
    path = Path(path)
    return str(path.relative_to(ROOT)) if ROOT in path.parents else "/".join(("…", *path.parts[-2:]))


def published():
    """{hash: {source: SOURCE/FILE}} from all lists of hashes in this repository. Only the files of the sources have such names there, so what somebody made
    from them is not among these. That holds for S19A as well: whatever has its name and is not the table was made from it"""
    sources = {*re.findall(r"(?m)^## (S[\w-]*)", (ROOT / "SOURCES.md").read_text(encoding="utf-8"))} - {"S19A"}
    pins = collections.defaultdict(dict)
    for path in sorted(p for part in ("experiments", "tools") for p in (ROOT / part).rglob("*.sha256")):
        for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
            digest, name, *_ = [*line.split("  "), ""]
            if name.split("/")[0] in sources and "/" in name:
                pins[digest].setdefault(name.split("/")[0], name)
    return pins


def beside(r, handed, rows, folder):
    """What the program read in this run besides what the tool hands to it. First {SOURCE/FILE: its columns, or None if it is no csv} for the other published
    tables that have faults on the list. Then the files that are no published table and no program: the table may be in them"""
    pins, sources = published(), {s for r in rows for s in r["sources"].split()}
    no_data = [Path(os.path.realpath(os.path.expanduser(p))) for p in (*NO_DATA, sys.prefix, sys.base_prefix, site.getusersitepackages(), folder)]
    skip, found, others = {*handed, *map(os.path.realpath, r["files"])}, {}, []
    for path in sorted({Path(os.path.realpath(n)) for n in r["opened"] if n.startswith(os.sep) and os.path.isfile(n)}):
        if (str(path) in skip or path.suffix in (".py", ".so", ".sha256") or "__pycache__" in path.parts or any(p in path.parents for p in no_data)
                or not path.stat().st_size):
            continue
        with open(path, "rb") as f:
            names = pins.get(hashlib.file_digest(f, "sha256").hexdigest())
            f.seek(0)
            if not names:
                others.append(shown(path))
            for name in (n for s, n in (names or {}).items() if s in sources):
                f.seek(0)
                found[name] = {*next(csv.reader([f.readline().decode("utf-8-sig").strip()]))} if name.endswith(".csv") else None
    return dict(sorted(found.items())), others


def shares(row, name, columns, ours):
    """Can this other table have the fault of the row? Not if it has none of the columns that the row names, nor if it is the record of another tag"""
    named, ours, columns = ({*map(str.lower, names)} for names in (row["field"].split(), ours, columns or ()))
    tag = re.search(r"(sw|pm)\d\d_\d{3}[a-z]", name)
    return (name.split("/")[0] in row["sources"].split() and not (columns and named & ours and not named & columns)
            and not (tag and row["recordings"] != "all" and tag[0] not in row["recordings"].split()))


def short(names):
    """S01/DominicaCodas.csv, S06 (20 files)"""
    sources = collections.defaultdict(list)
    for name in names:
        sources[name.split("/")[0]].append(name)
    return ", ".join(f"{s} ({len(n)} files)" if len(n) > 2 else ", ".join(n) for s, n in sources.items())


def content(data):
    """The text of a file, or for a picture or a very long file a word that changes with it"""
    try:
        if len(data) < 5e6:
            return data.decode("utf-8")
    except UnicodeDecodeError:
        pass
    return "file " + hashlib.sha256(data).hexdigest().translate(str.maketrans("0123456789", "ghijklmnop"))


def flat(text):
    """A JSON text as one line for each value with the way to it in front, any other text as it is"""
    try:
        found = json.loads(text) if text.lstrip()[:1] in ("{", "[") else None
    except ValueError:
        found = None
    if not isinstance(found, (dict, list)):
        return text
    lines, open_still = [], [("", found)]
    while open_still:
        way, x = open_still.pop()
        if isinstance(x, dict) and x:
            open_still += [(f"{way}.{k}" if way else str(k), v) for k, v in reversed(x.items())]
        elif isinstance(x, list) and any(isinstance(v, (dict, list)) for v in x):
            open_still += [(f"{way}[{n}]", v) for n, v in reversed([*enumerate(x)])]
        else:
            lines.append(f"{way}: {json.dumps(x, ensure_ascii=False)}")
    return "\n".join(lines)


def last(r):
    return (r["err"].strip().splitlines() or ["it says nothing"])[-1][:200]


def differ(rerun, plain, new, again):
    """Pairs of lines that differ, without the lines that differ between the two runs on the published table as well"""
    pairs, (a, b, c), times = [], (rerun.texts(r) for r in (plain, new, again)), again.get("times", {})
    for name in sorted({*a, *b}):
        x, y, z = (rerun.lines(flat(t.get(name, ""))) for t in (a, b, c))
        if name in times:
            x, y, z = (untimed(rerun, side, times[name]) for side in (x, y, z))
        if len(x) == len(y) == len(z):
            pairs += [(p, q) for p, q, r in zip(x, y, z) if p != q and p == r]
            continue
        noise = {*x} ^ {*z}
        for kind, i, j, k, m in difflib.SequenceMatcher(None, x, y, autojunk=False).get_opcodes():
            if kind != "equal":
                pairs += aligned(rerun, *([line for line in side if line not in noise] for side in (x[i:j], y[k:m])))
    return pairs


def shape(rerun, line):
    """What a line says without its numbers and without the word of a verdict"""
    return " ".join(rerun.NUMBER.sub("#", rerun.WORD.sub("?", re.sub(r"(?i)\bnot\s", "", line.replace("_", " ")))).split())


def aligned(rerun, p, q):
    """Two pieces of text as pairs of lines: first those that say the same but for a number or a verdict, the others in their order"""
    pairs, shapes = [], ([shape(rerun, line) for line in side] for side in (p, q))
    for _, i, j, k, m in difflib.SequenceMatcher(None, *shapes, autojunk=False).get_opcodes():
        pairs += [(p[i + n] if i + n < j else "", q[k + n] if k + n < m else "") for n in range(max(j - i, m - k))]
    return pairs


PIECE = re.compile(r"\d{4}-\d\d-\d\d[T ]\d\d:\d\d(?::\d\d(?:[.,]\d+)?)?|\d+:\d\d(?::\d\d(?:[.,]\d+)?)?|"           # a time of day, with its date or without,
                   r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?(?![^\W_]*\d)|[^\W_]+|\S")                                    # a number, a word such as days or sw061b, or a sign


def back(rerun, first, again, now):
    """Whether a file says again what both runs on the published table wrote: as many lines, each line that is the same in the two and, in a line that is not,
    as with a running time, each number and each word that is"""
    first, again, now = ([line for line in rerun.lines(flat(text)) if line.strip()] for text in (first, again, now))
    if now == first:
        return True
    both = collections.Counter(first) & collections.Counter(again)      # they can stand in another order in every run
    if not len(first) == len(again) == len(now) or both - collections.Counter(now):
        return False
    for p, q, r in (map(PIECE.findall, lines) for lines in zip(first, again, now) if lines[0] != lines[2]):
        if len(p) == len(q):
            if len(r) != len(p) or any(u == v != w for u, v, w in zip(p, q, r)):
                return False
        else:                                                      # such as 50 s and 8 min 20 s: what the two have in common, in this order
            rest = iter(r)
            if not all(p[i + n] in rest for i, _, size in difflib.SequenceMatcher(None, p, q, autojunk=False).get_matching_blocks() for n in range(size)):
                return False
    return True


def timed(rerun, p, q, most):
    """The places of the running times among the numbers of a line, if the two runs on the published table differ there by nothing else. In the second, with
    the fast clock, a running time is some ten times as long. most: the seconds that the two runs took by the clock that the program saw. No running time in
    them is longer, but for the rounding of its last digit"""
    numbers = [*zip(*(rerun.NUMBER.findall(line) for line in (p, q)))]
    units = re.findall(r"(?i)(?<![a-z])(s|secs?|seconds?|ms|mins?|minutes?|h|hours?|took|elapsed|runtime|time)(?![a-z])", p.replace("_", " "))

    def fits(two):
        u, v = map(float, two)
        return (0 == u < v or 0 < 2 * u <= v <= 40 * u) and all(float(n) <= s * (1000 if "ms" in units else 1) + 10 ** -len(n.partition(".")[2]) for n, s in zip(two, most))
    places = {n for n, two in enumerate(numbers) if float(two[0]) != float(two[1])}
    return places if units and shape(rerun, p) == shape(rerun, q) and all(fits(numbers[n]) for n in places) else set()


def by_wording(rerun, lines):
    """The numbers of the lines, those together that say the same but for a number or a verdict"""
    found = collections.defaultdict(list)
    for n, line in enumerate(lines):
        found[shape(rerun, line)].append(n)
    return found


def untimed(rerun, lines, times):
    """The lines of a file without its running times. times: by what a line says, the places of the running times in the first line that says so, in the second
    and so on. If there are more of these lines here, or fewer, nobody knows which is which. Then they lose only what is a running time in every one"""
    lines, found = [*lines], by_wording(rerun, lines)
    for says, places in times.items():
        here = found[says]
        if len(places) != len(here):
            places = [set.intersection(*places)] * len(here)
        for n, now in zip(here, places):
            place = itertools.count()
            lines[n] = rerun.NUMBER.sub(lambda m: "…" if next(place) in now else m[0], lines[n])
    return lines


def words(rerun, line):
    """The words of a verdict in a line, with every "not", or "not held" would be the same as "held" here"""
    line = line.replace("_", " ")
    return [w.lower() for w in rerun.WORD.findall(line)] + ["not"] * len(re.findall(r"(?i)\bnot\b", line))


def chances(rerun, line):
    """The p values in a line, also with longer names such as test.p_value: 0.03 or p_shift=0.2"""
    return rerun.P.findall(line) or re.findall(r"(?i)(?<![a-z0-9])p(?:[_-]?val(?:ue)?)?(?:_[a-z0-9_]+)?\s?[=:<≤]\s?(0?\.\d+|[01](?:\.0+)?(?![\d.])|[\d.]+e-\d+)", line)


def weigh(rerun, pairs):
    """What kinds of change there are, the largest change of a number that keeps its sign, as a share of the larger of the two, and the pairs of lines
    with the most telling first. Numbers are compared only between lines that say the same without them. The last value tells whether these are all, and
    every number that changes is a whole one"""
    every, order, whole = set(), [], True
    for p, q in pairs:
        kinds, size, numbers = set(), 0, [[float(n) for n in rerun.NUMBER.findall(line)] for line in (p, q)]
        if words(rerun, p) != words(rerun, q):
            kinds.add("word")
        if any((float(u) <= t) != (float(v) <= t) for u, v in zip(chances(rerun, p), chances(rerun, q)) for t in (.05, .025, .01)):
            kinds.add("p")
        if shape(rerun, p) == shape(rerun, q):
            size = max((abs(u - v) / max(abs(u), abs(v)) for u, v in zip(*numbers) if u != v and u * v >= 0), default=0)
            if any(u * v < 0 and max(abs(u), abs(v)) > 1e-4 for u, v in zip(*numbers)):
                kinds.add("sign")
            whole &= all(n.lstrip("+-").isdigit() for two in zip(*(rerun.NUMBER.findall(line) for line in (p, q))) if two[0] != two[1] for n in two)
        else:
            whole = False
        every |= kinds
        order.append((*(k in kinds for k in WHAT), size, (p, q)))
    order.sort(key=lambda o: o[:-1], reverse=True)
    return [k for k in WHAT if k in every], max(o[-2] for o in order), [o[-1] for o in order], whole


WHAT = dict(word="a word such as held or true", p="a p across .05, .025 or .01", sign="a sign")


def judge(rerun, plain, r, again):
    if r["code"] != 0:
        return dict(result="stops", note=last(r))
    pairs = [*dict.fromkeys(differ(rerun, plain, r, again))]       # a line that is printed and also written to a file counts once
    if not pairs:
        return dict(result="same")
    kinds, size, order, whole = weigh(rerun, pairs)
    return dict(result="changes", kinds=kinds, size=size, whole=whole, lines=len(pairs), most=[[p.strip(), q.strip()] for p, q in order[:3]])


def compared(rerun, plain, again):
    """What two runs on the published table show about the comparison: notes for the report, and the reasons why a fault that changes nothing is not settled"""
    both, notes, doubts = {*rerun.texts(plain)} & {*rerun.texts(again)}, [], []               # the files that both wrote. "" is what they printed
    first, second = ({**r, "files": {n: x for n, x in r["files"].items() if rerun.TEMP.sub("tmp", n) in both}} for r in (plain, again))
    times, left, most, theirs = {}, [], (plain["seconds"], 10 * again["seconds"]), rerun.texts(second)
    for name, text in rerun.texts(first).items():
        x, z = (rerun.lines(flat(t)) for t in (text, theirs[name]))
        if x != z:
            others = by_wording(rerun, z)
            for says, here in by_wording(rerun, x).items():
                if any(places := [timed(rerun, x[n], z[k], most) for n, k in zip(here, others[says])]):
                    times.setdefault(name, {})[says] = places
                    left += [x[n].strip() for n, now in zip(here, places) if now]
    again["times"] = times
    chance = differ(rerun, first, second, first | dict(times=times))
    if sum(line.strip() != "" for x in rerun.texts(first).values() for line in rerun.lines(flat(x))) <= sum(p.strip() != "" for p, _ in chance):
        sys.exit("The program prints nothing, and writes nothing to a file that Python opens, that is the same in two runs. So there is nothing to compare. Nothing was tried.")
    if left:
        some = [*{shape(rerun, line): cut(line, line)[0] for line in reversed(left)}.values()][::-1]
        notes.append(f"Running times are left out, here in {len(left)} line{'s' * (len(left) > 1)}: {'; '.join(some[:3])}{'; and others' * (len(some) > 3)}")
    if chance:
        doubts.append("{} of its lines differ between two runs on the published table, and not as a running time does. They are left out:\n      {}\n   -> {}\n"
                      "      Do: give the program a fixed seed, or leave the time of day out, and try again".format(len(chance), *cut(*chance[0])))
    if kept := sorted({n.removeprefix(KEPT) for n in again["opened"] if n.startswith(KEPT)} | plain["files"].keys() - first["files"].keys()):
        doubts.append(f"its second run did not write this again, or read it before that, so a repair may not reach it:\n      {', '.join(map(shown, kept[:3]))}\n"
                      "      Do: let it write to {out}, where each run finds an empty folder, under the same name in every run")
    if "[another program]" in plain["opened"]:
        doubts.append("it starts another program, and what that one reads stays as published, but for a list of lines that it prints whole, as git show does."
                      "\n      Do: try the other program by itself")
    if engines := sorted(n.removeprefix(ENGINE) for n in plain["opened"] if n.startswith(ENGINE)):
        doubts.append(f"it loads {' and '.join(engines)}, which can open files past this tool.\n      Do: read them with csv, NumPy or pandas and try again, or answer "
                      "for these faults yourself")
    if "[network]" in plain["opened"]:
        doubts.append("it reads from the network, and what comes from there stays as published.\n      Do: keep that in a file and try again")
    return notes, doubts


# ---- the report

NOT_BACK = "NOT RESTORED. What your program wrote can hold numbers of a repaired table. Run it once more by itself and look at these:\n  "


def said(r):
    if r["result"] == "same":
        return "nothing changes"
    if r["result"] == "stops":
        return f"cannot tell, the program stops: {r['note']}"
    kind = "only whole numbers" if r["whole"] and not r["kinds"] else "numbers"
    numbers = [f"{kind} by up to {r['size']:.1%}" if r["size"] >= .0005 else f"{kind} in the last digits"] if r["size"] else []
    return f"changes {', '.join([WHAT[k] for k in r['kinds']] + numbers) or 'the text'}, in {r['lines']} line{'s' * (r['lines'] > 1)}"


def cut(p, q, most=150):
    """The two lines from shortly before the place where they part"""
    apart = next((n for n, (a, b) in enumerate(zip(p, q)) if a != b), 0)
    start = max(0, apart - 50) if max(len(p), len(q)) > most else 0
    return [("… " if start else "") + line[start:start + most] + (" …" if len(line) > start + most else "") for line in (p, q)]


def strength(r):
    """For the order of the report: the most telling change first, what stopped the program last"""
    return r["result"] == "changes", *(k in r.get("kinds", ()) for k in WHAT), not r.get("whole"), r.get("size", 0)


def report(program, run, seconds, whole, found, elsewhere, doubts, known, notes):
    order = sorted(found, key=lambda f: strength(found[f]), reverse=True)
    print(f"{program}: {run} runs of about {seconds:.1f} s")
    for note in notes:
        print(f"NOTE: {note}")
    if whole:
        print(f"\nAll repairs together{', without those that stop the program' if whole['without'] else ''}: {said(whole)}")
        if whole["result"] == "changes":
            for pair in whole["most"]:
                print("    {}\n -> {}".format(*cut(*pair)))
    for title, doubt in (("One at a time", False), ("In doubt, changed only to see whether your program uses it", True)):
        if group := [f for f in order if (f in DOUBT) == doubt and found[f]["result"] != "same"]:
            print(f"\n{title}")
        for f in group:
            print(f"  {f}: {said(found[f])}")
            if not doubt and found[f]["result"] == "changes":
                print("      {}\n   -> {}".format(*cut(*found[f]["most"][0])))
            if "otherwise" in found[f]:
                print(f"      {OTHERWISE[f][0].upper()}{OTHERWISE[f][1:]}: {said(found[f]['otherwise'])}")
            print(f"      Do: {known[f]['do']}")
    quiet = {f: found[f]["why"] for f in order if found[f]["result"] == "same"}
    if still := [f for f in quiet if f in elsewhere]:
        print("\nNothing changes, but another table that your program opens has the same fault, and that table stayed as published")
        for f in still:
            print(f"  {f}: {short(elsewhere[f])}\n      Do: {known[f]['do']}")
    rest = [f for f in quiet if f not in elsewhere]
    if rest and doubts:
        print("\n  ".join(["\nNothing changes that the tool can compare, and that does not settle these:", ", ".join(rest), *(f"Because {x}" for x in doubts)]))
    elif rest:
        print("\nSettled. tools/answer_faults.py takes these lines as answers:")
        print("\n".join(f"# fault {f}: {quiet[f]} (try_faults.py, {datetime.date.today()})" for f in rest))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--only", metavar="FAULTS", help="only these faults, with commas between them")
    p.add_argument("--limit", type=float, default=600, metavar="SECONDS", help="stop a run after this time, 600 if not given")
    p.add_argument("--json", type=Path, metavar="FILE", help="write the result to a file as well")
    p.add_argument("--list", action="store_true", help="what it can try, and what you have to read yourself")
    p.add_argument("program", nargs="?", help="your program, and after it whatever it needs")
    p.add_argument("arguments", nargs=argparse.REMAINDER)
    a = p.parse_args()
    if sys.version_info < (3, 11):
        sys.exit("Python 3.11 or later, please. In older versions pathlib would open the published table and not the copy.")
    listed = module("tools/known_faults.py").load()
    known = {r["id"]: r for r in listed if "S19A" in r["sources"].split()}
    able = [*RIGHT, *CALLED, *DOUBT]
    if a.list:
        for title, group in (("It puts these right", RIGHT), ("These too, they concern who called", CALLED), ("In doubt: it changes them to see whether your program uses them", DOUBT),
                             ("It cannot try these, please read them", [f for f in known if f not in able])):
            print("\n  ".join([title, *(f"{f}: {known[f]['fault']}" for f in group)]) + "\n")
        return
    if not a.program:
        p.error("name the program that you want to try, with its arguments")
    only = a.only.split(",") if a.only else able
    if wrong := [f for f in only if f not in able]:
        p.error(f"cannot be tried: {', '.join(wrong)}. These can: {', '.join(able)}")
    rerun = module("tools/rerun.py")
    with tempfile.TemporaryDirectory() as folder:
        folder = os.path.realpath(folder)
        run = Runs([a.program, *a.arguments], folder, a.limit)
        plain = run()
        if plain["code"] != 0:
            sys.exit(f"On the published table the program stops, so there is nothing to compare: {last(plain)}")
        copies = sorted({os.path.realpath(n) for n in plain["opened"] if os.path.isfile(n) and os.path.getsize(n) == SIZE
                         and hashlib.sha256(Path(n).read_bytes()).hexdigest() == SHA})
        if plain["seconds"] > 5:
            print(f"One run takes {plain['seconds']:.0f} s. There will be up to {len(only) + len(OTHERWISE.keys() & {*only}) + 5}.", file=sys.stderr, flush=True)
        if not copies:
            sys.exit("The program did not open the published table of S19A where this tool can see it, so nothing was tried. See tools/try-faults.md.")
        again = run(fast=True)
        if again["code"] != 0:
            sys.exit(f"The program ran once and stops when it runs again: {last(again)}\nIf it does not write over its own files, give it {{out}} as the folder to write "
                     "to. Each run then finds an empty one. Nothing was tried and nothing removed.")
        if not any(os.path.realpath(n) in copies for n in again["opened"]):
            sys.exit("The program did not open the table a second time. Does it keep a copy of its own? Remove that and switch it off, then try again.")
        table = Table(copies, plain["opened"])
        change, (notes, doubts) = changes(table.rows), compared(rerun, plain, again)
        others, unknown = beside(plain, {*copies, *table.lists}, listed, folder)
        if unknown:
            doubts.append("it also reads files that this tool does not know. If one was made from S19A or has the same fault, the repairs do not reach it:\n      "
                          f"{', '.join(unknown[:3])}{f' and {len(unknown) - 3} more' * (len(unknown) > 3)}\n      Do: look where they come from. Try a program that makes one "
                          "from S19A by itself, too, or answer for these faults yourself")
        if others:
            sources = " ".join(sorted({n.split("/")[0] for n in others}))
            notes.append(f"your program also opens {short(others)}. What it takes from there stays as published. See tools/known_faults.py {sources}")
        found, ways, whole, wrong = {}, {}, None, []

        def attempt(*repairs, why=None):
            """why: the answer that goes into the report if nothing changes"""
            r = judge(rerun, plain, run(*table.write(repairs, folder)), again)
            return r | dict(why=why) if why and r["result"] == "same" else r
        try:
            one_row = run(*table.write([lambda rows: rows[:1]], folder), limit=min(a.limit, 3 * plain["seconds"] + 10))
            if any(os.path.realpath(n) in copies for n in one_row["opened"]):
                doubts.append("it opens the table in a way that this tool cannot turn to the copy.\n      Do: open it with open(), NumPy or pandas and try again")
            if judge(rerun, plain, one_row, again)["result"] == "same":
                sys.exit("With a table of one row your program still says the same. So this tool would not see a repair either, and nothing was tried. Perhaps what it says "
                         "comes from another table or from a copy, something other than Python reads this one, or the program says only a verdict.")
            for f in only:
                ways[f], *second = change[f]
                found[f] = attempt(ways[f], why="with other values there nothing changes" if f in DOUBT else "put right, it changes nothing here")
                if second and found[f]["result"] != "same":
                    other = attempt(*second, why=f"{OTHERWISE[f]}, nothing changes")
                    if f in EITHER and (other["result"] == "stops", strength(other)) < (found[f]["result"] == "stops", strength(found[f])):
                        ways[f] = second[0]                        # with the others together goes the way that changes less
                    found[f] = other if f in EITHER and other["result"] == "same" else found[f] | dict(otherwise=other)
            fixes = [f for f in able if f in only and f not in DOUBT and found[f]["result"] != "stops"]       # one that stops the program would hide the others
            if len(fixes) > 1:
                whole = attempt(*(ways[f] for f in fixes)) | dict(without=[f for f in only if f not in DOUBT and f not in fixes])
        finally:
            if run.written:
                wrong = ["the last run on the published table did not end"]
                try:
                    wrong = run.put_back(rerun, plain, again)
                finally:                                           # also if someone stops the last run, or if something else went wrong and there is no report
                    if wrong:
                        print(NOT_BACK + "\n  ".join(wrong), file=sys.stderr, flush=True)
    elsewhere = {f: names for f in found if (names := [n for n, columns in others.items() if shares(known[f], n, columns, table.fields)])}
    report(a.program, run.n, plain["seconds"], whole, found, elsewhere, doubts, known, notes)
    if not a.only:
        print(f"\nIt cannot try these, please read them with tools/known_faults.py S19A: {', '.join(f for f in known if f not in able)}")
    if run.written:
        kept = len(run.written & plain["files"].keys())
        print("\n" + (NOT_BACK + "\n  ".join(wrong) if wrong else "The last run was on the published table again, and what your program wrote is as after its first run: "
                      f"{kept} file{'s' * (kept != 1)}."))
        if run.varies and not wrong:
            print(f"Left out of this comparison is what differs between two runs on that table, in {', '.join(map(shown, run.varies))}.")
    if a.json:
        a.json.write_text(json.dumps(dict(program=a.program, arguments=a.arguments, runs=run.n, seconds=plain["seconds"], notes=notes, together=whole, faults=found,
                                          elsewhere=elsewhere, doubts=doubts, files=dict(written=len(run.written), wrong=wrong, left_out=run.varies)), indent=1), encoding="utf-8")
    if wrong:
        sys.exit(1)


if __name__ == "__main__":
    if sys.argv[1:2] == ["--child"]:
        child(*sys.argv[2:])
    else:
        main()
