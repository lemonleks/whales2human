"""Run T-3944's search unchanged at HAT2018-501. Start in the root of the repository.

    python3 experiments/hatteras-beginnings/run.py check CLICKS
    python3 experiments/hatteras-beginnings/run.py guides
    python3 experiments/hatteras-beginnings/run.py pick  CLICKS WORK
    python3 experiments/hatteras-beginnings/run.py cut   WORK JOBS
    python3 experiments/hatteras-beginnings/run.py search CLICKS WORK OUT JOBS
    python3 experiments/hatteras-beginnings/run.py around CLICKS OUT

CLICKS holds HAT2018-501.parquet. WORK is a folder outside the repository for the cut sound.
OUT receives odd/ and even/ with the tables of gate.py, beside.py, other.py and near.py.

check stops if any data or program pin of inputs.sha256 differs. It skips the two guides, which no program reads.
guides compares those two pins with the text at the main revision the plan was based on (needs git history)."""
import csv, gzip, hashlib, json, multiprocessing, pathlib, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "turn-to-starter")]
import train
train.RECORDER = "HAT2018-501"
import gate, beside, near, other, inputs

NAME = "HAT2018-501"
SOUND = "adeon/audio/hat/adeon_hat_amar501.1-2-3-4.16/audio/"
for m in (gate, beside, near):
    m.NAME = NAME
gate.SOUND = SOUND
HALVES = ("even", "odd")
HOSTS = 75
GUIDES = ("tools/whale-minutes.md", "tools/whale-north.md")
PINNED_AT = "8eceb7bbb24ce91930b75a7c737e2b0a26f79d09"


def pins():
    return [line.split("  ") for line in (HERE / "inputs.sha256").read_text().splitlines()]


def guides():
    for digest, path in pins():
        if path not in GUIDES: continue
        old = subprocess.run(["git", "show", f"{PINNED_AT}:{path}"], capture_output=True)
        if old.returncode: sys.exit(f"revision {PINNED_AT} is not in this clone; fetch it to check {path}")
        if hashlib.sha256(old.stdout).hexdigest() != digest: sys.exit(f"guide differs at {PINNED_AT}: {path}")
        now = hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()
        print(f"{path} as pinned at {PINNED_AT[:10]};", "unchanged here" if now == digest else f"edited since, now {now}")


def check(clicks):
    for digest, path in pins():
        if path in GUIDES: continue
        p = pathlib.Path(clicks) / path[7:] if path.startswith("CLICKS/") else pathlib.Path(path)
        if hashlib.sha256(p.read_bytes()).hexdigest() != digest:
            sys.exit(f"changed input: {path}")
    row = next(r for r in csv.DictReader(open("experiments/start-stop/inputs.csv")) if r["recorder"] == NAME)
    wanted = [x.split()[1] for x in gzip.open("experiments/start-stop/inputs-recordings.txt.gz", "rt") if x.split()[0] == NAME]
    n, size, h, missing = inputs.digest(row["folder"], wanted)
    if (str(n), str(size), h, missing) != (row["files"], row["bytes"], row["sha256_of_name_md5_size"], 0):
        sys.exit("the archive listing changed")
    print("inputs as in the plan;", n, "files in the archive listing")


def pick(clicks, work):
    work = pathlib.Path(work); work.mkdir(parents=True, exist_ok=True)
    for h in HALVES:
        gate.pick(clicks, "experiments/turn-to-starter/begin.csv.gz", h, HOSTS, work / f"{h}.json")


def cut(work, jobs):
    """Both pieces of each beginning in one download, cut exactly as gate.cut and other.cut do."""
    work = pathlib.Path(work)
    F = {k.split(".")[1]: v for k, v in inputs.listing(SOUND).items() if "." in k}
    for h in HALVES:
        L = json.load(open(work / f"{h}.json")); before, after = work / h, work / f"{h}-after"
        before.mkdir(exist_ok=True); after.mkdir(exist_ok=True); need = {}
        for r in L["beginnings"]:
            n, b = r["recording"], r["begin"]
            need.setdefault(n, []).append((f"b-{n}-{b:.2f}", b - 62, b + 1))
            need[n].append((f"../{h}-after/a-{n}-{b:.2f}", b - 2, b + 61))
        for r in L["donors"]:
            need.setdefault(r["recording"], []).append((f"d-{r['recording']}-{r['whale']}", r["start"] - 1, r["start"] + 61))
        todo = [(n, sorted(F[n], key=lambda f: not f[0].endswith(".flac"))[0], c, before) for n, c in sorted(need.items())]
        print(h, len(todo), "recordings", round(sum(j[1][2] for j in todo) / 1e9, 2), "GB", flush=True)
        for attempt in range(3):
            with multiprocessing.Pool(int(jobs)) as p:
                bad = [x for x in p.imap_unordered(gate.fetch, todo) if x]
            if not bad: break
            print("retrying", len(bad), bad[:3], flush=True)
        if bad: sys.exit(f"{len(bad)} recordings missing")
        with open(work / f"{h}-files.csv", "w") as f:
            w = csv.writer(f, lineterminator="\n"); w.writerow(["recording", "object", "md5", "bytes"])
            for n, (path, md5, size), *_ in todo: w.writerow([n, path, md5, size])


def around(clicks, out):
    """Clicks within 6 degrees of the mean direction in the 60 s before, counted as in marks.py."""
    from tracks import angle, recordings, unit
    C = {n: (t, u) for n, t, u, *_ in recordings(pathlib.Path(clicks), NAME)}
    out = pathlib.Path(out); out.mkdir(parents=True, exist_ok=True)
    with open(out / "around-mean.csv", "w") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(["recording", "begin", "clicks_before"])
        for k in gate.rows("experiments/turn-to-starter/begin.csv.gz"):
            if k["recorder"] != NAME: continue
            b = float(k["begin"]); t, u = C[k["recording"]]; q = (t >= b - 60.005) & (t < b - .005)
            w.writerow([k["recording"], k["begin"], int((angle(u[q], unit(float(k["bearing"]), float(k["height"]))) < 6).sum())])


def search(clicks, work, out, jobs):
    work, out = pathlib.Path(work), pathlib.Path(out)
    for h in HALVES:
        L, B, A, O = work / f"{h}.json", work / h, work / f"{h}-after", out / h
        O.mkdir(parents=True, exist_ok=True)
        if not (O / "beginnings.csv.gz").exists(): gate.run(clicks, L, B, O, jobs)
        print(h, "gate done", flush=True)
        if not (O / "near.csv.gz").exists(): near.run(clicks, L, B, O / "near.csv.gz", jobs)
        print(h, "near done", flush=True)
        if not (O / "beside.csv.gz").exists(): beside.run(clicks, L, B, O, jobs)
        print(h, "beside done", flush=True)
        if not (O / "rhythm.csv.gz").exists(): other.run(clicks, L, B, A, O, jobs)
        print(h, "other done", flush=True)


if __name__ == "__main__":
    steps = dict(check=check, guides=guides, pick=pick, cut=cut, search=search, around=around)
    if len(sys.argv) < 2 or sys.argv[1] not in steps: sys.exit(__doc__)
    steps[sys.argv[1]](*sys.argv[2:])
