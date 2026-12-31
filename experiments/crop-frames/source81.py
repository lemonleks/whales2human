"""Post hoc. Check an earlier release of the same annotations against all 219 stereo files."""
import csv
from hashlib import sha256
from io import BytesIO, StringIO
from itertools import combinations
from pathlib import Path
import sys
import wave
from xml.etree import ElementTree as ET
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import align
from milliseconds import begin, end
from relink import proposals, identical

BOOK = "88f7651e170b5d067a11f1508b5aa2054669d64722a937ded53b099998f5918d"
ZER0DOT_LF = "a7a23b132d8ccc9c8ea8fc49e7d78aad5b04e8a43dc803bfc458fba586e3551b"


def annotations(path):
    # Parse only the five required columns of the pinned public workbook.
    with ZipFile(align.checked(path, BOOK)) as z:
        ss = ["".join(e.itertext()) for e in ET.fromstring(z.read("xl/sharedStrings.xml"))]
        sheet = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
    names = {"A": "codaNUM2018", "B": "REC", "C": "nClicks", "D": "Duration", "BD": "TsTo"}
    rows = {}
    blank = 0
    for row in sheet.findall(".//{*}row"):
        data = {}
        for c in row:
            col = c.get("r").rstrip("0123456789")
            v = c.findtext("{*}v")
            if col in names and v is not None:
                data[names[col]] = ss[int(v)] if c.get("t") == "s" else v
        if row.get("r") == "1":
            assert data == {v: v for v in names.values()}
        elif not data:
            assert not any(c.findtext("{*}v") for c in row)
            blank += 1
        else:
            assert len(data) == 5
            k = int(data["codaNUM2018"])
            assert k not in rows
            rows[k] = data
    print("Keyed rows, empty rows, zero durations", len(rows), blank,
          sum(float(r["Duration"]) == 0 for r in rows.values()))
    return rows


def audio(folder, manifest):
    lines = align.checked(manifest, align.MANIFEST).read_text().splitlines()
    pins = {p: h for h, p in map(str.split, lines)}
    pcm = {}
    for k in range(1204, 1423):
        path = folder/f"{k}.wav"
        blob = align.checked(path, pins["S07/"+path.name]).read_bytes()
        with wave.open(BytesIO(blob)) as f:
            assert (f.getframerate(), f.getnchannels(), f.getsampwidth()) == (120000, 2, 2)
            pcm[k] = f.readframes(f.getnframes())
            assert len(pcm[k]) == 4*f.getnframes()
    return pcm


def link(rows, pcm, lengths):
    t, groups = proposals(rows, 120000, lengths, False)
    links, pairs = {}, []
    early = late = backwards = 0
    for group in groups.values():
        for (i, k), (j, l) in combinations(group, 2):
            if i == j or k == l:
                continue
            d = t[j]-t[i]
            n = min(lengths[k]-max(d, 0), lengths[l]-max(-d, 0))
            if n < 120:
                continue
            a, b = pcm[k], pcm[l]
            early += identical(a, b, d-1, 2, 120)
            late += identical(a, b, d+1, 2, 120)
            if 1390 in (k, l):
                r = pcm[1390]
                rev = b"".join(r[q:q+4] for q in range(len(r)-4, -1, -4))
                backwards += identical(rev if k == 1390 else a, rev if l == 1390 else b, d, 2, 120)
            if identical(a, b, d, 2, 120):
                assert links.get(k, i) == i and links.get(l, j) == j
                links[k], links[l] = i, j
                pairs.append((k, l, n))
    assert len(set(links.values())) == len(links)
    print("Length candidates, supported links, pairs at 1 ms and 50 ms",
          sum(map(len, groups.values())), len(links), len(pairs), sum(n >= 6000 for k, l, n in pairs))
    print("Shared frames with 1390", sorted(n for k, l, n in pairs if 1390 in (k, l)))
    print("All at -1, +1, reversed 1390", early, late, backwards)
    return links


def ordered(rows, lengths):
    # Post hoc order check. No prior key assignment enters the window search.
    sizes = {k: end(r["TsTo"], r["Duration"])-begin(r["TsTo"]) for k, r in rows.items()}
    ids = sorted(lengths)
    hits = {}
    for start in rows:
        if all(start+j in sizes for j in range(len(ids))):
            hits[start] = sum(sizes[start+j] == lengths[k] for j, k in enumerate(ids))
    best = max(hits, key=hits.get)
    print("Consecutive key windows, best two counts, tied maxima",
          len(hits), sorted(hits.values(), reverse=True)[:2], sum(s == hits[best] for s in hits.values()))
    print("Adjacent windows, earlier and later", hits.get(best-1), hits.get(best+1))
    for shift in (-1, 1):
        shared = [(sizes[best+j+shift], lengths[k]) for j, k in enumerate(ids) if 0 <= j+shift < len(ids)]
        print("Shift", shift, "over comparable slots, exact", len(shared), sum(a == b for a, b in shared))
    return {k: best+j for j, k in enumerate(ids)}


def compare(rows, recovered, block, table, join):
    with align.checked(table, align.TABLE).open(encoding="utf8", newline="") as f:
        earlier = {i: r for i, r in enumerate(csv.DictReader(f), 2) if i <= 219}
    first = {}
    for i, r in earlier.items():
        first.setdefault(r["REC"], i)
    order = sorted(earlier, key=lambda i: (first[earlier[i]["REC"]], int(earlier[i]["Whale"]), i))
    ref = {k: int(earlier[i]["codaNUM2018"]) for k, i in
           zip((k for k in sorted(block) if k != 1390), order, strict=True)}
    buf = join.read_bytes().replace(b"\r\n", b"\n")
    assert sha256(buf).hexdigest() == ZER0DOT_LF
    external = {int(r["clip"]): int(r["codaNUM"]) for r in csv.DictReader(StringIO(buf.decode()))
                if int(r["clip"]) in block}
    for name, source in (("T-748", ref), ("Zer0dot", external), ("PCM", recovered)):
        print(name, "keys, agree with window", len(source), sum(block[k] == v for k, v in source.items()))
    common = recovered.keys() & external.keys()
    print("Zer0dot with direct PCM links, agreed", len(common), sum(recovered[k] == external[k] for k in common))
    key = recovered[1390]
    print("1390 same key by PCM, sequence and Zer0dot", key == block[1390] == external[1390])
    print("1390 single mark, zero duration", int(rows[key]["nClicks"]) == 1, float(rows[key]["Duration"]) == 0)


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 6:
        raise SystemExit("python3 -IB source81.py BOOK WAV MANIFEST TABLE JOIN")
    book, folder, manifest, table, join = map(Path, sys.argv[1:])
    rows = annotations(book)
    pcm = audio(folder, manifest)
    lengths = {k: len(v)//4 for k, v in pcm.items()}
    matches = link(rows, pcm, lengths)
    block = ordered(rows, lengths)
    compare(rows, matches, block, table, join)
