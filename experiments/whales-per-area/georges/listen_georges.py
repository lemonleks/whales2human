"""listen.py alone, before the shape of the recorders is known: python3 listen_georges.py LIST FOUND PROCESSES, in the copy made by setup_georges.py. Says only how many are done"""
import multiprocessing
import pathlib
import sys

from places import listen, recordings


def one(job):
    return listen.one(job)


if __name__ == "__main__":
    take, found = recordings(sys.argv[1]), pathlib.Path(sys.argv[2])
    for r in {t[0] for t in take}:
        (found / r).mkdir(parents=True, exist_ok=True)
    wrong = []
    with multiprocessing.Pool(int(sys.argv[3]), maxtasksperchild=40) as pool:
        for i, e in enumerate(pool.imap_unordered(one, [(*t, found) for t in take]), 1):
            if e:
                wrong.append(e)
            if i % 200 == 0 or i == len(take):
                print(i, "of", len(take), len(wrong), "problems", *wrong[-1:], flush=True)
    print("HEARD", flush=True)
