"""Run one_host of T-3944's second program on 200 kept pairs and compare its finds at 5.8 dB with ours.

    python3 experiments/savannah-donors/second_check.py CLICKS WORK RESULTS [JOBS]"""
import csv, gzip, importlib.util, json, multiprocessing, os, pathlib, random, sys

HERE = pathlib.Path(__file__).resolve().parent
SOURCE = HERE.parent / "turn-to-starter" / "second" / "second.py"


def one(job):
    r = second.one_host(("sound", job[0], job[1], "donor"))
    return r["recording"], f"{r['donor']}-{r['whale']}", second.found(r[5.8])


def main(clicks, work, results, jobs=4):
    global second
    work = pathlib.Path(work).resolve(); base = work / "second"; base.mkdir(exist_ok=True)
    os.environ.update(CLICKS=str(pathlib.Path(clicks).resolve()), SOUND=str(work), OUT=str(base))
    text = SOURCE.read_text().replace('RECORDER = "BLE2018-384"', 'RECORDER = "SAV2019-679"')
    text = text.replace("REPO = pathlib.Path(__file__).resolve().parents[2]", f"REPO = pathlib.Path({str(HERE.parent)!r})")
    copy = base / "second_sav2019.py"; copy.write_text(text)
    spec = importlib.util.spec_from_file_location("second_sav2019", copy)
    second = importlib.util.module_from_spec(spec); spec.loader.exec_module(second)

    L = json.load(open(work / "crossed.json"))
    hosts = {h["recording"]: h for h in L["hosts"]}; donors = {f"{d['recording']}-{d['whale']}": d for d in L["donors"]}
    ours = {(r["recording"], r["donor"]): float(r["score"]) >= 3.6 and float(r["off"]) <= 5
            for r in csv.DictReader(gzip.open(pathlib.Path(results) / "pairs.csv.gz", "rt")) if not r["excluded"]}
    chosen = random.Random(20261230).sample(sorted(ours), 200)
    with multiprocessing.get_context("fork").Pool(int(jobs)) as pool:
        got = pool.map(one, [(hosts[h], donors[d]) for h, d in chosen], chunksize=2)
    both = [(ours[h, d], f) for h, d, f in got]
    print(f"{len(both)} pairs at 5.8 dB: finds ours {sum(a for a, _ in both)}, second program {sum(b for _, b in both)}, agree {sum(a == b for a, b in both)}, "
          f"only ours {sum(a and not b for a, b in both)}, only second {sum(b and not a for a, b in both)}")


if __name__ == "__main__":
    main(*sys.argv[1:])
