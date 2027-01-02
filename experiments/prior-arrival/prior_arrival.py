"""Compare matched and adjacent arrivals on the fixed #5493 histories."""

import argparse
from collections import Counter
from fractions import Fraction
import hashlib
import json
from pathlib import Path
import sys

from scipy import signal
import soundfile as sf


def previous(experiments):
    hashes = {
        "receiver-sign/receiver_sign.py": "bca9d3c1a15e9ebc68b9bbe2c82b6d71e5c795cc13a140aa5ff9481823eb7692",
        "receiver-sign/links.py": "b1c0d24d81d419f0a1872057e2484d9c263defc0725f3e02518229f79ac7153b",
        "close_lead.py": "dfb970eb2e8e09e99a918e73cdcb0dfa8a535af5d5cd1f3a521a7e30e43325d5",
        "close-lead.sha256": "c7e6f84aa17241fe5dc0b166a73761785de3896f06bd480d595c6394db8c6f37",
    }
    for name, digest in hashes.items():
        content = (experiments / name).read_bytes().replace(b"\r\n", b"\n")
        if hashlib.sha256(content).hexdigest() != digest:
            raise ValueError(f"changed #5493 input: {name}")
    sys.path.insert(0, str(experiments.resolve() / "receiver-sign"))
    import receiver_sign
    return receiver_sign


def histories(root, ref):
    events = ref.links.lock(root)
    digest = hashlib.sha256(json.dumps(events, separators=(",", ":")).encode()).hexdigest()
    if digest != "081b451efa0e0242e73c9ef32893668dca85a8f54dbb1626947135bb6eb78256":
        raise ValueError("different #5493 histories")
    return events


def measure(root, events, ref):
    # Both positions use the filter context of B4, including across a block edge.
    rate = ref.F
    filters = [signal.butter(4, band, btype="bandpass", fs=rate, output="sos")
               for band in ref.BANDS]
    data = {e: ([], []) for e in events}
    with sf.SoundFile(root / ref.links.lead.WAV) as source:
        for k, channel in enumerate(ref.CHANNELS):
            source.seek(0)
            y = signal.resample_poly(source.read()[:, "ABCD".index(channel)], 12, 25)
            for j in sorted(set(map(ref.links.block, events))):
                start = (5 + 29 * j - 3) * rate
                x = y[start:start + 35 * rate]
                if len(x) != 35 * rate:
                    raise ValueError("short filter block")
                x = x - x.mean()
                waves = [signal.sosfiltfilt(sos, x, padtype="odd", padlen=27) for sos in filters]
                for e in events:
                    if ref.links.block(e) == j:
                        for row, t in zip(data[e], e[k][-2:], strict=True):
                            center = ref.tick(t) - start
                            row.append(tuple(start + ref.local_peak(w, center) for w in waves))
    return data


def describe(data, ref):
    print("channel distinct3 distinct4 shared max_uses")
    for k, c in enumerate(ref.CHANNELS):
        a, b = (Counter(e[k][i] for e in data) for i in (2, 3))
        print(c, len(a), len(b), len(a.keys() & b.keys()), max((a + b).values()))
    print("channel_position earlier tied later wide_edge narrow_edge")
    for i in (0, 1):
        for k, c in enumerate(ref.CHANNELS):
            signs = [ref.signs(rows[i])[k] for rows in data.values()]
            edges = [sum(abs(rows[i][k][band] - ref.tick(e[k][i+2])) == 96
                         for e, rows in data.items()) for band in (0, 1)]
            print(c + str(i + 3), *(signs.count(s) for s in (-1, 0, 1)), *edges)


def counts(rows, partners=(1, 2, 3)):
    """rows holds two sign vectors per history, each in B,C,D,A order."""
    n = same = previous_hit = reverse = next_hit = both = 0
    for third, fourth in rows:
        for k in partners:
            n += 1
            s44 = fourth[0] != 0 and fourth[0] == fourth[k]
            s43 = fourth[0] != 0 and fourth[0] == third[k]
            same += s44
            previous_hit += s43
            both += s44 and s43
            reverse += third[0] != 0 and third[0] == third[k]
            next_hit += third[0] != 0 and third[0] == fourth[k]
    return (n, same, previous_hit, reverse, next_hit, same - both,
            previous_hit - both, both, n - same - previous_hit + both)


def pp(x):
    return f"{float(x * 100):.4f}"


def show(label, row):
    n, same, prev, reverse, later, *_ = row
    if not n:
        print(label, *row, "NA NA NA")
        return None, None
    forward = Fraction(same - prev, n)
    backward = Fraction(reverse - later, n)
    print(label, *row, pp(forward), pp(backward), pp((forward + backward) / 2))
    return forward, backward


def decision(main, checks):
    if main <= 0:
        return "failed"
    if main < Fraction(1, 10) or any(x is None or x <= 0 for x in checks):
        return "unresolved"
    return "supported here"


def report(data, ref):
    def directions(tie):
        return {e: (ref.signs(a, tie), ref.signs(b, tie)) for e, (a, b) in data.items()}

    signs = directions(0)
    by_partner = [counts(signs.values(), (k,)) for k in (1, 2, 3)]
    separate = ref.disjoint(data)
    if [r[1] for r in by_partner] != [57, 45, 48] or len(separate) != 39:
        raise ValueError("changed #5493 result or disjoint selection")
    describe(data, ref)
    print("set n S44 S43 S33 S34 gained lost both neither forward_pp reverse_pp mean_pp")
    main, reverse = show("main", counts(signs.values()))
    for c, row in zip(ref.CHANNELS[1:], by_partner, strict=True):
        show("B" + c, row)
    omissions = []
    block = ref.links.block
    for j in sorted(set(map(block, data))):
        label = str(5 + j * 29)
        show(label, counts(s for e, s in signs.items() if block(e) == j))
        rest = counts(s for e, s in signs.items() if block(e) != j)
        omissions.append(show("omit_" + label, rest)[0])
    print("omission range pp", pp(min(omissions)), pp(max(omissions)))
    one, _ = show("one_tick_tie", counts(directions(1).values()))
    subset, _ = show("disjoint", counts(signs[e] for e in separate))
    print("Same arrival advantage", decision(main, [reverse, *omissions, one, subset]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="S87M WAV and two annotation files")
    parser.add_argument("experiments", type=Path, help="experiments directory from pinned #5493")
    args = parser.parse_args()
    ref = previous(args.experiments)
    report(measure(args.directory, histories(args.directory, ref), ref), ref)
