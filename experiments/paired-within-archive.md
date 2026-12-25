# S2958A · Do three Arctic recorders give a pair of listener tags?

25 December 2026 · @loglapa with Codex · [T-2958](../theories/failed/paired-within.md)

[De Vreese et al. (2018)](https://doi.org/10.1038/s41598-018-34624-z)
report sperm whale clicks in a 2013–14 acoustic survey. In the
[paper](https://www.nature.com/articles/s41598-018-34624-z), check
Methods, Figure 11 and the sperm whale results. Two stations off
Greenland and one in the Barents Sea returned recordings from four
deployments. These instruments monitored sites. Even concurrent
detections cannot establish an arrival and depth history on each
of two identified wearers.

A separate DataCite search covering Iceland, Greenland, the Faroes
and Denmark Strait returned 11 DOI records. Ten are GBIF occurrence
downloads. The remaining [NHMD Mammalogy Collection](https://doi.org/10.15468/54a94n)
from the Natural History Museum of Denmark returned 12 sperm whale
records under the species query below. All were preserved specimens
(CC BY 4.0) with no listed media. These are collection-wide counts,
not a claim that all specimens came from the search region.

No qualifying new paired deployment identified. This was a limited
metadata search and paper check. We did not inspect every underlying
occurrence download or private collection. No sensor data scored,
no original rows or media redistributed. Verification still needs
continuous raw sound and synchronized depth on two wearers with
caller identity and direct arrivals checked across dives.

## Replay in a scratch directory

```sh
set -e
curl -fsSLG --max-time 75 https://api.datacite.org/dois --data-urlencode 'query=("sperm whale" OR "sperm whales" OR Physeter OR cachalote) AND (Iceland OR Icelandic OR Greenland OR Faroese OR "Faroe Islands" OR "Denmark Strait") AND types.resourceTypeGeneral:Dataset' --data-urlencode 'page[size]=100' --data-urlencode 'fields[dois]=titles,url' > titles.json
curl -fsSL --max-time 60 'https://api.gbif.org/v1/occurrence/search?datasetKey=78b270c5-a5fe-4f1d-b87e-eb0dd7b7ae02&scientificName=Physeter%20macrocephalus&limit=300' > occ
curl -fsSL --max-time 60 'https://api.crossref.org/works/10.1038/s41598-018-34624-z' > paper
python3 - <<'PY'
from collections import Counter
import json
d = json.load(open('titles.json'))
rows = d['data']
assert d['meta']['total'] == len(rows) == len({r['id'] for r in rows})
print(len(rows), sum('/dl.' in r['id'] for r in rows))
for r in rows:
    print(r['id'], r['attributes']['titles'][0]['title'])
a = json.load(open('occ'))
assert a['endOfRecords'] and a['count'] == len(a['results'])
print(Counter((x.get('species'), x.get('basisOfRecord'), x.get('license'),
               bool(x.get('media'))) for x in a['results']))
p = json.load(open('paper'))['message']
print(p['author'][0]['family'], p['title'], p['abstract'])
PY
```
