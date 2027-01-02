"""Extract the four 1 Hz tracks from S09 outside git. No audio is read."""

import argparse
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np

DIGEST = "6fee112205314e065d5f86b2ff7173e32a69a0b420a255d68660ca7573996d8b"
FILE = "2023-12-19--21-55-13--01-42-19.hdf5"


def read(path):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != DIGEST:
        raise ValueError("unexpected S09 positions")
    tracks = np.frombuffer(raw, dtype="<f8").reshape(6139, 4, 3)
    if not np.isfinite(tracks).all():
        raise ValueError("missing position")
    return tracks


def extract(output, local):
    import h5py
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from lead_download import Archive

    start = np.datetime64("2023-12-19T21:55:13")
    seconds = start + np.arange(1323, 1600) * np.timedelta64(1, "s")
    columns = []
    with h5py.File(local if local else Archive(FILE), "r") as h:
        for c in "ABCD":
            buoy = h["recorders/Rec-" + c]
            track = buoy["track"]
            top = buoy["channels/Tetra-Top"]
            for obj, hz in ((track, 1), (top, 100000)):
                if np.datetime64(obj.attrs["start_time"]) != start or obj.attrs["sample_rate"] != hz:
                    raise ValueError("unexpected time base")
            if not np.array_equal(track["time"][1323:1600].astype("datetime64[ns]"), seconds):
                raise ValueError("unexpected time index")
            columns.extend(track[axis][:] for axis in "xyz")
    payload = np.column_stack(columns).astype("<f8").tobytes()
    if sha256(payload).hexdigest() != DIGEST:
        raise ValueError("changed track digest")
    with output.open("xb") as dest:
        dest.write(payload)
    print("Verified four S09 tracks", DIGEST)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="new private .f64 file outside the repository")
    parser.add_argument("--local", type=Path, help="original HDF5 file instead of HTTP ranges")
    args = parser.parse_args()
    extract(args.output, args.local)
