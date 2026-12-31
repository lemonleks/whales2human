from pathlib import Path
import os, subprocess as sp, sys, json, concurrent.futures as cf

os.environ.update(OPENBLAS_NUM_THREADS="1", OMP_NUM_THREADS="1")


def run(p):
    code = p.read_text()
    token = "arr = np.asarray([dvals[k] for k in keys], dtype=float)"
    assert code.count(token) == 1
    dst = p.with_suffix(".dates")
    mod = p.with_suffix(".capture.py")
    mod.write_text(
        code.replace(
            token,
            token
            + "\n    print(json.dumps(dict(zip(keys,arr.tolist()))),file=sys.stderr)",
        )
    )
    with dst.open("w") as f:
        x = sp.check_output(
            [sys.executable, "-I", mod, "--data-dir", "inputs/" + p.stem], stderr=f
        )
    assert json.loads(x) == json.loads(p.with_suffix(".json").read_text())
    assert len(dst.read_text().splitlines()) == 5


with cf.ThreadPoolExecutor(2) as pool:
    list(pool.map(run, [p.with_suffix(".py") for p in Path("runs").glob("*/*.json")]))
