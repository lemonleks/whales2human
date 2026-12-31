"""Run T-3944's second program at JAX2020-495 and compare its finds with ours.

    python3 experiments/jacksonville-beginnings/second_check.py CLICKS WORK RESULTS

The second program is copied into WORK/second with only its recorder name changed.
The odd half has more than 100 beginnings, so its first 100 are searched. The even half has fewer than 100, so every even beginning is searched.
Hosts are left out."""
import csv, gzip, json, os, pathlib, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent
SOURCE = HERE.parent / "turn-to-starter" / "second" / "second.py"


def main(clicks, work, results):
    work, results = pathlib.Path(work).resolve(), pathlib.Path(results)
    base = work / "second"; sound, out = base / "sound", base / "out"
    sound.mkdir(parents=True, exist_ok=True); out.mkdir(exist_ok=True)
    for h in ("even", "odd"):
        L = json.load(open(work / f"{h}.json"))
        json.dump(dict(hosts=[], donors=[], beginnings=L["beginnings"][:100]), open(sound / f"{h}.json", "w"))
        for d in (h, f"{h}-after"):
            if not (sound / d).exists(): os.symlink(work / d, sound / d)
    text = SOURCE.read_text()
    text = text.replace('RECORDER = "BLE2018-384"', 'RECORDER = "JAX2020-495"')
    text = text.replace("REPO = pathlib.Path(__file__).resolve().parents[2]", f"REPO = pathlib.Path({str(HERE.parent)!r})")
    copy = base / "second_jax2020.py"; copy.write_text(text)
    env = os.environ | dict(CLICKS=str(pathlib.Path(clicks).resolve()), SOUND=str(sound), OUT=str(out))
    for args in (["search", "even"], ["search", "odd"], ["report"]):
        subprocess.run([sys.executable, str(copy), *args], env=env, check=True, stdout=subprocess.DEVNULL if args[0] == "report" else sys.stderr)
    ours = {}
    for h in ("even", "odd"):
        for r in csv.DictReader(gzip.open(results / h / "beginnings.csv.gz", "rt")):
            ours[r["recording"], "%.2f" % float(r["begin"]), r["turned"]] = float(r["score"]) >= 3.6 and float(r["off"]) <= 5
    theirs = list(csv.DictReader(open(out / "found.csv")))
    for name, keep in (("beginnings", lambda t: t == "0"), ("turned directions", lambda t: t != "0")):
        X = [r for r in theirs if keep(r["turned"])]
        both = [(ours[(r["recording"], r["begin"], r["turned"])], r["found"] == "1") for r in X if (r["recording"], r["begin"], r["turned"]) in ours]
        print(f"{name}: {len(X)} searched by the second program, {len(both)} also by ours; finds ours {sum(a for a, _ in both)}, second {sum(b for _, b in both)}, agree {sum(a == b for a, b in both)}")
        for r in X:
            k = (r["recording"], r["begin"], r["turned"])
            if k in ours and ours[k] != (r["found"] == "1"): print("   differ", *k)


if __name__ == "__main__":
    main(*sys.argv[1:])
