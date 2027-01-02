"""Verify the frozen W02 source inputs. Keep the decision key sealed until comparison."""
import csv
from dataclasses import dataclass
import hashlib
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
TABLES = {
    'dive-events.csv': '12b3e74147c3ee497712ee967bd9b88346ae4936aa61e3519be10cac7efb1429',
    'behaviour-labels/deployments.csv': 'a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee',
    'pressure-faults/faults.csv': '2d242b05a197c5f1ded51ba5e954e2a51449c26ae0b501f3f56786501e67a9f2',
}
DIALOGUE = 'S01/sperm-whale-dialogues.csv'


def checked(filename, expected):
    with filename.open('rb') as binary:
        digest = hashlib.file_digest(binary, 'sha256').hexdigest()
    if digest != expected:
        raise ValueError(f'wrong input release: {filename.name}')


def read(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))


@dataclass(frozen=True)
class Anchor:
    row: int
    tag: str
    date: str

    @property
    def stem(self):
        return f'sw{self.date[2:4]}_{self.tag[2:]}'

    @property
    def path(self):
        return f'S06/{self.stem}prh10.mat'


def inventory(folder):
    for name, digest in TABLES.items():
        checked(ROOT / name, digest)
    rows = [Anchor(int(r['dialogue_row']), r['tag'], r['date'])
            for r in read(ROOT / 'dive-events.csv')]
    paths = {r.path for r in rows}
    assert len(rows) == len(set(r.row for r in rows)) == 45
    assert len(paths) == 12 and len(set(r.date for r in rows)) == 7
    pins = {}
    for line in (ROOT / 'inputs.sha256').read_text().splitlines():
        if line.strip() and not line.startswith('#'):
            digest, name = line.split(maxsplit=1)
            pins[name] = digest
    for name in sorted(paths | {DIALOGUE}):
        checked(folder / name, pins[name])
    return rows


if __name__ == '__main__':
    items = inventory(Path(sys.argv[1]))
    for path in sorted({r.path for r in items}):
        group = [r for r in items if r.path == path]
        print(group[0].date, path, len(group))
