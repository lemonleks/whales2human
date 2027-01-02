"""Local coda library. Only serve rows and recordings selected at startup."""
import argparse
import csv
import hashlib
import json
import math
import re
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit, parse_qsl

import soundfile as sf
import coda_view as view
import library_labels

S19A = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
S07 = 'e3900c2b262cf04214d75244342c40364d34cf337d5188c6237dde0afbc4effe'


def verify(path, expected):
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f'Unexpected file version for {path.name}')


def tags(path):
    verify(path, S19A)
    pairs = {}
    with Path(__file__).resolve().parents[1].joinpath('coda-pairs.csv').open() as ledger:
        for pair in csv.DictReader(ledger):
            if pair['table'] == 'S19A':
                a, b = int(pair['line']), int(pair['other_line'])
                pairs.setdefault(a, []).append(b)
                pairs.setdefault(b, []).append(a)
    with path.open() as stream:
        items = dict(enumerate(csv.DictReader(stream), 2))
    audit = Path(__file__).resolve().parents[2] / 'experiments/s19a-rows/rows.csv'
    with audit.open() as stream:
        faults = {int(r['line']): r for r in csv.DictReader(stream)}
    for row in tag_rows(items, pairs):
        fault = faults.get(int(row['id'].split('-')[-1]))
        if fault:
            problem = 'Repeated click' if int(fault['twice']) else 'Multiple codas'
            row['row_warning'] = f'{problem} in source row (T-4592). Count and type unreliable.'
            row['note'] += ' ' + row['row_warning']
            row['rhythm'] = ''
        yield row


def tag_rows(items, pairs):
    focal = {line for line, item in items.items() if item['Focal'] == '1.0'}
    for line, item in items.items():
        n = int(item['nClicks'])
        gaps = [float(item[f'ICI{i}'] or 0) for i in range(1, 41)]
        if n > 41 or min(gaps[:n-1]) <= 0 or any(v > 0 for v in gaps[n-1:]):
            continue
        times = [float(item['TsTo'])]
        for gap in gaps[:n-1]:
            times.append(times[-1]+gap)
        try:
            day = datetime.strptime(item['Date'].replace('מרץ','03').replace('מאי','05').replace('אפר','04'), '%d-%m-%Y').date().isoformat()
        except ValueError:
            day = ''
        role = {'1.0':'focal','0.0':'other'}.get(item['Focal'], '')
        warnings = []
        # tools/known-faults.csv, coda-after-tag-off. Include straddling calls.
        if item['Tag'] == 'sw106a' and times[-1] >= 30625:
            warnings.append('Tag attachment uncertain from 30,625 s')
        if line in focal and focal.intersection(pairs.get(line, ())):
            warnings.append('Both tags mark possible shared clicks as focal')
        annotation = role
        if warnings:
            role = ''
        note = 'Tag clock. Other tags may contain the same event.'
        if line in pairs:
            note += ' T-3074 possible shared clicks with ' + ', '.join(
                f'coda-s19a-{other}' for other in pairs[line])
        yield dict(id=f'coda-s19a-{line}', recording=item['Tag'], date=day,
                   level='A', place='Dominica', recorder='whale tag 2014-2016',
                   sources=f'S19A line {line}', rhythm=item['guy_coda_type'],
                   caller_label=role, tag_wearer='' if warnings else item['Name'], unit=item['Unit'],
                   annotated_role=annotation, annotated_name=item['Name'],
                   caller_warning='. '.join(warnings),
                   whale=item['Name'] if role == 'focal' else '',
                   click_times_s=' '.join(f'{t:.8f}' for t in times),
                   note=note)


def read_rows(args):
    if args.example:
        verify(args.example, S07)
        yield dict(id='coda-f43a38e6bd', place='Dominica', recording='dswp_44',
                   recorder='boat hydrophone, clip', sources='S07 clip 44 · S01 DominicaCodas.csv line 654', rhythm='2+3',
                   level='D', click_times_s='0.50000 0.54780 0.83110 1.00810 1.20480',
                   note='Illustrative local registration. Caller and absolute time unknown.',
                   terms='DSWP / WhAM, CC BY 4.0')
    if args.tags:
        yield from tags(args.tags)
    if args.csv:
        with args.csv.open() as stream:
            yield from csv.DictReader(stream)


def load(args):
    rows, files = {}, {}
    root = args.audio.resolve() if args.audio else None
    for item in read_rows(args):
        if item.get('trust') == 'rejected' or item.get('copy_of') or item.get('sound_hold'):
            continue
        r = dict.fromkeys(('date utc local_time recorder note check terms rhythm rhythm_how '
                           'depth_m whale sound sound_hold copy_of').split(), '')
        r.update(level='D', channel='0')
        r.update(item)
        uid = r['id']
        if uid in rows or not re.fullmatch(r'coda-[a-zA-Z0-9-]{1,64}', uid):
            raise ValueError(f'Duplicate or invalid id {uid}')
        times = list(map(float, r['click_times_s'].split()))
        if (not 2 <= len(times) <= 100 or not all(math.isfinite(t) for t in times)
                or times[0] < 0 or times[-1]-times[0] > 15
                or any(b <= a for a,b in zip(times,times[1:]))):
            raise ValueError(f'Invalid times for {uid}')
        r.setdefault('trust', dict(A='labelled', B='likely', C='possible', D='weak')[r['level']])
        r.setdefault('start_s', str(times[0]))
        r['clicks'] = str(len(times))
        path = args.example if uid == 'coda-f43a38e6bd' and args.example else None
        if root and r['sound']:
            path = (root/r['sound']).resolve()
            if not path.is_relative_to(root) or path.suffix.lower() not in ('.flac','.wav'):
                raise ValueError(f'Unsafe audio path for {uid}')
        r['reason'] = 'Timing marks only'
        if path and path.is_file():
            meta = sf.info(path)
            if (0 <= int(r['channel']) < meta.channels and 8000 <= meta.samplerate <= 192000
                    and times[-1] < meta.duration):
                files[uid] = path
                r['reason'] = ''
            else:
                r['reason'] = 'Check recording length, channel and sample rate'
        rows[uid] = r
    return rows, files


class Handler(BaseHTTPRequestHandler):
    def out(self, body, mime, status=200, keep=False):
        self.send_response(status)
        self.send_header('Content-Type', mime)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Frame-Options', 'DENY')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.end_headers()
        self.wfile.write(body)

    def _send_json(self, obj, status=200):
        self.out(json.dumps(obj, allow_nan=False).encode(), 'application/json', status)

    def do_GET(self):
        url = urlsplit(self.path)
        try:
            view.serve(self, url.path, dict(parse_qsl(url.query)))
        except (ValueError, KeyError, IndexError, OSError, RuntimeError):
            self.send_error(400)

    def do_POST(self):
        host = self.headers.get('Host')
        if (self.path != '/library/labels' or library_labels.PATH is None
                or host not in (f'127.0.0.1:{self.server.server_port}', f'localhost:{self.server.server_port}')
                or self.headers.get('Origin') != 'http://'+host
                or self.headers.get_content_type() != 'application/json'):
            return self.send_error(403)
        try:
            size = int(self.headers.get('Content-Length','0'))
            if not 0 < size <= 4096:
                return self.send_error(400)
            data = json.loads(self.rfile.read(size))
            if not isinstance(data, dict) or not isinstance(data.get('id'), str):
                return self.send_error(400)
            self._send_json(*library_labels.save(view.ROWS, data))
        except ValueError:
            self.send_error(400)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    for field in ('example','tags','csv','audio','labels','assets'):
        cli.add_argument('--'+field, type=Path)
    cli.add_argument('--port', type=int, default=7874)
    args = cli.parse_args()
    rows, files = load(args)
    if not rows:
        cli.error('Provide --example 44.wav, --tags S19A.csv or --csv catalogue.csv')
    view.register(rows, files)
    view.assets = args.assets
    library_labels.PATH = args.labels
    with ThreadingHTTPServer(('127.0.0.1', args.port), Handler) as server:
        print(f'{len(rows)} entries, {len(files)} with audio. http://127.0.0.1:{args.port}/library', flush=True)
        server.serve_forever()
