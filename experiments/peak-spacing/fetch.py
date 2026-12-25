"""Download only the pinned NOAA prefixes and annotation tables outside the repo."""
import csv
import hashlib
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import Request, urlopen

HERE = Path(__file__).resolve().parent
ROOT = 'https://storage.googleapis.com/noaa-passive-bioacoustic/'


def get(task):
    key, size, digest, total = task
    path = dest / Path(key).name
    if not path.exists():
        headers = {'Range': f'bytes=0-{size - 1}'} if size else {}
        for attempt in range(5):
            try:
                with urlopen(Request(ROOT + key, headers=headers), timeout=90) as r:
                    if size and r.headers['Content-Range'] != f'bytes 0-{size - 1}/{total}':
                        raise ValueError((key, r.headers['Content-Range']))
                    data = r.read()
                if size and len(data) != size:
                    raise OSError(f'Short read of {key}')
                break
            except OSError:
                if attempt == 4:
                    raise
                time.sleep(2 ** attempt)
    else:
        data = path.read_bytes()
    actual = hashlib.sha256(data).hexdigest()
    if (size and len(data) != size) or (digest and digest != actual):
        raise ValueError(f'Unexpected size or version for {key}')
    if not path.exists():
        path.write_bytes(data)
    return f'{actual}  {key}'


if __name__ == '__main__':
    dest = Path(sys.argv[1]).resolve()
    if dest.is_relative_to(HERE.parents[1]):
        raise ValueError('Use a directory outside the repository')
    dest.mkdir(parents=True, exist_ok=True)
    lock = HERE / 'prefixes.sha256'
    pins = {key: h for h, key in (line.split() for line in lock.read_text().splitlines())}
    labels = [line.split() for line in (HERE / 'labels.sha256').read_text().splitlines()]
    tasks = [(key, 0, h, None) for h, key in labels]
    for row in csv.DictReader((HERE / 'files.csv').open()):
        key = row['object']
        size = (64 if row['role'] == 'donor' else 16) * 2**20
        tasks.append((key, size, pins[key], row['bytes']))
    with ThreadPoolExecutor(4) as pool:
        for line in pool.map(get, tasks):
            print(line, flush=True)
