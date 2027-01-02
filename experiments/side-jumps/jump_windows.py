"""Versioned side-channel cuts for four-step histories. Keep the cache outside git."""

from hashlib import sha256
from pathlib import Path
import sys

import h5py
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lead_download import Archive

BUOYS = "BCDA"
RATE = 100000
ALIGN = 132514030
FILE = "2023-12-19--21-55-13--01-42-19.hdf5"
DIGEST = "1b0d2665423915014fbf69f38756bfec3135eaa783eea161cecffd8d6228a5f2"


def panel(directory, ref, track):
    # The fixed geometry labels precede any reading of the side channels.
    for path, digest in {
        "top-arrivals/top_arrivals.py": "b03f0a2f2788875e7bd9a59665c6addb83cdc7358386e8d9764e7543f43f7f38",
        "top-arrivals/top_tracks.py": "dd786d2724aaa44b50f282109ac4b3730cf1554392c72c74a75fa3de1222b09c",
        "s09-tdoa-branches/score.py": "256ea74223e0207dc082dbf0fe1e37b4ee0dc0f255ce57236b2ac12bcd7a2f27",
    }.items():
        if sha256((ref / path).read_bytes().replace(b"\r\n", b"\n")).hexdigest() != digest:
            raise ValueError(f"changed geometry input {path}")
    sys.path.insert(0, str(ref.resolve() / "top-arrivals"))
    import top_arrivals as prior
    events, kept = prior.locked(directory, ref)
    tracks = prior.top_tracks.read(track)
    ticks = [[channel[-1] for channel in event] for event in events]
    labels = []
    for row in ticks:
        case = prior.classify(tracks, row)
        labels.append("excluded" if case.excluded else "feasible" if case.witness else "open")
    if [labels.count(k) for k in ("excluded", "feasible", "open")] != [9, 89, 1]:
        raise ValueError("changed source groups")
    return events, labels, kept


def roster(events):
    return [(b, t) for k, b in enumerate(BUOYS)
            for t in sorted({t for e in events for t in e[k]})]


def runs(ticks):
    # A one-second HDF5 chunk may contain several nominated peaks.
    spans = []
    for t in ticks:
        left, end = (t - 4000) // RATE, (t + 3999) // RATE + 1
        if spans and left <= spans[-1][1]:
            spans[-1][1] = max(end, spans[-1][1])
        else:
            spans.append([left, end])
    return spans


def extract(keys, local=None):
    archive = None if local else Archive(FILE)
    data = np.empty((len(keys), 3, 8000), dtype="<f4")
    serials = set()
    with h5py.File(local or archive, "r") as h:
        for b in BUOYS:
            rows = [(i, ALIGN + t) for i, (key, t) in enumerate(keys) if key == b]
            spans = runs([t for i, t in rows])
            for j, side in enumerate("ABC"):
                ch = h[f"recorders/Rec-{b}/channels/Tetra-{side}"]
                name = ch.attrs["hydrophone_serial_number"]
                if (name in serials or ch.chunks != (RATE,) or not ch.fletcher32
                        or ch.attrs["sample_rate"] != RATE or ch.attrs["signal_unit"] != "Pa"
                        or np.datetime64(ch.attrs["start_time"]) != np.datetime64("2023-12-19T21:55:13")):
                    raise ValueError("unexpected side sensor or sample clock")
                serials.add(name)
                n = 0
                for left, end in spans:
                    piece = (archive.piece(ch, left, end - left) if archive is not None
                             else ch[left * RATE:end * RATE])
                    for i, tick in rows:
                        if left * RATE <= tick < end * RATE:
                            t = tick - left * RATE
                            data[i, j] = piece[t-4000:t+4000]
                            n += 1
                if n != len(rows):
                    raise ValueError("incomplete windows")
    return data


def frames(keys, cache, local):
    if [sum(c == b for c, _ in keys) for b in BUOYS] != [189, 191, 190, 189]:
        raise ValueError("changed clock roster")
    fresh = not cache.exists()
    x = extract(keys, local) if fresh else np.memmap(cache, mode="r", dtype="<f4")
    if sha256(x).hexdigest() != DIGEST:
        raise ValueError("unexpected decoded window digest")
    if fresh:
        with cache.open("xb") as stream:
            x.tofile(stream)
    return x.reshape(len(keys), 3, 8000)
