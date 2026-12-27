"""With the shape that came out, which recordings have to be heard once more, for the echoes and the pulses? Those in which a whale is followed. python3 second_2021.py WORK list.json.gz FOUND LIST2
Says only that it is done, not how many there are"""

import json
import multiprocessing
import pathlib
import sys

import numpy as np


def one(job):
    work, found, recorder, name = job
    sys.path.insert(0, str(pathlib.Path(work) / "whale-distances"))
    from places import listen, tables

    with np.load(pathlib.Path(found) / recorder / f"{name}.npz") as z:
        d, seconds = z["d"], len(z["noise"])
    return bool(tables.alone(listen.whales(d, listen.array(recorder, name.split(".")[1]), seconds)))


if __name__ == "__main__":
    work, take, found, out = str(pathlib.Path(sys.argv[1]).resolve()), sys.argv[2], str(pathlib.Path(sys.argv[3]).resolve()), sys.argv[4]
    sys.path.insert(0, str(pathlib.Path(work) / "whale-distances"))
    from places import recordings

    every = recordings(take)
    with multiprocessing.Pool(6) as pool:
        use = pool.map(one, [(work, found, r, n) for r, n, _ in every], chunksize=32)
    pathlib.Path(out).write_text(json.dumps({"take": [t for t, u in zip(every, use) if u]}))
    print("list written")
