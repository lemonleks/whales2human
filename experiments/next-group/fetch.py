"""Fetch the Atlantic and Gulf survey rows from GBIF, for the surveys in atlantic-surveys.txt.
usage: fetch.py atlantic-surveys.txt OUT.jsonl      (GBIF may re-index: compare counts, not only the checksum)"""
import json, sys, time, urllib.request
A = 'https://api.gbif.org/v1/'

def get(u):
    for k in range(8):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'research-script'}), timeout=90))
        except Exception as e:
            err = e; time.sleep(5 * (k + 1))
    raise err

sets = [l.split(' | ') for l in open(sys.argv[1]).read().splitlines()[1:]]
with open(sys.argv[2], 'w') as f:
    for k, doi, *_ in sorted(sets):
        o = 0
        while True:
            r = get(f'{A}occurrence/search?datasetKey={k}&limit=300&offset={o}'); o += 300
            for x in r['results']:
                f.write(json.dumps(dict(ds=k, doi=doi, id=x['key'], t=x.get('eventDate'), et=x.get('eventTime'), lat=x.get('decimalLatitude'), lon=x.get('decimalLongitude'),
                    sp=x.get('species') or x.get('scientificName'), order=x.get('order'), vern=x.get('vernacularName'), n=x.get('individualCount'),
                    rem=x.get('occurrenceRemarks'), dyn=x.get('dynamicProperties'))) + '\n')
            if r['endOfRecords']: break
            time.sleep(.3)
