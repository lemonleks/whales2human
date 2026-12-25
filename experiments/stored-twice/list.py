"""Fetch the list of files of one collection:  python3 -I list.py LISTS PREFIX ...      python3 -I list.py sums LISTS > lists.txt

One line a file in LISTS/<prefix>.csv.gz: noaa-passive-bioacoustic/name,size,md5 (base64),last change. CAREFUL: about 230 bytes come over the line for each file,
0.2 GB for ESRF. Our own lists were fetched by an earlier form of this program that kept all files, not only the sound.

The ten lists of lists.txt (added at the revision; =850551 stops after so many files, where our own list was cut off; bucket: names another bucket):
    python3 -I list.py LISTS boem/audio/boem_ngomexpam/shru_2018/ boem/audio/boem_ngomexpam/shru_2019/ dclde/2015/ dclde/2018/ dclde/2022/ dclde/2027/ \\
        jasco/audio/=850551 mbarc_flip/ pifsc/audio/ swfsc/audio/
    python3 -I list.py CLEARED boem/audio/boem_ngomexpam/rockhopper/ adeon/audio/sav/
    python3 -I list.py SECOND noaa-pifsc-bioacoustic:1705_FLAC/ noaa-pifsc-bioacoustic:1706_FLAC/"""
import csv, glob, gzip, hashlib, itertools, json, os, sys, time, urllib.parse, urllib.request

BUCKET = "noaa-passive-bioacoustic"


def listed(prefix, BUCKET=BUCKET):
    token = ""
    while True:
        q = {"prefix": prefix, "maxResults": 1000, "fields": "nextPageToken,items(name,size,md5Hash,updated)", **({"pageToken": token} if token else {})}
        d = json.load(urllib.request.urlopen(f"https://storage.googleapis.com/storage/v1/b/{BUCKET}/o?{urllib.parse.urlencode(q)}", timeout=120))
        yield from ([f"{BUCKET}/{x['name']}", x.get("size", 0), x.get("md5Hash", ""), x["updated"]] for x in d.get("items", []) if x["name"].lower().endswith((".flac", ".wav")))
        token = d.get("nextPageToken")
        if not token:
            return


if sys.argv[1] == "sums":
    print("files\tFLAC\tGB\tSHA-256 of the sorted lines name,size,md5\tlist")
    for p in sorted(glob.glob(os.path.join(sys.argv[2], "*.csv.gz"))):
        r = sorted(r[:3] for r in csv.reader(gzip.open(p, "rt")))
        print(len(r), sum(x[0].lower().endswith(".flac") for x in r), round(sum(int(x[1]) for x in r) / 1e9, 1), hashlib.sha256("\n".join(map(",".join, r)).encode()).hexdigest(), os.path.basename(p), sep="\t")
else:
    for prefix in sys.argv[2:]:
        prefix, _, n = prefix.partition("=")
        bucket, _, prefix = (prefix if ":" in prefix else f"{BUCKET}:{prefix}").partition(":")
        with gzip.open(os.path.join(sys.argv[1], prefix.strip("/").replace("/", "_") + ".csv.gz"), "wt") as f:
            csv.writer(f, lineterminator="\n").writerows(itertools.islice(listed(prefix, bucket), int(n) if n else None))
        print(time.strftime("%Y-%m-%d %H:%M:%S"), prefix, flush=True)
