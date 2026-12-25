"""ADDED AT THE REVISION. python3 -I headers.py LISTS      Are the 14 pairs of the one row at ESRF 250 kHz the same sound?

A FLAC file starts with 42 bytes that hold the number of samples and the MD5 of the decoded sound. Reads those bytes of the 28 files, 1.2 kB in all, as T-2700 does."""
import csv, glob, gzip, os, sys, urllib.parse, urllib.request

names = [r[0] for p in glob.glob(os.path.join(sys.argv[1], "jasco*.csv.gz")) for r in csv.reader(gzip.open(p, "rt")) if ".250000." in r[0] and r[0].endswith(".flac")]
a, b = (sorted(n for n in names if s in n) for s in ("stn16_amar384.9", "stn17_amar383.9"))
i, j = (next(k for k, n in enumerate(v) if n.endswith(e)) for v, e in ((a, "20151005T070345Z.flac"), (b, "20151212T220759Z.flac")))


def head(name):
    q = urllib.request.Request("https://storage.googleapis.com/" + urllib.parse.quote(name), headers={"Range": "bytes=0-41"})
    x = urllib.request.urlopen(q, timeout=60).read(42)
    assert x[:4] == b"fLaC" and x[4] & 127 == 0, name
    v = int.from_bytes(x[18:26], "big")
    return v >> 44, v & (1 << 36) - 1, x[26:42].hex()


print("file a\tsamples a second\tsamples\tMD5 of the sound\tfile b\tsamples a second\tsamples\tMD5 of the sound\tsame sound")
same = 0
for m in range(14):
    x, y = head(a[i + m]), head(b[j - m])
    assert int(x[2], 16) and int(y[2], 16), "a header without a checksum"
    same += x == y
    print(a[i + m].rsplit("/", 1)[1], *x, b[j - m].rsplit("/", 1)[1], *y, "yes" if x == y else "no", sep="\t")
print("pairs with the same sound:", same, "of 14")
