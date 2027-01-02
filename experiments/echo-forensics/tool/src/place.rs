//! Where was a clicking whale? Arrival times at THREE microphones, plus surface and seabed echoes over a real seabed map.
//! Port of the Python that passed a fixed test on two dates (whales2human T-4611). The control, the same with the sound just before each click, always runs too.
use crate::{mark, signal};
use rayon::prelude::*;

pub struct Set { pub speed: f64, pub half: f64, pub step: f64, pub weight: f64, pub lo: f64, pub hi: f64, pub every: f64, pub least: usize }
impl Default for Set { fn default() -> Self { Set { speed: 1480.0, half: 2000.0, step: 25.0, weight: 0.3, lo: 3000.0, hi: 20000.0, every: 30.0, least: 12 } } }

/// Seabed depth on an even grid; 0 = land or not known.
pub struct Map { pub x0: f64, pub y0: f64, pub step: f64, pub nx: usize, pub ny: usize, pub d: Vec<f32> }
impl Map {
    /// Rows of `x y depth` in metres, any order, one even step both ways.
    pub fn rows(r: &[[f64; 3]]) -> Result<Map, String> {
        let axis = |k: usize| { let mut v: Vec<f64> = r.iter().map(|q| q[k]).collect(); v.sort_by(f64::total_cmp); v.dedup(); v };
        let (x, y) = (axis(0), axis(1));
        if x.len() < 2 || y.len() < 2 { return Err("the seabed map needs at least 2 by 2 points".into()); }
        let s = x[1] - x[0];
        if x.windows(2).chain(y.windows(2)).any(|w| ((w[1] - w[0]) - s).abs() > 0.01 * s) { return Err("the seabed map must be an even grid with one step in x and y".into()); }
        let mut m = Map { x0: x[0], y0: y[0], step: s, nx: x.len(), ny: y.len(), d: vec![0.0; x.len() * y.len()] };
        for q in r { let (i, j) = (((q[0] - m.x0) / s).round() as usize, ((q[1] - m.y0) / s).round() as usize); m.d[i * m.ny + j] = if q[2].is_finite() { q[2] as f32 } else { 0.0 }; }
        Ok(m)
    }
    pub fn inside(&self, x: f64, y: f64) -> bool { let h = self.step / 2.0; x >= self.x0 - h && y >= self.y0 - h && x <= self.x0 + self.step * (self.nx as f64 - 0.5) && y <= self.y0 + self.step * (self.ny as f64 - 0.5) }
    pub fn at(&self, x: f64, y: f64) -> f64 {
        let (i, j) = (((x - self.x0) / self.step).round(), ((y - self.y0) / self.step).round());
        if i < 0.0 || j < 0.0 || i >= self.nx as f64 || j >= self.ny as f64 { 0.0 } else { self.d[i as usize * self.ny + j as usize] as f64 }
    }
}
/// One microphone: where it was at given seconds, its depth, and the power of its sound in the click band.
pub struct Mic { pub way: Vec<(f64, f64, f64)>, pub depth: f64, pub power: Vec<f32> }
impl Mic {
    pub fn at(&self, t: f64) -> (f64, f64) {
        let w = &self.way;
        let k = w.partition_point(|p| p.0 <= t);
        if k == 0 { return (w[0].1, w[0].2); }
        if k == w.len() { return (w[k - 1].1, w[k - 1].2); }
        let (a, b) = (w[k - 1], w[k]); let f = (t - a.0) / (b.0 - a.0);
        (a.1 + f * (b.1 - a.1), a.2 + f * (b.2 - a.2))
    }
}
/// Adds the band power of one channel, in pieces of 20 s so that long sounds fit.
pub fn add_power(p: &mut Vec<f32>, x: &[f32], fs: f64, s: &Set) {
    let (n, e) = ((20.0 * fs) as usize, (0.05 * fs) as usize);
    p.resize(x.len(), 0.0);
    p.par_chunks_mut(n).enumerate().for_each(|(k, o)| {
        let a = k * n; let f = a.saturating_sub(e); let b = (a + o.len() + e).min(x.len());
        // there and back, so that nothing shifts in time (scipy sosfiltfilt)
        let mut y: Vec<f32> = signal::band_butter(&x[f..b], fs, s.lo, s.hi).iter().rev().map(|&v| v as f32).collect();
        y = signal::band_butter(&y, fs, s.lo, s.hi).iter().rev().map(|&v| v as f32).collect();
        for (i, v) in o.iter_mut().enumerate() { let q = y[a - f + i]; *v += q * q; }
    });
}
#[derive(Clone, Copy)]
pub struct Click { pub t: f64, pub h: f64 }
/// Peaks 9 times above the middle level of their 20 s, 5 ms apart or more, in steps of .2 ms.
pub fn clicks(p: &[f32], fs: f64) -> Vec<Click> {
    let n = (20.0 * fs) as usize;
    p.par_chunks(n).enumerate().flat_map_iter(|(k, o)| {
        let bin = fs * 2e-4; let m = (o.len() as f64 / bin) as usize;
        let v: Vec<f64> = (0..m).map(|i| { let (a, b) = ((i as f64 * bin) as usize, ((i + 1) as f64 * bin) as usize); (o[a..b].iter().map(|&q| q as f64).sum::<f64>() / (b - a) as f64).sqrt() }).collect();
        // a dropout (exact zeros) is no quiet sea: it must not lower the level
        let mut on: Vec<f64> = v.iter().copied().filter(|&q| q > 1e-9).collect();
        let md = if on.is_empty() { return vec![]; } else { signal::median(&mut on) };
        mark::peaks(&v, 9.0 * md, 25).into_iter().map(|i| Click { t: k as f64 * n as f64 / fs + (i as f64 * bin).floor() / fs, h: v[i] / md }).collect::<Vec<_>>()
    }).collect()
}
fn median(v: &[f64]) -> f64 { signal::median(&mut v.to_vec()) }
/// How often each arrival difference occurs, as height above chance; steps of 1 ms.
fn differences(x: &[Click], y: &[Click], mx: f64) -> Vec<f64> {
    let n = (2.0 * mx / 0.001).round() as usize + 1;
    let mut h = vec![0.0; n];
    for a in x {
        let i = y.partition_point(|b| b.t <= a.t - mx);
        for b in y[i..].iter().take_while(|b| b.t < a.t + mx) { let k = ((b.t - a.t + mx) / 0.001) as usize; if k < n { h[k] += a.h.ln().min(b.h.ln()); } }
    }
    let s: Vec<f64> = (0..n).map(|i| h[i.saturating_sub(1)..(i + 2).min(n)].iter().sum()).collect();
    let m = median(&s); let d = 1.48 * median(&s.iter().map(|v| (v - m).abs()).collect::<Vec<_>>()) + 1e-9;
    let g: Vec<f64> = s.iter().map(|v| ((v - m) / d).min(25.0)).collect();
    (0..n).map(|i| g[i.saturating_sub(7)..(i + 8).min(n)].iter().copied().fold(f64::MIN, f64::max).min(12.0)).collect()
}
fn triples(x: &[Vec<Click>; 3], d: [f64; 2], tol: f64) -> Vec<[usize; 3]> {
    if x.iter().any(|v| v.len() < 8) { return vec![]; }
    let near = |v: &[Click], t: f64| { let i = v.partition_point(|c| c.t < t) as i64; let mut o = None; let mut best = -1.0;
        for k in i - 2..i + 3 { let j = k.clamp(0, v.len() as i64 - 1) as usize; if (v[j].t - t).abs() < tol && v[j].h > best { best = v[j].h; o = Some(j); } } o };
    let mut c: Vec<[usize; 3]> = x[0].iter().enumerate().filter_map(|(i, a)| Some([i, near(&x[1], a.t + d[0])?, near(&x[2], a.t + d[1])?])).collect();
    c.sort_by(|a, b| x[0][b[0]].h.total_cmp(&x[0][a[0]].h));
    let (mut u, mut w) = (std::collections::HashSet::new(), std::collections::HashSet::new());
    let mut m = vec![];
    for q in c { if u.contains(&q[1]) || w.contains(&q[2]) { continue; } u.insert(q[1]); w.insert(q[2]); m.push(q); }
    m.sort(); m
}
/// Whales of one half minute: click times at the three microphones, one row per click. Clearest whale first.
pub fn sort(mut x: [Vec<Click>; 3], b: &[(f64, f64, f64); 3], s: &Set) -> Vec<Vec<[f64; 3]>> {
    let far = (0..3).map(|i| { let j = (i + 1) % 3; (b[i].0 - b[j].0).hypot(b[i].1 - b[j].1) }).fold(0.0, f64::max);
    let mx = (far / s.speed + 0.05).max(0.8);
    let (cx, cy) = (b.iter().map(|v| v.0).sum::<f64>() / 3.0, b.iter().map(|v| v.1).sum::<f64>() / 3.0);
    let g = (s.half * 1.5 / 50.0) as i64;
    let grid: Vec<[f64; 2]> = (-g..=g).flat_map(|i| (-g..=g).flat_map(move |j| [20.0, 120.0, 250.0].map(|z| (i, j, z)))).map(|(i, j, z)| {
        let t = b.map(|m| ((cx + 50.0 * i as f64 - m.0).powi(2) + (cy + 50.0 * j as f64 - m.1).powi(2) + (z - m.2).powi(2)).sqrt() / s.speed); [t[1] - t[0], t[2] - t[0]] }).collect();
    let mut out = vec![];
    for _ in 0..6 {
        let h = [differences(&x[0], &x[1], mx), differences(&x[0], &x[2], mx), differences(&x[1], &x[2], mx)];
        let look = |k: usize, d: f64| h[k][(((d + mx) / 0.001).round().max(0.0) as usize).min(h[k].len() - 1)];
        let mut best = (f64::MIN, [0.0; 2]);
        for d in &grid { let v = look(0, d[0]) + look(1, d[1]) + look(2, d[1] - d[0]); if v > best.0 { best = (v, *d); } }
        let mut d = best.1; let mut m = vec![];
        for tol in [0.012, 0.006, 0.003, 0.002] {
            m = triples(&x, d, tol);
            if m.len() < 8 { break; }
            for k in 0..2 { d[k] = median(&m.iter().map(|q| x[k + 1][q[k + 1]].t - x[0][q[0]].t).collect::<Vec<_>>()); }
        }
        if m.len() < s.least { break; }
        out.push(m.iter().map(|q| [x[0][q[0]].t, x[1][q[1]].t, x[2][q[2]].t]).collect());
        for k in 0..3 { let gone: std::collections::HashSet<usize> = m.iter().map(|q| q[k]).collect(); let mut i = 0; x[k].retain(|_| { i += 1; !gone.contains(&(i - 1)) }); }
    }
    out
}
const DT: f64 = 2e-4;
const N: usize = 3500;
/// Middle log level from .7 s before to .7 s after the clicks, steps of .2 ms. None with fewer than 8 usable clicks.
pub fn stack(p: &[f32], fs: f64, at: &[f64]) -> Option<Vec<f64>> {
    let near = (6e-4 * fs) as usize; let half = (N as f64 * DT * fs) as usize;
    let r: Vec<Vec<f32>> = at.iter().filter_map(|t| {
        let i = (t * fs) as usize; let a = i.saturating_sub(near);
        if i + near >= p.len() { return None; }
        let i = a + (a..i + near).max_by(|&u, &v| p[u].total_cmp(&p[v]).then(v.cmp(&u)))? - a;
        if i < half || i + half + 1 > p.len() { return None; }
        Some((0..2 * N).map(|k| { let e = |k: usize| i - half + (k as f64 * DT * fs).round() as usize; let q = &p[e(k)..e(k + 1).min(p.len())]; ((q.iter().map(|&v| v as f64).sum::<f64>() / q.len() as f64 + 1e-30).ln() / 2.0) as f32 }).collect())
    }).collect();
    if r.len() < 8 { return None; }
    Some((0..2 * N).into_par_iter().map(|k| median(&r.iter().map(|v| v[k] as f64).collect::<Vec<_>>())).collect())
}
fn smooth(y: &[f64], w: &[f64]) -> Vec<f64> { let h = w.len() as i64 / 2; let n = y.len() as i64; (0..n).map(|i| w.iter().enumerate().map(|(k, v)| v * y[(i + k as i64 - h).clamp(0, n - 1) as usize]).sum()).collect() }
fn interp(t0: f64, dt: f64, y: &[f64], t: f64, out: Option<f64>) -> f64 {
    let u = (t - t0) / dt; let n = y.len();
    if u < 0.0 { return out.unwrap_or(y[0]); } if u > (n - 1) as f64 { return out.unwrap_or(y[n - 1]); }
    let i = (u as usize).min(n - 2); y[i] + (u - i as f64) * (y[i + 1] - y[i])
}
const NT: usize = 593;
/// What the echo search looks at: the seabed part (26 to 618 ms) and the surface part (.4 to 20 ms). `y[0]` lies at time `t0`.
struct Trace { late: Vec<f32>, early: Vec<f64>, e0: f64 }
fn trace(y: &[f64], t0: f64) -> Trace {
    let han: Vec<f64> = (1..32).map(|i| 0.5 - 0.5 * (2.0 * std::f64::consts::PI * i as f64 / 32.0).cos()).collect(); let hs: f64 = han.iter().sum();
    let sm = smooth(y, &han.iter().map(|v| v / hs).collect::<Vec<_>>());
    let part = |a: f64, b: f64| { let i = ((a - t0) / DT).floor() as usize + 1; let j = ((b - t0) / DT).ceil() as usize; (i, j.min(y.len())) };
    let (i, j) = part(0.025 + 1e-9, 0.62 - 1e-9);
    let l: Vec<f64> = sm[i..j].iter().step_by(5).copied().collect();
    let base = smooth(&l, &[1.0 / 121.0; 121]);
    let l: Vec<f64> = l.iter().zip(&base).map(|(a, b)| a - b).collect();
    let d = 1.48 * median(&l.iter().map(|v| v.abs()).collect::<Vec<_>>()) + 1e-9;
    let l: Vec<f64> = l.iter().map(|v| (v / d).clamp(-2.0, 6.0)).collect();
    let tl = t0 + i as f64 * DT;
    let q: Vec<f64> = (0..NT).map(|k| interp(tl, 5.0 * DT, &l, 0.026 + 0.001 * k as f64, None)).collect();
    let m = q.iter().sum::<f64>() / NT as f64; let n = q.iter().map(|v| (v - m).powi(2)).sum::<f64>().sqrt().max(1e-12);
    let (a, b) = part(0.0004 + 1e-9, 0.02 - 1e-9);
    let e = &y[a..b]; let g = smooth(e, &[1.0 / 19.0; 19]);
    let c: Vec<f64> = e.iter().zip(&g).map(|(u, v)| ((u - v) * 8.7 / 3.0).clamp(-1.0, 3.0)).collect();
    let early = (0..c.len()).map(|i| c[i.saturating_sub(1)..(i + 2).min(c.len())].iter().sum::<f64>() / 3.0).collect();
    Trace { late: q.iter().map(|v| ((v - m) / n) as f32).collect(), early, e0: t0 + a as f64 * DT }
}
const NR: usize = 100; const NZ: usize = 26; const NH: usize = 44;
const GZ: [f64; 15] = [5.0, 15.0, 30.0, 50.0, 75.0, 100.0, 125.0, 150.0, 175.0, 200.0, 230.0, 260.0, 300.0, 340.0, 380.0];
fn far(i: usize) -> f64 { 200.0 * 25f64.powf(i as f64 / (NR - 1) as f64) }
/// Fit of the four seabed bounces over flat seabeds 20 to 450 m deep, distances 200 to 5,000 m, whale depths 10 to 385 m.
fn table(y: &[Trace], zr: f64, c: f64) -> Vec<Vec<f32>> {
    let v: Vec<Vec<f32>> = (0..NH * NR * NZ).into_par_iter().map_init(|| vec![0f32; NT], |t, n| {
        let (h, r, z) = (20.0 + 10.0 * (n / (NR * NZ)) as f64, far(n / NZ % NR), 10.0 + 15.0 * (n % NZ) as f64);
        if h <= zr || z >= h { return vec![0.0; y.len()]; }
        t.fill(0.0);
        let b = h.max(zr + 1.0); let d = r.hypot(z - zr);
        for (l, w) in [(2.0 * b - z - zr, 1.0), (2.0 * b + z - zr, 0.8), (2.0 * b - z + zr, 1.0), (2.0 * b + z + zr, 0.8)] {
            let m = ((r.hypot(l) - d) / c + 0.007 - 0.026) / 0.001;
            for k in ((m - 60.0).max(0.0) as usize)..((m + 61.0).max(0.0) as usize).min(NT) { let e = (w * (-0.5 * ((k as f64 - m) / 10.0).powi(2)).exp()) as f32; if e > t[k] { t[k] = e; } }
        }
        let m = t.iter().sum::<f32>() / NT as f32; let s = t.iter().map(|v| (v - m).powi(2)).sum::<f32>().sqrt();
        if s <= 1.0 { return vec![0.0; y.len()]; }
        y.iter().map(|q| t.iter().zip(&q.late).map(|(a, b)| a * b).sum::<f32>() / s).collect()
    }).collect();
    (0..y.len()).map(|k| v.iter().map(|q| q[k]).collect()).collect()
}
/// Flat seabed depth that gives the same first bounce as the real map, for whales on a 100 m grid at 5 depths.
struct Flat { n: usize, v: Vec<f32> }
const FZ: [usize; 5] = [1, 4, 7, 10, 13];
fn flat(map: &Map, mid: (f64, f64), m: (f64, f64, f64), half: f64) -> Flat {
    let n = (2.0 * half / 100.0).round() as usize + 1; let k = (2.0 * half / 50.0).round() as usize + 1;
    let p: Vec<[f64; 4]> = (0..k * k).filter_map(|q| { let (x, y) = (mid.0 - half + 50.0 * (q / k) as f64, mid.1 - half + 50.0 * (q % k) as f64); let h = map.at(x, y); (h > 25.0).then(|| [x, y, h, ((x - m.0).powi(2) + (y - m.1).powi(2) + (h - m.2).powi(2)).sqrt()]) }).collect();
    let v = (0..n * n * 5).into_par_iter().map(|q| { let (x, y, z) = (mid.0 - half + 100.0 * (q / 5 / n) as f64, mid.1 - half + 100.0 * (q / 5 % n) as f64, GZ[FZ[q % 5]]);
        let s = p.iter().filter(|b| b[2] > z + 3.0).map(|b| b[3] + ((b[0] - x).powi(2) + (b[1] - y).powi(2) + (b[2] - z).powi(2)).sqrt()).fold(f64::INFINITY, f64::min);
        if s.is_infinite() { return 0.0; }
        (((s * s - (x - m.0).powi(2) - (y - m.1).powi(2)).max(0.0).sqrt() + z + m.2) / 2.0) as f32 }).collect();
    Flat { n, v }
}
impl Flat {
    fn at(&self, u: f64, w: f64, z: f64) -> f64 {
        let i = (u as usize).min(self.n - 2); let j = (w as usize).min(self.n - 2);
        let zs = FZ.map(|k| GZ[k]); let f = if z <= zs[0] { 0.0 } else if z >= zs[4] { 4.0 } else { let k = (0..4).rfind(|&k| zs[k] <= z).unwrap(); k as f64 + (z - zs[k]) / (zs[k + 1] - zs[k]) };
        let k = (f as usize).min(3); let (a, b, c) = (u - i as f64, w - j as f64, f - k as f64);
        let g = |i: usize, j: usize, k: usize| self.v[(i * self.n + j) * 5 + k] as f64;
        let e = |i: usize, j: usize| g(i, j, k) * (1.0 - c) + g(i, j, k + 1) * c;
        (e(i, j) * (1.0 - b) + e(i, j + 1) * b) * (1.0 - a) + (e(i + 1, j) * (1.0 - b) + e(i + 1, j + 1) * b) * a
    }
}
#[derive(Clone, Copy, Debug)]
pub struct Spot { pub x: f64, pub y: f64, pub area: f64, pub edge: bool }
pub struct Whale { pub t: f64, pub clicks: usize, pub at: Vec<[f64; 3]>, pub echoes: Spot, pub alone: Spot, pub control: Spot, pub map: Vec<f32> }
/// Best place and the size in km2 of the smallest area of `step` squares that holds 90%. `p` = probability on the fine grid.
fn spot(p: &[f64], m: usize, n: usize, mid: (f64, f64), s: &Set) -> Option<(Spot, Vec<f32>)> {
    let f = s.step / FINE as f64; let a: f64 = p.iter().sum();
    // An empty search must not turn into a corner fix and a full-grid area.
    if !a.is_finite() || a <= 0.0 { return None; }
    let b = (0..p.len()).max_by(|&i, &j| p[i].total_cmp(&p[j]).then(j.cmp(&i))).unwrap();
    let mut c = vec![0f64; n * n];
    for i in 0..m { for j in 0..m { c[(i + FINE / 2) / FINE * n + (j + FINE / 2) / FINE] += p[i * m + j] / a; } }
    let mut o = c.clone(); o.sort_by(|a, b| b.total_cmp(a));
    let (mut u, mut k) = (0.0, 0); while k < o.len() && u < 0.9 { u += o[k]; k += 1; }
    let least = o[k - 1]; let (i, j) = (b / m, b % m); let e = 3 * FINE;
    Some((Spot { x: mid.0 - s.half + f * i as f64, y: mid.1 - s.half + f * j as f64, area: k as f64 * s.step * s.step / 1e6, edge: i < e || j < e || i + e >= m || j + e >= m }, c.iter().map(|&v| if v >= least { v as f32 } else { 0.0 }).collect()))
}
/// Arrival times are sharp to about 3 m, echoes to about 50 m: times are worked out on a grid this many times finer, and every 5 m of depth. On the coarse grid the 90% areas came out too small.
const FINE: usize = 5;
/// All whales given by their click times. `mid` = middle of the searched square.
pub fn whales(groups: &[(f64, Vec<[f64; 3]>)], mics: &[Mic; 3], fs: f64, map: &Map, mid: (f64, f64), s: &Set) -> Vec<Option<Whale>> {
    let st: Vec<Option<[Vec<f64>; 3]>> = groups.par_iter().map(|(_, c)| { let v: Vec<Vec<f64>> = (0..3).filter_map(|k| stack(&mics[k].power, fs, &c.iter().map(|q| q[k]).collect::<Vec<_>>())).collect(); v.try_into().ok() }).collect();
    let good: Vec<usize> = (0..groups.len()).filter(|&i| st[i].is_some()).collect();
    let n = (2.0 * s.half / s.step).round() as usize + 1; let nz = GZ.len();
    let key = |t: f64| (t / 300.0).round() as i64;
    let mut echo: Vec<[Vec<f32>; 2]> = good.iter().map(|_| [vec![0f32; n * n * nz], vec![0f32; n * n * nz]]).collect();
    for (k, mic) in mics.iter().enumerate() {
        let tr: Vec<Trace> = good.iter().flat_map(|&i| { let y = &st[i].as_ref().unwrap()[k]; let r: Vec<f64> = y.iter().rev().copied().collect(); [trace(y, -0.7), trace(&r, -0.7 + DT)] }).collect();
        let tb = table(&tr, mic.depth, s.speed);
        let mut keys: Vec<i64> = good.iter().map(|&i| key(groups[i].0)).collect(); keys.sort(); keys.dedup();
        let fl: std::collections::HashMap<i64, Flat> = keys.into_iter().map(|q| { let p = mic.at(300.0 * q as f64); (q, flat(map, mid, (p.0, p.1, mic.depth), s.half)) }).collect();
        echo.par_iter_mut().enumerate().for_each(|(g, e)| {
            let t = groups[good[g]].0; let p = mic.at(t); let f = &fl[&key(t)];
            for q in 0..n * n {
                let (u, w) = ((q / n) as f64 * s.step, (q % n) as f64 * s.step);
                let d = (mid.0 - s.half + u - p.0).hypot(mid.1 - s.half + w - p.1);
                let ir = ((d.max(1.0) / 200.0).ln() / 25f64.ln() * (NR - 1) as f64).round().clamp(0.0, (NR - 1) as f64) as usize;
                for (z, &gz) in GZ.iter().enumerate() {
                    let ih = ((f.at(u / 100.0, w / 100.0, gz) - 20.0) / 10.0).round().clamp(0.0, (NH - 1) as f64) as usize;
                    let iz = ((gz - 10.0) / 15.0 - 1e-6).round().clamp(0.0, (NZ - 1) as f64) as usize;
                    let del = (d.hypot(gz + mic.depth) - d.hypot(gz - mic.depth)) / s.speed; let i = (ih * NR + ir) * NZ + iz;
                    for b in 0..2 { let c = &tr[2 * g + b]; e[b][q * nz + z] += 6.0 * tb[2 * g + b][i] + interp(c.e0, DT, &c.early, del, Some(0.0)) as f32; }
                }
            }
        });
    }
    let m = (n - 1) * FINE + 1; let fz: Vec<f64> = (1..=76).map(|i| 5.0 * i as f64).collect();
    let kz: Vec<(usize, f32)> = fz.iter().map(|&z| { let k = (0..nz - 1).rfind(|&k| GZ[k] <= z).unwrap(); (k, ((z - GZ[k]) / (GZ[k + 1] - GZ[k])) as f32) }).collect();
    let mut out: Vec<Option<Whale>> = groups.iter().map(|_| None).collect();
    let w: Vec<(usize, Whale)> = good.iter().zip(&echo).filter_map(|(&g, e)| {
        let (t, c) = &groups[g]; let b: Vec<(f64, f64)> = mics.iter().map(|m| m.at(*t)).collect();
        let r: Vec<f64> = (0..3).map(|k| median(&c.iter().map(|q| q[k] - (q[0] + q[1] + q[2]) / 3.0).collect::<Vec<_>>())).collect();
        // the largest echo term of each kind is taken off first, so that nothing overflows
        let top = [0, 1].map(|k: usize| e[k].iter().copied().fold(f32::MIN, f32::max) as f64 * s.weight);
        let mut p = vec![[0f64; 3]; m * m];
        p.par_chunks_mut(m).enumerate().for_each(|(i, row)| for (j, o) in row.iter_mut().enumerate() {
            let (x, y) = (mid.0 - s.half + s.step / FINE as f64 * i as f64, mid.1 - s.half + s.step / FINE as f64 * j as f64); let sea = map.at(x, y);
            let h: Vec<f64> = b.iter().map(|q| (x - q.0).powi(2) + (y - q.1).powi(2)).collect();
            let (a, d) = ((i / FINE).min(n - 2), (j / FINE).min(n - 2)); let (u, v) = (i as f32 / FINE as f32 - a as f32, j as f32 / FINE as f32 - d as f32);
            let flat = |k: usize, z: usize| { let q = |a: usize, d: usize| e[k][(a * n + d) * nz + z]; (q(a, d) * (1.0 - v) + q(a, d + 1) * v) * (1.0 - u) + (q(a + 1, d) * (1.0 - v) + q(a + 1, d + 1) * v) * u };
            let col = [0, 1].map(|k: usize| { let mut c = [0f32; 15]; for (z, c) in c.iter_mut().enumerate() { *c = flat(k, z); } c });
            for (z, &(k, w)) in fz.iter().zip(&kz) {
                if sea <= z + 3.0 { break; }
                let a = [0, 1, 2].map(|q: usize| (h[q] + (z - mics[q].depth).powi(2)).sqrt() / s.speed); let mean = (a[0] + a[1] + a[2]) / 3.0;
                let l = -2.5 * (0..3).map(|q| 1.0 + ((a[q] - mean - r[q]) / 0.002).powi(2) / 4.0).product::<f64>().ln();
                o[2] += l.exp();
                for q in 0..2 { o[q] += (l + s.weight * (col[q][k] * (1.0 - w) + col[q][k + 1] * w) as f64 - top[q]).exp(); }
            }
        });
        let one = |k: usize| spot(&p.iter().map(|v| v[k]).collect::<Vec<_>>(), m, n, mid, s);
        let (echoes, area) = one(0)?;
        Some((g, Whale { t: *t, clicks: c.len(), at: c.clone(), echoes, alone: one(2)?.0, control: one(1)?.0, map: area }))
    }).collect();
    for (g, v) in w { out[g] = Some(v); }
    out
}

#[cfg(test)]
mod placement_tests {
    use super::*;

    #[test]
    fn no_probability_mass_means_no_position() {
        let s = Set::default();
        assert!(spot(&[0.0], 1, 1, (0., 0.), &s).is_none());
        assert!(spot(&[f64::NAN], 1, 1, (0., 0.), &s).is_none());
        let (_, cells) = spot(&[1e-310], 1, 1, (0., 0.), &s).unwrap();
        assert_eq!(cells, vec![1.0]);
    }

    #[test]
    fn all_zero_seabed_returns_no_fix_even_with_usable_clicks() {
        let s = Set { half: 100., ..Default::default() };
        let map = Map::rows(&[[-100., -100., 0.], [-100., 100., 0.],
                              [100., -100., 0.], [100., 100., 0.]]).unwrap();
        let times: Vec<_> = (0..8).map(|i| 1. + i as f64 * 0.1).collect();
        let mut power = vec![0f32; 144000];
        for &t in &times { power[(t * 48000.) as usize] = 1.; }
        assert!(stack(&power, 48000., &times).is_some());
        let mics = [(0., 0.), (50., 0.), (0., 50.)].map(|(x, y)| Mic {
            way: vec![(0., x, y)], depth: 10., power: power.clone(),
        });
        let groups = [(1.35, times.iter().map(|&t| [t; 3]).collect())];
        let result = whales(&groups, &mics, 48000., &map, (0., 0.), &s);
        assert_eq!(result.len(), 1);
        assert!(result[0].is_none());
    }
}
