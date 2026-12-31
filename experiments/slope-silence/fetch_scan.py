"""Click tables of the Slope array 2018 with the unchanged reader vla.py of T-2560. Each file is fetched, checked by MD5, read and deleted.

    python fetch_scan.py LIST.tsv OUT TMP [--jobs 6] [--least 60000000]

LIST: name, bytes, md5 (base64) as the archive lists them. Files below --least bytes (some 25 minutes) are too short to hold a pair."""
import argparse, base64, hashlib, os, subprocess, sys, time
from multiprocessing import Pool
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "gulf-pace"))
import vla


def one(a):
    name, size, md5, out, tmp = a
    stem = Path(name).stem
    done = Path(out) / f"{stem}.npz"
    if done.exists():
        return stem, "there"
    part = Path(tmp) / f"{stem}.flac"
    t0 = time.time()
    try:
        for _ in range(4):
            r = subprocess.run(["curl", "-sSf", "--retry", "3", "-m", "1500", "-o", str(part), "https://storage.googleapis.com/noaa-passive-bioacoustic/" + name])
            if r.returncode == 0 and part.stat().st_size == size:
                h = hashlib.md5()
                with open(part, "rb") as f:
                    for b in iter(lambda: f.read(1 << 22), b""):
                        h.update(b)
                if base64.b64encode(h.digest()).decode() == md5:
                    break
        else:
            return stem, "NOT FETCHED"
        t1 = time.time()
        with vla.sf.SoundFile(str(part)) as f:
            seconds, fs = int(f.frames / f.samplerate), f.samplerate
        D, N = [], []
        for t in range(0, seconds, 60):
            n = min(60, seconds - t)
            if n < 5:
                break
            d, noise = vla.clicks(vla.read(str(part), t, n))
            if len(d):
                d[:, 0] += t
                D.append(d)
            N.append(noise)
        d = np.concatenate(D) if D else np.zeros((0, 14))
        q = Path(out) / f"{stem}.tmp.npz"
        np.savez_compressed(q, d=d.astype(np.float32), t=d[:, 0], noise=np.concatenate(N).astype(np.float32), seconds=seconds, fs=fs)
        os.replace(q, done)
        return stem, len(d), seconds, fs, f"{t1 - t0:.0f}s fetch {time.time() - t1:.0f}s read"
    except Exception as e:
        return stem, "ERROR " + repr(e)[:200]
    finally:
        if part.exists():
            part.unlink()


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("list"); p.add_argument("out"); p.add_argument("tmp"); p.add_argument("--jobs", type=int, default=6); p.add_argument("--least", type=int, default=60_000_000); p.add_argument("--first", default="")
    a = p.parse_args()
    L = [q.rstrip("\n").split("\t") for q in open(a.list)]
    L = [(n, int(s), m, a.out, a.tmp) for n, s, m in L if n.endswith(".flac") and int(s) >= a.least]
    first = a.first.split(",")
    L.sort(key=lambda q: Path(q[0]).stem not in first)
    print(len(L), "files", sum(q[1] for q in L) / 1e9, "GB", flush=True)
    with Pool(a.jobs) as pool:
        for k, r in enumerate(pool.imap_unordered(one, L)):
            print(k, *r, flush=True)
