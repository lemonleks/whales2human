//! Speed of sound by depth, and travel times along bent rays.
use rayon::prelude::*;
const DZ: f64 = 20.0;

/// (depth, speed), depths rising. One row = the same speed everywhere.
#[derive(Clone, Debug)]
pub struct Water(pub Vec<(f64, f64)>);
impl Water {
    pub fn even(c: f64) -> Self { Water(vec![(0.0, c)]) }
    /// Rows `depth speed`; # starts a comment.
    pub fn parse(s: &str) -> Result<Self, String> {
        let mut v = vec![];
        for l in s.lines().filter(|l| !l.trim().is_empty() && !l.starts_with('#')) {
            let w: Vec<f64> = l.split_whitespace().map(|x| x.parse().map_err(|_| format!("bad profile row: {l}"))).collect::<Result<_, _>>()?;
            if w.len() < 2 || !w[0].is_finite() || w[0]<0. || !(1350.0..1700.0).contains(&w[1]) { return Err(format!("bad profile row: {l}")); }
            v.push((w[0], w[1]));
        }
        if v.is_empty() || v.windows(2).any(|w| w[1].0 <= w[0].0) { return Err("profile depths must rise".into()); }
        Ok(Water(v))
    }
    pub fn at(&self, z: f64) -> f64 {
        let v = &self.0;
        let i = v.partition_point(|q| q.0 <= z);
        if i == 0 { return v[0].1; }
        if i == v.len() { return if v.len() > 1 { v[i - 1].1 + 0.0165 * (z - v[i - 1].0) } else { v[0].1 }; }
        let (a, b) = (v[i - 1], v[i]);
        a.1 + (b.1 - a.1) * (z - a.0) / (b.0 - a.0)
    }
    /// Straight up from `z` to the surface, one way, seconds.
    pub fn up(&self, z: f64) -> f64 { let n = (z / 2.0).ceil().max(1.0); let h = z / n; (0..n as usize).map(|i| h / self.at((i as f64 + 0.5) * h)).sum() }
    /// Depth of a recorder whose sound comes back from straight above after `d` seconds.
    pub fn depth_of(&self, d: f64) -> f64 { let (mut lo, mut hi) = (0.0, 6000.0); for _ in 0..50 { let m = (lo + hi) / 2.0; if 2.0 * self.up(m) < d { lo = m } else { hi = m } } (lo + hi) / 2.0 }
}

/// Travel times between any two depths, straight across or by way of the surface. Kept as mean slowness, which changes slowly.
pub struct Rays { n: usize, k: usize, far: f64, direct: Vec<f32>, top: Vec<f32>, one: Option<f64> }
impl Rays {
    pub fn new(w: &Water, deepest: f64, far: f64) -> Self {
        if w.0.len() == 1 { return Rays { n: 0, k: 0, far, direct: vec![], top: vec![], one: Some(1.0 / w.0[0].1) }; }
        let (n, k) = ((deepest / DZ).ceil() as usize + 2, 56usize);
        let c: Vec<f64> = (0..n).map(|i| w.at((i as f64 + 0.5) * DZ)).collect();
        let cs: Vec<f64> = (0..=160).map(|i| { let u = i as f64 / 160.0; (90.0f64 * (1.0 - u) * (1.0 - u) * 0.9995 + 0.01).to_radians().cos() }).collect();
        // rays steep to flat: distance rises
        let leg = |a: usize, b: usize, cm: f64| -> Vec<(f64, f64)> { cs.iter().map(|&q| { let p = q / cm; c[a..b].iter().fold((0.0, 0.0), |s, &v| { let y = (1.0 - (p * v).powi(2)).max(1e-9).sqrt(); (s.0 + DZ * p * v / y, s.1 + DZ / (v * y)) }) }).collect() };
        let time = |v: &[(f64, f64)], r: f64, cm: f64| -> f64 {
            let i = v.partition_point(|q| q.0 < r);
            if i == 0 { return v[0].1; }
            if i == v.len() { let l = v[i - 1]; return l.1 + (r - l.0) / cm; }
            let (a, b) = (v[i - 1], v[i]);
            a.1 + (b.1 - a.1) * (r - a.0) / (b.0 - a.0).max(1e-9)
        };
        let max = |a: usize, b: usize| c[a..b].iter().copied().fold(0.0, f64::max);
        let rk = |j: usize| (far * (j as f64 / (k - 1) as f64).powi(2)).max(1.0);
        let rows: Vec<(Vec<f32>, Vec<f32>)> = (0..n).into_par_iter().map(|a| {
            let (mut d, mut t) = (vec![0f32; n * k], vec![0f32; n * k]);
            for b in a..n {
                let cm = if b > a { max(a, b) } else { w.at(a as f64 * DZ) };
                let l = if b > a { leg(a, b, cm) } else { vec![] };
                let cu = if b > 0 { max(0, b) } else { c[0] };
                let u: Vec<(f64, f64)> = if b > 0 { leg(0, a, cu).iter().zip(&leg(0, b, cu)).map(|(x, y)| (x.0 + y.0, x.1 + y.1)).collect() } else { vec![] };
                for j in 0..k {
                    let r = rk(j);
                    d[b * k + j] = if b > a { time(&l, r, cm) / r.hypot((b - a) as f64 * DZ) } else { 1.0 / cm } as f32;
                    t[b * k + j] = if b > 0 { time(&u, r, cu) / r.hypot((a + b) as f64 * DZ) } else { 1.0 / cu } as f32;
                }
            }
            (d, t)
        }).collect();
        let (mut direct, mut top) = (vec![0f32; n * n * k], vec![0f32; n * n * k]);
        for a in 0..n { for b in a..n { for j in 0..k { for (x, y) in [(&mut direct, &rows[a].0), (&mut top, &rows[a].1)] { x[(a * n + b) * k + j] = y[b * k + j]; x[(b * n + a) * k + j] = y[b * k + j]; } } } }
        Rays { n, k, far, direct, top, one: None }
    }
    fn slow(&self, m: &[f32], a: f64, b: f64, r: f64) -> f64 {
        if let Some(s) = self.one { return s; }
        let g = |z: f64| { let u = (z / DZ).clamp(0.0, self.n as f64 - 1.001); (u as usize, u.fract()) };
        let ((i, x), (j, y)) = (g(a), g(b));
        let u = ((r / self.far).min(1.0)).sqrt() * (self.k - 1) as f64;
        let q = (u as usize).min(self.k - 2);
        let z = u - q as f64;
        let e = |i: usize, j: usize| { let o = (i * self.n + j) * self.k + q; m[o] as f64 * (1.0 - z) + m[o + 1] as f64 * z };
        (e(i, j) * (1.0 - y) + e(i, j + 1) * y) * (1.0 - x) + (e(i + 1, j) * (1.0 - y) + e(i + 1, j + 1) * y) * x
    }
    pub fn direct(&self, a: f64, b: f64, r: f64) -> f64 { self.slow(&self.direct, a, b, r) * r.hypot(a - b) }
    pub fn surface(&self, a: f64, b: f64, r: f64) -> f64 { self.slow(&self.top, a, b, r) * r.hypot(a + b) }
    /// Sine of the angle at which sound from `z` arrives at `m`: above the horizon positive. `up` = by way of the surface.
    pub fn angle(&self, z: f64, m: f64, r: f64, c: f64, up: bool) -> f64 { let h = 10.0; let f = |q: f64| if up { self.surface(z, q, r) } else { self.direct(z, q, r) }; (c * (f(m + h) - f(m - h)) / (2.0 * h)).clamp(-1.0, 1.0) }
}
