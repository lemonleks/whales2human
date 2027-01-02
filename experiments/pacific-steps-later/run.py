#!/usr/bin/env python3
"""Run the studies of plan.md on S02 and on copies without its coarsely timed rows, and put every number into one CSV.

  python3 -I run.py run INPUTS WORK [--jobs 4] [--only STUDY ...]    five tables, then sham3..sham20 for the studies that move
  python3 -I run.py table WORK OUT.csv [HAND.csv]                    every study and every compared statistic
  python3 -I run.py lines WORK                                       the changed lines of the text studies, to read by hand
  python3 -I run.py --self-test                                      invented rows only

INPUTS holds the five files of plan.md under any name; they are found by SHA-256. WORK is a new folder outside the checkout. HAND.csv
(study, copy, changes, note) is the verdict of each text study as read by hand. The copies come from coarse.py of T-3399 and the masking
of hashes and sizes from tools/rerun.py (T-2643); the programs of the studies run unchanged. Needs numpy and scipy.
"""
import csv, hashlib, json, os, re, shutil, subprocess, sys, tempfile, time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "experiments" / "pacific-steps")]
import coarse  # noqa: E402
import rerun  # noqa: E402

LIMIT = 600
FIRST_FIVE = ("plain", "without", "loose", "sham1", "sham2")
MORE = tuple(f"sham{n}" for n in range(3, 21))
# role: (SHA-256, the names under which the programs ask for it)
FILES = {
    "S02": ("96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf", ["pacific_coda_data.csv", "S02/pacific_coda_data.csv"]),
    "S782M": ("67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71", ["med.csv", "S782M/data_MedSpermWhales_AnalysedCodas.csv"]),
    "S01": ("53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45", ["DominicaCodas.csv", "S01/DominicaCodas.csv"]),
    "S03": ("7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d", ["s03_galapagos_2023.csv", "codasp.galapagos.20260423.csv", "S03/codasp.galapagos.20260423.csv"]),
    "S19A": ("17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856", ["S19A.csv", "dswp-2014-2016-retagged-maor-2025.csv", "S19A/dswp-2014-2016-retagged-maor-2025.csv"]),
}
SMALL = ["cross-ocean-coda-click-count-vs-tempo-cv", "cross-ocean-coda-duration-skewness", "cross-ocean-coda-final-ici-share-vs-nclicks", "cross-ocean-coda-final-lengthening", "cross-ocean-coda-first-ici-share-vs-nclicks", "cross-ocean-coda-first-vs-second-ici", "cross-ocean-coda-half-pace-ratio", "cross-ocean-coda-interior-cv-vs-duration", "cross-ocean-coda-interior-step-asymmetry", "cross-ocean-coda-max-ici-position", "cross-ocean-coda-penultimate-vs-final-ici", "cross-ocean-even-coda-first-vs-last-var", "cross-ocean-seq-duration-lag1-perm", "cross-ocean-seq-ici-last-lag1-perm", "cross-ocean-seq-ici1-lag1-perm", "cross-ocean-seq-mean-ici-lag1-perm", "cross-ocean-seq-nclicks-lag1-perm", "s02-4click-cv-vs-duration", "s02-4click-ici2-vs-ici1-ratio", "s02-4click-ici21-vs-dur", "s02-4click-ici3-vs-ici2-ratio", "s02-4click-ici31-vs-dur", "s02-4click-ici32-vs-dur", "s02-4click-last-vs-first-ici-ratio", "s02-5click-cv-vs-duration", "s02-5click-edge-vs-interior-ratio", "s02-5click-ici2-vs-ici1-ratio", "s02-5click-ici21-vs-dur", "s02-5click-ici3-vs-ici2-ratio", "s02-5click-ici32-vs-dur", "s02-5click-ici4-vs-ici3-ratio", "s02-5click-ici41-vs-dur", "s02-5click-ici43-vs-dur", "s02-5click-last-vs-first-ici-ratio", "s02-6click-cv-vs-duration", "s02-6click-edge-vs-interior-ratio", "s02-6click-ici2-vs-ici1-ratio", "s02-6click-ici21-vs-dur", "s02-6click-ici3-vs-ici2-ratio", "s02-6click-ici32-vs-dur", "s02-6click-ici4-vs-ici3-ratio", "s02-6click-ici43-vs-dur", "s02-6click-ici51-vs-dur", "s02-6click-ici54-vs-dur", "s02-6click-last-vs-first-ici-ratio", "s02-7click-cv-vs-duration", "s02-7click-edge-vs-interior-ratio", "s02-7click-ici2-vs-ici1-ratio", "s02-7click-ici3-vs-ici2-ratio", "s02-7click-ici4-vs-ici3-ratio", "s02-7click-ici5-vs-ici4-ratio", "s02-7click-ici61-vs-dur", "s02-7click-ici65-vs-dur", "s02-8click-cv-vs-duration", "s02-8click-ici71-vs-dur", "s02-final-ici-share-vs-duration", "s02-final-step-ratio-vs-duration", "s02-ici-cv-vs-nclicks", "s02-ici1-share-vs-duration", "s02-nclicks-vs-mean-ici"]
OTHER = ["blake-calls", "clock-bound", "coda-click-count-transitions", "gap-contrast", "gap-factorization", "pacadj", "pacific-overlap-lock", "recheck-nearby-clan-contrasts", "recheck-pacific-identity-placement", "recheck-s02-local-tempo-scale", "step-mixture", "t2018-circularity"]
BESIDE = ["whale-minutes", "adeon", "adeon-onsets", "coda-listeners", "pacific-clock", "pacific-steps", "pacific-steps-later"]  # imported or read by those above
JSON_STUDIES = SMALL + ["coda-click-count-transitions"]


def commands(study):
    """(program, words) in order. {D} the inputs, {P} S02, {M} S01, {T} times.csv, {O} a folder for outputs."""
    p = f"experiments/{study}/"
    if study in SMALL:
        option = "--json-in" if "--json-in" in (ROOT / p / "check.py").read_text() else "--score-json"
        more = [("s02_sensitivity.py", "--data-dir {D}")] if (ROOT / p / "s02_sensitivity.py").exists() else []
        all_ = [("score.py", "--data-dir {D} --json-out {O}/score.json"), ("check.py", "--data-dir {D} " + option + " {O}/score.json")] + more
    else:
        all_ = {
            "blake-calls": [("after.py", "{D}/DominicaCodas.csv {P} experiments/coda-listeners/blake-codas.csv")],
            "clock-bound": [("score.py", "{P} {T}"), ("verify.py", "{P} {T} --decimal"), ("verify.py", "{P} {T} --float")],
            "coda-click-count-transitions": [("score.py", "--data-dir {D} --out {O}/score.json"), ("check.py", "--data-dir {D} --results {O}/score.json")],
            "gap-contrast": [("audit.py", "{P} {M}"), ("audit.py", "{P} {M} --posthoc"), ("check.py", "{P} {M}")],
            "gap-factorization": [("factor.py", "{P} {M} --cells {O}/cells.jsonl"), ("precision.py", "{P} {M}")],
            "pacadj": [(f"{s}.py", "{P} {T}") for s in ("verify", "support", "score", "review")],
            "pacific-overlap-lock": [("../pacific-steps-later/run.py", "overlap {D}"), ("recount.py", "")],
            "recheck-nearby-clan-contrasts": [("score.py", "{P}"), ("check.py", "{P}")],
            "recheck-pacific-identity-placement": [("score.py", "{P}"), ("check.py", "{P}")],
            "recheck-s02-local-tempo-scale": [("score.py", "{P} --private-cases {O}/cases.json"), ("check.py", "{P} --compare-private-cases {O}/cases.json"),
                                              ("review_checks.py", "{P} {O}/cases.json")],
            "step-mixture": [("fit.py", "{P} {M} {O}/fit"), ("sign.py", "{P} {M}"), ("census.py", "S02 {P} {O}/fit"), ("census.py", "S01 {M} {O}/fit"), ("pairing.py", "{P} {M} {O}/fit")],
            "t2018-circularity": [("score.py", "{P}"), ("check.py", "{P}")],
        }[study]
    return [(p + program, words) for program, words in all_]


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def find(inputs):
    have = {}
    for d, _, files in os.walk(inputs, followlinks=True):
        for f in files:
            have.setdefault(digest(Path(d, f)), Path(d, f))
    if missing := [role for role, (h, _) in FILES.items() if h not in have]:
        sys.exit(f"INPUTS lacks: {', '.join(missing)}")
    return {role: have[h] for role, (h, _) in FILES.items()}


def renumbered(times, keep, out):
    """times.csv of T-4403 names rows of S02 by their number, from 1 below the header. Drop those of rows left out and renumber the rest."""
    new, n = {}, 0
    for old, kept in enumerate(keep, 1):
        if kept:
            n += 1
            new[old] = n
    with open(times, newline="") as f:
        r = csv.DictReader(f)
        rows, names = list(r), r.fieldnames
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, names, lineterminator="\n")
        w.writeheader()
        w.writerows(x | {"row": new[int(x["row"])]} for x in rows if int(x["row"]) in new)


def kept(original, copy):
    """Which rows of S02 are in a copy that only leaves rows out."""
    a, b = coarse.read(original)[1], coarse.read(copy)[1]
    out, k = [], 0
    for row in a:
        here = k < len(b) and b[k] == row
        out.append(here)
        k += here
    assert k == len(b), "the copy is not the original with rows left out"
    return out


def table(work, kind, files, times):
    """The folder of inputs for one copy, and the file that tells the child process which hashes and sizes to answer with."""
    root, hashes = work / "in" / kind, work / f"{kind}.hashes"
    if hashes.exists():
        return
    shutil.rmtree(root, ignore_errors=True)
    changed = {}
    for role, (_, names) in [*FILES.items(), ("times", (None, ["times.csv"]))]:
        plain = times if role == "times" else files[role]
        for name in names:
            to = root / name
            to.parent.mkdir(parents=True, exist_ok=True)
            if kind != "plain" and role == "S02":
                coarse.write(plain, to, kind)
            elif kind not in ("plain", "loose") and role == "times":
                renumbered(plain, kept(files["S02"], root / "pacific_coda_data.csv"), to)
            else:
                shutil.copyfile(plain, to)
                continue
            changed[name] = (plain, to)
    rerun.save(hashes, rerun.answers(root, changed))


def checkout(work, kind):
    """A copy of the programs for one table, so that what they write stays apart."""
    to = work / "repo" / kind
    if (to / ".whole").exists():
        return to
    shutil.rmtree(to, ignore_errors=True)
    wanted = set(SMALL + OTHER + BESIDE)
    names = subprocess.run(["git", "ls-files", "-z", "tools", "experiments"], cwd=ROOT, capture_output=True, text=True, check=True).stdout.split("\0")
    for name in filter(None, names):
        part = name.split("/")
        if (part[0] == "tools" and name.endswith((".py", ".csv"))) or (part[0] == "experiments" and (len(part) == 2 and name.endswith(".py") or len(part) > 2 and part[1] in wanted)):
            (to / name).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / name, to / name)
    (to / ".whole").touch()
    return to


def study_on(work, study, kind, fenced=True):
    """Run the commands of one study on one table and keep what they print and write."""
    record = work / "runs" / study / f"{kind}.json"
    if record.exists():
        return
    repo, out = checkout(work, kind), work / "out" / kind / study
    out.mkdir(parents=True, exist_ok=True)
    folder = repo / "experiments" / study
    before = {f: digest(f) for f in folder.rglob("*") if f.is_file()} if folder.is_dir() else {}
    data, steps = work / "in" / kind, []
    for program, words in commands(study):
        words = [w.format(D=data, P=data / "pacific_coda_data.csv", M=data / "DominicaCodas.csv", T=data / "times.csv", O=out) for w in words.split()]
        log = out / "opened.log"
        log.write_text("")
        command = [sys.executable, "-P", "-s", "-B", str(ROOT / "tools" / "rerun.py"), "--child", str(log), str(work / f"{kind}.hashes"), str(repo / program), *words]
        if fenced and sys.platform == "darwin":
            command = ["/usr/bin/sandbox-exec", "-p", rerun.FENCE % work, *command]
        env = dict(PATH="/usr/bin:/bin", HOME=str(out), TMPDIR=str(out), OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", VECLIB_MAXIMUM_THREADS="1",
                   LANG="en_US.UTF-8", MPLBACKEND="Agg", PYTHONHASHSEED="0")
        start = time.time()
        try:
            r = subprocess.run(command, cwd=repo, env=env, capture_output=True, text=True, errors="replace", timeout=LIMIT)
            code, said, wrong = r.returncode, r.stdout, r.stderr
        except subprocess.TimeoutExpired:
            code, said, wrong = "time", "", ""
        steps.append(dict(program=program, code=code, seconds=round(time.time() - start, 1), out=said.replace(str(work), "W"), err=wrong.replace(str(work), "W")[-2000:]))
    written = {f: None for f in out.rglob("*") if f.is_file() and f.name != "opened.log"}
    written.update({f: None for f in folder.rglob("*") if f.is_file() and f.suffix != ".pyc" and before.get(f) != digest(f)} if folder.is_dir() else {})
    files = {f.name: f.read_text(errors="replace").replace(str(work), "W") for f in written if f.stat().st_size < 2e7}
    record.parent.mkdir(parents=True, exist_ok=True)
    rerun.save(record, dict(study=study, kind=kind, steps=steps, files=files))
    print(study, kind, [s["code"] for s in steps], flush=True)


def overlap(data):
    """pacific-overlap-lock: the Pacific part of its score.py, unchanged, written where its recount.py reads it. Runs inside the copy."""
    import importlib.util
    folder = HERE.parent / "pacific-overlap-lock"
    spec = importlib.util.spec_from_file_location("overlap_score", folder / "score.py")
    score = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(score)
    loaded = score.load_pacific(str(Path(data, "times.csv")), str(Path(data, "pacific_coda_data.csv")))
    days = score.score_pacific(loaded[0])[0]
    with open(folder / "pacific_days.csv", "w", newline="") as f:
        w = csv.DictWriter(f, list(days[0]))
        w.writeheader()
        w.writerows(days)


# ---- reading

def flat(x, at=""):
    if isinstance(x, dict):
        for k, v in x.items():
            yield from flat(v, f"{at}.{k}" if at else str(k))
    elif isinstance(x, list):
        for k, v in enumerate(x):
            yield from flat(v, f"{at}.{k}")
    else:
        yield at, x


def kind_of(path):
    """verdict, p, statistic or other, by the name of the field (plan.md)."""
    parts = path.split(".")
    name = next(p for p in reversed(parts) if not p.isdigit())
    if name.startswith("verdict"):
        return "verdict"
    if any(p.startswith("ci") for p in parts):
        return "other"
    return "p" if name.startswith("p") else "statistic"


def limits(source):
    """Every constant against which a program compares a p, assert lines aside. .01 if there is none."""
    text = "\n".join(line for line in source.splitlines() if not line.lstrip().startswith("assert"))
    return sorted({float(x) for x in re.findall(r"""\bp(?:_\w+)?["'\]\)]*\s*(?:<=|<|>=|>)\s*(0?\.\d+)""", text)}) or [0.01]


def moves(path, a, b, at_limits):
    """What moves between the value a on the published table and b on a copy: verdict, sign, limit L, gone, number, or nothing."""
    if a == b:
        return []
    kind = kind_of(path)
    if kind == "verdict":
        return ["verdict"]
    number = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)
    if number(a) and (b is None or b == ""):
        return ["gone"]
    if not (number(a) and number(b)):
        return ["number"]
    found = []
    if kind == "p" and isinstance(a + b, float):
        found = [f"limit {L:g}" for L in at_limits if (a <= L) != (b <= L)]
    elif kind == "statistic" and isinstance(a, float) and a * b < 0 and max(abs(a), abs(b)) > 1e-4:
        found = ["sign"]
    return found or ["number"]


def values(record):
    """{path: value} of the JSON that a study has written, or None if a command did not end well."""
    main = record["steps"][0]
    name = "score.json" if "score.json" in record["files"] else None
    if main["code"] != 0 or not name:
        return None
    return dict(flat(json.loads(record["files"][name])))


def published(study):
    for part in ("current", "failed"):
        page = ROOT / "theories" / part / f"{study}.md"
        if page.exists():
            text = page.read_text()
            if m := re.search(r"NOT_SUPPORTED|EXPLORATORY_SIGNAL|SUPPORTED", text):
                return m[0]
            if "Exploratory descriptive pattern" in text:     # the five lag-1 pages give their verdict, EXPLORATORY_SIGNAL, in these words
                return "EXPLORATORY_SIGNAL"
    return ""


def load(work, study, kind):
    f = work / "runs" / study / f"{kind}.json"
    return json.loads(f.read_text()) if f.exists() else None


def compare(a, b, at_limits):
    """{(path, what): (a, b)} for every path where something moves."""
    return {(path, what): (a.get(path), b.get(path)) for path in a.keys() | b.keys() for what in moves(path, a.get(path), b.get(path), at_limits)}


def read_json(work, study):
    """Rows for the CSV, the class, and what moved on without or loose."""
    at = limits((ROOT / "experiments" / study / "score.py").read_text())
    got = {k: (r and values(r)) for k in FIRST_FIVE + MORE for r in [load(work, study, k)]}
    plain = got["plain"]
    if plain is None:
        return [], "not tested", []
    said = next((v for p, v in plain.items() if p == "verdict"), "")
    if study in SMALL and said != published(study):
        return [], "not reproduced", []
    if got["without"] is None or got["loose"] is None:
        return [], "not tested", []
    delta = {k: compare(plain, v, at) for k, v in got.items() if v is not None and k != "plain"}
    notable = sorted({key for k in ("without", "loose") for key in delta[k] if key[1] != "number"})
    verdict = lambda k: any(w == "verdict" for _, w in delta.get(k, {}))
    changed = any(w in ("number", "sign", "gone", "verdict") or w.startswith("limit") for k in ("without", "loose") for _, w in delta[k])
    if verdict("without") or verdict("loose"):
        shams = [k for k in ("sham1", "sham2") if k not in delta]
        group = "not tested" if shams else "2" if verdict("sham1") or verdict("sham2") else "1"
    else:
        group = "3" if changed else "4"
    rows = []
    made = [k for k in MORE + ("sham1", "sham2") if k in delta]
    for path in plain:
        here = [f"{k}: {w}" for k in ("without", "loose") for p, w in delta[k] if p == path and w != "number"]
        again = {w: f"{sum((path, w) in delta[k] for k in made)}/{len(made)}" for p, w in notable if p == path}
        rows.append(dict(study=study, statistic=path, **{k: got[k].get(path, "") if got[k] is not None else "not tested" for k in FIRST_FIVE},
                         moves="; ".join(sorted(here)), same_on_shams="; ".join(f"{w} {n}" for w, n in sorted(again.items())), **{"class": group}))
    return rows, group, notable


def text_of(record):
    return dict(out="\n".join(s["out"] for s in record["steps"]), files=record["files"])


def read_text(work, study, hand):
    """A study that prints text: flagged lines for the reader, the class from HAND.csv where a verdict line is flagged."""
    got = {k: load(work, study, k) for k in FIRST_FIVE + MORE}
    fine = lambda r: r is not None and r["steps"][0]["code"] == 0
    if not fine(got["plain"]):
        return "not tested", {}, {}
    delta = {k: rerun.difference(text_of(got["plain"]), text_of(r)) for k, r in got.items() if k != "plain" and r is not None}
    codes = {k: [s["code"] for s in r["steps"]] for k, r in got.items() if r is not None}
    if not all(fine(got[k]) or got[k] and got[k]["steps"][0]["code"] != "time" for k in ("without", "loose")):
        return "not tested", delta, codes
    flagged = any(delta[k][1] or codes[k] != codes["plain"] for k in ("without", "loose"))
    if not flagged:
        moved = any(rerun.moved(text_of(got["plain"]), text_of(got[k]), None) for k in ("without", "loose"))
        return "3" if moved else "4", delta, codes
    read = {k: hand.get((study, k)) for k in ("without", "loose", "sham1", "sham2")}
    if any(read[k] is None for k in ("without", "loose")):
        return "to read", delta, codes
    if "yes" not in (read["without"], read["loose"]):
        return "3", delta, codes
    if any(read[k] is None for k in ("sham1", "sham2")):
        return "to read", delta, codes
    return "2" if "yes" in (read["sham1"], read["sham2"]) else "1", delta, codes


def make_table(work, out, hand_file=None):
    hand = {}
    if hand_file:
        with open(hand_file, newline="") as f:
            hand = {(r["study"], r["copy"]): r["changes"] for r in csv.DictReader(f)}
    rows, groups = [], {}
    for study in JSON_STUDIES:
        some, groups[study], _ = read_json(work, study)
        rows += some or [dict(study=study, statistic="", **{"class": groups[study]})]
    for study in OTHER:
        if study in JSON_STUDIES:
            continue
        groups[study], delta, codes = read_text(work, study, hand)
        rows.append(dict(study=study, statistic="printed text", **{k: "" if k not in codes else " ".join(map(str, codes[k])) if k == "plain" else
                         (delta[k][1] or ("same" if not delta[k][0] else "number")) for k in FIRST_FIVE},
                         moves="; ".join(f"{k}: {hand[study, k]}" for k in ("without", "loose") if (study, k) in hand), **{"class": groups[study]}))
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, ("study", "statistic", *FIRST_FIVE, "moves", "same_on_shams", "class"), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    count = defaultdict(int)
    for g in groups.values():
        count[g] += 1
    tested = sum(count[g] for g in "1234")
    print(f"{len(groups)} studies, {tested} tested ({100 * tested / len(groups):.0f}%):", ", ".join(f"class {g}: {n}" if g in "1234" else f"{g}: {n}" for g, n in sorted(count.items())))


def run(inputs, work, jobs, only):
    work.mkdir(parents=True, exist_ok=True)
    files, times = find(inputs), ROOT / "experiments" / "pacific-clock" / "times.csv"
    studies = [s for s in SMALL + OTHER if not only or s in only]

    def all_on(kinds, some):
        for kind in kinds:                      # tables and copies first, one at a time
            table(work, kind, files, times)
            checkout(work, kind)
        with ThreadPoolExecutor(jobs) as pool:
            list(pool.map(lambda x: study_on(work, *x), [(s, k) for s in some for k in kinds]))

    all_on(FIRST_FIVE, studies)
    move = []
    for s in studies:
        if s in JSON_STUDIES:
            if read_json(work, s)[2]:
                move.append(s)
        elif read_text(work, s, {})[0] == "to read":
            move.append(s)
    print("sham3..sham20 for:", *move)
    all_on(MORE, move)


def lines(work):
    for study in OTHER:
        if study in JSON_STUDIES:
            continue
        group, delta, codes = read_text(work, study, {})
        if group == "to read":
            for k in ("without", "loose", "sham1", "sham2"):
                if k in delta:
                    print(f"## {study} | {k} | exit {codes[k]} (plain {codes['plain']}) | {delta[k][1]}")
                    print("\n".join(delta[k][0]))


def self_test():
    sys.path.insert(0, str(HERE))
    import test_run
    test_run.main()


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["--self-test"]:
        self_test()
    elif a[:1] == ["overlap"] and len(a) == 2:
        overlap(a[1])
    elif a[:1] == ["run"] and len(a) >= 3:
        only = a[a.index("--only") + 1:] if "--only" in a else []
        jobs = int(a[a.index("--jobs") + 1]) if "--jobs" in a else 4
        run(Path(a[1]).resolve(), Path(a[2]).resolve(), jobs, only)
    elif a[:1] == ["table"] and len(a) in (3, 4):
        make_table(Path(a[1]).resolve(), a[2], a[3] if len(a) == 4 else None)
    elif a[:1] == ["lines"] and len(a) == 2:
        lines(Path(a[1]).resolve())
    else:
        sys.exit(__doc__)
