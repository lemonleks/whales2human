"""Do our programs follow a whale where another program followed one? python3 known.py list known.json.gz, then listen_georges.py known.json.gz KNOWN 1, then python3 known.py count WORK KNOWN

@abarsegov followed whales in recordings of these two recorders (../../aeon/course-pace.csv). Prints numbers alone, no dates"""

import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

if __name__ == "__main__":
    if sys.argv[1] == "list":
        from draw import listing
        from draw_georges import STAY, save

        his = set(re.findall(r"^AMAR\d+\.\d{8}T\d{6}Z", (HERE.parent.parent / "aeon/course-pace.csv").read_text(), re.M))
        take = []
        for recorder, (folder, _, _) in STAY.items():
            files = listing(folder)
            some = [n for n in sorted(files) if n in his or n.removesuffix(".flac") in his]
            take += [[recorder, n, [files[n]]] for n in some]
            print(recorder, len(some), "recordings")
        save(sys.argv[2], json.dumps({"take": take}))
    else:
        work, found = (pathlib.Path(x).resolve() for x in sys.argv[2:4])
        sys.path.insert(0, str(work / "whale-distances"))
        import numpy as np
        from places import listen, tables

        for folder in sorted(found.iterdir()):
            n, loud = [], []
            for p in sorted(folder.glob("*Z.npz")):
                with np.load(p) as z:
                    n.append(len(tables.alone(listen.whales(z["d"], listen.array(folder.name, p.name.split(".")[1]), len(z["noise"])))))
                    loud.append(len(z["d"]))
            print(folder.name, len(n), "recordings in which the other program followed a whale; ours follows one in", sum(x > 0 for x in n), "| clicks in the middle one:", int(np.median(loud)))
