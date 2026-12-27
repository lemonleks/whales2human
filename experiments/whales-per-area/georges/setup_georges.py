"""A copy of the programs with the two recorders of Georges Basin: python3 setup_georges.py WORK. The programs themselves stay as they are"""

import pathlib
import shutil
import sys

from draw_georges import STAY

HERE = pathlib.Path(__file__).resolve().parent
FROM = HERE.parent.parent
NEEDS = ("whale-distances", "whale-minutes", "whales-per-area", "adeon", "gulf-far", "slow-listeners", "start-stop", "water")

if __name__ == "__main__":
    work = pathlib.Path(sys.argv[1])
    for name in NEEDS:
        if (FROM / name).exists():
            shutil.copytree(FROM / name, work / name, ignore=shutil.ignore_patterns("__pycache__", "*.png", "new", "counted", "spring-*", "georges"), dirs_exist_ok=True)
    table = work / "whale-distances/recorders.csv"
    old, new = table.read_text().rstrip("\n"), (HERE / ("recorders-2023.csv" if "AEON3-679" in STAY else "recorders-georges.csv")).read_text().split("\n", 1)
    assert old.split("\n")[0] == new[0]  # the same columns
    table.write_text(old + "\n" + new[1])
    draw = work / "whales-per-area/draw.py"  # heard.py asks there which recorders there are
    a = '    "AEON4JOB-929": ("aeon4-job/aeon_aeon4-job_amar929", "20221213", "20231220"),\n'
    text = draw.read_text()
    assert text.count(a) == 1
    draw.write_text(text.replace(a, a + "".join(f"    {r!r}: {v!r},\n" for r, v in STAY.items())))
    print("ready:", work)
