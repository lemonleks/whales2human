"""Compare the January 31 step on two recorders using range reads."""
from datetime import datetime
from hashlib import sha256
from io import RawIOBase
from urllib.request import Request, urlopen

import numpy as np
import soundfile as sf

FILES = [
    ('HI01', '671129638', '050039', '1676062542289848', 609329482),
    ('HI03', '1208496153', '024406', '1676062700893139', 581938394),
]
TIMES = ['071407', '071602', '071910', '072027']
HASHES = {
    "HI01": "8f3b4fd6c87c5d1738c2eb1fff6a4d05d4a1e644c9cd5c39e1204e74ea1b7dec",
    "HI03": "e3d38c59543bf518df94d39b9591e6ccb9c3f935bb466da6b93bc28dffb2d40c",
}


class Remote(RawIOBase):
    """Provide libsndfile with seekable access to one pinned generation."""
    def __init__(self, url, size):
        self.url, self.size = url, size
        self.pos = 0
        self.blocks = {}

    def tell(self):
        return self.pos

    def seek(self, offset, whence=0):
        self.pos = (0, self.pos, self.size)[whence] + offset
        return self.pos

    def readinto(self, buf):
        n = 0
        while n < len(buf) and self.pos < self.size:
            start = self.pos // 1048576 * 1048576
            if start not in self.blocks:
                end = min(start + 1048576, self.size) - 1
                req = Request(self.url, headers={'Range': f'bytes={start}-{end}'})
                with urlopen(req, timeout=60) as r:
                    assert r.headers['Content-Range'] == f'bytes {start}-{end}/{self.size}'
                    data = r.read()
                    assert len(data) == end-start+1
                    self.blocks[start] = data
            part = self.blocks[start][self.pos-start:self.pos-start+len(buf)-n]
            buf[n:n+len(part)] = part
            self.pos += len(part)
            n += len(part)
        return n


def levels(x):
    frames = x.reshape(100, 4800)
    w = np.hanning(4800)
    y = (frames - frames.mean(axis=1, keepdims=True)) * w
    p = abs(np.fft.rfft(y))**2 * 2 / (4800 * (w @ w))
    power = np.array([p[:, a:b].sum(axis=1) for a, b in
                      [(10, 100), (100, 800), (800, 2000)]])
    # Recount via both signs of the full spectrum and frequency masks.
    hz = abs(np.fft.fftfreq(4800, 1/48000)).round()
    full = abs(np.fft.fft(y))**2 / (4800 * sum(w*w))
    for row, (lo, hi) in zip(power, [(100, 1000), (1000, 8000), (8000, 20000)]):
        np.testing.assert_allclose(row, full[:, (hz >= lo) & (hz < hi)].sum(axis=1),
                                   rtol=1e-9, atol=0)
    stats = np.array([np.sort(power)[:, 9], np.median(power, axis=1)])
    assert np.all(stats > 0)
    return 10*np.log10(stats)


def clock_time(stamp):
    return datetime.strptime(stamp, '%H%M%S')


def compare(site, serial, start, version, size):
    name = f'SanctSound_{site}_01_{serial}_20190131T{start}Z.flac'
    url = ('https://storage.googleapis.com/noaa-passive-bioacoustic/sanctsound/audio/'
           f'{site.lower()}/sanctsound_{site.lower()}_01/audio/{name}?generation={version}')
    digest = sha256()
    rows = []
    with sf.SoundFile(Remote(url, size)) as f:
        assert f.channels == 1 and f.samplerate == 48000 and f.format == 'FLAC'
        for t in TIMES:
            offset = (clock_time(t) - clock_time(start)).seconds * 48000
            assert f.seek(offset) == offset
            x = f.read(480000)
            digest.update(x.astype('<f8').tobytes())
            rows.append(levels(x))
            print(site, t, rows[-1][0], flush=True)
    assert digest.hexdigest() == HASHES[site]
    before, after = np.split(np.array(rows), 2)
    pairs = (after[:, None] - before).reshape(4, 2, 3)
    change = after.mean(axis=0) - before.mean(axis=0)
    np.testing.assert_allclose(change, pairs.mean(axis=0))
    print('change, min, max (quiet then median)', change, pairs.min(0), pairs.max(0))
    return change


if __name__ == '__main__':
    np.set_printoptions(precision=3)
    first, second = [compare(*row) for row in FILES]
    print('HI03 minus HI01', second-first)
