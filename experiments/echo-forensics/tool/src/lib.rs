pub mod count;
pub mod model;
pub mod reflect;
pub mod signal;
pub mod track;
pub mod water;
pub mod call;
pub mod ear;
pub mod gate;
pub mod head;
pub mod mark;
pub mod place;
pub mod ship;

#[cfg(test)]
mod tests {
    use super::*;
    fn row(from: f64, gap: f64, n: usize, seed: u64) -> Vec<f64> {
        // slow random wander of the gap, own generator so the test needs nothing else
        let (mut s, mut t, mut g) = (seed, from, gap);
        (0..n).map(|_| { s = s.wrapping_mul(6364136223846793005).wrapping_add(1442695040888963407); let u = (s >> 40) as f64 / 16777216.0 - 0.5; g *= (0.08 * u + 0.05 * (gap / g).ln()).exp(); t += g; t }).collect()
    }
    fn whales(rows: &[Vec<f64>]) -> usize {
        let mut v: Vec<(f64, f64)> = rows.iter().enumerate().flat_map(|(i, r)| r.iter().map(move |&t| (t, 20.0 + i as f64))).collect();
        v.sort_by(|a, b| a.0.total_cmp(&b.0));
        let (t, a): (Vec<f64>, Vec<f64>) = v.into_iter().unzip();
        let r = count::rows(&t, &a, &count::Settings::default());
        count::at_once(&t, &r, 4.0)
    }
    #[test] fn one_whale() { assert_eq!(whales(&[row(0.0, 0.8, 70, 1)]), 1); }
    #[test] fn echo_is_not_a_whale() { let a = row(0.0, 0.8, 70, 1); let e = a.iter().map(|t| t + 0.31 + 4e-4 * t).collect(); assert_eq!(whales(&[a, e]), 1); }
    #[test] fn two_whales() { assert_eq!(whales(&[row(0.0, 0.8, 70, 1), row(0.3, 0.95, 60, 9)]), 2); }
    /// The same delays as the frozen Python over the real Monterey seabed and June water, 12 bearings, 4 to 10 km.
    #[test] fn ship_delays_agree_with_python() {
        let bed = track::Seabed::parse(include_str!("../ship/monterey_seabed.txt")).unwrap(); let w = water::Water::parse(include_str!("../ship/monterey_water_06.txt")).unwrap();
        let sea = ship::Sea::new(bed, &w, &ship::Set::default()); let mut m = vec![];
        for l in include_str!("../ship/python_delays.txt").lines().skip(1) { let v: Vec<f64> = l.split_whitespace().map(|x| x.parse().unwrap()).collect(); let d = sea.delays(v[1], v[0]); m.push(((d[0] - v[2]).abs() * 1e3, (d[1] - v[3]).abs() * 1e3)); }
        let (a, b) = m.iter().fold((0f64, 0f64), |s, q| (s.0.max(q.0), s.1.max(q.1))); let mut z: Vec<(f64, usize)> = m.iter().enumerate().map(|(i, q)| (q.0.max(q.1), i)).collect(); z.sort_by(|x, y| y.0.total_cmp(&x.0)); println!("worst ms: first {a:.2}, second {b:.2}; middle {:.2}; rows {:?}", z[z.len() / 2].0, &z[..5]); assert!(m.len() == 48 && a < 4.0 && b < 4.0, "{a} {b}");
    }
    /// Made noise with one seabed echo of a ship that comes nearer: the distance must come back.
    #[test] fn ship_distance_comes_back() {
        let (fs, s) = (400.0, ship::Set { near: 4000.0, far: 9000.0, ..Default::default() });
        let sea = ship::Sea::new(track::Seabed::default(), &water::Water::even(1490.0), &s);
        let d = sea.delays(6000.0, 0.0); let want = (6000f64.hypot(2.0 * 891.0 - 5.0 + 885.0) - 6000f64.hypot(880.0)) / 1490.0; assert!((d[0] - want).abs() < 2e-3, "{d:?} {want}");
        let n = 100; let (mut g, len) = (7u64, (n as f64 * ship::BLOCK * fs) as usize);
        let w: Vec<f32> = (0..len + 1000).map(|_| (0..4).map(|_| { g ^= g << 13; g ^= g >> 7; g ^= g << 17; (g >> 40) as f32 / 8388608.0 - 1.0 }).sum()).collect();
        let r = |t: f64| if t < 25.0 || t > 75.0 { f64::NAN } else { 8500.0 - 70.0 * (t - 25.0) };
        let q: Vec<usize> = (0..n).map(|t| { let v = r(t as f64); if v.is_nan() { 0 } else { (sea.delays(v, 0.0)[0] * fs).round() as usize } }).collect();
        let x: Vec<f32> = (0..len).map(|i| { let t = (i as f64 / fs / ship::BLOCK) as usize; w[i + 1000] + if q[t] > 0 { 0.8 * w[i + 1000 - q[t]] } else { 0.0 } }).collect();
        let e = ship::stripes(&x, fs, &s); let (o, z) = ship::follow(&e[26..75], &[0.0; 49], &sea);
        let bad = o.iter().enumerate().filter(|(i, v)| (*v / r((i + 26) as f64) - 1.0).abs() > 0.1).count(); assert!(bad < 8 && z > 1.0, "{bad} {z}");
    }
    #[test] fn silence() { assert_eq!(whales(&[]), 0); }
    #[test] fn overhead_whale() { let e = model::echoes(500.0, 0.0, 880.0, 10.0, 1490.0); assert!((e.surface - 1000.0 / 1490.0).abs() < 1e-9 && (e.seabed - 20.0 / 1490.0).abs() < 1e-9 && (e.seabed_surface - (2.0 * 880.0 - 500.0 + 870.0 - 370.0) / 1490.0).abs() < 1e-9); }
    #[test] fn pulse_is_found() {
        let fs = 10000.0;
        let mut x = vec![0f32; 20000];
        let mut s = 1u64;
        for v in x.iter_mut() { s = s.wrapping_mul(6364136223846793005).wrapping_add(1442695040888963407); *v = ((s >> 40) as f32 / 16777216.0 - 0.5) * 0.01; }
        for i in [8000, 12000] { x[i] += 1.0; x[i + 1] -= 0.8; x[i + 43] += 0.5; x[i + 44] -= 0.4; }
        let p = signal::pulse(&x, fs, &[0.8, 1.2], 1500.0, 4800.0);
        let k = (30..56).max_by(|&a, &b| p[a].total_cmp(&p[b])).unwrap();
        assert_eq!(k, 43);
        assert_eq!(signal::clicks(&x, fs, 1800.0, 4800.0, 20.0, 0.02).len(), 2);
    }

    #[test]
    fn noise_curve_is_taken_out() {
        let e = crate::signal::flat(10000.0, 1500.0, 4800.0);
        assert!(e[87] > 1.3 * e[43], "the hump at 8.7 ms is what the correction is for");
        let mut s = 7u64;
        let x: Vec<f32> = (0..600000).map(|_| { s ^= s << 13; s ^= s >> 7; s ^= s << 17; (s >> 40) as f32 / 8388608.0 - 1.0 }).collect();
        let at: Vec<f64> = (0..1400).map(|i| 0.7 + i as f64 * 0.041).collect();
        let c = crate::signal::pulse(&x, 10000.0, &at, 1500.0, 4800.0);
        for i in 30..150 { assert!((c[i] / e[i] - 1.0).abs() < 0.12, "{i}: {}", c[i] / e[i]); }
    }

    #[test]
    fn echo_and_click_told_apart() {
        let a = row(0.0, 0.8, 70, 1);
        let mut v: Vec<(f64, f64, bool)> = a.iter().map(|&t| (t, 25.0, false)).chain(a.iter().map(|&t| (t + 0.31 + 4e-4 * t, 20.0, true))).chain(row(0.3, 0.95, 60, 9).iter().map(|&t| (t, 23.0, false))).collect();
        v.sort_by(|a, b| a.0.total_cmp(&b.0));
        let (t, l): (Vec<f64>, Vec<f64>) = v.iter().map(|q| (q.0, q.1)).unzip();
        let (r, _) = reflect::judge(&t, &l, &count::Settings::default(), &reflect::Judge::default());
        let c = |k, e| r.iter().zip(&v).filter(|(x, y)| x.kind == k && y.2 == e).count();
        assert!(c(reflect::Kind::Echo, true) >= 60, "{}", c(reflect::Kind::Echo, true));
        assert!(c(reflect::Kind::Echo, false) <= 3, "{}", c(reflect::Kind::Echo, false));
    }
    #[test]
    fn machine_is_flagged() {
        let q = |t: &[f64]| count::rows(t, &vec![20.0; t.len()], &count::Settings::default()).iter().any(|r| reflect::machine(t, r));
        assert!(q(&(0..60).map(|i| i as f64).collect::<Vec<_>>()));
        assert!(!q(&row(0.0, 0.8, 70, 1)));
    }
    #[test]
    fn place_comes_back() {
        for (z, r) in [(220.0, 800.0), (600.0, 500.0), (450.0, 2500.0)] {
            let e = model::echoes(z, r, 880.0, 15.0, 1490.0);
            assert!(reflect::locate(e.surface, e.seabed, 880.0, 15.0, 1490.0, false).iter().any(|q| (q.0 - z).abs() < 2.0 && (q.1 - r).abs() < 10.0));
            assert!(reflect::locate(e.seabed_surface, e.seabed, 880.0, 15.0, 1490.0, true).iter().any(|q| (q.0 - z).abs() < 2.0 && (q.1 - r).abs() < 10.0));
        }
        let p = reflect::paths(0.3, 880.0, 10.0, 1490.0, 20000.0);
        assert!((p.least_depth - 223.5).abs() < 0.1 && p.seabed_range.is_some());
        assert!(reflect::paths(0.03, 880.0, 10.0, 1490.0, 20000.0).seabed_range.is_none());
    }

    #[test]
    fn slope_model_agrees_with_the_flat_one() {
        let (w, b) = (water::Water::even(1490.0), track::Seabed::default());
        let ray = water::Rays::new(&w, 900.0, 3000.0);
        for (z, r) in [(220.0, 800.0), (600.0, 500.0), (450.0, 2500.0)] {
            let (e, d) = (model::echoes(z, r, 880.0, 15.0, 1490.0), track::delays(&b, &ray, 0, &[(z, r)], 880.0, &[15.0])[0][0]);
            assert!((e.surface - d[0] as f64).abs() < 1e-6 && (e.seabed - d[1] as f64).abs() < 3e-5 && (e.seabed_surface - d[2] as f64).abs() < 1e-3, "{e:?} {d:?}");
        }
    }
    #[test]
    fn bent_rays_match_known_cases() {
        // same speed everywhere, given as a profile: straight lines
        let ray = water::Rays::new(&water::Water(vec![(0.0, 1500.0), (1.0, 1500.0), (3000.0, 1500.0001)]), 2000.0, 8000.0);
        for (a, b, r) in [(300.0f64, 1500.0f64, 700.0f64), (650.0, 1530.0, 4300.0), (900.0, 910.0, 2500.0)] {
            assert!((ray.direct(a, b, r) - r.hypot(a - b) / 1500.0).abs() < 3e-4, "{a} {b} {r}");
            assert!((ray.surface(a, b, r) - r.hypot(a + b) / 1500.0).abs() < 3e-4);
        }
        // speed rising evenly by g: time = acosh(1 + g^2 (r^2 + dz^2) / (2 c1 c2)) / g
        let g = 0.05;
        let ray = water::Rays::new(&water::Water((0..=60).map(|i| (i as f64 * 50.0, 1450.0 + g * i as f64 * 50.0)).collect()), 2000.0, 8000.0);
        for (a, b, r) in [(300.0f64, 1500.0f64, 700.0f64), (650.0, 1530.0, 3000.0)] {
            let (c1, c2) = (1450.0 + g * a, 1450.0 + g * b);
            let t = (1.0 + g * g * (r * r + (b - a) * (b - a)) / (2.0 * c1 * c2)).acosh() / g;
            assert!((ray.direct(a, b, r) - t).abs() < 4e-4, "{} {t}", ray.direct(a, b, r));
        }
    }
    #[test]
    fn depth_of_a_tag() { let w = water::Water(vec![(0.0, 1540.0), (500.0, 1500.0), (1500.0, 1490.0)]); for z in [5.0, 80.0, 900.0] { assert!((w.depth_of(2.0 * w.up(z)) - z).abs() < 0.1); } }
    #[test]
    fn track_comes_back() {
        let o: Vec<track::Moment> = (0..15).map(|i| { let (t, z, r) = (20.0 * i as f64, 300.0 + 20.0 * i as f64, 900.0 - 10.0 * i as f64); let e = model::echoes(z, r, 880.0, 14.0, 1490.0); track::Moment::new(t, e.surface, e.seabed) }).collect();
        let s = track::Set { far: 3000.0, ..Default::default() };
        let run = |o: &[track::Moment]| track::solve(o, &track::Seabed::default(), &water::Water::even(1490.0), &s);
        let a = run(&o);
        assert!(a.surface > 0.9);
        for (i, z) in a.z.iter().enumerate() { let v = 300.0 + 20.0 * i as f64; assert!(z[0] - 10.0 < v && v < z[2] + 10.0, "{i} {z:?}"); }
        // the arrival angle, told, makes the answer narrower and keeps the truth
        let only: Vec<track::Moment> = o.iter().map(|m| track::Moment { bounce: f64::NAN, ..*m }).collect();
        let told: Vec<track::Moment> = only.iter().enumerate().map(|(i, m)| { let (z, r) = (300.0 + 20.0 * i as f64, 900.0 - 10.0 * i as f64); track::Moment { angle: (((866.0 - z) / r).atan().to_degrees(), 1.0), ..*m } }).collect();
        let (b, c) = (run(&only), run(&told));
        assert!(c.z[7][2] - c.z[7][0] < 0.5 * (b.z[7][2] - b.z[7][0]), "{:?} {:?}", b.z[7], c.z[7]);
        assert!(c.z[7][0] - 10.0 < 440.0 && 440.0 < c.z[7][2] + 10.0);
    }
    #[test]
    fn echo_of_one_call() {
        let mut g = 7u64;
        let mut noise = || { g ^= g << 13; g ^= g >> 7; g ^= g << 17; (g >> 11) as f32 / (1u64 << 53) as f32 - 0.5 };
        let mut x: Vec<f32> = (0..96_000).map(|_| 0.01 * noise()).collect();
        let at = [0.5, 0.62, 0.79, 0.88, 1.03];
        let clean = x.clone();
        for t in at { for (d, a) in [(0.0, 0.5f32), (0.233, 0.05)] { let i = ((t + d) * 48_000.0) as usize; for j in 0..48 { x[i + j] += a * (j as f32 * 1.3).sin(); } } }
        let e = call::echo(&call::envelope(&x, 48_000.0, 2000.0, 20_000.0), &at, 16, 600, 300, 1, false);
        assert!(e.p < 0.01 && (e.delay - 233.0).abs() < 3.0, "{} {}", e.p, e.delay);
        let e = call::echo(&call::envelope(&clean, 48_000.0, 2000.0, 20_000.0), &at, 16, 600, 300, 1, false);
        assert!(e.p > 0.01);
    }
    #[test]
    fn calls_of_one_whale_are_linked() {
        let mut g = 99u64;
        let mut r = || { g ^= g << 13; g ^= g >> 7; g ^= g << 17; (g >> 11) as f32 / (1u64 << 53) as f32 };
        let noise: Vec<(f64, Vec<f32>)> = (0..10).map(|i| (4.0 * i as f64, (0..800).map(|_| 10.0 * r()).collect())).collect();
        let mut v = noise.clone();
        for (i, c) in v.iter_mut().enumerate() { c.1[200 + 8 * i] = 11.0; }
        let (p, d) = call::follow(&v, &[12.0; 10], 3.4, 200, 3);
        assert!(p < 0.02, "{p}");
        assert!(d.iter().enumerate().filter(|(i, q)| q.0.abs_diff(200 + 8 * i) <= 3).count() >= 8, "{d:?}");
        assert!(call::follow(&noise, &[12.0; 10], 3.4, 200, 3).0 > 0.02);
    }
    #[test]
    fn next_click_is_no_echo() {
        let (mut g, mut t) = (5u64, 0.5);
        let mut r = || { g ^= g << 13; g ^= g >> 7; g ^= g << 17; (g >> 11) as f64 / (1u64 << 53) as f64 };
        let mut e: Vec<f32> = (0..40_000).map(|_| 3.0 * r() as f32).collect();
        let mut at = vec![];
        while t < 38.0 { let i = (t * 1e3) as usize; e[i] = 30.0; e[i + 210] = 14.0; at.push(t); t += 0.8; }
        // every second click is told, the next one is a trap 800 ms later
        let told: Vec<f64> = at.iter().step_by(2).copied().collect();
let (x, y) = (call::echo(&e, &told, 40, 1200, 200, 1, false), call::echo(&e, &told, 40, 1200, 200, 1, true));
        assert!((x.delay - 800.0).abs() < 3.0, "{}", x.delay);
        assert!((y.delay - 210.0).abs() < 2.0, "{}", y.delay);
    }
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

/// `mark`, `check` and their traps, on made sound with known answers.
#[cfg(test)]
mod traps {
    use super::*;
    const FS: f64 = 48000.0;
    /// quiet noise with short 8 kHz clicks (time s, strength)
    fn sound(len: f64, clicks: &[(f64, f64)], seed: u64) -> signal::Part {
        let mut s = seed;
        let mut x: Vec<f32> = (0..(len * FS) as usize).map(|_| { s ^= s << 13; s ^= s >> 7; s ^= s << 17; ((s >> 11) as f64 / (1u64 << 53) as f64 - 0.5) as f32 * 0.002 }).collect();
        for &(t, a) in clicks { let k = (t * FS) as usize; for i in 0..96 { if k + i < x.len() { x[k + i] += (a * (-(i as f64) / 20.0).exp() * (2.0 * std::f64::consts::PI * 8000.0 * i as f64 / FS).sin()) as f32; } } }
        signal::Part::whole(x)
    }
    #[test]
    fn an_echo_in_a_steady_train_is_marked() {
        let own: Vec<f64> = (0..9).map(|i| 1.0 + 0.74 * i as f64).collect();
        let mut c: Vec<(f64, f64)> = own.iter().map(|&t| (t, 0.5)).collect();
        c.extend(own.iter().map(|&t| (t + 0.261, 0.1)));
        let x = sound(9.0, &c, 7);
        let r = mark::group(&x, FS, &[own[3], own[3] + 0.261, own[4]], 2000.0, 20000.0).unwrap();
        assert_eq!(r[0].iter().map(|v| v.0).collect::<Vec<_>>(), vec![1]);
        assert!((r[0][0].1 - 261).abs() <= 1);
        assert!(r[1..].iter().all(|v| v.is_empty()), "the moved distances mark nothing");
    }
    #[test]
    fn a_steady_clicker_without_echo_is_not_marked() {
        let own: Vec<(f64, f64)> = (0..20).map(|i| (1.0 + 0.3 * i as f64, if i % 2 == 0 { 0.5 } else { 0.2 })).collect();
        let x = sound(8.0, &own, 9);
        let t: Vec<f64> = own[6..10].iter().map(|v| v.0).collect();
        assert!(mark::group(&x, FS, &t, 2000.0, 20000.0).unwrap()[0].is_empty());
    }
    #[test]
    fn next_click_and_echo_are_told_apart() {
        let t: Vec<f64> = (0..8).map(|i| 3.0 + 0.09 * i as f64).collect();
        let c: Vec<(f64, f64)> = t.iter().map(|&v| (v, 0.5)).collect();
        let s = gate::Set::default();
        assert!(gate::next_click(&sound(9.0, &c, 3), FS, &t, 90.0, &s), "nothing after the last click");
        let mut e = c.clone();
        e.push((t[7] + 0.09, 0.2));
        assert!(!gate::next_click(&sound(9.0, &e, 3), FS, &t, 90.0, &s), "the last click has one, too");
    }
    #[test]
    fn a_collection_that_fails_its_control_gets_no_verdict() {
        let l = |p: f64, c: f64, delay: f64, click: f64| Some(gate::Look { p, delay, over: 9.0, limit: 5.0, click, control: [Some(c), Some(0.5)], next: false });
        let mut v: Vec<_> = (0..60).map(|_| l(0.5, 0.5, 300.0, 20.0)).collect();
        v[0] = l(0.0005, 0.5, 300.0, 20.0);
        v[1] = l(0.0005, 0.5, 41.0, 20.0);
        v[2] = l(0.0005, 0.5, 300.0, 2.0);
        v[3] = None;
        let (w, g) = gate::words(&v);
        assert!(g.pass);
        assert_eq!(&w[..5], &[gate::Word::Echo, gate::Word::Tail, gate::Word::NotInSound, gate::Word::TooShort, gate::Word::Undecided]);
        for i in 10..14 { v[i] = l(0.5, 0.001, 300.0, 20.0); }
        let (w, g) = gate::words(&v);
        assert!(!g.pass && w[0] == gate::Word::NoVerdict && w[2] == gate::Word::NotInSound);
        assert!(!gate::words(&v[..20]).1.pass, "too few controls");
    }
    #[test]
    fn a_call_with_an_echo_is_found_and_its_control_is_clean() {
        let t = [5.0, 5.21, 5.38, 5.73, 5.95];
        let mut c: Vec<(f64, f64)> = t.iter().map(|&v| (v, 0.5)).collect();
        c.extend(t.iter().map(|&v| (v + 0.4, 0.05)));
        let l = gate::look(&sound(22.0, &c, 5), FS, &t, &gate::Set { draws: 400, ..Default::default() }, 1).unwrap();
        assert!(l.p < 0.01 && (l.delay - 400.0).abs() <= 2.0 && !l.next, "{l:?}");
        assert!(l.control.iter().flatten().all(|&p| p > 0.01), "{l:?}");
    }
    fn found_in(p: &[f32], fs: f64) -> usize { place::clicks(p, fs).len() }
    #[test]
    fn three_microphones_place_a_whale_and_find_its_clicks() {
        let (fs, c) = (50_000.0, 1480.0);
        let map = place::Map::rows(&(0..61).flat_map(|i| (0..61).map(move |j| [-3000.0 + 100.0 * i as f64, -3000.0 + 100.0 * j as f64, 250.0])).collect::<Vec<_>>()).unwrap();
        let (w, at) = ([700.0, 400.0, 120.0f64], [(0.0, 0.0, 10.0), (600.0, 0.0, 20.0), (0.0, 600.0, 20.0f64)]);
        let mut seed = 7u64; let mut u = || { seed = seed.wrapping_mul(6364136223846793005).wrapping_add(1442695040888963407); (seed >> 40) as f64 / 16777216.0 };
        let mut t = 1.5; let mut clicks = vec![]; while t < 28.0 { clicks.push(t); t += 0.8 + 0.2 * u(); }
        let mics = at.map(|(x, y, z)| {
            let mut p: Vec<f32> = (0..(31.0 * fs) as usize).map(|_| (0.5 + u()) as f32).collect();
            let r = (w[0] - x).hypot(w[1] - y); let h = 250.0;
            for t in &clicks { for (l, a) in [((w[2] - z).abs(), 4000.0), (w[2] + z, 400.0), (2.0 * h - w[2] - z, 12.0), (2.0 * h + w[2] - z, 9.0), (2.0 * h - w[2] + z, 9.0), (2.0 * h + w[2] + z, 6.0)] {
                let i = ((t + r.hypot(l) / c) * fs) as usize; let n = if a > 100.0 { 10 } else { 500 };
                for v in &mut p[i..i + n] { *v += a as f32; } } }
            place::Mic { way: vec![(0.0, x, y)], depth: z, power: p }
        });
        let s = place::Set { speed: c, half: 1500.0, ..Default::default() };
        let found = [0, 1, 2].map(|k: usize| place::clicks(&mics[k].power, fs));
        let g = place::sort(found, &at, &s);
        assert!(g.len() == 1 && g[0].len() >= 25, "{} whales", g.len());
        let v = place::whales(&[(15.0, g[0].clone())], &mics, fs, &map, (200.0, 200.0), &s);
        let v = v[0].as_ref().unwrap();
        assert!((v.echoes.x - w[0]).hypot(v.echoes.y - w[1]) < 40.0 && !v.echoes.edge, "{:?}", v.echoes);
        assert!(v.echoes.area < v.control.area * 1.05, "echoes {} control {}", v.echoes.area, v.control.area);
        let dry = place::Map::rows(&(0..61).flat_map(|i| (0..61).map(move |j| [-3000.0 + 100.0 * i as f64, -3000.0 + 100.0 * j as f64, 0.0])).collect::<Vec<_>>()).unwrap();
        let missing = place::whales(&[(15.0, g[0].clone())], &mics, fs, &dry, (200.0, 200.0), &s);
        assert!(missing[0].is_none(), "an all-zero map must give no location");
        assert!(map.inside(2900.0, 0.0) && !map.inside(3200.0, 0.0), "off the map is not land");
        let mut gap = mics[0].power.clone(); let n = found_in(&gap, fs); gap[(12.0 * fs) as usize..(29.0 * fs) as usize].fill(0.0);
        assert!(found_in(&gap, fs) < n, "a dropout must not turn noise into clicks");
    }
}

pub mod ipi;
pub mod calibration;
