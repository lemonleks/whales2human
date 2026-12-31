"""Trace selected operations on the 160 previously checked synthetic inputs."""
from pathlib import Path
from unittest.mock import patch
import argparse
import platform
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import cutoff_stages as stages
import numpy as np
import echo_free as e
import steer as s
import trim
import variable


def trace(x, tau):
    # Reconstruct the steering transform and check it against the implementation.
    f = s.rfft(x.astype('f', copy=False), n=s._FFT, axis=-1, workers=1)
    arg = 1j*tau[:, :, None].astype('f')*s._OMEGA
    phase = np.exp(arg)
    shifted = f.copy()
    shifted *= phase
    q = s._SIZE
    folded = shifted[:, None, :, :q]*s._BANK[None, :, None, :q]
    folded += shifted[:, None, :, q:-1]*s._BANK[None, :, None, q:-1]
    waves = s.ifft(folded, axis=3, workers=1)[:, :, :, :1024]
    np.testing.assert_array_equal(waves, s._waves(x, tau))
    selected = e.rfft(x, n=e.FFT, axis=2, workers=1)[:, :, e.K]
    arg2 = 1j*tau[:, :, None].astype('f')*e.W[e.K]
    phase2 = np.exp(arg2)
    direct = (selected * phase2).sum(axis=1)/2.
    return dict(fft=f, argument=arg, phase=phase, shifted=shifted, folded=folded,
                waves=waves, magnitude=abs(waves), selected=selected, argument2=arg2,
                phase2=phase2, direct=direct, beams=np.stack(e._beams(x, tau)))


def store(work, runtime):
    assert platform.system() == {'W': 'Windows', 'L': 'Linux'}[runtime]
    np.savez(work / ('constants' + runtime + '.npz'), omega=s._OMEGA, bank=s._BANK,
             omega2=e.W, indices=e.K, bank2=e.BANK)
    for i, (x, tau) in enumerate(zip(*stages.load(work, 'W'))):
        np.savez(work / f'trace{runtime}{i}.npz', **trace(x, tau))


def substitute(x, tau, waves, beams):
    def give_waves(*_):
        # The steering path mutates its own output. Preserve the crop and strides.
        buf = np.empty((*waves.shape[:3], s._SIZE), dtype=waves.dtype)
        buf[..., :1024] = waves
        return buf[..., :1024]
    with (patch.object(s, '_waves', give_waves), patch.object(trim, '_waves', give_waves),
          patch.object(variable, '_waves', give_waves),
          patch.object(e, '_beams', lambda *_: tuple(beams))):
        return variable.search(x, tau)


def check(work):
    assert platform.system() == 'Windows'
    counts = {}

    def add(key, a, b):
        assert a.shape == b.shape and np.isfinite(a).all() and np.isfinite(b).all()
        changed, total = counts.get(key, (0, 0))
        counts[key] = (changed + int(np.count_nonzero(a != b)), total + a.size)

    with np.load(work / 'constantsW.npz', allow_pickle=False) as w, \
            np.load(work / 'constantsL.npz', allow_pickle=False) as l:
        for key in w.files:
            add(key, w[key], l[key])
    for i, (x, tau) in enumerate(zip(*stages.load(work, 'W'))):
        with np.load(work / f'traceW{i}.npz', allow_pickle=False) as w, \
                np.load(work / f'traceL{i}.npz', allow_pickle=False) as l:
            for key in w.files:
                add(key, w[key], l[key])
            for label, src in [('WW', w), ('LW', l)]:
                ref = np.load(work / ('small' + label + '.npy'), allow_pickle=False)
                z = substitute(x, tau, src['waves'], src['beams'])
                add('substitution_vs_' + label, z, ref[20*i:20*i+20])
    assert counts['substitution_vs_WW'] == (0, 27520)
    stages.cc.write(work / 'operations.json', counts)
    print(counts)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=['W', 'L', 'check'])
    parser.add_argument('--work', type=Path, required=True)
    args = parser.parse_args()
    if args.stage == 'check':
        check(args.work)
    else:
        store(args.work, args.stage)
