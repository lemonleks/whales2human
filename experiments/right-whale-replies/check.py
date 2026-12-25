"""A second program for the two main numbers. Shares only the file reader with the first. Time in steps of 15 seconds, Poisson counts in each
step, fitted by turns (EM): share out every call between background, own bout and link, then fit each part.
python3 -I check.py ccb.RData"""
import os, sys
import numpy as np
from scipy.linalg import solve
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rdata import load

STEP, DECAY, MEMORY, CURVE = .25, .151, 60., .6


def run(back):
    d = load(sys.argv[1])
    t, m, D = np.array(d['data']['ts'], float), np.array(d['data']['marks']).astype(int), np.array(d['distmat'], float)
    end, K = 12930., 10
    if back:
        t = end - t
    M = int(end / STEP)
    n = np.array([np.bincount(np.minimum((t[m == k] / STEP).astype(int), M - 1), minlength=M) for k in range(K)]).astype(float)
    # pull of the past calls of each recorder, in each step
    P = np.zeros((K, M)); r = np.exp(-DECAY * STEP); s = np.zeros(K)
    for i in range(M):
        P[:, i] = s * np.exp(-DECAY * STEP / 2) if i else 0
        s = s * r + n[:, i]
    nb = ((D > 0) & (D < 10)).astype(float)
    Q = nb @ P
    # background on knots every 20 minutes, as constant pieces around the knots
    B = int(end // 20) + 1
    mid = (np.arange(M) + .5) * STEP
    knot = np.minimum(np.round(mid / 20).astype(int), B - 1)
    size = np.bincount(knot, minlength=B) * STEP
    clock = np.arange(B) * 20.
    clock = (end - clock if back else clock) + 901
    nt = np.array(d['noise']['ts'], float)
    want = clock - 901
    Z = np.array([np.interp(want, nt, np.array(d['noise']['maru_%d' % k], float)) for k in range(K)])
    Z = (Z - Z.mean(1, keepdims=True)) / Z.std(1, keepdims=True)
    w1 = 2 * np.pi * clock / 1440
    X = np.array([np.c_[np.ones(B), Z[k], *[f(q * w1) for q in (1, 2, 3) for f in (np.sin, np.cos)]] for k in range(K)])
    p = X.shape[2]
    b = np.zeros((K, p)); b[:, 0] = np.log(n.sum(1) / end * .4)
    a, g, w = np.full(K, .06), .005, np.zeros(B)
    rho = np.exp(-20 / MEMORY); v = 1 - rho ** 2
    R = np.diag(np.r_[1 / v, np.full(B - 2, (1 + rho ** 2) / v), 1 / v]) - np.diag(np.full(B - 1, rho / v), 1) - np.diag(np.full(B - 1, rho / v), -1)
    old = 0
    for it in range(600):
        mu = np.exp(np.einsum('kbp,kp->kb', X, b) + CURVE * w)
        lam = mu[:, knot] + a[:, None] * P + g * Q
        y = n / np.maximum(lam, 1e-300)
        own, link = (y * P).sum(1) * a, (y * Q).sum() * g
        Y = np.array([np.bincount(knot, y[k] * mu[k, knot], minlength=B) for k in range(K)])
        a = own / (P.sum(1) * STEP) * STEP
        a, g = own / P.sum(1), link / Q.sum()
        for _ in range(2):                                     # background: weighted Poisson, by turns recorder and curve
            for k in range(K):
                e = np.exp(X[k] @ b[k] + CURVE * w) * size / STEP
                b[k] += solve(X[k].T @ (e[:, None] * X[k]) + 1e-6 * np.eye(p), X[k].T @ (Y[k] - e), assume_a='pos')
            e = (np.exp(np.einsum('kbp,kp->kb', X, b) + CURVE * w) * size / STEP).sum(0)
            w += solve(R + np.diag(CURVE ** 2 * e), CURVE * (Y.sum(0) - e) - R @ w, assume_a='pos')
        if it > 50 and abs(link - old) < 1e-3:
            break
        old = link
    return link, own.sum(), it


f, b = run(False), run(True)
print('linked %.0f, backwards %.0f, difference %.0f (own bouts %.0f and %.0f; %d and %d rounds)' % (f[0], b[0], f[0] - b[0], f[1], b[1], f[2], b[2]))
