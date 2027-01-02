//! Evidence for a repeat within a click. No species or length inference.
use crate::signal;
use rustfft::{num_complex::Complex, FftPlanner};

pub struct Verification {
    pub used: usize,
    pub ms: [f64; 6],
    pub reason: &'static str,
}

fn peak(x: &[f64], fs: f64) -> f64 {
    let k = x
        .iter()
        .enumerate()
        .max_by(|a, b| a.1.total_cmp(b.1))
        .unwrap()
        .0;
    (k + (fs * 0.002).ceil() as usize) as f64 * 1000. / fs
}

/// Names of the six columns: all, envelope, odd, even, before, after.
/// Use disjoint 30 ms click detections and supply competing detections for exclusion.
pub fn verify(x: &[f32], fs: f64, times: &[f64]) -> Result<Verification, String> {
    if !(48000.0..=384000.0).contains(&fs) {
        return Err("ipi requires 48–384 kHz audio".into());
    }
    if times
        .iter()
        .any(|&t| !t.is_finite() || t < 0. || t * fs >= x.len() as f64)
        || times.windows(2).any(|v| v[1] - v[0] < 0.03 - 1e-9)
    {
        return Err("supply distinct click times in the file, sorted at least 30 ms apart".into());
    }
    let a = (fs * 0.002).ceil() as usize;
    let b = (fs * 0.01).floor() as usize;
    let n = (fs * 0.016).ceil() as usize;
    let pre = (fs * 0.003).round() as usize;
    let shift = (fs * 0.05).round() as usize;
    let fft_size = (2 * n).next_power_of_two();
    let mut fft = FftPlanner::<f64>::new();
    let forward = fft.plan_fft_forward(fft_size);
    let inverse = fft.plan_fft_inverse(fft_size / 2);
    let mut sums = vec![vec![0.; b - a]; 4];
    let mut envs = Vec::new();
    for &t in times {
        let center = (fs * t).round() as usize;
        if center < shift + pre || center + shift + n - pre > x.len() {
            continue;
        }
        let overlaps = |target: f64| {
            let i = times.partition_point(|&u| u < target - 0.02);
            i < times.len() && times[i] <= target + 0.02
        };
        if overlaps(t - 0.05) || overlaps(t + 0.05) {
            continue;
        }
        let main = &x[center - pre..center - pre + n];
        let y = signal::band(main, fs, 3000., 20000.);
        let power = signal::power(&y);
        let k = (pre / 2..=pre + pre / 2)
            .max_by(|&i, &j| power[i].total_cmp(&power[j]))
            .unwrap();
        if !power[k].is_finite() || power[k] <= 0. {
            continue;
        }
        let mut cepstra = Vec::new();
        for pos in [center, center - shift, center + shift] {
            let mut data = vec![Complex::default(); fft_size];
            for (z, &v) in data.iter_mut().zip(&x[pos - pre..pos - pre + n]) {
                z.re = v as f64;
            }
            forward.process(&mut data);
            data.truncate(fft_size / 2);
            for z in &mut data {
                *z = Complex::new(z.norm_sqr().max(1e-30).ln(), 0.);
            }
            inverse.process(&mut data);
            let q: Vec<_> = data.iter().map(|z| z.norm()).collect();
            let bins: Vec<_> = (a..b).map(|i| (q[i / 2] + q[(i + 1) / 2]) / 2.).collect();
            if !bins.iter().all(|v| v.is_finite()) || bins.iter().all(|v| *v == 0.) {
                break;
            }
            cepstra.push(bins);
        }
        if cepstra.len() != 3 {
            continue;
        }
        for (i, values) in [envs.len() % 2, 2, 3].into_iter().zip(cepstra) {
            for (sum, value) in sums[i].iter_mut().zip(values) {
                *sum += value;
            }
        }
        envs.push(
            (a..b)
                .map(|j| (power[k + j] / power[k]).sqrt())
                .collect::<Vec<_>>(),
        );
    }
    let used = envs.len();
    if used < 12 {
        return Ok(Verification {
            used,
            ms: [f64::NAN; 6],
            reason: "too-few",
        });
    }
    let all: Vec<_> = sums[0].iter().zip(&sums[1]).map(|(x, y)| x + y).collect();
    let envelope: Vec<_> = (0..b - a)
        .map(|j| signal::median(&mut envs.iter().map(|v| v[j]).collect::<Vec<_>>()))
        .collect();
    let ms = [
        peak(&all, fs),
        peak(&envelope, fs),
        peak(&sums[0], fs),
        peak(&sums[1], fs),
        peak(&sums[2], fs),
        peak(&sums[3], fs),
    ];
    let matches = |i: usize| (ms[i] - ms[0]).abs() <= 0.15 + 1e-10;
    let reason = if !matches(1) {
        "envelope"
    } else if !matches(2) || !matches(3) {
        "unstable"
    } else if matches(4) || matches(5) {
        "control"
    } else {
        "candidate"
    };
    Ok(Verification { used, ms, reason })
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn refuses_bad_or_missing_evidence() {
        let x = vec![0.; 96000];
        assert!(verify(&x, 48000., &[0.2, 0.2]).is_err());
        assert!(verify(&x, 48000., &[f64::NAN]).is_err());
        assert!(verify(&x, 8000., &[]).is_err());
        let ts: Vec<_> = (1..16).map(|i| i as f64 / 10.).collect();
        assert_eq!(verify(&x, 48000., &ts).unwrap().reason, "too-few");
    }
    #[test]
    fn repeat_in_the_control_vetoes_a_peak() {
        let mut x = vec![0.; 96000];
        let ts: Vec<_> = (1..16).map(|i| i as f64 / 10.).collect();
        for i in 1..=32 {
            x[2400 * i] = 1.;
            x[2400 * i + 216] = 0.5;
        }
        let v = verify(&x, 48000., &ts).unwrap();
        assert_eq!(v.reason, "control");
        assert!((v.ms[0] - 4.5).abs() < 0.1);
    }
}
