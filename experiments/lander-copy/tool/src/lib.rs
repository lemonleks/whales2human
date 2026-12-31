//! Two readings of echoes: `ear` (distance and depth at a deep seabed microphone) and `head` (a pulse inside the head).
pub mod ear;
pub mod head;
pub mod signal;

#[cfg(test)]
mod tests {
    use super::*;
    /// Made sound with a known place: click, head pulse, seabed copy and surface echo (which has the head pulse, too).
    #[test]
    fn two_echoes_give_the_place() {
        let (fs, u, z, r) = (48000.0, 1600.0f64, 700.0f64, 2500.0f64);
        let s = ear::Set { depth: u, least: 2, ..Default::default() };
        let l = r.hypot(u - z);
        let (line, copy) = (r.hypot(u + z) / s.fast - l / s.slow, 2.0 * s.height * (u - z) / l / s.slow);
        let mut g = 11u64;
        let mut n = || { g ^= g << 13; g ^= g >> 7; g ^= g << 17; (g >> 11) as f64 / (1u64 << 53) as f64 - 0.5 };
        let mut x: Vec<f32> = (0..(150.0 * fs) as usize).map(|_| 0.02 * n() as f32).collect();
        let mut put = |t: f64, a: f64| { let k = (t * fs) as usize; for i in k..k + 40 { let q = i as f64 / fs - t; if q >= 0.0 { x[i] += (a * (-q / 6e-5).exp() * (2.0 * std::f64::consts::PI * 9000.0 * q).sin()) as f32; } } };
        let mut t = 1.0;
        while t < 146.0 { for (d, a) in [(0.0, 1.0), (0.0047, 0.3), (copy, -0.3), (line, 0.25), (line + 0.0047, 0.08)] { put(t + d, a); } t += 0.8 + 0.3 * n(); }
        let w = ear::whales(&x, fs, &s);
        assert_eq!(w.len(), 1);
        assert!((w[0].pulse - 4.7).abs() < 0.1 && w[0].sure >= 8.0, "{} {}", w[0].pulse, w[0].sure);
        for m in &w[0].minutes { assert!((m.distance[1] / l - 1.0).abs() < 0.05 && (m.depth[1] - z).abs() < 60.0, "{} {:?} {:?}", m.copy, m.distance, m.depth); assert!(m.distance[0] < l && l < m.distance[2]); }
    }
    /// A pulse at one delay passes, the same pulse at a delay that wanders from click to click does not.
    #[test]
    fn head_pulse_holds_still() {
        let fs = 192000.0;
        let made = |still: bool| {
            let mut g = 5u64;
            let mut n = || { g ^= g << 13; g ^= g >> 7; g ^= g << 17; (g >> 11) as f64 / (1u64 << 53) as f64 - 0.5 };
            let mut x: Vec<f32> = (0..(8.0 * fs) as usize).map(|_| 0.02 * n() as f32).collect();
            let at: Vec<f64> = (0..12).map(|i| 0.5 + 0.6 * i as f64 + 0.05 * n()).collect();
            for t in &at { for (d, a) in [(0.0, 1.0), (if still { 0.0052 } else { 0.006 + 0.006 * n() }, 0.2)] {
                let k = ((t + d) * fs) as usize; for i in k..k + 160 { let q = i as f64 / fs - t - d; if q >= 0.0 { x[i] += (a * (-q / 6e-5).exp() * (2.0 * std::f64::consts::PI * 12000.0 * q).sin()) as f32; } } } }
            head::pulse(&x, fs, &at).unwrap()
        };
        let (a, b) = (made(true), made(false));
        assert!(a.head > head::BAR && (a.ms - 5.2).abs() < 0.11 && a.control < head::BAR, "{} {} {}", a.head, a.ms, a.control);
        assert!(b.head < head::BAR, "{}", b.head);
    }
    #[test]
    fn two_delays_there_and_back() {
        for (z, r) in [(400.0f64, 900.0f64), (900.0, 5000.0)] {
            let (u, h, f, c) = (1650.0, 5.5, 1514.0, 1495.0);
            let l = r.hypot(u - z);
            let (d, y) = ear::both((r.hypot(u + z) / f - l / c) * 1e3, 2e3 * h * (u - z) / l / c, u, h, f, c);
            assert!((d - l).abs() < 1.0 && (y - z).abs() < 1.0, "{d} {l} {y} {z}");
        }
        let (a, b) = ear::length(4.3);
        assert!((a - 11.06).abs() < 0.02 && (b - 11.15).abs() < 0.02);
    }
}
