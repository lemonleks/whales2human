"""Direct centering on small lists and an independent population fixture."""
from pathlib import Path
import runpy
import numpy as np

model = runpy.run_path(str(Path(__file__).with_name("finite.py")))
rng = np.random.Generator(np.random.PCG64(1))
for n in (3, 8, 500):
    y = model["generate"](rng, n, .25, .50, .60)
    one_hot = np.eye(3)[y]
    center = one_hot - one_hot.mean(axis=0)
    w = center[:, :, 0]
    direct = (one_hot.mean(0).T, (center[:-1]*w[1:, :, None]).mean(0).T,
              (w[:-2]*w[2:]).mean(0), (w[:-2]*w[1:-1]*w[2:]).mean(0))
    for a, b in zip(model["moments"](y), direct):
        np.testing.assert_allclose(a, b, rtol=0, atol=1e-13)

# Build triple probabilities directly from a true chain, through arbitrary
# misses. Asymmetric transitions and unequal retention in the two states.
P = np.array([[.76, .24], [.44, .56]])
pi = np.array([.44, .24])/.68
l = np.array([.31, .81])
r = np.array([.63, .47])
obs = np.array([l*(1-r), (1-l)*r, l*r]).T
missing = np.diag((1-l)*(1-r))
V = np.linalg.inv(np.eye(2) - P @ missing) @ P
T = np.einsum("i,ia,ij,jb,jk,kc->abc", pi, obs, V, obs, V, obs)
T /= T.sum()
m = T.sum(axis=(1, 2))
center = np.eye(3) - m
w = center[:, 0]
lag = (center.T @ T.sum(axis=2)) @ w
c2 = w @ T.sum(axis=1) @ w
third = np.einsum("ijk,i,j,k", T, w, w, w)
stats = (m, lag, c2, third)
for known in (None, obs/obs.sum(axis=1, keepdims=True)):
    estimate = model["invert"](stats, known)
    np.testing.assert_allclose(estimate, .24*pi[0]+.44*pi[1], rtol=0, atol=1e-12)
print("Direct centering and the asymmetric population fixture agree")
