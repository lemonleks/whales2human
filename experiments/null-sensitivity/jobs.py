"""Score one test: python3 jobs.py a1 WORKERS [extend]. Resumes from res/<test>.csv."""
import importlib, os, sys
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import core

SLOW = ("a5", "a7")


def plan(test, extend=False):
    m = importlib.import_module(test)
    n = (1000 if extend else 500) if test in SLOW else (2000 if extend else 1000)
    out = [(c, n) for c in m.HEAD]
    out += [(c, 400) for c in m.CELLS if c.startswith("real_")]
    return out + [(c, 200) for c in m.CELLS if c != "gate" and c not in dict(out)]


if __name__ == "__main__":
    test = sys.argv[1]
    if core.HALF:
        core.drive(test, [(c, 200) for c in importlib.import_module(test).HEAD], f"res/{test}-half.csv", int(sys.argv[2]))
        raise SystemExit
    core.drive(test, plan(test, "extend" in sys.argv), f"res/{test}.csv", int(sys.argv[2]))
