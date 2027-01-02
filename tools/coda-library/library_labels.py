"""Local unblinded annotations. Never feed these into blind validation."""
import json
import os
from pathlib import Path
from datetime import datetime, timezone
from threading import Lock

PATH = None  # set by serve.py
LOCK = Lock()
VALUES = ('coda', 'unsure', 'fp', '')


def _read(rows):
    latest = {}
    if PATH.exists():
        with PATH.open() as f:
            for line in f:
                event = json.loads(line)
                uid = event['id']
                if uid in rows and event['recording'] == rows[uid]['recording'] and event['start'] == rows[uid]['start_s']:
                    latest[uid] = event
    return latest


def latest(rows):
    with LOCK:
        return _read(rows)


def save(rows, data, source='library'):
    uid = data.get('id')
    value = data.get('value')
    note = data.get('note', '')
    if uid not in rows or value not in VALUES or not isinstance(note, str) or len(note)>300:
        return {'error':'Invalid entry, label or note'}, 400
    with LOCK:
        old = _read(rows).get(uid, {})
        rev = old.get('rev', 0)
        if data.get('rev') != rev:
            return {'error':'Label changed elsewhere. Check the new label and retry.', 'current':old}, 409
        row = rows[uid]
        event = dict(id=uid, recording=row['recording'], start=row['start_s'],
                     value=value, note=note.strip() if value else '', rev=rev+1,
                     source=source, time=datetime.now(timezone.utc).isoformat())
        with PATH.open('a') as out:
            out.write(json.dumps(event)+'\n')
            out.flush()
            os.fsync(out.fileno())
        return event, 200
