"""Coarse clip alignment in ms from two mono 60 kHz files, no worksheet."""
import argparse
import csv
from hashlib import file_digest
from pathlib import Path
import numpy as np
import soundfile as sf


def peaks(path):
    data, rate = sf.read(path, dtype="float32")
    if rate != 60000 or data.ndim != 1 or sf.info(path).subtype != "PCM_16":
        raise ValueError("Expected 60 kHz mono PCM16")
    n = len(data)//60
    if not n:
        raise ValueError("Audio shorter than 1 ms")
    e = np.mean(np.diff(data[:60*n], prepend=np.float32(0)).reshape(n,60)**2, axis=1)
    threshold = np.repeat([16*np.median(e[i:i+1000]) for i in range(0,n,1000)],1000)
    cand = np.flatnonzero(e > threshold[:n])
    mask = np.zeros(n, bool)
    selected = []
    for i in cand[np.argsort(-e[cand], kind="stable")]:
        if not mask[i]:
            selected.append(i)
            mask[max(0,i-15):i+16] = True
    return np.array(sorted(selected),dtype=np.int64), n


def histogram(a, b, na, nb):
    h = np.zeros(na+nb+11, dtype=np.int64)
    for t in a:
        h[t+nb+5-b] += 1
    cum = np.cumsum(np.r_[0,h])
    return cum[11:]-cum[:-11]


def residuals(a, b, lag):
    i = np.searchsorted(b, a-lag-5)
    valid = i < len(b)
    ts = a[valid]
    err = ts-b[i[valid]]-lag
    keep = abs(err) <= 5
    return len(np.unique(ts[keep]//5000)), abs(err[keep])


def align(a, b, na, nb, swap=False):
    even = a[(a//5000)%2 == 0]
    odd = a[(a//5000)%2 == 1]
    if swap:
        even, odd = odd, even
    h = histogram(even,b,na,nb)
    i = int(np.argmax(h))
    lag = i-nb
    best = int(h[i])
    rival = int(max(h[:max(0,i-100)].max(initial=0), h[i+101:].max(initial=0)))
    blocks, train = residuals(even,b,lag)
    hold, test = residuals(odd,b,lag)
    assert len(train) == best
    control = max(len(residuals(odd,b,lag+k)[1]) for k in range(-2000,2001,100) if k)
    ok = best >= max(15,2*rival) and blocks >= 2 and len(test) >= max(10,2*control) and hold >= 2
    return dict(status="candidate" if ok else "abstain",lag_ms=lag if best else None,
                fit=best,rival=rival,fit_blocks=blocks,test=len(test),shift_control=control,
                test_blocks=hold,median_abs_ms=float(np.median(test)) if len(test) else None,
                max_abs_ms=int(test.max()) if len(test) else None)


def replay(root, dest, swap=False):
    files = {"a":{}, "b":{}}
    for line in Path(__file__).with_name("audio.sha256").read_text().splitlines():
        sha, name = line.split()
        path = root/name
        with path.open("rb") as f:
            if file_digest(f,"sha256").hexdigest() != sha:
                raise ValueError("Unexpected audio version")
        files[name[5]][int(path.stem.split("_")[-1])] = peaks(path)
    rows = []
    for ia,(a,na) in sorted(files["a"].items()):
        for ib,(b,nb) in sorted(files["b"].items()):
            for rev in (0,1):
                r = align(a,nb-1-b[::-1] if rev else b,na,nb,swap)
                rows.append(dict(A=ia,B=ib,reversed=rev,**r))
                if r["status"]=="candidate" or (ia,ib) in {(15,19),(16,21)}:
                    print(ia,ib,rev,r)
    with dest.open("w",newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0],lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("first",type=Path)
    parser.add_argument("second",type=Path)
    parser.add_argument("--replay",action="store_true",help="input directory and output CSV instead of two clips")
    parser.add_argument("--swap",action="store_true",help="fit on odd blocks, check on even")
    args = parser.parse_args()
    if args.replay:
        replay(args.first,args.second,args.swap)
    else:
        a,na = peaks(args.first)
        b,nb = peaks(args.second)
        print(align(a,b,na,nb,args.swap))
