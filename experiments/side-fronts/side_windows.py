"""Extract only the four local sensors at the fixed marks, outside git."""

from hashlib import sha256
from pathlib import Path
import sys

import h5py
import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lead_download import Archive

BUOYS = "BCDA"
DEPTH = dict(A=10.2, B=19.1, C=19.4, D=9.6)
HALF = 17700
RATE = 100000
FILE = "2023-12-19--21-55-13--01-42-19.hdf5"
ALIGN = 132514030
DIGEST = "0f782c57f8ed0d2de7727bc034f75007946c2ad8743f70c27528e807f308c888"
WAV = "2023-12-19--22-10-13--fully_annotated_clip.wav"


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
    return ticks, labels, kept


def prefetch(archive, channel, ticks):
    # Coalesce adjacent one-second chunks for the HTTP range reader from #87.
    archive.audio.clear()
    seconds = {s for t in ticks for s in range((t - HALF) // RATE, (t + HALF - 1) // RATE + 1)}
    chunks = [channel.id.get_chunk_info_by_coord((s * RATE,)) for s in sorted(seconds)]
    spans = []
    for a, b in sorted((ch.byte_offset, ch.byte_offset + ch.size) for ch in chunks):
        if spans and a - spans[-1][1] <= 100000 and b - spans[-1][0] <= 16000000:
            spans[-1][1] = b
        else:
            spans.append([a, b])
    archive.audio = [(a, archive.fetch(a, b - a)) for a, b in spans]


def extract_buoy(h, archive, buoy, ticks, serials):
    group = h["recorders/Rec-" + buoy]
    if group.attrs["array_depth_m"] != DEPTH[buoy]:
        raise ValueError("unexpected array depth")
    raw = np.empty((len(ticks), 4, 2 * HALF), dtype="<f4")
    for j, name in enumerate(("Top", "A", "B", "C")):
        ch = group["channels/Tetra-" + name]
        sensor = ch.attrs["hydrophone_serial_number"]
        if sensor in serials:
            raise ValueError("repeated sensor")
        serials.add(sensor)
        if (ch.attrs["sample_rate"] != RATE or ch.attrs["signal_unit"] != "Pa"
                or np.datetime64(ch.attrs["start_time"]) != np.datetime64("2023-12-19T21:55:13")
                or ch.chunks != (RATE,) or not ch.fletcher32):
            raise ValueError("unexpected channel metadata")
        if archive is not None:
            prefetch(archive, ch, ticks)
        for i, tick in enumerate(ticks):
            raw[i, j] = ch[tick - HALF:tick + HALF]
    return raw


def frames(ticks, output, local=None):
    shape = (len(ticks), 4, 4, 2 * HALF)
    if not output.exists():
        archive = None if local else Archive(FILE)
        data = np.empty(shape, dtype="<f4")
        serials = set()
        with h5py.File(local or archive, "r") as h:
            for k, key in enumerate(BUOYS):
                centres = [row[k] + ALIGN for row in ticks]
                data[:, k] = extract_buoy(h, archive, key, centres, serials)
        if sha256(data).hexdigest() != DIGEST:
            raise ValueError("unexpected decoded pressure windows")
        with output.open("xb") as stream:
            data.tofile(stream)
        return data
    data = np.memmap(output, mode="r", dtype="<f4")
    if sha256(data).hexdigest() != DIGEST:
        raise ValueError("unexpected cached pressure windows")
    return data.reshape(shape)


def align(directory, ticks, data):
    with sf.SoundFile(directory / WAV) as wav:
        for k, key in enumerate(BUOYS):
            scores = []
            for row, frame in zip(ticks, data, strict=True):
                wav.seek(row[k] - 250)
                x = np.diff(wav.read(500)[:, "ABCD".index(key)])
                y = np.diff(frame[k, 0, HALF-250:HALF+250].astype(float))
                denom = np.linalg.norm(x) * np.linalg.norm(y)
                scores.append(abs(x @ y) / denom if denom > 0 else 0.0)
            median = np.median(scores)
            print("Top alignment", key, "median", f"{median:.5f}", "min", f"{min(scores):.5f}")
            if not median >= .90:
                raise ValueError("Top alignment check failed")
