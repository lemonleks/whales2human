"""The corrected tables again with the present tools/coda_pairs.py: python3 fix.py D FIXED. Every file of FIXED is made from the published one that has the same name in D"""
import contextlib, io, pathlib, sys

sys.path.insert(0, "tools")
import coda_pairs

D, fixed = map(pathlib.Path, sys.argv[1:])
n = 0
for p in sorted(fixed.rglob("*")):
    if p.is_file():
        p.unlink()
        with contextlib.redirect_stderr(io.StringIO()):
            coda_pairs.alike(D / p.relative_to(fixed), p)
        n += 1
print(n, "tables made again")
