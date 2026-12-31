"""Catalogue queries for the second listener-data screen (plan: ../archive-screen-2-plan.md).

Usage: python3 -I experiments/archive_screen_2/query.py OUTDIR

Queries figshare, PANGAEA, Movebank Data Repository (DSpace 7), DataONE,
Zenodo (species terms only), NCEI OneStop and OSF with the fixed term set of
the plan. Saves every raw JSON reply in OUTDIR and prints one line per hit:
catalogue, term, identifier, title. Metadata only; no data files are fetched.
"""
import json
import os
import sys
import time
import urllib.parse
import urllib.request

TERMS = ["sperm whale tag", "DTAG", "acoustic tag whale", "Acousonde",
         "narwhal acoustic", "beluga tag", "pilot whale tag",
         "beaked whale tag", "dolphin tag acoustic", "Risso",
         "simultaneous tags whale"]
ZENODO_TERMS = ["narwhal acoustic tag", "beluga acoustic tag", "pilot whale tag",
                "beaked whale tag", "Risso dolphin tag", "bottlenose dolphin tag acoustic"]
UA = {"User-Agent": "whales2human-archive-screen/1.0", "Accept": "application/json"}


def get(url, data=None, headers=None):
    h = dict(UA)
    if headers:
        h.update(headers)
    req = urllib.request.Request(url, data=data, headers=h)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, r.read()
    except Exception as e:  # record the failure, keep going
        return getattr(e, "code", -1), str(e).encode()


def save(outdir, name, status, body):
    with open(os.path.join(outdir, name), "wb") as f:
        f.write(body)
    return status


def hits_figshare(js):
    return [(str(a.get("doi") or a.get("id")), a.get("title", "")) for a in js]


def hits_pangaea(js):
    # reply: {"results": [{"URI", "score", "html"}], ...}; title taken from the html citation
    import re
    out = []
    for h in js.get("results", []):
        txt = re.sub(r"<[^>]+>", " ", h.get("html", ""))
        out.append((h.get("URI", ""), " ".join(txt.split())[:200]))
    return out


def hits_movebank(js):
    out = []
    objs = js.get("_embedded", {}).get("searchResult", {}).get("_embedded", {}).get("objects", [])
    for o in objs:
        it = o.get("_embedded", {}).get("indexableObject", {})
        md = it.get("metadata", {})
        doi = [v["value"] for v in md.get("dc.identifier.uri", [])]
        out.append((doi[0] if doi else it.get("handle", ""), it.get("name", "")))
    return out


def hits_dataone(js):
    return [(d.get("id", ""), d.get("title", "")) for d in js.get("response", {}).get("docs", [])]


def hits_zenodo(js):
    return [(h.get("doi", str(h.get("id"))), h.get("metadata", {}).get("title", ""))
            for h in js.get("hits", {}).get("hits", [])]


def hits_dryad(js):
    return [(d.get("identifier", ""), d.get("title", ""))
            for d in js.get("_embedded", {}).get("stash:datasets", [])]


def hits_osf(js):
    return [(d.get("links", {}).get("html", d.get("id", "")), d.get("attributes", {}).get("title", ""))
            for d in js.get("data", [])]


def hits_ncei(js):
    out = []
    for d in js.get("data", []):
        if d.get("type") == "count":
            continue
        a = d.get("attributes", {})
        out.append((a.get("fileIdentifier", d.get("id", "")), a.get("title", "")))
    return out


def main():
    outdir = sys.argv[1]
    os.makedirs(outdir, exist_ok=True)
    q = urllib.parse.quote
    jobs = []
    for i, t in enumerate(TERMS):
        jobs.append(("figshare", t, f"figshare_{i}.json", "https://api.figshare.com/v2/articles/search",
                     json.dumps({"search_for": t, "page_size": 50}).encode(),
                     {"Content-Type": "application/json"}, hits_figshare))
        jobs.append(("pangaea", t, f"pangaea_{i}.json",
                     f"https://www.pangaea.de/advanced/search.php?q={q(t)}&count=50", None, None, hits_pangaea))
        # DSpace re-encodes %20, so spaces are sent as '+'
        jobs.append(("movebank", t, f"movebank_{i}.json",
                     "https://datarepository.movebank.org/server/api/discover/search/objects?query="
                     f"{urllib.parse.quote_plus(t)}&dsoType=ITEM&size=50", None, None, hits_movebank))
        jobs.append(("dataone", t, f"dataone_{i}.json",
                     "https://cn.dataone.org/cn/v2/query/solr/?q=" + q('"' + t + '"')
                     + "&fl=id,title&rows=50&wt=json", None, None, hits_dataone))
        # OSF: public nodes whose title contains the term
        jobs.append(("osf", t, f"osf_{i}.json",
                     "https://api.osf.io/v2/nodes/?filter%5Btitle%5D=" + q(t) + "&page%5Bsize%5D=50",
                     None, None, hits_osf))
        # NCEI OneStop ignores GET q; the search is a POST with a queryText
        jobs.append(("ncei", t, f"ncei_{i}.json",
                     "https://www.ncei.noaa.gov/onestop/api/search/collection",
                     json.dumps({"queries": [{"type": "queryText", "value": t}],
                                 "page": {"max": 50, "offset": 0}}).encode(),
                     {"Content-Type": "application/json"}, hits_ncei))
    # Dryad metadata search (open; file downloads need a login, which we do not use)
    for i, t in enumerate(TERMS + ["simultaneously tagged", "tag pair", "CATS tag whale"]):
        jobs.append(("dryad", t, f"dryad_{i}.json",
                     f"https://datadryad.org/api/v2/search?q={q(t)}&per_page=50", None, None, hits_dryad))
    for i, t in enumerate(ZENODO_TERMS):
        jobs.append(("zenodo", t, f"zenodo_{i}.json",
                     f"https://zenodo.org/api/records?q={q(t)}&size=25&type=dataset", None, None, hits_zenodo))
    tsv = open(os.path.join(outdir, "hits.tsv"), "w")
    only = set(sys.argv[2].split(",")) if len(sys.argv) > 2 else None
    for cat, term, name, url, data, hdr, parse in jobs:
        if only and cat not in only:
            continue
        status, body = get(url, data, hdr)
        save(outdir, name, status, body)
        try:
            hits = parse(json.loads(body))
        except Exception as e:
            print(f"{cat}\t{term}\tERROR status={status} {str(e)[:60]}")
            continue
        print(f"{cat}\t{term}\tstatus={status}\tn={len(hits)}")
        for ident, title in hits:
            tsv.write(f"{cat}\t{term}\t{ident}\t{' '.join(str(title).split())[:200]}\n")
        time.sleep(1.0)
    tsv.close()


if __name__ == "__main__":
    main()
