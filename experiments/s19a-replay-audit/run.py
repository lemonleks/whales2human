import os, sys, pathlib, subprocess as sp, hashlib, csv, json, re, concurrent.futures as cf

P = pathlib.Path
py = sys.executable
os.environ.update(OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1")
H = lambda f: hashlib.sha256(P(f).read_bytes()).hexdigest()
raw, dia = map(P, sys.argv[1:3])
assert H(raw).startswith("17b37605e56a21fb") and H(dia).startswith("1856c8bf915cc5ae")
assert sp.check_output([py, "-I", "find.py", raw, dia]) == P("rows.csv").read_bytes()
variants = ["original", "clicks", "both", "exact", "omit"]
for v in variants:
    d = P("inputs") / v
    d.mkdir(parents=True, exist_ok=True)
    p = d / "S19A.csv"
    if v == "original":
        p.write_bytes(raw.read_bytes())
    elif v == "omit":
        skip = {3608} | {int(x["line"]) for x in csv.DictReader(open("rows.csv"))}
        assert len(skip) == 77
        p.write_bytes(
            b"".join(
                x
                for i, x in enumerate(raw.read_bytes().splitlines(True), 1)
                if i not in skip
            )
        )
    else:
        sp.run(
            [py, "-I", "mend.py", raw, p]
            + {"both": [], "clicks": ["--clicks"], "exact": ["--s01", dia]}[v],
            check=True,
        )
    print(v, H(p), flush=True)


def run(t):
    f, v = t
    src = P("src") / f
    name = src.parent.name
    n = re.search(
        "T-(\\d+)", next(P("src/theories").glob("*/" + name + ".md")).read_text()
    )[1]
    dest = P("runs") / n
    dest.mkdir(parents=True, exist_ok=True)
    d = P("inputs") / v
    out = dest / (v + ".json")
    sc = dest / (v + ".py")
    assert src.read_text().count(H(raw)) == 1
    sc.write_text(src.read_text().replace(H(raw), H(d / "S19A.csv")))
    with open(dest / (v + ".log"), "w") as log:
        for cmd in [
            [sc, "--data-dir", d, "--json-out", out],
            [src.with_name("check.py"), "--data-dir", d, "--score-json", out],
        ]:
            if sp.run([py, "-I", *cmd], stdout=log, stderr=sp.STDOUT).returncode:
                print("FAIL", n, v, flush=True)
                return
    print(n, v, json.loads(out.read_text())["verdict"], flush=True)


with cf.ThreadPoolExecutor(2) as pool:
    list(
        pool.map(
            run,
            [
                (f, v)
                for f in P("studies.txt").read_text().splitlines()
                for v in variants
            ],
        )
    )
