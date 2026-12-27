"""Shape and lean of the two recorders of 2021, before any whale is counted: python3 shape_2021.py WORK FOUND SHIPS

WORK is the copy made by setup_2021.py, FOUND what listen_2021.py kept, SHIPS what ships.py kept (ships-heard.csv.gz, ships-passed.csv.gz). Prints the lines for recorders-2021.csv, or that a
shape is not good enough. The rule for the lean is that of ships_lean.py, the rule for the shape stands in plan.md"""

import pathlib
import re
import sys

from draw_2021 import STAY

MISS, APART, LEAST = 3.0, 3.5, 8  # %; cm between the two halves; recordings with loud clicks

if __name__ == "__main__":
    work, found, ships = (pathlib.Path(x).resolve() for x in sys.argv[1:4])
    sys.path.insert(0, str(work / "whale-distances"))
    from places import listen  # first, so that the two recorders are known

    import place
    import ships_lean

    passages = ships_lean.read(ships) if ships.exists() else {}
    for r in STAY:
        said = place.arms((found, r))
        print(said)
        a, odd, even = ([float(x) for x in re.findall(r"\d+\.\d", part)[:3]] for part in (said[12:].split(":")[0], *(said.split("halves ")[1].split(";")[0].split(" and ") if "halves" in said else ("", ""))))
        miss = float(re.search(r"([\d.]+)% now", said)[1]) if "% now" in said else 99.0
        many = int(re.search(r"(\d+) recordings", said)[1])
        good = many >= LEAST and miss <= MISS and max(abs(x - y) for x, y in zip(odd, even)) <= APART
        some = passages.get(r, [])
        many_ships, lean, toward = len({p[0] for p in some}), 0.0, 0.0
        if many_ships >= ships_lean.SHIPS:
            x, y, error, _ = ships_lean.lean(some, float(listen.recorders()[r]["depth_m"]))
            use = error <= ships_lean.LARGEST and x >= ships_lean.TIMES * error
            print(f"  {many_ships} ships in {len(some)} recordings: leans {x:.1f} toward {y:.0f}, error {error:.1f}, {'used' if use else 'not used: upright, and four leans of 6 degrees beside it'}")
            if use:
                lean, toward = x, y
        else:
            print(f"  {many_ships} ships, too few: upright, and four leans of 6 degrees beside it")
        print(f"  {'GOOD' if good else 'NOT GOOD ENOUGH, 5 km cannot be measured here'}: x_cm,y_cm,up_cm,lean,toward = {','.join(f'{v:.1f}' for v in a)},{lean:.1f},{toward:.0f}")
