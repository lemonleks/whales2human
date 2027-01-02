#!/usr/bin/env python3
"""Draw blind call pictures for the 53 leftover Gulf marks. Writes no look word and reads no echo line.

    python3 experiments/gulf-eye-check/draw.py INVENTORY KEEP OUT

INVENTORY: #5546 inventory.csv. KEEP and OUT stay outside the repository.
"""
import csv, pathlib, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / "experiments" / "group-turns"))
from sea import whale as w
import cards

SEED = 20270101
STEP, BEFORE, AFTER = 240., 2., 7.


def key_of(r):
    return f"{r['file']}@{float(r['start']):.4f}"


def load_marks(inventory):
    calls = {key_of(r): r for r in csv.DictReader(open(ROOT / "experiments" / "group-turns" / "calls.csv"))}
    rows = []
    for r in csv.DictReader(open(inventory)):
        if r["keep"] != "1":
            continue
        c = calls[r["call"]]
        rows.append(c)
    if len(rows) != 53:
        raise SystemExit(f"expected 53 kept marks, got {len(rows)}")
    return rows


def stretch_file(keep, r):
    return pathlib.Path(keep) / r["deployment"] / f"{r['file']}_{int(float(r['start']) // STEP):02d}.npz"


def extract(keep, rows):
    keep = pathlib.Path(keep)
    files = {}
    for r in rows:
        dest = stretch_file(keep, r)
        if dest.exists():
            continue
        dep = r["deployment"]
        if dep not in files:
            files[dep] = {w.stamp(name): (name, size) for name, size, _ in w.recordings(dep)}
        name, size = files[dep][r["file"]]
        tile = int(float(r["start"]) // STEP)
        b0 = tile * STEP
        total = w.length(name)
        x, t0 = w.sound(name, size, max(0., b0 - BEFORE), min(total, b0 + STEP + AFTER))
        z = w.clicks(x)
        dest.parent.mkdir(parents=True, exist_ok=True)
        np.savez(dest, t0=t0, **z)
        print(r["deployment"], r["file"], tile, "clicks", len(z["t"]), flush=True)


def draw(keep, out, rows):
    out = pathlib.Path(out)
    out.mkdir(parents=True, exist_ok=True)
    order = np.random.default_rng(SEED).permutation(len(rows))
    key_rows = []
    for number, i in enumerate(order, 1):
        r = rows[int(i)]
        fig, ax = plt.subplots(figsize=(7.2, 3.4), dpi=110)
        cards.call(ax, {**r, "level": float(r["level"]), "start": float(r["start"])}, keep, number)
        fig.tight_layout()
        fig.savefig(out / f"card{number:02d}.png")
        plt.close(fig)
        key_rows.append((number, key_of(r), r["deployment"], r["file"], r["start"]))
    # key stays unread by the looker until words are written; stored outside the public look folder name
    key_path = out / "key.csv"
    with open(key_path, "w", newline="") as f:
        wri = csv.writer(f, lineterminator="\n")
        wri.writerow(["card", "call", "deployment", "file", "start"])
        wri.writerows(key_rows)
    print(len(rows), "pictures", out)


def main(inventory, keep, out):
    w.clicks(np.random.default_rng(0).normal(size=w.FS * 2).astype("f4") * 1e-3)
    rows = load_marks(inventory)
    extract(keep, rows)
    draw(keep, out, rows)


if __name__ == "__main__":
    main(*sys.argv[1:4])
