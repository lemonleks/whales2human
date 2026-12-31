//! The echo inside the head: a second pulse that stands at ONE delay after every click of a group.
use crate::signal;
use rayon::prelude::*;

const STEP: f64 = 0.05; // ms
const LAST: usize = 380; // 19 ms
pub const BAR: f64 = 3.5;
/// strength and delay, ms, of the best bump from 2.5 to 9.5 ms (head) and from 10.5 to 17.5 ms (control)
pub struct Pulse { pub head: f64, pub ms: f64, pub control: f64, pub control_ms: f64, pub clicks: usize }

/// Loudness after one click, dB under its loudest moment, every .05 ms.
fn curve(x: &[f32], fs: f64, t: f64) -> Option<Vec<f64>> {
    let (a, b) = (((t - 0.011) * fs).round(), ((t + 0.021) * fs).round());
    if a < 0.0 || b as usize > x.len() { return None; }
    let y = signal::band(&x[a as usize..b as usize], fs, 5e3, 40e3);
    let p = signal::power(&y);
    // smoothed with a bell .1 ms wide at half height
    let s = fs * 1e-4 / 2.355;
    let n = (4.0 * s).ceil() as isize;
    let w: Vec<f64> = (-n..=n).map(|i| (-0.5 * (i as f64 / s).powi(2)).exp()).collect();
    let sum: f64 = w.iter().sum();
    let m = (y.len() as f64 / fs * 1e3 / STEP) as usize;
    let q: Vec<f64> = (0..m).map(|i| { let c = (i as f64 * STEP * fs / 1e3).round() as isize; (-n..=n).zip(&w).map(|(d, w)| p[(c + d).clamp(0, p.len() as isize - 1) as usize] * w).sum::<f64>() / sum }).collect();
    let z = 220; // the click, 11 ms in
    let k = (z - 30..z + 30).fold(z, |b, i| if q[i] > q[b] { i } else { b });
    let v: Vec<f64> = (0..=LAST).map(|i| { let u = q.get(k + i).copied().unwrap_or(q[m - 1]); 10.0 * ((u + 1e-6 * q[k]) / q[k]).log10() }).collect();
    v.iter().all(|u| u.is_finite()).then_some(v)
}
pub fn pulse(x: &[f32], fs: f64, at: &[f64]) -> Option<Pulse> {
    // each curve less its own surroundings, .5 to .8 ms to both sides
    let c: Vec<Vec<f64>> = at.par_iter().filter_map(|&t| curve(x, fs, t)).map(|v| (0..=LAST as isize).map(|i| {
        let g = |j: isize| v[j.clamp(0, LAST as isize) as usize];
        g(i) - (10..=16).map(|d| g(i - d) + g(i + d)).sum::<f64>() / 14.0
    }).collect()).collect();
    if c.len() < 6 { return None; }
    let n = c.len() as f64;
    let s: Vec<f64> = (0..=LAST).map(|i| { let m = c.iter().map(|v| v[i]).sum::<f64>() / n; let d = (c.iter().map(|v| (v[i] - m).powi(2)).sum::<f64>() / (n - 1.0)).sqrt(); m / (d / n.sqrt() + 0.5) }).collect();
    let best = |a: usize, b: usize| (a..=b).fold(a, |k, i| if s[i] > s[k] { i } else { k });
    let (h, k) = (best(50, 190), best(210, 350));
    Some(Pulse { head: s[h], ms: h as f64 * STEP, control: s[k], control_ms: k as f64 * STEP, clicks: c.len() })
}
