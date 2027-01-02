"""Four-channel spectrum and microphone omissions."""

import numpy as np

FS = 16000


def crop(p, frame, n, shift=0):
    start = p.time(frame) - n // 2 - shift
    assert start >= 0 and start + n <= len(p.x)
    return p.x[start : start + n]


def norm2(x, axis=None):
    return np.sum(np.abs(x) ** 2, axis=axis)


class Model:
    def forward(self, data):
        return np.fft.rfft(data * self.window[:, None], axis=0)[self.use, :]

    def inverse(self, U):
        a = np.zeros((self.n // 2 + 1, *U.shape[1:]), dtype=complex)
        a[self.use] = U
        return np.fft.irfft(a, n=self.n, axis=0)

    def wave(self, p, frame, shift=0):
        return self.forward(crop(p, frame, self.n, shift))

    def get(self, x, key):
        h = self.index[key]
        coefficients = np.einsum("fij,fj->fi", h.inv, x)
        components = h.H[:, 2, :] * coefficients
        return components

    def locate(self, component, centre):
        x = self.inverse(component)
        energy = np.convolve(x * x, np.ones(12), "same")
        start = self.n // 2 - 32
        r = start + np.argmax(energy[start : start + 65])
        return int(r + centre - self.n // 2), energy[r]

    def loss(self, X):
        # (batch, frequencies, four hydrophones)
        x = np.stack(X) if isinstance(X, list) else X
        if x.ndim == 2:
            x = x[None, :, :]
        power = norm2(x, axis=(1, 2))
        out = {}
        for name, h in self.index.items():
            residual = norm2(np.einsum("fij,bfj->bfi", h.res, x), axis=1)
            missing = norm2(np.einsum("fij,bfj->bfi", h.held, x), axis=1)
            out[name] = np.column_stack(
                [
                    residual.sum(1) / power,
                    missing.sum(1) / power,
                    missing / np.maximum(norm2(x, axis=1), 1.0e-40),
                ]
            )
        return out


class Design:
    def __init__(self, H):
        self.H = H
        self.inv = np.linalg.pinv(H)
        self.res = np.eye(4)[None, :, :] - H @ self.inv
        self.held = np.tile(np.eye(4, dtype=complex)[None, :, :], (len(H), 1, 1))
        self.worst = []
        for j in range(4):
            keep = [k for k in range(4) if j != k]
            t = H[:, keep, :]
            self.held[:, j, keep] = -(H[:, j : j + 1, :] @ np.linalg.pinv(t))[:, 0, :]
            self.worst.extend(np.linalg.cond(t))
