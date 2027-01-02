from __future__ import annotations
import io, numpy as np, seasound
from scipy import fft,signal
from PIL import Image,ImageDraw,ImageFont
FULL_WAVES = (2.5, 6.0, 15.0, 38.0, 80.0)

def safe_focus(D_rel: np.ndarray, dt: float, rows_per_octave: float, p: float=3.0) -> np.ndarray:
    """NaN-proof equivalent of `seasound.focus` immune to digital-zero lead-ins or constant padded edges."""
    D_clean = np.nan_to_num(D_rel, nan=0.0, posinf=80.0, neginf=-40.0)
    A = 10.0 ** (np.clip(D_clean, -40.0, 85.0) / 10.0)
    r = max(2, int(rows_per_octave * 0.12))
    c = max(3, int(0.12 / dt))
    m1 = np.maximum(seasound.box(A, r, c), 1e-12)
    m2 = np.maximum(seasound.box(A * A, r, c), 1e-24)
    K = np.maximum(m2 / (m1 * m1), 1.0)
    K_max = np.maximum(np.max(K, axis=0, keepdims=True), 1e-09)
    W = np.nan_to_num((K / K_max) ** p, nan=1.0, posinf=1.0, neginf=0.0)
    W_sum = np.maximum(np.sum(W, axis=0), 1e-09)
    out = np.sum(W * (10.0 * np.log10(np.maximum(A, 1e-12))), axis=0) / W_sum
    return np.nan_to_num(out, nan=0.0, posinf=80.0, neginf=-40.0).astype(np.float32)

def _band_even(sp: np.ndarray) -> np.ndarray:
    """Restlessness equalization across log-frequency bands (from `real-day/tiles.py`)."""
    med = float(np.median(sp))
    sm = np.maximum(seasound.blur(sp[:, None], 3.0, 0)[:, 0], 0.001)
    return np.clip(med / sm, 0.35, 1.3).astype(np.float32)

def fast_seasound_bank(x: np.ndarray, sr: int, F: np.ndarray, cols: int, longest: float=0.65, waves: tuple[float, ...]=seasound.WAVES, fastest: float | None=None) -> np.ndarray:
    """Batch-IFFT multi-wavelet dB bank matching `seasound.bank` (`len(waves) x len(F) x cols`)."""
    x = np.asarray(x, dtype=np.float32)
    n = len(x)
    X = fft.rfft(x - float(x.mean()))
    df = sr / float(n)
    O = np.empty((len(waves), len(F), cols), dtype=np.float32)
    u = np.arange(cols + 1, dtype=np.float64) / cols
    fastest_v = fastest or 1000000000.0
    s_floor = 1.0 / (2.0 * np.pi * longest)
    s_ceil = max(fastest_v, s_floor)
    tasks_by_L: dict[int, list[tuple[int, int, float, float, int, int]]] = {}
    dup_copies: list[tuple[int, int, int]] = []
    for i, f_val in enumerate(F):
        f = float(f_val)
        old = None
        for k, c in enumerate(waves):
            s = float(min(max(f / c, s_floor), s_ceil))
            if s == old:
                dup_copies.append((k, i, k - 1))
                continue
            old = s
            a = max(0, int((f - 3.5 * s) / df))
            b = min(len(X), int((f + 3.5 * s) / df) + 2)
            L = fft.next_fast_len(max(2 * (b - a), 2 * cols))
            tasks_by_L.setdefault(L, []).append((k, i, f, s, a, b))
    for L, tlist in tasks_by_L.items():
        idx_grid = u * L
        idx_lo = np.minimum(idx_grid.astype(np.int64), L - 1)
        frac = idx_grid - idx_lo
        idx_hi = np.minimum(idx_lo + 1, L)
        scale_col = L / float(cols)
        chunk_sz = 24 if L >= 16384 else 64
        for c0 in range(0, len(tlist), chunk_sz):
            chunk = tlist[c0:c0 + chunk_sz]
            G = np.zeros((len(chunk), L), dtype=np.complex64)
            scales = np.empty(len(chunk), dtype=np.float32)
            for row_j, (_k, _i, f, s, a, b) in enumerate(chunk):
                freqs_ab = np.arange(a, b, dtype=np.float32) * np.float32(df) - np.float32(f)
                G[row_j, :b - a] = X[a:b] * np.exp(np.float32(-0.5) * (freqs_ab / np.float32(s)) ** 2)
                scales[row_j] = (L / float(n)) ** 2 * (2.0 / s)
            Z = fft.ifft(G, n=L, axis=-1)
            P = (Z.real ** 2 + Z.imag ** 2) * scales[:, None]
            C = np.concatenate([np.zeros((len(chunk), 1), dtype=np.float64), np.cumsum(P, axis=-1, dtype=np.float64)], axis=-1)
            q_vals = C[:, idx_lo] * (1.0 - frac) + C[:, idx_hi] * frac
            d_energy = np.maximum(np.diff(q_vals, axis=-1) / scale_col, 1e-20)
            db_rows = (10.0 * np.log10(d_energy)).astype(np.float32)
            for row_j, (k, i, _f, _s, _a, _b) in enumerate(chunk):
                O[k, i] = db_rows[row_j]
    for k, i, k_prev in dup_copies:
        O[k, i] = O[k_prev, i]
    return O

def render_seasound_webp(x: np.ndarray, sr: int, pad_left_s: float, span_s: float, lo_hz: float=20.0, hi_hz: float=60000.0, rows: int=360, cols: int=1280, mode: str='focus', waves: tuple[float, ...]=FULL_WAVES, quality: int=91) -> bytes:
    """Render full-band log-frequency `seasound` multi-wavelet spectrogram (Adaptive Focus or Superlet) to WebP."""
    x = np.asarray(x, dtype=np.float32)
    x = np.nan_to_num(x, nan=0.0, posinf=0.0, neginf=0.0)
    if x.size < 64 or float(np.max(np.abs(x))) < 1e-12:
        rgb_blank = np.zeros((rows, cols, 3), dtype=np.uint8)
        rgb_blank[:] = (4, 22, 27)
        buf = io.BytesIO()
        Image.fromarray(rgb_blank).save(buf, 'WEBP', quality=85)
        return buf.getvalue()
    rms = float(np.std(x)) + 1e-07
    rng_d = np.random.default_rng(len(x) ^ int(abs(x[len(x) // 2]) * 1000000.0))
    x = x + rms * 1e-05 * rng_d.standard_normal(len(x)).astype(np.float32)
    hi_eff = float(min(max(hi_hz, lo_hz * 2.0), 0.485 * sr))
    lo_eff = float(max(12.0, min(lo_hz, hi_eff * 0.25)))
    F = np.geomspace(lo_eff, hi_eff, rows)
    dt = max(span_s / float(cols), 1.0 / sr)
    m_left = max(0, int(round(pad_left_s / dt)))
    total_dur = len(x) / float(sr)
    pad_right_s = max(0.0, total_dur - pad_left_s - span_s)
    m_right = max(0, int(round(pad_right_s / dt)))
    cols_total = cols + m_left + m_right
    longest = float(np.clip(span_s * 0.35, 0.04, 0.9))
    fastest = 1.6 / dt
    if mode == 'superlet':
        _F, _t, P01 = seasound.picture(x, sr, lo_eff, hi_eff, rows=rows, cols=cols_total, cycles=(3, 10, 32, 80), longest=longest)
        P_crop = np.nan_to_num(P01[:, m_left:m_left + cols], nan=0.0)
    else:
        D = fast_seasound_bank(x, sr, F, cols_total, longest=longest, waves=waves, fastest=fastest)
        D = np.nan_to_num(D, nan=-120.0, posinf=80.0, neginf=-120.0)
        D_inner = D[:, :, m_left:m_left + cols]
        col_energy = np.mean(D_inner[-1], axis=0)
        active_cols = col_energy > float(np.max(col_energy)) - 75.0
        D_bg = D_inner[:, :, active_cols] if int(np.sum(active_cols)) >= 16 else D_inner
        q = np.percentile(D_bg, 30, axis=2)
        q_smooth = seasound.blur(q, 1.2, 1)[:, :, None]
        D_rel = D - q_smooth
        rpo = rows / max(np.log2(hi_eff / lo_eff), 0.5)
        dt_focus = max(dt, 0.12 / max(16.0, min(cols_total * 0.25, 160.0)))
        S = safe_focus(D_rel, dt_focus, rpo, p=3.0)[:, m_left:m_left + cols]
        S_stat = S[:, active_cols] if int(np.sum(active_cols)) >= 16 else S
        p15, p50 = np.percentile(S_stat, (15, 50), axis=1)
        gain = _band_even(p50 - p15)
        L = seasound.blur(seasound.blur((S - p15[:, None]) * gain[:, None], 0.55, 0), 0.45, 1)
        L = np.nan_to_num(L, nan=0.0, posinf=60.0, neginf=-20.0)
        L_stat = L[:, active_cols] if int(np.sum(active_cols)) >= 16 else L
        c_med = float(np.median(L_stat))
        sd = 1.4826 * float(np.median(np.abs(L_stat - c_med))) + 0.0001
        top = max(float(np.percentile(L_stat, 99.65)) - c_med, 7.0 * sd, 1.5)
        P_crop = np.clip((L - c_med - 0.5 * sd) / max(top - 0.5 * sd, 0.0001), 0.0, 1.0) ** 0.8
    if P_crop.shape[1] != cols:
        P_pad = np.zeros((rows, cols), dtype=np.float32)
        w_copy = min(cols, P_crop.shape[1])
        P_pad[:, :w_copy] = P_crop[:, :w_copy]
        P_crop = P_pad
    rgb_img = seasound.rgb(np.nan_to_num(P_crop))
    buf = io.BytesIO()
    Image.fromarray(rgb_img.astype(np.uint8)).save(buf, 'WEBP', quality=quality, method=2)
    return buf.getvalue()
FONT=None
def picture(x, sr, start, seconds, out, lo=200., hi=24000., per_second=160, height=300, scale=3, axes=True, quality=90):
    """writes OUT (webp or png); returns {width, height} in screen points. per_second: screen points for a second"""
    assert per_second >= 150 or seconds > 60, "clicks turn into hair lines: make the picture wider and let it scroll"
    x = np.asarray(x, "f4"); assert x.ndim == 1, "one channel, please"; pad = .5; a, b = int((start - pad) * sr), int((start + seconds + pad) * sr)
    left, right = max(0, -a), max(0, b - len(x)); y = np.pad(x[max(0, a):min(b, len(x))], (left, right), mode="reflect"); hi = min(hi, .485 * sr)
    W, H = int(seconds * per_second * scale), int(height * scale); im = Image.open(io.BytesIO(render_seasound_webp(y, sr, pad, seconds, lo, hi, rows=H, cols=W, waves=seasound.WAVES, quality=100))).convert("RGB"); d = ImageDraw.Draw(im); f = ImageFont.load_default()
    for u, v in ((0, -start), (len(x) / sr - start, seconds)):   # rule 5
        if v > u + .002: d.rectangle([max(0, u) * per_second * scale, 0, v * per_second * scale, H], fill=(70, 80, 84)); d.text(((max(0, u) + v) / 2 * per_second * scale, H / 2), "no sound", font=f, fill="white", anchor="mm")
    if axes:
        for s in range(1, int(np.ceil(seconds))): d.line([s * per_second * scale, H - 7 * scale, s * per_second * scale, H], fill=(210, 230, 228), width=scale); d.text((s * per_second * scale, H - 9 * scale), f"{s} s", font=f, fill=(210, 230, 228), anchor="ms")
        for k in (.05, .1, .2, .5, 1, 2, 5, 10, 20, 50):
            yy = H * (1 - np.log2(k * 1000 / lo) / np.log2(hi / lo))
            if 12 * scale < yy < H - 26 * scale: d.line([0, yy, 6 * scale, yy], fill=(210, 230, 228), width=scale); d.text((9 * scale, yy), f"{k:g} kHz", font=f, fill=(210, 230, 228), anchor="lm")
    im.save(out, quality=quality, **({"method": 6} if str(out).endswith("webp") else {})); return {"width": W // scale, "height": height}
