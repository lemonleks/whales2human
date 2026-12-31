"""Read the NCEI manifest of accession 0142174 (beluga DTags) and check it.

Usage: python3 -I experiments/archive_screen_2/beluga_manifest.py DIR

DIR holds 0142174.1.1.xml and the small files fetched by beluga_heads.py.
Prints: file and byte totals; per-deployment file counts and bytes; files
whose SHA-256 appears more than once (identical content filed twice); and
whether the small files we fetched match the manifest digests.
"""
import collections
import hashlib
import os
import sys
import xml.etree.ElementTree as ET


def main():
    d = sys.argv[1]
    root = ET.parse(os.path.join(d, "0142174.1.1.xml")).getroot()
    print("manifest head:", root.findtext("head/file_count"), "files,", root.findtext("head/byte_count"), "bytes")
    rows = []
    for f in root.iter("file"):
        dig = {g.get("algorithm"): g.text for g in f.findall("digest")}
        rows.append((f.findtext("path"), int(f.findtext("size") or -1), dig))
    print("file entries:", len(rows), " bytes:", sum(r[1] for r in rows))
    per = collections.defaultdict(lambda: [0, 0])
    for p, s, _ in rows:
        if p.endswith(".dtg"):
            k = p.split("/")[2]
            per[k][0] += 1
            per[k][1] += s
    for k in sorted(per):
        print(f"  {k}: {per[k][0]} dtg files, {per[k][1] / 1e9:.2f} GB")
    by = collections.defaultdict(list)
    for p, s, dig in rows:
        by[dig.get("sha256") or dig.get("md5")].append(p)
    dup = [v for v in by.values() if len(v) > 1]
    print("identical-content groups:", len(dup))
    for v in dup:
        print("   ", " == ".join(v))
    for name, path in [("NODC-Readme.txt", "NODC-Readme.txt"), ("journal.txt", "about/journal.txt"),
                       ("Bristol_Bay_Beluga_Dtag_Castellote.xml", "data/0-data/Bristol Bay Beluga Dtag_Castellote.xml"),
                       ("Y5DUA9-ISO-19115-2.xml", "data/0-data/Y5DUA9-ISO-19115-2.xml")]:
        fp = os.path.join(d, name)
        mine = hashlib.md5(open(fp, "rb").read()).hexdigest()
        ref = [r[2].get("md5") for r in rows if r[0] == path]
        print("md5 check", name, "OK" if ref and ref[0] == mine else f"MISMATCH/absent {ref} {mine}")


if __name__ == "__main__":
    main()
