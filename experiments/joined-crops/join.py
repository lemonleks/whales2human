"""Exact reconstruction from PCM prefix matches. No sound is written."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
import sys
import wave

import numpy as np

DIGEST = '69315b65931c9075e6c6fc0040f745825bfaf19fcbe0377202300ec74f7571ea'


def inventory(directories):
    paths = {}
    digest = sha256()
    for i in range(1, 1502):
        path = next((p/f'{i}.wav' for p in directories if (p/f'{i}.wav').is_file()), None)
        if path is None:
            raise FileNotFoundError(f'missing {i}.wav')
        digest.update(sha256(path.read_bytes()).digest())
        paths[i] = path
    if digest.hexdigest() != DIGEST:
        raise ValueError('S07 inventory mismatch')
    return paths


@dataclass(frozen=True)
class Audio:
    hz: int
    channels: int
    pcm: bytes

    @property
    def width(self):
        return 2*self.channels

    @property
    def frames(self):
        return len(self.pcm)//self.width

    def array(self):
        return np.frombuffer(self.pcm, dtype='<i2').reshape(-1, self.channels)


def audio(path):
    with wave.open(str(path), 'rb') as f:
        assert f.getsampwidth() == 2 and f.getcomptype() == 'NONE'
        assert f.getnchannels() in (1, 2)
        value = Audio(f.getframerate(), f.getnchannels(), f.readframes(f.getnframes()))
        assert value.frames == f.getnframes() and value.hz in (44100, 48000, 96000, 120000)
        return value


def edges(bank,ms=50):
    """Find every equal intersection of at least ms milliseconds containing one file start."""
    by_format = defaultdict(dict)
    for i, a in bank.items():
        by_format[a.hz, a.channels][i] = a
    out = set()
    for (hz, nc), items in by_format.items():
        minimum = (hz*ms+999)//1000
        assert minimum >= 8
        index = defaultdict(list)
        for j, b in items.items():
            if b.frames >= minimum and b.array()[:,0].any():
                index[int.from_bytes(b.pcm[:8], 'little')].append(j)
        if not index:
            continue
        keys = np.array(sorted(index), dtype='<u8')
        for i, a in items.items():
            # A silent first channel cannot supply 16 distinct levels.
            if a.frames < minimum or not a.array()[:,0].any():
                continue
            view = np.ndarray((a.frames-minimum+1,), dtype='<u8',
                              buffer=a.pcm, strides=(a.width,))
            loc = np.searchsorted(keys, view)
            hits = np.flatnonzero((loc < len(keys)) & (view == keys[loc.clip(max=len(keys)-1)]))
            for start in map(int, hits):
                for j in index[int(view[start])]:
                    if i == j:
                        continue
                    b = items[j]
                    size = min(a.frames-start, b.frames)
                    if a.pcm[start*a.width:(start+size)*a.width] != b.pcm[:size*a.width]:
                        continue
                    if len(np.unique(b.array()[:size, 0])) < 16:
                        continue
                    # Signed start of the larger file ID relative to the smaller.
                    out.add((min(i, j), max(i, j), start if i < j else -start))
    return sorted(out)


def offsets(bank, links):
    """Check every cycle. Place the earliest frame at coordinate zero."""
    graph = defaultdict(list)
    for i, j, delta in links:
        graph[i].append((j, delta))
        graph[j].append((i, -delta))
    seen = set()
    groups = {}
    for key in sorted(bank):
        if key in seen:
            continue
        assigned = {key:0}
        stack = [key]
        while stack:
            i = stack.pop()
            for j, delta in graph[i]:
                pos = assigned[i] + delta
                if j in assigned:
                    if assigned[j] != pos:
                        raise ValueError(f'inconsistent cycle involving {i} {j}')
                else:
                    assigned[j] = pos
                    stack.append(j)
        lo = min(assigned.values())
        groups[key] = {k:assigned[k]-lo for k in sorted(assigned)}
        seen.update(assigned)
    return groups


def assemble(bank, placement):
    """Refuse holes or conflicts, including overlaps shorter than 50 ms."""
    data = bytearray()
    first = bank[min(placement)]
    for i, start in sorted(placement.items(), key=lambda item: (item[1], item[0])):
        a = bank[i]
        assert (a.hz, a.channels) == (first.hz, first.channels)
        p = start*a.width
        if p > len(data):
            raise ValueError(f'uncovered frame before {i}')
        overlap = min(len(a.pcm), len(data)-p)
        if data[p:p+overlap] != a.pcm[:overlap]:
            raise ValueError(f'conflicting samples in {i}')
        data.extend(a.pcm[overlap:])
    return Audio(first.hz, first.channels, bytes(data))


def make(directories):
    files = {i:audio(p) for i,p in inventory(directories).items()}
    links = edges(files)
    groups = offsets(files, links)
    joined = {k:assemble(files, placement) for k,placement in groups.items()}
    return files, links, groups, joined


def summary(files, links, groups, joined):
    print('files, translations, components, non-singleton components, files with partners')
    print(len(files), len(links), len(groups), sum(len(v)>1 for v in groups.values()),
          sum(len(v) for v in groups.values() if len(v)>1))
    print('Hz channels files edges groups max_file_frames max_joined_frames group max_seconds')
    for fmt in sorted(set((v.hz, v.channels) for v in files.values())):
        part = {i:a for i,a in files.items() if (a.hz,a.channels) == fmt}
        count = sum(i in part for i,j,d in links)
        keys = [k for k in groups if k in part]
        size,key = max((joined[k].frames,k) for k in keys)
        print(*fmt, len(part), count, len(keys), max(a.frames for a in part.values()),
              size, key, f'{size/fmt[0]:.7f}')
    for name, bank in [('raw',files),('union',joined)]:
        duration = sum(v.frames/v.hz for v in bank.values())
        print(name, 'seconds', f'{duration:.7f}')
    print('sizes', sorted(Counter(map(len, groups.values())).items()))
    print('longest group start frames')
    k = max(joined,key=lambda i:joined[i].frames/joined[i].hz)
    print(' '.join(f'{i}:{n}' for i,n in groups[k].items()))
    by_clip = sorted((i,k,n,files[i]) for k,g in groups.items() for i,n in g.items())
    raw = ''.join(f'{k} {i} {n} {a.frames} {a.hz} {a.channels}\n' for i,k,n,a in by_clip)
    print('placement SHA256', sha256(raw.encode('ascii')).hexdigest())
    if '--table' not in sys.argv:
        return
    print('id component start_frame rate channels frames')
    for k, positions in groups.items():
        for i,n in positions.items():
            a = files[i]
            print(i,k,n,a.hz,a.channels,a.frames)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Leave assertions enabled')
    summary(*make(list(map(Path,(p for p in sys.argv[1:] if p!='--table')))))
