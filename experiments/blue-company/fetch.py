"""Rebuild the two input tables from GBIF's open interface and check their SHA-256.   python3 -I fetch.py DIR   (standard library only)

Whole datasets, no other filter. Pages of 300 rows from offset 0, kept in the order in which GBIF returns them. Of each row the
fields named below, in this order, a missing one as null, written with json.dumps at its defaults, one row per line.
"""
import sys, os, json, time, hashlib, urllib.request as u
BLUE = ('key', 'species', 'organismID', 'eventDate', 'eventTime', 'decimalLatitude', 'decimalLongitude', 'individualCount', 'occurrenceRemarks',
        'sex', 'lifeStage', 'behavior', 'recordedBy', 'coordinateUncertaintyInMeters', 'license')
SPERM = ('occurrenceID', 'eventDate', 'decimalLatitude', 'decimalLongitude', 'individualCount', 'organismID',
         'sex', 'lifeStage', 'occurrenceRemarks', 'recordedBy', 'countryCode', 'key')
TABLES = (('blue', 'f30db7c2-5f7b-449d-a508-34b701e95c43', BLUE, 'cf04afd6e84fe1c4c2d0108894e66812473c64e98593ba41192efc2538270082'),
          ('sperm', '3855e887-6d48-43a5-ac36-59efa6e18d7d', SPERM, '86f896f9e837dda7a833312d5f5e745e55f45c1bd0d23916bda64f34e6996dea'))
def get(path):
    for k in range(5):
        try: return json.load(u.urlopen(u.Request('https://api.gbif.org/v1/'+path, headers={'User-Agent': 'research-script'}), timeout=90))
        except OSError:
            if k == 4: raise
            time.sleep(5)
for name, key, fields, want in TABLES:
    rows = []; o = 0
    while True:
        d = get(f'occurrence/search?datasetKey={key}&limit=300&offset={o}'); rows += [json.dumps({k: r.get(k) for k in fields})+'\n' for r in d['results']]; o += 300
        if d['endOfRecords']: break
    b = ''.join(rows).encode(); h = hashlib.sha256(b).hexdigest(); open(os.path.join(sys.argv[1], name+'.jsonl'), 'wb').write(b)
    print(name, 'rows', len(rows), 'of', d['count'], '| SHA-256', h, '|', 'same file as in the plan' if h == want else 'NOT the file of the plan', flush=True)
