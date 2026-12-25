"""The model of Kang et al. (2025), written anew from the paper and from reading (not running) their code.

rate at recorder k = background_k(t) + sum over earlier calls j of a[m_j] * exp(-eta*(t - t_j - d/c)) * exp(-phi*d)
background_k = exp(b0 + 7 covariates [+ delta * w(t)]), set at knots 20 minutes apart, straight lines between them.
w(t) = a slow random curve shared by all recorders, correlation exp(-lag / 60 min). Times in minutes, distances in km, c = 90 km/min.
"""
import os
import sys

import numpy as np
from scipy.optimize import minimize

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rdata import load

C = 90.0
RHO = np.exp(-20 / 60)


class Calls:
    def __init__(s, path):
        d = load(path)
        s.t = np.array(d['data']['ts'], float)
        s.m = np.array(d['data']['marks']).astype(int)
        s.D = np.array(d['distmat'], float)
        s.K = len(s.D)
        s.T = float(np.ceil(s.t.max()))
        s.knots = np.unique(np.r_[np.arange(0, s.T, 20), s.T])
        nt = np.array(d['noise']['ts'], float)
        noise = np.array([np.array(d['noise']['maru_%d' % k], float)[np.searchsorted(nt, s.knots)] for k in range(s.K)])
        noise = (noise - noise.mean(1, keepdims=True)) / noise.std(1, ddof=1, keepdims=True)
        h = 2 * np.pi * (s.knots + 901) / 1440
        waves = [f(q * h) for q in (3, 2, 1) for f in (np.sin, np.cos)]
        s.X = np.array([np.c_[np.ones(len(h)), noise[k], np.array(waves).T] for k in range(s.K)])


def place(t, knots, T):
    """Left knot and weight of the right knot, with the authors' even step T/m."""
    i = np.clip(np.searchsorted(knots, t, side='left') - 1, 0, len(knots) - 2)
    return i, np.clip((t - knots[i]) / (T / (len(knots) - 1)), 0, 1)


def pulls(t, m, D, eta, T):
    """G[i, l] = sum over earlier calls j at recorder l of exp(-eta*(t_i - t_j - d/c)); I[l, k] = integral of the same to the end."""
    n, K = len(t), len(D)
    G = np.zeros((n, K))
    for l in range(K):
        tl = t[m == l]
        # running sum just after each call of recorder l
        run = np.zeros(len(tl))
        for i in range(len(tl)):
            run[i] = 1 + (run[i - 1] * np.exp(-eta * (tl[i] - tl[i - 1])) if i else 0)
        at = t - D[m, l] / C
        q = np.searchsorted(tl, at, side='left') - 1
        ok = q >= 0
        G[ok, l] = run[q[ok]] * np.exp(-eta * (at[ok] - tl[q[ok]]))
    I = np.array([[((1 - np.exp(-eta * np.clip(T - t[m == l] - D[l, k] / C, 0, None))) / eta).sum() for k in range(K)] for l in range(K)])
    return G, I


def fit(t, m, D, X, knots, T, eta=None, phi=None, delta=0.0, start=None, phi_free=True, ridge=0.0, link=None):
    """Largest likelihood for a given eta. eta None: no pull between calls. delta > 0: with the shared curve w (most likely curve).
    phi None and phi_free False: pull only within a recorder.
    link = a distance in km: OUR variant. Calls at neighbours closer than that pull with one strength g of their own, free to be zero."""
    K, M, P = len(D), len(knots), X.shape[2]
    i, f = place(t, knots, T)
    step = T / (M - 1)
    trap = np.full(M, step)
    trap[[0, -1]] = step / 2
    pull = eta is not None
    if pull:
        G, I = pulls(t, m, D, eta, T)
        dist = D[m]
        if link:
            phi_free, phi = False, None
            nb_ = (D > 0) & (D < link)
            Xn, In = (G * nb_[m]).sum(1), (I * nb_).sum()
    lo, hi = 3 / D.max(), 3 / D[np.triu_indices(K, 1)].min()
    nb = K * P

    def unpack(z):
        b = z[:nb].reshape(K, P)
        a = np.exp(np.clip(z[nb:nb + K], -15, 3)) if pull else None
        ph = (lo + (hi - lo) / (1 + np.exp(-np.clip(z[nb + K], -30, 30)))) if pull and phi_free and phi is None else phi
        w = z[nb + K + 1:] if delta > 0 else np.zeros(M)
        return b, a, ph, w

    def f_g(z, full=False):
        b, a, ph, w = unpack(z)
        lin = np.clip(np.einsum('kmp,kp->km', X, b) + delta * w, -30, 6)
        mu = np.exp(lin)
        r0, r1 = mu[m, i] * (1 - f), mu[m, i + 1] * f
        lam = r0 + r1
        g = np.zeros_like(z)
        total = (mu * trap).sum()
        if pull:
            if ph is None:
                E, EI = (dist == 0).astype(float), np.eye(K)
            else:
                E, EI = np.exp(-ph * dist), np.exp(-ph * D)
            S = G * E
            lam = lam + S @ a
            total += (a[:, None] * EI * I).sum()
            if link:
                gx = np.exp(np.clip(z[nb + K], -15, 3))
                lam = lam + gx * Xn
                total += gx * In
        ll = np.log(lam).sum() - total
        if full:
            return ll, mu, lam, (S * a if pull else None)
        # gradient
        gm = -mu * trap
        np.add.at(gm, (m, i), r0 / lam)
        np.add.at(gm, (m, i + 1), r1 / lam)
        gb = np.einsum('km,kmp->kp', gm, X)
        g[:nb] = gb.ravel()
        val = ll
        if pull:
            g[nb:nb + K] = a * ((S / lam[:, None]).sum(0) - (EI * I).sum(1))
            if phi_free and phi is None:
                dph = -((S * dist) @ a / lam).sum() + (a[:, None] * EI * D * I).sum()
                s_ = (ph - lo) / (hi - lo)
                g[nb + K] = dph * (hi - lo) * s_ * (1 - s_)
            if link:
                g[nb + K] = gx * ((Xn / lam).sum() - In)
            # keep parameters that do nothing from running away
            val -= 1e-4 * (z[nb:nb + K + 1] ** 2).sum()
            g[nb:nb + K + 1] -= 2e-4 * z[nb:nb + K + 1]
        if ridge:
            val -= ridge * (b ** 2).sum()
            g[:nb] -= 2 * ridge * z[:nb]
        if delta > 0:
            gw = gm.sum(0) * delta
            e = w[1:] - RHO * w[:-1]
            v = 1 - RHO ** 2
            val -= w[0] ** 2 / 2 + (e ** 2).sum() / (2 * v)
            gw[0] -= w[0]
            gw[1:] -= e / v
            gw[:-1] += RHO * e / v
            g[nb + K + 1:] = gw
        return -val, -g

    z = np.zeros(nb + K + 1 + (M if delta > 0 else 0))
    z[:nb].reshape(K, P)[:, 0] = np.log(np.maximum(np.bincount(m, minlength=K), 1) / T)
    if pull:
        z[nb:nb + K] = np.log(0.3 * eta)
        if link:
            z[nb + K] = np.log(.02 * eta)
    if start is not None:
        z[:min(len(z), len(start))] = start[:len(z)]
    r = minimize(f_g, z, jac=True, method='L-BFGS-B', options=dict(maxiter=4000, maxfun=6000, maxcor=30, ftol=1e-8, gtol=1e-4))
    ll, mu, lam, parts = f_g(r.x, True)
    b, a, ph, w = unpack(r.x)
    out = dict(ll=ll, dev=-2 * ll, b=b, a=a, phi=ph, eta=eta, w=w, delta=delta, mu=mu, z=r.x, lam=lam, parts=parts, pen=-r.fun, ok=r.success)
    if link:
        out['g'] = float(np.exp(np.clip(r.x[nb + K], -15, 3)))
        out['linked'] = out['g'] * In
        out['Xn'] = Xn
    if delta > 0:  # Laplace: likelihood with the curve summed out
        H = np.zeros((2, M))  # tridiagonal, minus second derivative in w
        bg0, bg1 = mu[m, i] * (1 - f), mu[m, i + 1] * f
        d2 = delta ** 2
        H[0] += d2 * (mu * trap).sum(0)
        np.add.at(H[0], i, -d2 * (bg0 / lam - (bg0 / lam) ** 2))
        np.add.at(H[0], i + 1, -d2 * (bg1 / lam - (bg1 / lam) ** 2))
        np.add.at(H[1], i, d2 * bg0 * bg1 / lam ** 2)
        v = 1 - RHO ** 2
        H[0][0] += 1
        H[0][1:] += 1 / v
        H[0][:-1] += RHO ** 2 / v
        H[1][:-1] += -RHO / v
        ld, piv = 0.0, None
        for q in range(M):
            piv = H[0][q] - (H[1][q - 1] ** 2 / piv if q else 0)
            ld += np.log(piv)
        ldprior = (M - 1) * np.log(1 / v)
        e = w[1:] - RHO * w[:-1]
        out['marg'] = ll - w[0] ** 2 / 2 - (e ** 2).sum() / (2 * v) + ldprior / 2 - ld / 2
    return out
