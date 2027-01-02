"""Run the published commands again on corrected inputs and list the ones that print something else.

  python3 tools/rerun.py list                         the published commands
  python3 tools/rerun.py run WORK INPUTS NAME=FOLDER [NAME=FOLDER ...]    run them, then print the tables
  python3 tools/rerun.py table WORK NAME [OUT.csv]    the result of every command for one correction
  python3 tools/rerun.py show WORK NAME PART          the lines that differ, for programs whose path holds PART

  --reads REGEX   only programs that hold REGEX, for example 'prh|S06': in their text, in a list of files that they name, in a program that they
                  import, name or are given
  --only PART     only programs whose path holds PART        --limit 120   seconds for one command
  --jobs 4        commands at a time                         --unfenced    run although nothing fences the programs in

Start it in the root of a checkout. INPUTS holds the inputs under the names that the commands use. FOLDER holds the corrected files
only, each at its place in INPUTS. WORK is a new folder outside the checkout. See tools/rerun.md.

The reading of commands and the comparison come from experiments/fault-audit/audit.py (#2032) by @sergey-nechaev.
"""
import csv
import difflib
import functools
import hashlib
import json
import os
import queue
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from collections import Counter, defaultdict
from pathlib import Path

HERE, KINDS = Path(__file__).resolve(), ("md5", "sha1", "sha256", "sha512")
HOME = str(Path.home())
LISTS = (".sha256", ".json", ".txt", ".csv", ".tsv", ".toml")
OWN = re.compile(r"(?<![\w$/.-])(?:\$(?![DO]\b)\w+|(?:\$[DO]/)?[A-Z][A-Z0-9]*_[A-Z0-9_]+)(?![\w.])")   # a name in a page that the reader must fill in
FENCE = ('(version 1)(allow default)(deny network*)(deny file-write*)(allow file-write* (subpath "%s")(subpath "/dev"))(deny file-read* '
         + "".join(f'(subpath "{HOME}/{x}")' for x in (".ssh", ".aws", ".config", ".claude", "Library/Keychains", "Documents")) + ")")


def git(at, *words, given=None, **names):
    """What git prints in the folder `at`. It follows no GIT_DIR of a hook and no replacement of an object that the reader has noted."""
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")} | names
    little = ["-c", "core.packedGitLimit=256m", "-c", "core.packedGitWindowSize=16m"]           # of a pack in memory at a time
    p = subprocess.run(["git", "--no-replace-objects", *little, "-C", str(at), *words], env=env, input=given, capture_output=True, text=True)
    if p.returncode:
        raise RuntimeError(f"git {words[0]}: {p.stderr.strip()}")
    return p.stdout.strip()


@functools.cache
def stores(top="."):
    """The folders of the reader's own git: .git of the checkout `top`, its objects, and those that it borrows from another repository."""
    lent = re.findall("(?m)^alternate: (.+)", git(top, "count-objects", "-v"))
    return [Path(top, x).resolve() for x in (git(top, "rev-parse", "--git-common-dir"), git(top, "rev-parse", "--git-path", "objects"), *lent)]


def closed(work):
    """Rules to add to FENCE: the keychain gives out no password, in the reader's home nothing can be opened but WORK, this tool and the folders
    of Python, and the reader's own git stays closed wherever it lies. A guard against accidents: what else lies outside the home stays open,
    and a program can still ask for the size of a file in the home whose name it knows."""
    home, python = Path(HOME).resolve(), {Path(p).resolve() for p in (sys.prefix, sys.base_prefix, *sys.path) if p and Path(p).exists()}
    under = lambda folders: "".join(f'(subpath "{p}")' for p in sorted(folders))
    may = lambda folders: f'(allow file-read-data (literal "{HERE}"){under(p for p in folders if not home.is_relative_to(p))})'
    return ('(deny mach-lookup (global-name "com.apple.SecurityServer")(global-name "com.apple.securityd.xpc"))'
            f"(deny file-read-data {under([home])}){may(python)}(deny file-read* {under(stores())}){may([Path(work).resolve()])}")      # the last rule that fits counts


def history(repo, work, top="."):
    """Gives `repo`, a copy of the checkout `top` without its .git, a new .git, so that a program can read an older file with git. It knows the
    commit of HEAD and the names of its files, but no branch, setting or remote of the reader. Its objects lie in WORK/history: the commit of
    HEAD with all that came before it, and nothing else that the reader's git holds, such as a branch that was never published."""
    commit = git(top, "rev-parse", "HEAD")
    store = Path(work, "history", commit).resolve()
    if not store.exists():
        with tempfile.TemporaryDirectory(prefix="part-", dir=work) as new:         # it gets its name only when it is whole
            part = Path(new, "store").resolve()
            (part / "pack").mkdir(parents=True)
            git(top, "pack-objects", "--revs", "--missing=allow-any", "--threads=2", "-q", str(part / "pack/pack"), given=commit,
                GIT_OBJECT_DIRECTORY=str(part), GIT_ALTERNATE_OBJECT_DIRECTORIES=str(stores(top)[1]))         # git writes here, and only reads there
            store.parent.mkdir(exist_ok=True)
            part.rename(store)
    new = Path(repo, ".git")
    for folder in ("objects/info", "refs"):
        (new / folder).mkdir(parents=True)
    (new / "objects/info/alternates").write_text(f"{store}\n")      # git's own list of folders with further objects
    (new / "HEAD").write_text(commit + "\n")
    git(repo, "read-tree", "HEAD")


# ---- inside the process of a program

def child(log, hashes, program, *arguments):
    """Run a program as it is. Note every file it opens, and let a corrected input pass a check of the hash or size of the published one."""
    import multiprocessing
    import runpy
    if "fork" in multiprocessing.get_all_start_methods():
        multiprocessing.set_start_method("fork")                   # the workers of a pool are then noted too
    to = os.open(log, os.O_WRONLY | os.O_APPEND)

    def hook(event, args):
        if event == "open" and isinstance(args[0], (str, bytes, os.PathLike)):
            os.write(to, os.path.abspath(os.fsdecode(args[0])).encode() + b"\n")
        elif event == "subprocess.Popen":
            os.write(to, b"[another program]\n")

    published = json.loads(Path(hashes).read_text())
    if published:
        class Hash:
            def __init__(self, real): self.real = real
            def hexdigest(self, *a): return published.get(self.real.hexdigest(*a), self.real.hexdigest(*a))
            def digest(self, *a): return bytes.fromhex(self.hexdigest(*a))
            def copy(self): return Hash(self.real.copy())
            def __getattr__(self, name): return getattr(self.real, name)
        for kind in (*KINDS, "new"):
            setattr(hashlib, kind, lambda *a, _real=getattr(hashlib, kind), **k: Hash(_real(*a, **k)))
        real = os.stat
        sizes = {(r.st_dev, r.st_ino): size for path, size in published.items() if os.path.isabs(path) and os.path.exists(path) for r in [real(path)]}

        def stat(path, *a, **k):
            r = real(path, *a, **k)
            size = None if isinstance(path, int) else sizes.get((r.st_dev, r.st_ino))
            if size is None:
                return r
            held = "st_mode st_ino st_dev st_nlink st_uid st_gid st_size".split()  # in the first ten already, and Python 3.14 refuses them twice
            return os.stat_result((*r[:6], size, *r[7:10]), {n: getattr(r, n) for n in dir(r) if n.startswith("st_") and n not in held})
        os.stat = stat
    sys.addaudithook(hook)
    sys.argv = [program, *arguments]
    sys.path[0] = str(Path(program).resolve().parent)
    runpy.run_path(program, run_name="__main__")


# ---- which programs, which commands

def tracked(kind):
    return subprocess.run(["git", "ls-files", kind], capture_output=True, text=True, check=True).stdout.splitlines()


def chosen(reads, only):
    """All programs, those to run, and those that belong to them but have no command in a page. A program is chosen if its path holds `only`
    and `reads` is found in its text, in a list of files beside it that it names, in a program that it imports or names (as for `run_path`),
    or in what a published command hands to it."""
    read = lambda f: Path(f).read_text(errors="replace")
    text = {f: read(f) for f in tracked("*.py")}
    named, lists, uses = defaultdict(list), {}, {}
    for f in text:
        named[Path(f).name].append(f)
    for f in tracked("*"):
        if f.endswith(LISTS) and Path(f).is_file() and Path(f).stat().st_size < 1e6:
            lists[f] = None
    found = set()
    for f, s in text.items():
        beside = {str(Path(f).with_name(n)) for n in re.findall(r"[\"'/]([\w.-]+\.\w+)[\"']", s)}
        if re.search(reads, s) or any(re.search(reads, read(g)) for g in beside if g in lists):
            found.add(f)
        names = [n.split(".")[-1] + ".py" for m in re.finditer(r"^\s*(?:from\s+([\w.]+)\s+import|import\s+([\w., ]+))", s, re.M) for n in re.split(r"[, ]+", m[1] or m[2])]
        names += [Path(n).name for n in re.findall(r"[\"']([\w./-]+\.py)[\"']", s)]
        near = lambda g, same: len(same) == 1 or Path(g).parent == Path(f).parent or Path(g).parent.name in s
        uses[f] = {g for n in names for g in named.get(n, []) if near(g, named[n])}
    given = defaultdict(set)
    for k in blocks(set(text), set(text))[1]:
        given[k[0]].update(k[1:])
    for f, words in given.items():
        if any(re.search(reads, a) for a in words):
            found.add(f)
        uses[f].update(g for a in words if a.endswith(".py") for g in named.get(Path(a).name, []) if g.endswith(a.removeprefix("./")))
    while more := {f for f in text if f not in found and uses[f] & found}:
        found |= more
    found = {f for f in found if only in f and Path(f).resolve() != HERE}
    return set(text), found, sorted(f for f in found if f not in given and re.search("__main__|sys.argv", text[f]))


def fenced(text):
    """Code blocks of a page with the number of their first line."""
    block = None
    for n, line in enumerate(text.splitlines(), 1):
        m = re.match(r"\s*(`{3,}|~{3,})\s*(\S*)", line)
        if m and block is None:
            block, start, kind = [], n + 1, m[2].lower()
        elif m:
            if kind in ("", "sh", "bash", "shell", "console", "zsh", "text"):
                yield start, "\n".join(block)
            block = None
        elif block is not None:
            block.append(line)


def steps(line, env, folder, page, wanted, programs):
    """Python commands of one shell line, with < > >> | and tee. Returns the steps and the folder after a `cd`."""
    found, parts, part = [], [], []
    try:
        words = shlex.split(re.sub(r"(;|&&|\|\||\|)", r" \1 ", line), comments=True)
    except ValueError:
        return found, folder
    for w in words + [";"]:
        if w in (";", "&&", "||", "|"):
            parts.append((part, w))
            part = []
        else:
            part.append(w)
    before = None                                                  # step whose output runs into this part
    for q, end in parts:
        while q and q[0] in ("export", "do", "then"):
            q = q[1:]
        while q and re.match(r"[A-Za-z_]\w*=", q[0]):
            k, v = q[0].split("=", 1)
            env[k], q = v, q[1:]
        for _ in range(3):
            q = [re.sub(r"\$\{?(\w+)\}?", lambda m: env.get(m[1], m[0]), x) for x in q]
        now = None
        if q[:1] == ["cd"] and len(q) > 1:
            folder = q[1]
        elif q[:1] == ["tee"] and before and len(q) > 1:
            before["stdout"] = q[-1]
        k = next((k for k, x in enumerate(q) if x.endswith(".py")), None)
        if k is not None:
            x = q[k].removeprefix("./")
            places = x, "experiments/" + x, folder + "/" + x, str(Path(page).parent / x)
            f = next((y for y in places if y in wanted), None) or next((y for y in places if y in programs), None)
            if f:
                rest = q[k + 1:]
                cut = next((j for j, y in enumerate(rest) if re.match(r"[0-9&]*[<>]", y)), len(rest))
                now = dict(program=f, given=rest[:cut], stdin="|" if before else None, stdout=None)
                for j in range(cut, len(rest)):
                    m = re.fullmatch(r"([1&]?)(<|>>?)(.*)", rest[j])
                    to = m and (m[3] or (rest[j + 1] if j + 1 < len(rest) else ""))
                    if to and not to.startswith(("&", "/dev/")):
                        now["stdin" if m[2] == "<" else "stdout"] = to
                found.append(now)
        before = now if end == "|" else None
    return found, folder


def blocks(wanted, programs):
    """[(page, line, steps)] for every block with a command of a wanted program, and the commands. Equal commands share a number."""
    out, given = [], {}
    for page in tracked("*.md"):
        for start, text in fenced(Path(page).read_text(errors="replace")):
            env, folder, all_steps = {}, "", []
            for line in re.sub(r"\|\s*\n", "| ", re.sub(r"\\\n\s*", " ", text)).splitlines():
                now, folder = steps(re.sub(r"^\s*\$ ", "", line).strip(), env, folder, page, wanted, programs)
                all_steps += now
            if any(s["program"] in wanted for s in all_steps):
                out.append((page, start, all_steps))
                for s in all_steps:
                    if s["program"] in wanted and s["given"] not in given.setdefault(s["program"], []):
                        given[s["program"]].append(s["given"])
    number = {k: n for n, k in enumerate((f, *a) for f in sorted(given) for a in given[f])}
    for _, _, all_steps in out:
        for s in all_steps:
            s["id"] = number.get((s["program"], *s["given"])) if s["program"] in wanted else None
    return out, number


# ---- the inputs

ALIAS = dict(S06="S06", SENSORS="S06", MOTION="S06", S19A="retag.csv", WEAR="deployments.csv", D=".", RETAG="retag.csv", ROLES="retag.csv",
             CLICKS="clall.txt", S01="S01/sperm-whale-dialogues.csv", S02="pacific_coda_data.csv")
FOLDER = r"^(\$HOME/whales2human-inputs|\$PWD/\.\./[\w-]+|\$HOME/[\w-]*inputs[\w-]*|\.\./[\w-]*(inputs|data)[\w-]*|/path/outside/the/repository|/path/to|\$[A-Z]\w*)(?=/|$)"


def digests(path):
    made = [hashlib.new(kind) for kind in KINDS]
    with open(path, "rb") as f:
        while part := f.read(1 << 20):
            for h in made:
                h.update(part)
    return [h.hexdigest() for h in made]


def answers(root, files):
    """What NAME.hashes has to hold for the corrected files {name: (published, corrected)} that stand in `root`: the size of every published
    file, and its four digests beside those of the corrected one."""
    pairs = {str(root / k): p.stat().st_size for k, (p, _) in files.items()}
    for p, q in dict.fromkeys(files[k] for k in sorted(files, key=Path)):      # one input can have several names
        pairs.update(zip(digests(q), digests(p)))
    return pairs


def held(f):
    """What a JSON file holds. None if it is missing or cannot be read."""
    try:
        return json.loads(f.read_text())
    except (OSError, ValueError):
        return None


def save(f, x):
    """Write x as JSON. The file gets its name only when it is whole: a run can break off at any time."""
    part = f.with_name(f.name + ".part")
    part.write_text(json.dumps(x))
    part.replace(f)


def files_in(folder):
    return sorted(str(f.relative_to(folder)) for f in folder.rglob("*") if f.is_file())


def trees(inputs, fixes, work):
    """One folder of inputs per correction and a plain one, all alike but for the corrected files. No symbolic links: some programs
    refuse them. Returns the folders, and for each correction its files."""
    place, changed = {}, {}
    files = {str(Path(d, f).relative_to(inputs)): Path(d, f).resolve() for d, _, fs in os.walk(inputs, followlinks=True) for f in fs}
    for name, folder in {"plain": None, **fixes}.items():
        root = place[name] = work / "in" / name
        new = {str(p.relative_to(folder)): p.resolve() for p in sorted(folder.rglob("*")) if p.is_file()} if folder else {}
        if extra := sorted(set(new) - set(files)):
            sys.exit(f"{name}: not in INPUTS: {extra}")
        by_file = {files[k]: p for k, p in new.items()}            # one input can have several names
        changed[name] = sorted(k for k, p in files.items() if p in by_file)
        pairs, hashes = answers(root, {k: (files[k], by_file[files[k]]) for k in changed[name]}), work / f"{name}.hashes"
        there = held(hashes)
        if there not in (None, pairs):                             # its results would be those of other files
            sys.exit(f"{name}: WORK holds other files under this name, or not all of their hashes. Give this correction a new name.")
        if there == pairs and root.exists():
            continue
        hashes.unlink(missing_ok=True)                             # they are written last: without them a run was broken off here
        shutil.rmtree(root, ignore_errors=True)
        for k, p in files.items():
            to, p = root / k, by_file.get(p, p)
            to.parent.mkdir(parents=True, exist_ok=True)
            try:
                if sys.platform != "darwin":                       # no fence there: a program must not reach the originals
                    raise OSError
                os.link(p, to)
            except OSError:
                shutil.copyfile(p, to)
        save(hashes, pairs)
    return place, changed


def put(given, root, out, names):
    """Published arguments as local paths. First a file that this block has made, then an input by its place or its name. All
    other names of files are outputs and go to `out`."""
    words, done = [], []
    for a in given:
        words += a.split() if re.search(r"\s(--|\$)", a) else [a]
    for a in words:
        m = re.match(r"(--[\w-]+=)(.*)", a)
        option, a = (m[1], m[2]) if m else ("", a)
        made = out / Path(a).name
        if Path(a).suffix and made.exists():
            done.append(option + str(made))
            continue
        if "mktemp" in a:
            n = a.split("/", 1)[1].replace(")", "") if "/" in a else ""
            a = str(root / n) if not n or (root / n).exists() or Path(n).name in names else str(out / n)
        elif re.match(r"(/private)?/tmp/", a):
            n = Path(a).name
            a = str(root / names[n]) if n in names else str(out / n)
        a = "$D" if a == "DATA" else re.sub(r"\$\{D:.*", "$D", a)
        a = re.sub(r"^\$\{?(\w+)\}?$", lambda m: str(root / ALIAS[m[1]]) if m[1] in ALIAS else m[0], a)
        b = re.sub(FOLDER, lambda m: str(root), a)
        n = Path(b).name
        if b.startswith(f"{root}/") and not Path(b).exists():
            b = str(root / "S06") if "S06" in n else str(root / names[n]) if n in names else \
                str(root) if "." not in n and ("input" in a or not option and not done) else str(out / n)
        elif "/" not in b and b in names and not b.startswith("S0"):
            b = str(root / names[b])
        elif re.fullmatch(r"\w+", b) and (root / b).is_dir() and not Path(b).exists() and not option and not (done and done[-1].startswith("-")):
            b = str(root / b)                                      # a folder of the inputs by its bare name
        done.append(option + b)
    return done


# ---- running them

def listed(root, name):
    """The name of an opened file as it stands in the folder. A Mac opens S19A.csv for a program that asks for s19a.csv."""
    at = root
    for part in Path(name).parts:
        if not (at / part).exists():
            return name
        there = os.listdir(at)
        at /= part if part in there else next((n for n in there if n.casefold() == part.casefold()), part)
    return str(at.relative_to(root))


def once(s, name, home, work, names, printed, limit):
    """Run one step on the inputs called `name`. Returns its exit code, text, files and the inputs it opened."""
    out, repo, log, root, start = home / "OUT", home / "repo", home / "log", work / "in" / name, time.time()
    said, wrong, asked = (work / f"{home.name}.{x}" for x in "oei")    # beside its folder: a program cannot put a link there
    log.unlink(missing_ok=True)                                        # nor is a link followed that an earlier one has left
    log.write_text("")
    args = put(s["given"], root, out, names)
    begun = log.stat().st_ctime                                    # by the clock that gives the files their times
    stdin = subprocess.DEVNULL
    if s["stdin"]:
        given = Path(put([s["stdin"]], root, out, names)[0])
        if s["stdin"] != "|" and not any(given.resolve().is_relative_to(d.resolve()) for d in (out, root, repo)):
            raise ValueError(f"{given.name}: not a file of this run")
        asked.write_text(printed if s["stdin"] == "|" else given.read_text(errors="replace"))
        stdin = open(asked)
    command = [sys.executable, "-P", "-s", "-B", str(HERE), "--child", str(log), str(work / f"{name}.hashes"), s["program"], *args]
    if sys.platform == "darwin":
        command = ["/usr/bin/sandbox-exec", "-p", FENCE % home.resolve() + closed(work), *command]
    env = dict(PATH="/usr/bin:/bin", HOME=str(home / "home"), TMPDIR=str(out), PYTHONDONTWRITEBYTECODE="1", OMP_NUM_THREADS="1",
               OPENBLAS_NUM_THREADS="1", VECLIB_MAXIMUM_THREADS="1", LANG="en_US.UTF-8", MPLBACKEND="Agg",
               PYTHONHASHSEED="0")                                      # a set prints in the same order in every run
    with open(said, "wb") as o, open(wrong, "wb") as e:
        p = subprocess.Popen(command, cwd=repo, env=env, stdin=stdin, stdout=o, stderr=e, start_new_session=True)
        try:
            code = p.wait(limit)
        except subprocess.TimeoutExpired:
            code = "time"
        try:
            os.killpg(p.pid, 9)
        except (ProcessLookupError, PermissionError):
            pass
        p.wait()
    printed, files = said.read_text(errors="replace"), {}
    if s["stdout"]:
        to = Path(put([s["stdout"]], root, out, names)[0])
        if to.parent.resolve().is_relative_to(out.resolve()):
            to.unlink(missing_ok=True)
            to.write_text(printed)
    for base in (repo, out):
        for d, _, fs in () if base.is_symlink() else os.walk(base):
            for f in map(Path(d).joinpath, fs):
                if f.lstat().st_ctime <= begun:                    # older, or put back after the command before
                    continue
                name = f.relative_to(base)                         # what git notes for itself is not a result
                if name.parts[0] != ".git" and f.is_file() and not f.is_symlink():       # a link can lead to any file of the reader
                    files[str(name)] = content(f)
                if base == repo:                                   # the next command sees the published file again
                    f.unlink()
                    first = work / "repo" / f.relative_to(repo)
                    if first.exists():
                        shutil.copy2(first, f)
    clean = lambda t: t.replace(str(out), "$O").replace(str(home), "W").replace(str(root), "$D").replace(HOME, "~")
    paths = set() if log.is_symlink() else set(log.read_text(errors="replace").splitlines())
    opened = sorted({listed(root, x[len(str(root)) + 1:]) for x in paths if x.startswith(f"{root}/")})
    return dict(code=code, sec=round(time.time() - start, 1), out=clean(printed), err=clean(wrong.read_text(errors="replace"))[-2000:],
                files={k: clean(v) for k, v in files.items()}, opened=opened, other="[another program]" in paths, args=clean(" ".join(args))), printed


def content(f):
    """The text of a file. One that is not only text also gets its size and digest, because other bytes can give the same text. One of 5 MB or more
    has nothing else."""
    small = f.stat().st_size < 5e6
    try:
        return f.read_text(encoding="utf-8") if small else digest(f)
    except UnicodeDecodeError:
        return f.read_text(encoding="utf-8", errors="replace") + "\n" + digest(f)


def digest(f):
    with open(f, "rb") as b:
        return f"{f.stat().st_size} bytes, SHA-256 {hashlib.file_digest(b, 'sha256').hexdigest()}\n"


def tail(s):
    """Names of the files that a step mentions: those with an ending and those in a temporary folder, such as "$(mktemp -d)/dev"."""
    words = [re.sub(r"^--[\w-]+=", "", a) for a in [*s["given"], s["stdin"] or "", s["stdout"] or ""]]
    return {Path(a).name for a in words if Path(a).suffix or "mktemp/" in a}


def chain(steps, k):
    """Step k and every step whose output it reads, directly or through another."""
    found = {k}
    while more := {j for i in found for j in steps[i]["first"]} - found:
        found |= more
    return sorted(found, reverse=True)


def reached(steps, k, changed):
    """Has step k opened a changed file, or a step whose output it reads?"""
    return any(changed & set(steps[j]["opened"]) for j in chain(steps, k))


def due(name, passes, changed):
    """Does a block need this pass? The plain one always, that of a correction if a step has opened one of its files, and `again`, a second plain
    one, if another pass shows something else."""
    plain, shown = passes.get("plain", []), lambda p: [(r["out"], r["files"], last(r) if r["code"] or not gave(r) else "") for r in p]
    if name in ("plain", "again"):
        return name == "plain" or any(shown(p) != shown(plain) for p in passes.values())
    return any(reached(plain, k, set(changed[name])) for k in range(len(plain)))


def needed(all_steps):
    """The wanted steps of a block, and before them the steps that write a file they name."""
    todo = []
    for k in range(len(all_steps) - 1, -1, -1):
        s = all_steps[k]
        if s["id"] is not None or any(tail(s) & tail(t) for t in todo if t["id"] is not None) or any(t["stdin"] == "|" for t in todo[-1:]):
            todo.append(s)
    return todo[::-1]


def run_block(home, work, names, all_steps, changed, limit, passes):
    """The needed steps of a block. Plain, corrected and, if needed, plain again. `passes` holds what an earlier call has done."""
    todo = needed(all_steps)
    for name in ("plain", *changed, "again"):
        if name in passes or not due(name, passes, changed):
            continue
        shutil.rmtree(home / "OUT", ignore_errors=True)
        (home / "OUT").mkdir()
        passes[name], printed, maker = [], "", {}
        for s in todo:
            k = len(passes[name])
            if name != "plain" and passes["plain"][k]["code"] == "time":
                passes[name].append(passes["plain"][k])            # too slow once is enough
                continue
            made = set(os.listdir(home / "OUT"))
            first = {maker[n] for n in tail(s) & made if n in maker} | ({k - 1} if s["stdin"] == "|" else set())
            try:
                r, printed = once(s, "plain" if name == "again" else name, home, work, names, printed, limit)
            except FileNotFoundError as e:
                r = dict(code="stdin", sec=0, out="", err=f"input missing: {Path(str(e.filename)).name}", files={}, opened=[], other=False, args="")
            for n in set(os.listdir(home / "OUT")) - made:
                maker[n] = k
            passes[name].append(r | dict(first=sorted(first)))
    return dict(steps=[dict(id=s["id"], program=s["program"]) for s in todo], passes=passes)


MARK, MADE = "made-by.txt", "tools/rerun.py of whales2human made this folder. It writes and removes files in it.\n"


ONE = dict(code=(int, "time", "stdin"), sec=(int, float), out=str, err=str, files={str: str}, opened=[str], other=bool, args=str, first=[int])
RESULT = dict(page=str, line=int, done=[str], steps=[dict(id=(int, None), program=str)], passes={str: [ONE]})


def fits(x, form):
    """Has x this form? A type or a value, (one, of, these), [form] for a list, {str: form} for a mapping, or a form for each field that must be there."""
    if isinstance(form, tuple):
        return any(fits(x, f) for f in form)
    if isinstance(form, list):
        return isinstance(x, list) and all(fits(y, form[0]) for y in x)
    if isinstance(form, dict):
        return isinstance(x, dict) and all(k in x and fits(x[k], f) for k, f in (dict.fromkeys(x, form[str]) if str in form else form).items())
    return type(x) is form or x == form


def whole(r, changed):
    """Is r a result as a run leaves it, with nothing missing? It has every field, a plain pass, every other pass that is due for the corrections in
    `done`, and in each pass one entry for every step. Whether a program has printed, written or opened more than stands there cannot be seen."""
    if not fits(r, RESULT) or not r["steps"] or not {*r["done"]} <= {*changed} - {"plain"} or "plain" not in r["passes"]:
        return False
    passes = r["passes"]
    return (all(len(p) == len(r["steps"]) and all(0 <= j < k for k, x in enumerate(p) for j in x["first"]) for p in passes.values())
            and passes.keys() - {"again"} == {"plain", *(k for k in r["done"] if due(k, passes, changed))}
            and ("again" in passes or not due("again", passes, changed)))


def ours(work):
    """Did this tool make the folder? Then MARK says so. A WORK from before 30 December 2026 has no MARK. It is taken only if nothing is missing in
    it: the two lists, for every correction the same input files and the hashes that these files give now, and every result in `runs`."""
    try:
        if (work / MARK).exists():
            return (work / MARK).read_text() == MADE
        changed, inputs, root = held(work / "changed.json"), held(work / "inputs.json"), work / "in"
        good = lambda k, v: (files_in(root / k) == inputs
                             and held(work / f"{k}.hashes") == answers(root / k, {f: (root / "plain" / f, root / k / f) for f in v}))
        return (fits(changed, {str: [str]}) and changed.get("plain") == [] and all(good(*x) for x in changed.items())
                and all(whole(held(f), changed) for f in (work / "runs").glob("*.json")))
    except (OSError, ValueError):
        return False


def run(work, inputs, fixes, reads, only, limit, jobs):
    programs, wanted, alone = chosen(reads, only)
    all_blocks, number = blocks(wanted, programs)
    if work.is_dir() and any(work.iterdir()) and not ours(work):
        sys.exit("WORK was not made by this tool, or something in it is missing or broken. Take a new folder.")   # the tool writes and removes files there
    file = [work / "runs" / f"{n:04d}.json" for n in range(len(all_blocks))]
    empty = [dict(page=page, line=line, done=[], steps=needed(all_steps), passes={}) for page, line, all_steps in all_blocks]
    earlier = [json.loads(f.read_text()) if f.exists() else r for f, r in zip(file, empty)]
    which = lambda r: (r["page"], r["line"], [(s["program"], s["id"] is None) for s in r["steps"]])
    if {*(work / "runs").glob("*.json")} - {*file} or [*map(which, earlier)] != [*map(which, empty)]:
        sys.exit("WORK holds runs of another revision or another --reads or --only. Take a new folder.")
    if not (work / MARK).exists():                                 # an older one: a half-made copy of the repository had the name of a whole one
        for d in work.glob("w[0-9]*"):
            shutil.rmtree(d / "repo", ignore_errors=True)
    work.mkdir(parents=True, exist_ok=True)
    (work / MARK).write_text(MADE)
    (work / "runs").mkdir(exist_ok=True)
    place, changed = trees(inputs, fixes, work)
    old = work / "changed.json"
    known = {**(json.loads(old.read_text()) if old.exists() else {}), **changed}
    save(old, known)
    names = {}
    for f in sorted(place["plain"].rglob("*"), key=lambda p: (len(p.parts), p)):
        names.setdefault(f.name, str(f.relative_to(place["plain"])))
    if not (work / "repo").exists():
        shutil.rmtree(work / "part", ignore_errors=True)
        (work / "part").mkdir()
        with subprocess.Popen(["git", "archive", "HEAD"], stdout=subprocess.PIPE) as head:     # more than 1 GB: straight on to tar, not into our memory
            subprocess.run(["tar", "-x", "-C", str(work / "part")], stdin=head.stdout, check=True)
        if head.returncode:
            sys.exit("git archive HEAD failed")
        history(work / "part", work)
        (work / "part").rename(work / "repo")                      # a copy gets its name only when it is whole
    save(work / "inputs.json", files_in(place["plain"]))
    corrected, todo = {k: v for k, v in changed.items() if k != "plain"}, queue.Queue()
    for f, (_, _, all_steps), before in zip(file, all_blocks, earlier):
        passes = before["passes"]
        opened = {n: [r | dict(opened=sorted({listed(place["plain"], x) for x in r["opened"]})) for r in p] for n, p in passes.items()}
        if opened != passes:                                       # until #4618 a name stood there as the program had asked for it
            passes.update(opened)
            before["done"] = [k for k in before["done"] if k in passes or not due(k, passes, known)]     # the others were passed over for that
        if set(corrected) - set(before["done"]):                   # a correction can be added later
            todo.put((f, all_steps, before))
    print(f"{len(number)} commands in {len(all_blocks)} blocks, {todo.qsize()} blocks to run", flush=True)
    print(f"not run, no command in a page: {len(alone)} programs", *alone, sep="\n  ", flush=True)

    def worker(i):
        home = work / f"w{i}"
        if not (home / "repo").exists():
            shutil.rmtree(home / "part", ignore_errors=True)
            shutil.copytree(work / "repo", home / "part")
            (home / "part").rename(home / "repo")
            time.sleep(1)
        (home / "home").mkdir(exist_ok=True)
        while True:
            try:
                f, all_steps, before = todo.get_nowait()
            except queue.Empty:
                return
            try:
                now = run_block(home, work, names, all_steps, corrected, limit, before["passes"])
            except Exception as e:                                 # one odd block must not stop the others
                print("block", f.stem, before["page"], before["line"], repr(e), flush=True)
                continue
            save(f, {**before, **now, "done": sorted({*before["done"], *corrected})})

    threads = [threading.Thread(target=worker, args=(i,)) for i in range(jobs)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()


# ---- sorting them

TEMP = re.compile(r"\btmp[a-z0-9_]{8}\b")
LONG = re.compile(r"-?\d+\.\d{8,}(?:[eE][-+]?\d+)?|-?\d(?:\.\d+)?[eE]-\d+")
NUMBER = re.compile(r"[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?")
PIECE = re.compile(NUMBER.pattern + r"(?![^\W_]*\d)|[^\W_]+|\S")           # a number, a word such as held or sw061b, or a sign
P = re.compile(r"(?i)\bp(?:[ _=:<≤]|\s(?:shift|value)\s?)+\s*(0?\.\d+|1\.0+|[\d.]+e-\d+)")
WORD = re.compile(r"(?i)\b(not shown|shown|pass(?:es|ed)?|fail(?:s|ed)?|held|holds|supported|retired?|inconclusive|undecided|unclear|open|true|false|yes|no|"
                  r"confirmed|refuted|transferred|repeated|advances?|rejected|not met|met)\b")


def lines(text):
    """Lines of an output with long numbers cut to nine digits. Later digits can differ between two equal runs."""
    return LONG.sub(lambda m: f"{float(m[0]):.9g}", text).splitlines()


def texts(r, words=False):
    """What a run printed and wrote, by file, and if asked its last words. The random part of the name of a temporary file is cut."""
    found = {"": [r["out"]]} | ({"its last words": [last(r)]} if words else {})
    for name, text in r["files"].items():
        found.setdefault(TEMP.sub("tmp", name), []).append(text)
    return {name: "\n".join(sorted(t)) for name, t in found.items()}


def spoken(a, b):
    """Do the last words of two runs count? If both give up, or if neither gives any text."""
    return bool(a["code"] and b["code"]) or not (gave(a) or gave(b))


def agree(p, q, r):
    """Does line q of a corrected run say what the lines p and r of two plain runs say? If these two are equal it has to be the same line. If not, as with
    a running time, q has to keep every number, word and sign that both have, and where both have another number it has to have a number too. If one of
    them has more of these, as with 59 s and 1 min 1 s, what both have can stand anywhere, and q may bring in no word or sign that neither has."""
    if p == r:
        return p == q
    p, q, r = (PIECE.findall(TEMP.sub("tmp", line)) for line in (p, q, r))
    if len(p) == len(r):
        return len(p) == len(q) and all(u == v if u == w else numeric(v) or not (numeric(u) and numeric(w)) for u, v, w in zip(p, q, r))
    p, q, r = map(Counter, (p, q, r))
    return not (p & r) - q and all(map(numeric, q - (p | r)))


def numeric(piece):
    return NUMBER.fullmatch(piece) is not None


def moved(a, b, c):
    """Does the corrected run b change what the two plain runs a and c share? A line that both have has to be there, wherever it stands. If both have as
    many lines, each line of b also has to agree with theirs in the same place. If not, and b has a line that neither has, nobody can say: None."""
    words, unclear = spoken(a, b), False
    a, b, c = (texts(r, words) for r in (a, b, c or a))
    for name in set(a) | set(b):
        x, y, z = (lines(t.get(name, "")) for t in (a, b, c))
        every, mine, other = map(Counter, (x, y, z))
        if (every & other) - mine or len(x) == len(z) and (len(x) != len(y) or not all(map(agree, x, y, z))):
            return True
        unclear = unclear or len(x) != len(z) and bool(mine - (every | other))
    return None if unclear else False


def difference(a, b):
    """The lines that differ, and what to look at first: a word of verdict, a p across .05, .025 or .01, a sign."""
    words = spoken(a, b)
    found, kind, a, b = [], set(), texts(a, words), texts(b, words)
    for name in sorted({*a, *b}):
        x, y = (lines(t.get(name, "")) for t in (a, b))
        d = [l for l in difflib.unified_diff(x, y, n=0, lineterm="") if not l.startswith(("---", "+++", "@@"))]
        found += ([f"[{name}]"] if name and d else []) + d
        for p, q in zip([l[1:] for l in d if l[0] == "-"], [l[1:] for l in d if l[0] == "+"]):
            if [w.lower() for w in WORD.findall(p)] != [w.lower() for w in WORD.findall(q)]:
                kind.add("word")
            if any((float(u) <= t) != (float(v) <= t) for u, v in zip(P.findall(p), P.findall(q)) for t in (.05, .025, .01)):
                kind.add("p")
            if any(float(u) * float(v) < 0 and max(abs(float(u)), abs(float(v))) > 1e-4 for u, v in zip(NUMBER.findall(p), NUMBER.findall(q))):
                kind.add("sign")
    return found, " ".join(sorted(kind))


def last(r):
    """The last line that a run prints, its message if it has one."""
    return (r["err"].strip().splitlines() or r["out"].strip().splitlines() or [""])[-1][:110]


def crashed(r):
    """Did the program end with an error message of Python? The start of a long one is cut."""
    return r["code"] not in (0, "time", "stdin") and re.search(r'Traceback|^  File "', r["err"], re.M) is not None


def gave(r):
    """Has a run given any text? An empty file is none: for a command that prints into a file the tool makes one itself."""
    return any(t.strip() for t in (r["out"], *r["files"].values()))


def failed(r):
    """Is a run no result? It broke off with an error message of Python or by a signal, or the file of an earlier step was missing. Or it ended with
    another code than 0 and had read no input or given no text: sys.exit("missing input") leaves no error message of Python."""
    return r["code"] == "stdin" or r["code"] not in (0, "time") and (r["code"] < 0 or crashed(r) or not (r["opened"] and gave(r)))


def share(a, c):
    """Have two plain runs a line of text in common?"""
    a, c = texts(a), texts(c)
    return any(line.strip() for name in a for line in {*lines(a[name])} & {*lines(c.get(name, ""))})


def unlike(plain, again, k):
    """Why the second plain run of step k cannot say what changes by itself: it or a step whose output it reads ended otherwise than in the first. "" if it can."""
    for j in sorted({*chain(plain, k), *chain(again, k)}, reverse=True):
        a, c = plain[j], again[j]
        if failed(c) or c["code"] != a["code"]:
            return f"a second plain run{' of an earlier step' * (j != k)} " + ("is too slow" if c["code"] == "time" else f"ends with {c['code']}: {last(c)}")
    return ""


def partly(steps, k):
    """Why the published run of step k holds only in part, or a step whose output it reads."""
    found = []
    for j in chain(steps, k):
        r, which = steps[j], "an earlier step " * (j != k)
        found += [f"{which}{' '.join(own)} not filled in"] if (own := OWN.findall(r["args"])) else []
        found += [f"{which}ends with {r['code']} on the published files: {last(r)}"] if r["code"] else []
    return found


def verdict(block, k, name, changed):
    """(result, note) of one step under one correction. What reads the output of an earlier step is worth no more than that step."""
    plain, again = block["passes"]["plain"], block["passes"].get("again")
    new = block["passes"].get(name, plain)

    @functools.cache
    def one(k):
        a, b = plain[k], new[k]
        if a["code"] == "time":
            return "too slow", ""
        if failed(a):
            return "error", last(a)
        first = [one(j) for j in sorted({*a["first"], *b["first"]})]      # a step that breaks off on one of the two may leave no file there
        for word in ("error", "too slow", "stops", "not known"):
            for result, note in first:
                if result == word and (word != "not known" or not changed & set(a["opened"])):
                    return word, note if note.startswith("an earlier step") else "an earlier step" + f": {note}" * bool(note)
        if not reached(plain, k, changed):
            return ("not known", "it starts another program") if a["other"] else ("not read", "")
        if b["code"] == "time":
            return "too slow", "on the corrected inputs only"
        why = unlike(plain, again, k) if again else ""
        if why and (b["code"] != a["code"] or moved(a, b, None)):  # what differs can change by itself, and the second plain run does not tell
            return "not known", why
        if failed(b) or a["code"] == 0 != b["code"]:
            return "stops", last(b)
        change = moved(a, b, again and again[k])
        if b["code"] != a["code"] or change:
            return "differs", difference(a, b)[1]
        if change is None:
            return "not known", "two plain runs do not have as many lines"
        if again and not why and gave(a) and not share(a, again[k]):
            return "not known", "no line is the same in two plain runs"
        if not reached(new, k, changed):                           # it may have kept what it read in the plain run
            return "not known", "it opened no corrected file in the corrected run"
        return "same", ""
    return one(k)


def results(work, name):
    """One row for each command. In two blocks it counts as stops or differs, else as same, else as untested."""
    changed, rows = set(json.loads((work / "changed.json").read_text())[name]), {}
    real = set(json.loads((work / "inputs.json").read_text()))     # programs also try names that are not there
    rank = ("same", "differs", "stops")
    for f in sorted((work / "runs").glob("*.json")):
        block = json.loads(f.read_text())
        for k, s in enumerate(block["steps"]):
            if s["id"] is None or name not in block["done"]:
                continue
            plain = block["passes"]["plain"]
            a, half = plain[k], partly(plain, k)
            result, note = verdict(block, k, name, changed)
            if result == "same":
                half += ["what changes between two plain runs is not compared"] * moved(a, block["passes"].get(name, plain)[k], None)
                half += [f"it gives no text, only its exit code and last words are compared: {last(a)}".removesuffix(": ")] * (not gave(a))
            if result in (*rank, "not read") and half:
                note = "; ".join([f"partly tested: {', '.join(half)}", *[note] * bool(note)])
            row = dict(program=s["program"], arguments=a["args"], result=result, note=note, opened=" ".join(Path(x).name for x in a["opened"] if x in real),
                       page=block["page"], seconds=a["sec"], file=f.name, step=k)
            key = row["program"], row["arguments"]
            if key not in rows or (rank.index(result) if result in rank else -1) > (rank.index(rows[key]["result"]) if rows[key]["result"] in rank else -1):
                rows[key] = row
    return [rows[k] for k in sorted(rows)]


def table(work, name, out=None):
    rows = results(work, name)
    half = sum(r["note"].startswith("partly tested") for r in rows)
    print(f"{name}: {len(rows)} commands,", ", ".join(f"{n} {k}" for k, n in Counter(r["result"] for r in rows).most_common()) + f"; {half} only partly tested" * bool(half))
    for r in rows:
        if r["result"] in ("differs", "stops"):
            print(f'  {r["result"]:8}{r["program"]} {r["arguments"]}' + (f'  [{r["note"]}]' if r["note"] else ""))
    if out:
        with open(out, "w", newline="") as f:
            w = csv.DictWriter(f, ("program", "arguments", "result", "note", "opened", "page"), extrasaction="ignore", lineterminator="\n")
            w.writeheader()
            w.writerows(rows)


def show(work, name, part):
    for r in results(work, name):
        if part in r["program"] and r["result"] in ("differs", "stops"):
            passes = json.loads((work / "runs" / r["file"]).read_text())["passes"]
            print("##", r["program"], r["arguments"], "|", r["result"], r["note"])
            print("\n".join(difference(passes["plain"][r["step"]], passes[name][r["step"]])[0]))


def main():
    if sys.argv[1:2] == ["--child"]:
        return child(*sys.argv[2:])
    if sys.version_info < (3, 11):
        sys.exit("Python 3.11 or later is needed")
    words, option = sys.argv[1:], dict(reads="", only="", limit="120", jobs="4")
    unfenced = "--unfenced" in words
    words = [w for w in words if w != "--unfenced"]
    for k in option:
        if f"--{k}" in words[:-1]:
            i = words.index(f"--{k}")
            option[k], words = words[i + 1], words[:i] + words[i + 2:]
    what, rest = (words[:1] or [""])[0], words[1:]
    if what == "list" and not rest:
        programs, wanted, alone = chosen(option["reads"], option["only"])
        for n, k in enumerate(blocks(wanted, programs)[1]):
            print(n, *k)
        print(f"no command in a page: {len(alone)} programs", *alone, sep="\n  ")
    elif what == "run" and len(rest) > 2 and all(re.match(r"[\w-]+=.", x) for x in rest[2:]):
        fixes = {k: Path(v).resolve() for k, v in (x.split("=", 1) for x in rest[2:])}
        if {"plain", "again"} & set(fixes) or not all(p.is_dir() for p in fixes.values()):
            sys.exit("a FOLDER is missing, or a correction is called plain or again")
        fence = sys.platform == "darwin" and subprocess.run(["/usr/bin/sandbox-exec", "-p", FENCE % "/tmp", "/usr/bin/true"], capture_output=True).returncode == 0
        if not fence and not unfenced:
            sys.exit("Nothing keeps the programs from the network and from your files here. Use a container and add --unfenced.")
        run(Path(rest[0]).resolve(), Path(rest[1]).resolve(), fixes, option["reads"], option["only"], float(option["limit"]), int(option["jobs"]))
        for name in fixes:
            table(Path(rest[0]), name)
    elif what == "table" and len(rest) in (2, 3):
        table(Path(rest[0]), *rest[1:])
    elif what == "show" and len(rest) == 3:
        show(Path(rest[0]), *rest[1:])
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main()
