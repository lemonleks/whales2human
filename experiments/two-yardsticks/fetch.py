"""Rebuild the three input tables of T-2828 from GBIF's open interface and check their SHA-256.

  python3 -I fetch.py DIR        (standard library only, about 100 requests, 16 MB)

Whole datasets, no other filter. Pages of 300 rows from offset 0, kept in the order in which GBIF returns them. Of each row the
fields named below, in this order, a missing one as null, written with json.dumps at its defaults (ASCII, ", " and ": "), one row
per line. humpback.jsonl and killer.jsonl have no line break after the last row, sperm.jsonl (the file of T-2799) has one.
"""
import sys, os, json, time, hashlib, urllib.request as u

SHORT = ('gbifID', 'eventDate', 'decimalLatitude', 'decimalLongitude', 'occurrenceRemarks', 'organismID', 'individualCount', 'locality')
LONG = ('occurrenceID', 'eventDate', 'decimalLatitude', 'decimalLongitude', 'individualCount', 'organismID',
        'sex', 'lifeStage', 'occurrenceRemarks', 'recordedBy', 'countryCode', 'key')
TABLES = (  # file, GBIF dataset key, doi, fields, end, SHA-256 as in plan.md
    ('humpback', '0649104b-c7d5-4bfc-8804-5d7b8e25be37', '10.82144/59b35120', SHORT, '', '33aa78c996c91a0cae23be38ff89ecabf71152cf8c67f7b371611669c8bc8d26'),
    ('killer', 'e0da2d53-86f0-440c-a11a-42ffb0b3fd3e', '10.82144/1131e581', SHORT, '', '3fbc234d98337b7acfb40fe664cde6795cb64894b1fa4d41f6911ffdee63c29f'),
    ('sperm', '3855e887-6d48-43a5-ac36-59efa6e18d7d', '10.82144/7629ad4a', LONG, '\n', '86f896f9e837dda7a833312d5f5e745e55f45c1bd0d23916bda64f34e6996dea'))

def get(path):
    q = u.Request('https://api.gbif.org/v1/' + path, headers={'User-Agent': 'research-script'})
    for k in range(5):
        try: return json.load(u.urlopen(q, timeout=90))
        except OSError:
            if k == 4: raise
            time.sleep(5)

for name, key, doi, fields, end, want in TABLES:
    rows = []; o = 0
    while True:
        d = get(f'occurrence/search?datasetKey={key}&limit=300&offset={o}'); rows += [json.dumps({k: r.get(k) for k in fields}) for r in d['results']]; o += 300
        if d['endOfRecords']: break
    b = ('\n'.join(rows) + end).encode(); h = hashlib.sha256(b).hexdigest(); open(os.path.join(sys.argv[1], name + '.jsonl'), 'wb').write(b)
    print(name, key, 'rows', len(rows), 'of', d['count'], '| SHA-256', h, '|', 'same file as in the plan' if h == want else 'NOT the file of the plan', flush=True)
