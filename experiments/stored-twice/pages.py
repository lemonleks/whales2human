"""Which result pages rest on which archive? python3 -I experiments/stored-twice/pages.py   (from the root of the repository)

A page counts when it, or a file under experiments/ that it links to (README.md left out, 300 kB at most), names the archive. A name is no proof of use. The page of this study is left out."""
import collections, glob, os, re

NAMES = {"PASCAL": r"PASCAL|s285p", "CCES": r"\bCCES\b|s279a", "PIPAN": r"PIPAN|s2636p|#spipan|pipan_10", "ESRF": r"ESRF|jasco-esrf|s2184e",
         "DCLDE 2015": r"DCLDE ?(20)?15|sdclde15|dclde/2015|dclde15", "DCLDE 2018": r"DCLDE ?2018|dclde/2018", "DCLDE 2022": r"dclde.?2022|DCLDE ?2022|#s08-|noaa-pifsc-bioacoustic/170|HICEAS|\b170[56]_2017",
         "DCLDE 2027": r"DCLDE ?2027|dclde/2027|dclde2027", "FLIP": r"\bFLIP|mbarc_flip|smbarc", "SHRU": r"SHRU|shru_20"}
res = collections.defaultdict(dict)
for p in sorted(p for d in ("discoveries", "theories/current", "theories/failed") for p in glob.glob(d + "/*.md") if not p.endswith(("README.md", "/stored-twice.md"))):
    text = open(p, errors="ignore").read()
    linked = {"experiments/" + m for m in re.findall(r"\]\((?:\.\./)+experiments/([^)#\s]+)", text)}
    more = [open(q, errors="ignore").read() for q in linked if os.path.isfile(q) and os.path.getsize(q) < 3e5 and not q.endswith("README.md")]
    for k, v in NAMES.items():
        if re.search(v, text):
            res[k][p] = "page"
        elif any(re.search(v, t) for t in more):
            res[k][p] = "linked file"
for k in NAMES:
    v = res[k]
    print(f"{k}: {len(v)} pages, {sum(x == 'page' for x in v.values())} by their own text")
    for p, how in v.items():
        print(f"    {p}{'' if how == 'page' else '   (only in a linked file)'}")
