"""listen.py and stack.py in one go, so that each recording is fetched once. python3 hear.py recordings.json.gz FOUND OUT [PROCESSES]"""

import functools
import multiprocessing
import pathlib
import sys

import stack
from places import listen, recordings

listen.sound = functools.lru_cache(maxsize=1)(listen.sound)


def one(job):
    recorder, name, parts, found, out = job
    parts = tuple(map(tuple, parts))
    return listen.one((recorder, name, parts, found)) or stack.one((recorder, name, parts, found, out))


if __name__ == "__main__":
    take, (found, out) = recordings(sys.argv[1]), map(pathlib.Path, sys.argv[2:4])
    for r in {t[0] for t in take}:
        (out / r).mkdir(parents=True, exist_ok=True)
        (found / r).mkdir(parents=True, exist_ok=True)
    wrong = []
    with multiprocessing.Pool(int((sys.argv[4:] or [1])[0]), maxtasksperchild=40) as pool:
        for i, e in enumerate(pool.imap_unordered(one, [(*t, found, out) for t in take])):
            if e:
                wrong.append(e)
            if i % 50 == 49:
                print(i + 1, "of", len(take), len(wrong), "problems", flush=True)
    print(len(take), "recordings,", len(wrong), "problems", *wrong[:5], sep="\n")
