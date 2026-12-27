"""A copy of the programs with the two recorders of 2021: python3 setup_2021.py WORK

Copies ../../whale-distances and what it needs to WORK and adds there: the recorders (recorders-2021.csv), the water of the buoy in 2021 (M01-2021.csv.gz), the thermometer beside the second
recorder (deep-2021.csv), and the depth from which echoes come in Jordan Basin. The programs themselves stay as they are"""

import gzip
import pathlib
import shutil
import sys

from draw_2021 import STAY

HERE = pathlib.Path(__file__).resolve().parent
FROM = HERE.parent.parent
NEEDS = ("whale-distances", "whale-minutes", "whales-per-area", "adeon", "gulf-far", "slow-listeners", "start-stop", "water")

if __name__ == "__main__":
    work = pathlib.Path(sys.argv[1])
    for name in NEEDS:
        if (FROM / name).exists():
            shutil.copytree(FROM / name, work / name, ignore=shutil.ignore_patterns("__pycache__", "*.png", "new", "counted"), dirs_exist_ok=True)
    d = work / "whale-distances"
    for name, more in (("recorders.csv", "recorders-2021.csv"), ("water/deep.csv", "deep-2021.csv")):
        old, new = (d / name).read_text().rstrip("\n"), (HERE / more).read_text().split("\n", 1)
        assert old.split("\n")[0] == new[0]  # the same columns
        (d / name).write_text(old + "\n" + new[1])
    m01 = d / "water/M01.csv.gz"
    old = gzip.decompress(m01.read_bytes()).decode().rstrip("\n")
    new = gzip.decompress((HERE / "M01-2021.csv.gz").read_bytes()).decode().split("\n", 1)
    assert old.split("\n")[0] == new[0]
    m01.write_bytes(gzip.compress((old + "\n" + new[1]).encode(), mtime=0))
    w = (d / "water.py").read_text()
    for a, b in (('"2022-01", "2025-05"', '"2021-01", "2025-05"'), ('BELOW = {"AEON4-504": 9, "AEON4JOB-929": 9}', 'BELOW = {"AEON4-504": 9, "AEON4JOB-929": 9, "AEON4-509": 9, "AEON4-679": 9}')):
        assert w.count(a) == 1
        w = w.replace(a, b)
    (d / "water.py").write_text(w)
    draw = work / "whales-per-area/draw.py"  # heard.py asks there which recorders there are
    a = '    "AEON4JOB-929": ("aeon4-job/aeon_aeon4-job_amar929", "20221213", "20231220"),\n'
    text = draw.read_text()
    assert text.count(a) == 1
    draw.write_text(text.replace(a, a + "".join(f"    {r!r}: {v!r},\n" for r, v in STAY.items())))
    print("ready:", d)
