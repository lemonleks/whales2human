//! One microphone near the seabed: whales sorted by their surface echo, each with distance and depth from that echo and the copy off the seabed.
//! The way of @Tenischev (whales2human T-3251, ear.py, after T-2975 and T-2959), ported with its numbers. Added here: other sampling rates, ranges, up or down, length.
use rayon::prelude::*;
use rustfft::{num_complex::Complex, FftPlanner};
type C64 = Complex<f64>;

const CAP: f32 = 40.0;
const COLUMN: f64 = 5.0;
const PIECE: usize = 12;
const MOST: f32 = 2.5;
const SHORTEST: usize = 25;
const WRONG: [f64; 12] = [-47., -39., -31., -23., -17., 17., 23., 31., 39., 47., 55., 63.];

#[derive(Clone, Debug)]
pub struct Set {
    /// depth of the microphone; its height over the seabed and the error of that (a slope of the seabed counts as height); speeds by way of the surface and straight, m/s
    pub depth: f64, pub height: f64, pub height_err: f64, pub fast: f64, pub slow: f64,
    /// error of the copy, ms, and of the speed by the surface, m/s
    pub copy_err: f64, pub fast_err: f64,
    /// least strength of the head pulse after the surface echo; least minutes of a whale
    pub ask: f64, pub least: usize,
}
impl Default for Set { fn default() -> Self { Set { depth: 1600.0, height: 5.5, height_err: 1.0, fast: 1514.0, slow: 1495.0, copy_err: 0.1, fast_err: 5.0, ask: 1.5, least: 4 } } }

#[derive(Clone, Debug)]
pub struct Minute { pub mid: f64, pub ms: f64, pub way: f64, pub score: f64, pub pure: f64, pub at: Vec<f64>, k: Vec<usize>, pub copy: f64, pub distance: [f64; 3], pub depth: [f64; 3] }
#[derive(Clone, Debug)]
pub struct Whale { pub minutes: Vec<Minute>, pub score: f64, pub pulse: f64, pub after_click: f64, pub after_surface: f64, pub sure: f64, pub down: [f64; 3] }

struct Rate { fs: f64, step: usize, fb: usize, thin: usize, rate: f64, k: usize, j0: usize, f0: f64, nf: usize, pad: usize, seek: usize, a0: usize, m: usize, n: usize, del: Vec<f64>, vs: Vec<f64>, h: Vec<f64> }
impl Rate {
    fn new(fs: f64) -> Self {
        let step = (fs / 4000.0).round() as usize;
        let thin = if fs >= 40000.0 { 2 } else { 1 };
        let rate = fs / thin as f64;
        let k = ((0.05 * rate / 1e3).round() as usize).max(1);
        let j0 = (0.6 * rate / 1e3) as usize;
        let n = (20e-3 * fs) as usize;
        let nd = ((((19.4 - 0.6) / 0.05) as usize).min((n / thin - j0 - 8) / k)).max(1);
        let top = (0.47 * fs).min(22000.0);
        let nf = if fs >= 40000.0 { ((8192.0 * fs / 48000.0) as usize).next_power_of_two() } else { 4096 };
        let s = bandpass(fs, 3000.0, top);
        let h = (0..=nf / 2).map(|i| gain2(&s, 2.0 * std::f64::consts::PI * i as f64 / nf as f64)).collect();
        let a0 = (0.25e-3 * fs) as usize;
        Rate { fs, step, fb: (fs / step as f64).round() as usize, thin, rate, k, j0, f0: if fs >= 40000.0 { 11000.0 } else { 0.5 * (3000.0 + top) }, nf, pad: (700.0 * fs / 48000.0) as usize, seek: (20.0 * fs / 48000.0).round() as usize,
            a0, m: a0 + (0.6e-3 * fs) as usize, n, del: (0..nd).map(|i| (j0 as f64 + k as f64 * (i as f64 + 0.5)) / rate * 1e3).collect(), vs: (0..13).map(|i| (i as f64 - 6.0) * 0.06).collect(), h }
    }
}
/// Butterworth band, fourth order on both sides, as second-order sections (b0 b1 b2 a1 a2).
fn bandpass(fs: f64, lo: f64, hi: f64) -> Vec<[f64; 5]> {
    let pi = std::f64::consts::PI;
    let w = |f: f64| 2.0 * fs * (pi * f / fs).tan();
    let (a, b) = (w(lo), w(hi));
    let (bw, w0) = (b - a, (a * b).sqrt());
    let mut s = vec![];
    for i in 0..2 {
        let p = C64::from_polar(1.0, pi * (2 * i + 5) as f64 / 8.0) * (bw / 2.0);
        let d = (p * p - w0 * w0).sqrt();
        for q in [p + d, p - d] { let z = (2.0 * fs + q) / (2.0 * fs - q); s.push([1.0, 0.0, -1.0, -2.0 * z.re, z.norm_sqr()]); }
    }
    let g = gain2(&s, 2.0 * (w0 / (2.0 * fs)).atan()).sqrt().powf(-1.0 / s.len() as f64);
    for v in s.iter_mut() { for q in &mut v[..3] { *q *= g; } }
    s
}
fn gain2(s: &[[f64; 5]], w: f64) -> f64 {
    let (z, zz) = (C64::from_polar(1.0, -w), C64::from_polar(1.0, -2.0 * w));
    s.iter().map(|q| ((q[0] + q[1] * z + q[2] * zz) / (1.0 + q[3] * z + q[4] * zz)).norm_sqr()).product()
}
fn median(v: &mut [f64]) -> f64 {
    if v.is_empty() { return f64::NAN; }
    v.sort_unstable_by(|a, b| a.total_cmp(b));
    let n = v.len();
    if n % 2 == 1 { v[n / 2] } else { 0.5 * (v[n / 2] + v[n / 2 - 1]) }
}

/// The filtered sound, and its level over the noise of the second, every .25 ms.
fn levels(x: &[f32], r: &Rate) -> (Vec<f32>, Vec<f32>) {
    let s = bandpass(r.fs, 3000.0, (0.47 * r.fs).min(20000.0));
    let mut z = vec![[0.0f64; 2]; s.len()];
    let y: Vec<f32> = x.iter().map(|&v| { let mut v = v as f64; for (q, z) in s.iter().zip(z.iter_mut()) { let o = q[0] * v + z[0]; z[0] = q[1] * v - q[3] * o + z[1]; z[1] = q[2] * v - q[4] * o; v = o; } v as f32 }).collect();
    let e: Vec<f64> = y.chunks_exact(r.step).map(|c| c.iter().map(|&v| (v as f64).powi(2)).sum::<f64>() / r.step as f64).collect();
    let mut b: Vec<f64> = e.chunks_exact(r.fb).map(|c| median(&mut c.to_vec())).collect();
    if b.is_empty() { b.push(median(&mut e.clone())); }
    let l = e.iter().enumerate().map(|(i, v)| (10.0 * (v / (b[(i / r.fb).min(b.len() - 1)] + 1e-30)).max(1e-3).log10()).clamp(-10.0, 60.0) as f32).collect();
    (y, l)
}
/// The loudest step within 4 ms, 14 dB or more over the noise.
fn clicks(l: &[f32], longest: usize) -> Vec<usize> {
    let mut k: Vec<usize> = vec![];
    let mut last = None;
    for i in 0..l.len() {
        if l[i] < 14.0 || l[i.saturating_sub(16)..(i + 17).min(l.len())].iter().any(|&v| v > l[i]) { continue; }
        if last.map(|q| i - q > 16).unwrap_or(true) { k.push(i); }
        last = Some(i);
    }
    k.retain(|&i| i > 60 && i + (longest + 60) * 4 + 800 < l.len());
    k
}
/// Level 0 to n ms after every click, capped, less that of the ms around. Nothing under a louder click.
fn after(l: &[f32], k: &[usize], n: usize) -> Vec<Vec<f32>> {
    (0..k.len()).into_par_iter().map(|q| {
        let mut raw: Vec<f64> = (0..n + 30).map(|j| { let a = k[q] + j * 4 - 2; if a + 4 <= l.len() { l[a..a + 4].iter().map(|v| v.min(CAP) as f64).sum::<f64>() / 4.0 } else { f64::NAN } }).collect();
        for m in q + 1..k.len() {
            if k[m] >= k[q] + (n + 40) * 4 { break; }
            if l[k[m]] >= l[k[q]] + 3.0 { let i = (k[m] - k[q]) / 4; for v in &mut raw[i.saturating_sub(2).min(n + 30)..(i + 8).min(n + 30)] { *v = f64::NAN; } }
        }
        (0..n).map(|j| {
            if j < 2 || raw[j].is_nan() { return f32::NAN; }
            let (mut b, mut c) = (0.0, 0);
            for i in (j.saturating_sub(14).max(2)..j.saturating_sub(3)).chain(j + 6..j + 20) { if !raw[i].is_nan() { b += raw[i]; c += 1; } }
            if c >= 8 { (raw[j] - b / c as f64) as f32 } else { f32::NAN }
        }).collect()
    }).collect()
}
/// Lines of a surface echo over a minute: middle s, delay ms, drift ms/s, score. None within 12 ms of a better one.
fn lines(rr: &[Vec<f32>], t: &[f64], nt: usize, nd: usize) -> Vec<(f64, f64, f64, f64)> {
    if nt < PIECE { return vec![]; }
    let (mut a, mut n) = (vec![vec![0f64; nd]; nt], vec![vec![0f64; nd]; nt]);
    for (r, &s) in rr.iter().zip(t) { let k = (s / COLUMN) as usize; if k < nt { for d in 0..nd { if !r[d].is_nan() { a[k][d] += r[d] as f64; n[k][d] += 1.0; } } } }
    let c: Vec<Vec<f32>> = (0..nt).map(|k| (0..nd).map(|d| {
        if d < SHORTEST || d + 1 >= nd { return f32::NAN; }
        let m = n[k][d - 1] + n[k][d] + n[k][d + 1];
        if m >= 3.0 { ((a[k][d - 1] + a[k][d] + a[k][d + 1]) / m.sqrt()).clamp(-MOST as f64, MOST as f64) as f32 } else { f32::NAN }
    }).collect()).collect();
    let best: Vec<Vec<(f32, f32)>> = (0..nt - PIECE + 1).into_par_iter().map(|k| (0..nd).map(|d| {
        let mut b = (-9f32, 0f32);
        if d < SHORTEST || d + 1 >= nd { return b; }
        for w in -20..=20 {
            let v = w as f64 / 20.0;
            let (mut p, mut m) = (0.0f64, 0);
            for i in 0..PIECE {
                let x = (d as f64 + v * (i as f64 - (PIECE - 1) as f64 / 2.0) * COLUMN + 0.5).floor();
                if x >= SHORTEST as f64 && x < (nd - 1) as f64 { let q = c[k + i][x as usize]; if !q.is_nan() { p += q as f64; m += 1; } }
            }
            if m >= 8 && p / (m as f64).sqrt() > b.0 as f64 { b = ((p / (m as f64).sqrt()) as f32, v as f32); }
        }
        b
    }).collect()).collect();
    let mut o: Vec<(usize, usize)> = (0..best.len()).flat_map(|k| (0..nd).map(move |d| (k, d))).filter(|&(k, d)| best[k][d].0 >= 7.0).collect();
    o.sort_by(|x, y| best[y.0][y.1].0.total_cmp(&best[x.0][x.1].0));
    let mut used = vec![vec![false; nd]; best.len()];
    let mut out = vec![];
    for (a, d) in o {
        if used[a][d] { continue; }
        let (s, v) = best[a][d];
        out.push((a as f64 * COLUMN + 30.0, d as f64, v as f64, s as f64));
        for j in a.saturating_sub(5)..(a + 6).min(used.len()) {
            let m = (d as f64 + (v * (j as f32 - a as f32) * COLUMN as f32) as f64).round_ties_even() as i64;
            for q in (m - 12).max(0)..(m + 13).clamp(0, nd as i64) { used[j][q as usize] = true; }
        }
    }
    out.sort_by(|x, y| x.0.total_cmp(&y.0).then(x.1.total_cmp(&y.1)));
    out
}
/// Is the surface echo there after a click? Energy at its place over that just before it.
fn echo_of(e: &[f64], fb: f64, t: f64, mid: f64, ms: f64, way: f64) -> f64 {
    let b = ((t + (ms + way * (t - mid)) / 1e3) * fb).round_ties_even() as i64;
    if b < 52 || b + 24 >= e.len() as i64 { return 0.0; }
    let b = b as usize;
    let f = |x: usize, y: usize| e[x..=y].iter().sum::<f64>() / (y - x + 1) as f64;
    f(b - 4, b + 16) / f(b - 52, b - 12)
}
fn minutes(l: &[f32], r: &Rate, longest: usize) -> Vec<Minute> {
    let fb = r.fb as f64;
    let k = clicks(l, longest);
    let t: Vec<f64> = k.iter().map(|&i| i as f64 / fb).collect();
    let nt = (l.len() as f64 / fb / COLUMN) as usize;
    let e: Vec<f64> = l.iter().map(|&v| 10f64.powf(v as f64 / 10.0)).collect();
    lines(&after(l, &k, longest), &t, nt, longest).into_iter().filter_map(|(mid, ms, way, score)| {
        let (a, b) = (t.partition_point(|&v| v < mid - 30.0), t.partition_point(|&v| v < mid + 30.0));
        let hit = |ms: f64| (a..b).filter(|&i| echo_of(&e, fb, t[i], mid, ms, way) >= 2.0).collect::<Vec<_>>();
        let q = hit(ms);
        if q.len() < 8 { return None; }
        let w: Vec<f64> = WRONG.iter().filter(|&&d| ms + d >= 14.0).map(|d| hit(ms + d).len() as f64 / (b - a) as f64).collect();
        let chance = w.iter().sum::<f64>() / w.len() as f64;
        let pure = ((q.len() as f64 - chance * (b - a) as f64) / (1.0 - chance).max(0.1)).max(0.0) / q.len() as f64;
        (pure >= 0.5 && q.len() as f64 * pure >= 8.0).then(|| Minute { mid, ms, way, score, pure, at: q.iter().map(|&i| t[i]).collect(), k: q.iter().map(|&i| k[i]).collect(), copy: 0.0, distance: [0.0; 3], depth: [0.0; 3] })
    }).collect()
}
/// The minutes joined to whales by their surface echo alone.
fn chains(x: &[Minute], least: usize) -> Vec<Vec<usize>> {
    let mut used = vec![false; x.len()];
    let mut out = vec![];
    for a in 0..x.len() {
        if used[a] { continue; }
        used[a] = true;
        let mut c = vec![a];
        loop {
            let j = *c.last().unwrap();
            let e = |i: usize| { let dt = (x[i].mid - x[j].mid) / 60.0; (x[i].ms - x[j].ms - (x[i].way + x[j].way) / 2.0 * 60.0 * dt).abs() / (1.0 + dt) + 0.5 * dt };
            let near = (0..x.len()).filter(|&i| !used[i] && (0.45..=2.6).contains(&((x[i].mid - x[j].mid) / 60.0))).min_by(|&p, &q| e(p).total_cmp(&e(q)));
            match near { Some(i) if e(i) <= 5.0 => { c.push(i); used[i] = true; } _ => break }
        }
        if c.len() >= least { out.push(c); }
    }
    out
}

/// Likeness of each click with the 20 ms after it, as a complex number.
fn turn(y: &[f32], p: &[usize], r: &Rate) -> Vec<Vec<C64>> {
    let mut pl = FftPlanner::<f64>::new();
    let (f, g) = (pl.plan_fft_forward(r.nf), pl.plan_fft_inverse(r.nf));
    p.par_iter().map(|&c| {
        let mut z: Vec<C64> = (0..r.nf).map(|i| C64::new((c + i).checked_sub(r.pad).and_then(|i| y.get(i)).copied().unwrap_or(0.0) as f64, 0.0)).collect();
        f.process(&mut z);
        for i in 0..r.nf { z[i] *= r.h[i.min(r.nf - i)] / r.nf as f64; }
        g.process(&mut z);
        let q = (r.pad - r.seek..=r.pad + r.seek).rev().max_by(|&a, &b| z[a].re.abs().total_cmp(&z[b].re.abs())).unwrap();
        let s = &z[q - r.a0..q - r.a0 + r.m + r.n];
        let e: f64 = s[..r.m].iter().map(|v| v.re * v.re).sum::<f64>() + 1e-30;
        let pad = |n: usize| { let mut v = vec![C64::new(0.0, 0.0); r.nf]; for i in 0..n { v[i].re = s[i].re; } f.process(&mut v); v };
        let (a, b) = (pad(r.m), pad(r.m + r.n));
        let mut c: Vec<C64> = a.iter().zip(&b).enumerate().map(|(i, (a, b))| if i >= r.nf / 2 { C64::new(0.0, 0.0) } else { a.conj() * b * if i > 0 { 2.0 } else { 1.0 } }).collect();
        g.process(&mut c);
        (0..r.n).step_by(r.thin).map(|i| c[i] / (e * r.nf as f64)).collect()
    }).collect()
}
/// How far what neighbouring clicks have in common stands over the noise, for every drift and delay.
fn strength(x: &Minute, c: &[Vec<C64>], r: &Rate) -> Vec<Vec<f64>> {
    let (n, nd, k) = (x.at.len(), r.del.len(), r.k);
    let w = 2.0 * std::f64::consts::PI * r.f0 / r.rate;
    let len = c[0].len() as i64;
    let mut pairs = 0;
    let mut lo = 0;
    for i in 0..n { while x.at[i] - x.at[lo] > 3.0 { lo += 1; } pairs += i - lo; }
    let mut p = vec![0.0; nd];
    for c in c { for j in 0..nd * k { p[j / k] += c[r.j0 + j].norm_sqr(); } }
    for v in p.iter_mut() { *v /= (n * k) as f64 * (2.0 * pairs.max(1) as f64).sqrt(); }
    let edge = |v: &[f64], i: i64| v[i.clamp(0, v.len() as i64 - 1) as usize];
    let noise: Vec<f64> = (0..nd as i64).map(|i| (-7..=7).map(|q| edge(&p, i + q)).sum::<f64>() / 15.0).collect();
    let half = (1.2 / (r.del[1] - r.del[0])) as i64;
    r.vs.par_iter().map(|v| {
        let d: Vec<Vec<C64>> = (0..n).map(|i| {
            let o = (x.at[i] - x.mid) / 60.0 * v * r.rate / 1e3;
            let (s, f) = (o.floor(), o - o.floor());
            let (g, h) = (C64::from_polar(1.0 - f, w * f), C64::from_polar(f, -w * (1.0 - f)));
            (0..nd * k).map(|j| { let b = ((r.j0 + j) as i64 + s as i64).clamp(0, len - 2) as usize; g * c[i][b] + h * c[i][b + 1] }).collect()
        }).collect();
        let (mut acc, mut lo, mut s) = (vec![C64::new(0.0, 0.0); nd * k], 0, vec![0.0; nd]);
        for i in 0..n {
            while x.at[i] - x.at[lo] > 3.0 { for (a, q) in acc.iter_mut().zip(&d[lo]) { *a -= q; } lo += 1; }
            for (j, (a, q)) in acc.iter_mut().zip(&d[i]).enumerate() { s[j / k] += (a.conj() * q).re; *a += q; }
        }
        for v in s.iter_mut() { *v /= (pairs.max(1) * k) as f64; }
        let t: Vec<f64> = (0..nd as i64).map(|i| (edge(&s, i - 1) + s[i as usize] + edge(&s, i + 1)) / 3.0 / (noise[i as usize] / 3f64.sqrt() * 1.2 + 1e-12)).collect();
        (0..nd as i64).map(|i| t[i as usize] - median(&mut (-half..=half).map(|q| edge(&t, i + q)).collect::<Vec<_>>())).collect()
    }).collect()
}
/// The whale's own later pulse: stays through the minutes after the click and after the surface echo, with a partner at twice the delay. (delay, after click, after surface, strength)
fn own_pulse(t: &[Vec<Vec<f64>>], u: &[Vec<Vec<f64>>], r: &Rate, ask: f64) -> (f64, f64, f64, f64) {
    let (del, nd) = (&r.del, r.del.len() as i64);
    let v: Vec<Vec<f64>> = [t, u].iter().map(|z| {
        let m: Vec<f64> = (0..nd as usize).map(|i| z.iter().map(|q| q[6][i].clamp(-3.0, 6.0)).sum::<f64>() / z.len() as f64).collect();
        let s: Vec<f64> = (0..nd).map(|i| (-3..=3).map(|q| m[(i + q).clamp(0, nd - 1) as usize]).sum::<f64>() / 7.0).collect();
        let mut w: Vec<f64> = s.iter().zip(del).filter(|q| *q.1 > 2.0 && *q.1 < 16.0).map(|q| *q.0).collect();
        let c = median(&mut w);
        let mad = median(&mut w.iter().map(|q| (q - c).abs()).collect::<Vec<_>>());
        s.iter().map(|q| q / (1.4826 * mad + 1e-12)).collect()
    }).collect();
    let mut b = (f64::NAN, 0.0, 0.0, f64::MIN);
    for i in (0..nd as usize).filter(|&i| del[i] >= 2.2 && del[i] <= 9.0) {
        let two = if 2.0 * del[i] < del[nd as usize - 1] - 0.2 { (0..nd as usize).filter(|&j| (del[j] - 2.0 * del[i]).abs() <= 0.2).map(|j| v[0][j]).fold(f64::MIN, f64::max) } else { 0.0 };
        let s = if v[0][i] < 2.0 || v[1][i] < ask { -9.0 } else { v[0][i].min(8.0) + v[1][i].min(8.0) + 0.5 * two.clamp(0.0, 6.0) };
        if s > b.3 { b = (del[i], v[0][i], v[1][i], s); }
    }
    b
}
/// The way through the minutes that collects most.
fn path(s: &[Vec<Vec<f64>>], t: &[f64], r: &Rate) -> (f64, Vec<usize>) {
    let (nv, nd, d) = (r.vs.len(), r.del.len(), &r.del);
    let step = d[1] - d[0];
    let mut w = s[0].clone();
    let mut back: Vec<Vec<usize>> = vec![];
    for k in 1..s.len() {
        let dt = t[k] - t[k - 1];
        let q = 0.06 * (1.0 + dt / 2.0);
        let reach = (q / step + 1.5) as i64;
        let row: Vec<(f64, usize)> = (0..nv * nd).into_par_iter().map(|a| {
            let (v, e) = (a / nd, a % nd);
            let mut b = (-1e9, 0);
            for u in v.saturating_sub(3)..(v + 4).min(nv) {
                let c = (d[e] - (r.vs[u] + r.vs[v]) / 2.0 * dt - d[0]) / step;
                let i0 = (c + 0.5).floor() as i64;
                for i in (i0 - reach).max(0)..(i0 + reach + 1).min(nd as i64) {
                    let x = w[u][i as usize] - ((i as f64 - c).abs() * step / q).powi(2) - 0.3 * (u as f64 - v as f64).abs();
                    if x > b.0 { b = (x, u * nd + i as usize); }
                }
            }
            if b.0 > -1e8 { (b.0 + s[k][v][e], b.1) } else { (-1e9, 0) }
        }).collect();
        for (a, x) in row.iter().enumerate() { w[a / nd][a % nd] = x.0; }
        back.push(row.into_iter().map(|x| x.1).collect());
    }
    let mut a = (0..nv * nd).rev().max_by(|&x, &y| w[x / nd][x % nd].total_cmp(&w[y / nd][y % nd])).unwrap();
    let top = w[a / nd][a % nd];
    let mut out = vec![a];
    for b in back.iter().rev() { a = b[a]; out.push(a); }
    out.reverse();
    (top, out)
}
/// Delays and drifts of the copy that would need a whale faster than 4 m/s, above the surface or in the ground.
fn impossible(ms: f64, way: f64, r: &Rate, u: f64, height: f64) -> Vec<Vec<bool>> {
    let g = 2e3 * height / 1500.0;
    let at = |s: f64, t: f64| { let q = 1500.0 * t; let l = (4.0 * u * u - q * q) / (2.0 * q + 4.0 * u * s); (l * (1.0 - s * s).max(0.0).sqrt(), u - l * s) };
    r.vs.iter().map(|v| r.del.iter().map(|d| {
        let s0 = d / g;
        let ((x0, z0), (x1, z1)) = (at(s0.min(1.0), ms / 1e3), at((s0 + v / g).min(1.0), ms / 1e3 + way * 60.0 / 1e3));
        (x1 - x0).hypot(z1 - z0) / 60.0 > 4.0 || z0 < -60.0 || z0 > u + height + 60.0 || s0 > 1.03
    }).collect()).collect()
}
/// Distance (straight) and depth from the delays, ms, of surface echo and seabed copy.
pub fn both(ms: f64, copy: f64, u: f64, height: f64, fast: f64, slow: f64) -> (f64, f64) {
    let s = (copy * slow / 2e3 / height).clamp(0.02, 1.0);
    let k = fast / slow;
    let (a, b, e) = (k * k - 1.0, 2.0 * k * fast * ms / 1e3 + 4.0 * u * s, (fast * ms / 1e3).powi(2) - 4.0 * u * u);
    let r = if a < 1e-9 { -e / b } else { (-b + (b * b - 4.0 * a * e).sqrt()) / (2.0 * a) };
    (r, u - r * s)
}
/// Length in m from the head pulse, by Gordon 1991 and by Growcott and others 2011.
pub fn length(ms: f64) -> (f64, f64) { (4.833 + 1.453 * ms - 0.001 * ms * ms, 5.736 + 1.258 * ms) }

/// 5%, middle, 95% for every minute, and metres a second downward (below 0: up). Errors of height and speed are shared by all minutes.
fn ranges(m: &mut [Minute], s: &Set) -> [f64; 3] {
    let mut g = 0x9E3779B97F4A7C15u64;
    let mut u = || { g ^= g << 13; g ^= g >> 7; g ^= g << 17; ((g >> 11) as f64 + 0.5) / (1u64 << 53) as f64 };
    let mut normal = || (-2.0 * u().ln()).sqrt() * (2.0 * std::f64::consts::PI * u()).cos();
    let mut all: Vec<Vec<(f64, f64)>> = vec![vec![]; m.len()];
    let mut down = vec![];
    for _ in 0..1000 {
        let (h, f) = ((s.height + s.height_err * normal()).max(0.4 * s.height), s.fast + s.fast_err * normal());
        let one: Vec<(f64, f64)> = m.iter().map(|q| both(q.ms, (q.copy + s.copy_err * normal()).max(0.05), s.depth, h, f, s.slow)).collect();
        let mut sl: Vec<f64> = (0..m.len()).flat_map(|i| (0..i).map(move |j| (i, j))).map(|(i, j)| (one[i].1 - one[j].1) / (m[i].mid - m[j].mid)).collect();
        down.push(median(&mut sl));
        for (a, v) in all.iter_mut().zip(one) { a.push(v); }
    }
    let q3 = |v: &mut Vec<f64>| { v.sort_by(|a, b| a.total_cmp(b)); [v[50], v[500], v[949]] };
    for (q, v) in m.iter_mut().zip(&all) {
        let c = both(q.ms, q.copy, s.depth, s.height, s.fast, s.slow);
        let (a, b) = (q3(&mut v.iter().map(|x| x.0).collect()), q3(&mut v.iter().map(|x| x.1).collect()));
        q.distance = [a[0], c.0, a[2]];
        q.depth = [b[0], c.1, b[2]];
    }
    if m.len() > 1 { q3(&mut down) } else { [f64::NAN; 3] }
}

/// All whales that one microphone hears. Sound of 16,000 samples a second or more.
pub fn whales(x: &[f32], fs: f64, s: &Set) -> Vec<Whale> {
    let r = Rate::new(fs);
    let longest = ((2.0 * s.depth / 1.5) as usize + 10).min(1600);
    let (y, l) = levels(x, &r);
    let all = minutes(&l, &r, longest);
    let c = chains(&all, s.least);
    let ids: Vec<std::collections::BTreeSet<usize>> = c.iter().map(|c| c.iter().flat_map(|&j| all[j].k.iter().copied()).collect()).collect();
    let mut o: Vec<usize> = (0..c.len()).collect();
    o.sort_by_key(|&i| std::cmp::Reverse(ids[i].len()));
    // a click has one surface echo: of two whales that share more than half of their clicks the smaller one goes
    let mut keep: Vec<usize> = vec![];
    for i in o { if keep.iter().all(|&j| ids[i].intersection(&ids[j]).count() as f64 <= 0.5 * ids[i].len() as f64) { keep.push(i); } }
    keep.sort_by(|&a, &b| all[c[a][0]].mid.total_cmp(&all[c[b][0]].mid));
    keep.into_iter().map(|i| {
        let mut m: Vec<Minute> = c[i].iter().map(|&j| all[j].clone()).collect();
        let fb = r.fb as f64;
        let direct: Vec<_> = m.iter().map(|q| strength(q, &turn(&y, &q.k.iter().map(|k| k * r.step + r.step / 2).collect::<Vec<_>>(), &r), &r)).collect();
        let above: Vec<_> = m.iter().map(|q| {
            let p: Vec<usize> = q.at.iter().map(|t| { let b = ((t + (q.ms + q.way * (t - q.mid)) / 1e3) * fb).round_ties_even() as i64; let w = (b - 6..b + 13).map(|i| i.clamp(0, l.len() as i64 - 1) as usize).rev().max_by(|&a, &b| l[a].total_cmp(&l[b])).unwrap(); w * r.step + r.step / 2 }).collect();
            strength(q, &turn(&y, &p, &r), &r)
        }).collect();
        let (pulse, after_click, after_surface, sure) = own_pulse(&direct, &above, &r, s.ask);
        let score: Vec<Vec<Vec<f64>>> = direct.iter().zip(&m).map(|(t, q)| {
            let no = impossible(q.ms, q.way, &r, s.depth, s.height);
            t.iter().zip(&no).map(|(t, no)| t.iter().zip(no).zip(&r.del).map(|((&t, &no), d)| if sure >= 8.0 && (d - pulse).abs() < 0.35 { -3.5 } else if no { -8.0 } else if t > 0.0 { (t * t / 2.0).min(12.0) - 3.5 } else { -3.5 }).collect()).collect()
        }).collect();
        let (top, p) = path(&score, &m.iter().map(|q| q.mid / 60.0).collect::<Vec<_>>(), &r);
        for (q, a) in m.iter_mut().zip(&p) { q.copy = r.del[a % r.del.len()]; }
        let down = ranges(&mut m, s);
        Whale { score: top / m.len() as f64, minutes: m, pulse, after_click, after_surface, sure, down }
    }).collect()
}
