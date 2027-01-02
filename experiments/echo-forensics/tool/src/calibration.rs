//! Calibrate a sound-speed profile with independently timed direct transmissions.
//! Only monotone direct paths are supported. Never use a whale's unknown position.
use crate::water::Water;
use rayon::prelude::*;

#[derive(Clone, Copy, Debug)]
pub struct Path {
    pub source: f64,
    pub target: f64,
    pub range: f64,
    // Return to a possibly moving transducer.
    pub back: Option<(f64, f64)>,
}

impl Path {
    pub fn parse(row: &[f64]) -> Result<Self, String> {
        let back = match row {
            [_, _, _] => None,
            [_, _, _, z, r] => Some((*z, *r)),
            _ => {
                return Err("expected source_m target_m range_m [receiver_m return_range_m]".into())
            }
        };
        if !row.iter().all(|x| x.is_finite() && *x >= 0.) {
            return Err("path depths and ranges must be finite and nonnegative".into());
        }
        Ok(Self {
            source: row[0],
            target: row[1],
            range: row[2],
            back,
        })
    }

    pub fn seconds(self, water: &Water) -> Result<f64, String> {
        let mut t = direct(water, self.source, self.target, self.range)?;
        if let Some((z, r)) = self.back {
            t += direct(water, self.target, z, r)?;
        }
        Ok(t)
    }
}

// Snell's law on horizontal layers at most 10 m thick. A single scale
// multiplies all velocities, preserving the path and dividing its time.
fn direct(w: &Water, a: f64, b: f64, range: f64) -> Result<f64, String> {
    let dz = (b - a).abs();
    if ![a, b, range].iter().all(|v| v.is_finite() && *v >= 0.)
        || a.max(b) > 12000.
        || range > 1e6
        || dz + range == 0.
    {
        return Err("invalid or zero-length calibration path".into());
    }
    if w.0.len() == 1 {
        return Ok(dz.hypot(range) / w.0[0].1);
    }
    if a.min(b) < w.0[0].0 || a.max(b) > w.0.last().unwrap().0 {
        return Err("profile does not span path depths".into());
    }
    if dz == 0. {
        return Err("equal-depth paths need a constant speed or a turning-ray model".into());
    }
    let n = (dz / 10.).ceil() as usize;
    let step = dz / n as f64;
    let c: Vec<_> = (0..n)
        .map(|i| w.at(a.min(b) + (i as f64 + 0.5) * step))
        .collect();
    let peak =
        w.0.iter()
            .filter(|(z, _)| *z >= a.min(b) && *z <= a.max(b))
            .map(|v| v.1)
            .fold(w.at(a).max(w.at(b)), f64::max);
    let horizontal = |p: f64| {
        step * c
            .iter()
            .map(|v| {
                let u = p * v;
                u / (1. - u * u).sqrt()
            })
            .sum::<f64>()
    };
    let (mut lo, mut hi) = (0., (1. - 1e-12) / peak);
    if horizontal(hi) < range {
        return Err("no monotone direct ray for this range and profile".into());
    }
    for _ in 0..48 {
        let p = (lo + hi) / 2.;
        if horizontal(p) < range {
            lo = p;
        } else {
            hi = p;
        }
    }
    let p = (lo + hi) / 2.;
    Ok(step
        * c.iter()
            .map(|v| 1. / (v * (1. - (p * v).powi(2)).sqrt()))
            .sum::<f64>())
}

fn middle(v: &mut [f64]) -> f64 {
    v.sort_unstable_by(f64::total_cmp);
    (v[(v.len() - 1) / 2] + v[v.len() / 2]) / 2.
}

pub fn fit(w: &Water, shots: &[(Path, f64)]) -> Result<(Water, f64, f64), String> {
    if shots.len() < 3 {
        return Err("need at least three independent timing observations".into());
    }
    let mut ratios = shots
        .par_iter()
        .map(|(path, t)| {
            if !t.is_finite() || *t <= 0. {
                return Err("travel seconds must be finite and positive".into());
            }
            Ok(path.seconds(w)? / t)
        })
        .collect::<Result<Vec<f64>, String>>()?;
    let scale = middle(&mut ratios);
    if !(0.95..=1.05).contains(&scale) {
        return Err("speed correction exceeds 5%, check units, offsets and paths".into());
    }
    for v in &mut ratios {
        *v = (*v - scale).abs();
    }
    let mad = middle(&mut ratios);
    let nodes: Vec<_> = w.0.iter().map(|&(z, v)| (z, v * scale)).collect();
    if nodes.iter().any(|(_, v)| !(1350.0..1700.0).contains(v)) {
        return Err("corrected speed outside supported range".into());
    }
    Ok((Water(nodes), scale, mad))
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn moving_receiver_and_clock_outlier() {
        let path = Path::parse(&[0., 300., 400., 0., 0.]).unwrap();
        let w = Water::even(1500.);
        assert!((path.seconds(&w).unwrap() - 800. / 1500.).abs() < 1e-10);
        let (result, _, _) = fit(
            &w,
            &[(path, 800. / 1480.), (path, 800. / 1480.), (path, 0.1)],
        )
        .unwrap();
        assert!((result.at(10.) - 1480.).abs() < 1e-8);
    }
    #[test]
    fn layered_reciprocal_and_scale() {
        let w = Water::parse("0 1540\n100 1480\n600 1500").unwrap();
        let p = Path::parse(&[10., 500., 850.]).unwrap();
        let t = p.seconds(&w).unwrap();
        assert!((t - direct(&w, 500., 10., 850.).unwrap()).abs() < 1e-10);
        let (f, _, _) = fit(&w, &[(p, t / 1.01); 4]).unwrap();
        assert!((p.seconds(&f).unwrap() - t / 1.01).abs() < 1e-10);
        // Independent closed-form ray in a linear gradient, dc/dz = 0.02 /s.
        let gradient = Water::parse("0 1480\n2000 1520").unwrap();
        let slowness = 0.0005;
        let cos = |v: f64| (1. - (slowness * v).powi(2)).sqrt();
        let range = (cos(1480.) - cos(1520.)) / (slowness * 0.02);
        let exact = (1520. * (1. + cos(1480.)) / (1480. * (1. + cos(1520.)))).ln() / 0.02;
        assert!((direct(&gradient, 0., 2000., range).unwrap() - exact).abs() < 1e-7);
        let flat = Water::parse("0 1500\n600 1500").unwrap();
        assert!((p.seconds(&flat).unwrap() - 490f64.hypot(850.) / 1500.).abs() < 1e-10);
    }
    #[test]
    fn rejects_bad_data() {
        let w = Water::parse("0 1500\n100 1450").unwrap();
        assert!(Path::parse(&[0., f64::NAN, 1.]).is_err());
        assert!(direct(&w, 0., 100., 50000.).is_err());
        assert!(direct(&w, 0., 101., 1.).is_err());
        let p = Path::parse(&[0., 10., 20.]).unwrap();
        assert!(fit(&w, &[(p, 1.); 3]).is_err());
        assert!(fit(&w, &[(p, 0.); 3]).is_err());
        assert!(fit(&w, &[]).is_err());
        assert!(Water::parse("NaN 1500").is_err());
    }
}
