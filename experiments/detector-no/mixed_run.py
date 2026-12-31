"""Real Hawaii minutes laid over other sound from the training pool, whose own peaks are marked "no".  PLAN.md here; everything else is coda-ocean/three/array_run.py, imported, not copied.
python -P mixed_run.py train ARM SEED [STEPS] | score ARM SEED | crc ARM SEED | look N      ARM: mixed, second (score and crc also take the stored control, planted, real)
TABLES = folder of the rebuilt pool.npy and real2.npy (remake.py). Networks go to nets/, scores to scores/."""
import os, sys, zlib, pickle; from pathlib import Path; H = Path(__file__).resolve().parent; R0 = H.parents[2]; T3H = R0 / "coda-ocean/three"; sys.path[:0] = [str(T3H), str(R0 / "coda-ocean"), str(R0 / "coda-language")]
import numpy as np, array_run as A; from scipy.ndimage import maximum_filter1d as mx
TABLES = Path(os.environ["TABLES"]); NETS = Path(os.environ.get("MIXED_OUT", H / "nets")); SCORES = H / "scores"; OLD_WORK, OLD_MAKER = A.work, A.maker
KINDS = ("dolphin", "quiet", "shrimp", "sonar"); KP = np.array([3, 3, 1.5, 1.5]) / 9   # the shares these kinds have in ordinary windows
HIDE = 3      # dB: a listed click must stand this far over the noise and over a peak of the overlay within 2 ms, if there is one, else weight 0
PEAK = 12     # dB over the overlay's own noise and over the noise of the mixture: what counts as a peak
OVER = 6      # dB by which that peak must beat the Hawaii sound at the same moment, else a whale nobody marked could be under it
AWAY = 5      # frames of 2.7 ms between a "no" and any listed click, marked or not
SECOND = .5   # share of ordinary windows with a second background (arm "second")
README = """Learned from Hawaii sound of 28 October, 16 July and 1 August 2017, laid over dolphins, shrimp, sonar and quiet sea of the training pool. esp-papers/try/detector/PLAN.md, after coda-ocean/three/ARRAY_PLAN.md
NEVER score it on hawaii_100 or the blind coda sample of 2026-12-23. NEVER use it as a start for network three (codas).
NOT for counting: "better on development sound" at most, there is no fresh test yet.\n"""
noise = lambda v: float(np.median(np.abs(v)) * 1.4826 + 1e-9)
def tables():
    os.environ.update(A.SET); import train_clicks as C, train2 as T2; C.T3.POOL = TABLES / "pool"; T2.REAL = TABLES / "real2"; return C
def loudest(v, T):
    """loudest sample of each frame and the frame on either side"""
    f = np.abs(v[:len(v) // 128 * 128]).reshape(-1, 128).max(1); return mx(np.pad(f, (0, max(0, T - len(f))))[:T], 3)
def lay(x, u, free, z, unsure, down, T):
    """x Hawaii sound, u listed clicks (s), free: may be marked, z overlay, unsure: frames of z that may hold a real click. Returns mixture, y, w of the click row, counts"""
    z = z * (noise(x) * np.sqrt(10 ** (down / 10) - 1) / noise(z)); m = x + z; now = noise(m); y = np.zeros(T, np.float32); w = np.zeros(T, np.float32); i = np.round(u * 48000).astype(int); pk = np.array([np.abs(x[max(0, j - 24):j + 25]).max() for j in i]); hid = np.array([np.abs(z[max(0, j - 96):j + 97]).max() for j in i]); g = 10 ** (HIDE / 20); hid[hid < 10 ** (PEAK / 20) * noise(z)] = 0; ok = free & (pk >= g * now) & (pk >= g * hid); fr = np.round(i / 128).astype(int)
    a, b = loudest(z, T), loudest(x, T); no = (a >= 10 ** (PEAK / 20) * max(noise(z), now)) & (a >= 10 ** (OVER / 20) * b) & ~unsure
    for j in fr: no[max(0, j - AWAY):j + AWAY + 1] = False
    w[no] = 1
    for j in fr[ok]: y[max(0, j - 1):j + 2] = 1; w[max(0, j - 1):j + 2] = 1
    for j in fr[free & ~ok]: q = slice(max(0, j - 1), j + 2); w[q] = np.where(y[q] > 0, w[q], 0)
    return m, y, w, (int(free.sum()), int(ok.sum()), int(no.sum()))
def maker(arm, seed):
    C = tables(); M = OLD_MAKER("real" if arm in ("mixed", "second") else arm, seed)
    if not arm in ("mixed", "second"): return M
    Inner = type(M)
    class Mixed(Inner):
        def other_piece(s, k):
            """a stretch of the training pool of this kind, half of them around a known false click, as in ordinary windows; never touches the draws the arms share"""
            keep, s.r = s.r, s.r2
            try:
                if k in s.hardc and s.r2.random() < .5: q, m, j = s.hardc[k][s.r2.integers(len(s.hardc[k]))]; z, p, _, _, t0 = s.cut3(q, m, j * C.DT)
                else: q, m = s.other[k][s.r2.integers(len(s.other[k]))]; z, p, _, _, t0 = s.cut3(q, m)
            finally: s.r = keep
            un = np.zeros(C.T, bool)
            for j in s.no.get((q, m["a"]), ()):
                j = int(round(j - t0 / C.DT))
                if -3 < j < C.T + 3: un[max(0, j - 2):max(0, j + 3)] = True
            return np.asarray(z, np.float32), p, un
        def real(s):
            r = s.r2
            while True:
                d = sorted(s.R)[r.integers(3)]; m = s.R[d][r.integers(len(s.R[d]))]; a = int(r.integers(0, m["n"] - C.N + 1)); x = np.array(s.live[m["at"] + a:m["at"] + a + C.N], np.float32); u = m["t"] - a / 48000; q = (u > .003) & (u < 5.1); u, free = u[q], m["free"][q]
                if free.sum() < 3: continue
                k = KINDS[r.choice(4, p=KP)]; z, p, un = s.other_piece(k); v, c, e, n = lay(x, u, free, z, un, r.uniform(0, 20), C.T)
                if not c.any(): continue
                y = np.zeros((3, C.T), np.float32); w = np.zeros((3, C.T), np.float32); y[0], w[0] = c, e; s.n += (1, n[0], n[1], 0); s.last = (k, *n); v = v * r.choice([-1, 1]); return (v / (np.abs(v).max() + 1e-9)).astype(np.float32), y, w
        def second(s, e):
            """another real background on top of an ordinary window; what it covers, and what may be a click or sonar in it, gets weight 0"""
            x, y, w = e; y, w = y.copy(), w.copy(); r = s.r2
            if r.random() < .5: b = s.P[r.choice(len(s.P), p=s.w)]; a = int(r.integers(0, (len(b[0]) - C.N) // 128 + 1)); z = np.asarray(b[0][slice(a * 128, a * 128 + C.N)], np.float32); p = b[1][:, a:a + C.T].astype(np.float32); un = mx(p[0], 5) >= .3
            else: z, p, un = s.other_piece(("shrimp", "quiet")[r.integers(2)])
            z = z * (noise(x) * 10 ** (r.uniform(-15, 5) / 20) / noise(z)); v = x + z; g = 10 ** (HIDE / 20); top = loudest(z, C.T); top[top < 10 ** (PEAK / 20) * noise(z)] = 0; hid = (y[0] > 0) & (loudest(x, C.T) < g * np.maximum(top, noise(v))); w[0][hid | (un & (y[0] == 0))] = 0; w[2][p[2] > .3] = 0; return (v / (np.abs(v).max() + 1e-9)).astype(np.float32), y, w
        def one(s):
            e = super(Inner, s).one(); s.n[3] += 1   # the ordinary window, drawn in every arm
            if s.r2.random() < A.SHARE: return s.real()
            return s.second(e) if arm == "second" and s.r2.random() < SECOND else e
    M.__class__ = Mixed; return M
def work(q, arm, seed, part): A.maker = maker; OLD_WORK(q, arm, seed, part)
def crc(arm, seed, total=A.STEPS):
    """the check sum of all training windows, without training: must equal the one stored with the old networks if the tables are the old ones"""
    import multiprocessing as mp; c = mp.get_context("spawn"); Q = [c.Queue(4) for _ in range(A.NM)]; W = [c.Process(target=work, args=(Q[k], arm, 7000 + 100 * seed + k, 0), daemon=True) for k in range(A.NM)]; [p.start() for p in W]; v = 0
    for step in range(total): v = zlib.crc32(Q[step % A.NM].get(timeout=1800)[0][:, ::997].tobytes(), v)
    [p.terminate() for p in W]; print("windows", arm, seed, v, "stored", pickle.load(open(R0 / f"cache/three/array_nets/array_{arm}{seed}.log.pkl", "rb"))["windows"])
def look(n):
    import collections; M = maker("mixed", 7100); D = collections.defaultdict(list)
    for _ in range(n): x, y, w = M.real(); D[M.last[0]].append((*M.last[1:], (w[0] > 0).sum(), (y[0] > 0).sum()))
    for k, v in D.items(): v = np.array(v); print(f"{k}: {len(v)} windows | listed clicks a window {v[:, 0].mean():.1f}, marked yes {v[:, 1].mean():.1f} | frames no: mean {v[:, 2].mean():.0f}, median {np.median(v[:, 2]):.0f}, windows with none {np.mean(v[:, 2] == 0):.2f} | frames yes {v[:, 4].mean():.0f}")
if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "look": look(int(a[1]))
    elif a[0] == "crc": crc(a[1], int(a[2]))
    else:
        tables(); NETS.mkdir(exist_ok=True, parents=True); SCORES.mkdir(exist_ok=True); old = a[1] in A.ARMS; assert not (old and a[0] == "train"), "the stored networks are not trained again"
        if a[0] == "train": A.ARMS, A.OUT, A.README, A.work = ("mixed", "second"), NETS, README, work; A.train(a[1], int(a[2]), int(a[3]) if len(a) > 3 else A.STEPS)
        elif a[0] == "score":
            import dev3; dev3.OUT = SCORES; A.OUT = R0 / "cache/three/array_nets" if old else NETS; A.score(a[1], int(a[2]))
