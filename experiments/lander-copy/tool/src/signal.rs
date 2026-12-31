//! Band filter and envelope.
use rustfft::{num_complex::Complex, FftPlanner};

/// Second-order section, run forwards and backwards so that nothing shifts in time.
struct Biquad { b: [f64; 3], a: [f64; 2] }
impl Biquad {
    fn new(fs: f64, f: f64, q: f64, high: bool) -> Self {
        let w = 2.0 * std::f64::consts::PI * f / fs;
        let (s, c) = w.sin_cos();
        let al = s / (2.0 * q);
        let a0 = 1.0 + al;
        let k = if high { (1.0 + c) / 2.0 } else { (1.0 - c) / 2.0 };
        let m = if high { -2.0 * k } else { 2.0 * k };
        Biquad { b: [k / a0, m / a0, k / a0], a: [-2.0 * c / a0, (1.0 - al) / a0] }
    }
    fn run(&self, x: &mut [f64]) {
        let (mut z1, mut z2) = (0.0, 0.0);
        for v in x.iter_mut() {
            let i = *v;
            let o = self.b[0] * i + z1;
            z1 = self.b[1] * i - self.a[0] * o + z2;
            z2 = self.b[2] * i - self.a[1] * o;
            *v = o;
        }
    }
}

/// Fourth-order Butterworth band, zero phase. The top edge is left out when it is close to half the sample rate.
pub fn band(x: &[f32], fs: f64, lo: f64, hi: f64) -> Vec<f64> {
    let mut y: Vec<f64> = x.iter().map(|&v| v as f64).collect();
    let mut s = vec![];
    for q in [0.541196, 1.306563] {
        s.push(Biquad::new(fs, lo, q, true));
        if hi < 0.49 * fs { s.push(Biquad::new(fs, hi, q, false)); }
    }
    for f in &s { f.run(&mut y); }
    y.reverse();
    for f in &s { f.run(&mut y); }
    y.reverse();
    y
}

/// Squared envelope (analytic signal).
pub fn power(y: &[f64]) -> Vec<f64> {
    let n = y.len();
    let mut p = FftPlanner::new();
    let mut z: Vec<Complex<f64>> = y.iter().map(|&v| Complex::new(v, 0.0)).collect();
    p.plan_fft_forward(n).process(&mut z);
    for (i, v) in z.iter_mut().enumerate() { *v *= if i == 0 || 2 * i == n { 1.0 } else if 2 * i < n { 2.0 } else { 0.0 }; }
    p.plan_fft_inverse(n).process(&mut z);
    z.iter().map(|v| v.norm_sqr() / (n * n) as f64).collect()
}
