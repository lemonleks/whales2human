"""The inputs of the rerun: python3 fetch.py inputs.tsv D FIXED. Every file is compared with its published SHA-256. The coda tables come under all names that the commands use,
in FIXED with the rows of one coda made alike (tools/coda_pairs.py)."""
import collections, concurrent.futures, csv, os, pathlib, subprocess, sys, time

sys.path.insert(0, "tools")
import originals as o

lines, D, fixed = sys.argv[1], pathlib.Path(sys.argv[2]), pathlib.Path(sys.argv[3])
names, url = collections.defaultdict(list), {}
for h, name, _, u in csv.reader(open(lines), delimiter="\t"):
    names[h].append(name)
    url[h] = u


def one(h):
    path = D / names[h][0]
    if path.is_file() and o.digest(path) == h:
        for n in names[h][1:]:
            (D / n).parent.mkdir(parents=True, exist_ok=True)
            if not (D / n).exists():
                os.link(path, D / n)
        return h, "", 0
    for wait in (0, 20, 90):
        time.sleep(wait)
        try:
            part, seen, size = o.fetch(url[h], path)
        except Exception as e:
            why = repr(e)[:90]
            continue
        if seen != h:
            part.unlink()
            return h, "another file", 0
        part.replace(path)
        for n in names[h][1:]:
            (D / n).parent.mkdir(parents=True, exist_ok=True)
            if not (D / n).exists():
                os.link(path, D / n)
        return h, "", size
    return h, why, 0


by = collections.defaultdict(list)
for h in names:
    by[url[h].split("/")[2]].append(h)
order = [h for row in __import__("itertools").zip_longest(*by.values()) for h in row if h]
bad, total = [], 0
with concurrent.futures.ThreadPoolExecutor(10) as ex:
    for h, why, size in ex.map(one, order):
        total += size
        if why:
            bad.append(f"{names[h][0]}  {why}  {url[h][:100]}")
print(len(order) - len(bad), "of", len(order), "files,", round(total / 1e9, 2), "GB. Not here:", *bad, sep="\n  ")
TABLES = {
    "17b37605": "S19A/dswp-2014-2016-retagged-maor-2025.csv S19A/retag.csv S19A/retagged.csv S19A/roles.csv S19A/s19a.csv S19A.csv retag.csv retagged.csv retagged/codas.csv retagged/dswp-2014-2016-retagged-maor-2025.csv dswp-2014-2016-retagged-maor-2025.csv S14/dswp-2014-2016-retagged-maor-2025.csv inputs/S19A/roles.csv Assayag/roles.csv assayag.csv vowel/dswp-2014-2016-retagged-maor-2025.csv S01/retag.csv",
    "1856c8bf": "S01/sperm-whale-dialogues.csv sperm-whale-dialogues.csv S01.csv dialogues.csv",
    "53dd44fb": "S01/DominicaCodas.csv DominicaCodas.csv dominica.csv",
    "96bbf264": "S02/pacific_coda_data.csv S02.csv pacific_coda_data.csv",
}
for short, more in TABLES.items():
    h = next(h for h in names if h.startswith(short))
    here = D / names[h][0]
    every = sorted({*names[h], *more.split()})
    for n in every:
        (D / n).parent.mkdir(parents=True, exist_ok=True)
        if not (D / n).exists():
            os.link(here, D / n)
        assert o.digest(D / n) == h, n
    if short != "96bbf264":
        alike = pathlib.Path("/tmp") / short
        subprocess.run([sys.executable, "tools/coda_pairs.py", "alike", here, alike], check=True)
        for n in every:
            (fixed / n).parent.mkdir(parents=True, exist_ok=True)
            (fixed / n).write_bytes(alike.read_bytes())
for h, ns in names.items():  # commands that take the whole folder of the movement records
    n = ns[0].split("/")[-1]
    if "prh" in n and n.startswith("sw") and (D / ns[0]).exists():
        for folder in ("S06", "S06-depth"):
            (D / folder).mkdir(exist_ok=True)
            if not (D / folder / n).exists():
                os.link(D / ns[0], D / folder / n)
print(sum(p.is_file() for p in D.rglob("*")), "names,", sum(p.is_file() for p in fixed.rglob("*")), "of them corrected")
