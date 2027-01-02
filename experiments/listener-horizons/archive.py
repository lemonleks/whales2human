"""Pin public, already-derived tables and decode UTC recording spans."""
import csv
from datetime import datetime, timedelta, timezone
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PINS = """01e179d55243d1827a63ee76e056ce7fdfdd1058361b3facabc45f975d35ddc4  slow-listeners/2022-listeners.csv
878f60ef1afe452a83ef5816ed780e85558904712715928db47b3d4b824498c4  slow-listeners/2022-bouts.csv
22ec33ad9579764df90b7f5d3177e659757175592b4c7417262e843241182fa0  slow-listeners/2022-recordings.csv
9c61016fb902dd0abf1f399e08a63284492d5b171a97932cc2da00efd3ee6e40  slow-listeners/2024-listeners.csv
65db8ffbea482673b53457f2f982d5a8b177654b8b3011293566818ab83c1c31  slow-listeners/2024-bouts.csv
62cef8f0a606af10ee9e07f8a38aafa64662bd86eb1b370f0af50131019fa5e9  slow-listeners/2024-recordings.csv
173ab1419467840f841c5035e98b006350da9f2a594736bb25e9c401c1a4456b  slow-listeners/2023-bouts.csv
fdcc87b1291b2166dc0f486262f3da84774782bb155b7d290681914793d95c4d  slow-listeners/2023-recordings.csv
ecde95d417ed619a6261a851b626fa67c984a5e926d49f00621a3e164d0147de  slow-listeners-gulf/cases.csv
"""


def check():
    for line in PINS.splitlines():
        digest, name = line.split()
        if sha256((ROOT / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f'Input differs: {name}')


def rows(name):
    with (ROOT / name).open(newline='', encoding='utf-8') as file:
        yield from csv.DictReader(file)


def stamp(name):
    return datetime.strptime(name.split('.')[1], '%Y%m%dT%H%M%SZ').replace(tzinfo=timezone.utc)


def dates(name, seconds):
    t = stamp(name)
    if seconds < 1:
        raise ValueError(name)
    return {t.date(), (t + timedelta(seconds=seconds - 1)).date()}


def week(name):
    return int(stamp(name).timestamp()) // 604800
