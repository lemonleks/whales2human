use std::io::{BufRead, Write};
use two_echoes::{ear, head};
type Res<T> = Result<T, Box<dyn std::error::Error>>;
const HELP: &str = "two-echoes ear SOUND [SOUND ...] depth=M [height=M height_err=M fast=M_S slow=M_S ask=N least=MIN clicks=1]
    a microphone near the seabed, minutes long: every whale with its distance, depth and head pulse. depth: of the microphone
two-echoes head SOUND < 'id t1 t2 ...'
    has a group of 6 or more hunting clicks a second pulse at one delay, 2.5 to 9.5 ms: the head of a large whale, and a length as a hint";

/// Sampling rate and first channel
fn read(path: &str) -> Res<(f64, Vec<f32>)> {
    if path.ends_with(".flac") {
        let mut r = claxon::FlacReader::open(path)?;
        let i = r.streaminfo();
        let (c, k) = (i.channels as usize, 1.0 / (1i64 << (i.bits_per_sample - 1)) as f32);
        let x = r.samples().step_by(c).map(|v| v.map(|v| v as f32 * k)).collect::<Result<_, _>>()?;
        Ok((i.sample_rate as f64, x))
    } else {
        let mut r = hound::WavReader::open(path)?;
        let i = r.spec();
        let c = i.channels as usize;
        let x = if i.sample_format == hound::SampleFormat::Float { r.samples::<f32>().step_by(c).collect::<Result<_, _>>()? }
            else { let k = 1.0 / (1i64 << (i.bits_per_sample - 1)) as f32; r.samples::<i32>().step_by(c).map(|v| v.map(|v| v as f32 * k)).collect::<Result<_, _>>()? };
        Ok((i.sample_rate as f64, x))
    }
}
/// key=value words
fn options(a: &[String]) -> Res<std::collections::HashMap<String, String>> { a.iter().map(|v| v.split_once('=').map(|(k, v)| (k.into(), v.into())).ok_or_else(|| format!("expected key=value, got {v}").into())).collect() }
fn known(o: &std::collections::HashMap<String, String>, k: &[&str]) -> Res<()> { match o.keys().find(|x| !k.contains(&x.as_str())) { Some(x) => Err(format!("unknown setting {x}; known: {}", k.join(" ")).into()), None => Ok(()) } }
fn main() -> Res<()> {
    let a: Vec<String> = std::env::args().skip(1).collect();
    let mut out = std::io::BufWriter::new(std::io::stdout().lock());
    match a.first().map(|s| s.as_str()) {
        Some("head") if a.len() > 1 => {
            let (fs, x) = read(&a[1])?;
            if fs < 90_000.0 { eprintln!("careful: the rule was tested at 240,000 samples a second and uses 5 to 40 kHz. This sound has {fs}."); }
            writeln!(out, "# id clicks strength ms | control strength ms | passes (over {}) | length m by two formulas. No pass says nothing. A bounce that moves slowly passes too: the delay must hold still over several groups", head::BAR)?;
            for l in std::io::stdin().lock().lines() {
                let l = l?; let mut w = l.split_whitespace(); let Some(id) = w.next() else { continue };
                let at: Vec<f64> = w.map(|v| v.parse()).collect::<Result<_, _>>()?;
                match head::pulse(&x, fs, &at) {
                    None => writeln!(out, "{id} - fewer than 6 clicks inside the sound")?,
                    Some(p) => { let (g, h) = ear::length(p.ms); let ok = p.head > head::BAR; writeln!(out, "{id} {} {:.2} {:.2} | {:.2} {:.2} | {} | {}", p.clicks, p.head, p.ms, p.control, p.control_ms, if ok { "yes" } else { "no" }, if ok { format!("{g:.1} {h:.1}") } else { "-".into() })? }
                }
            }
        }
        Some("ear") => {
            let (k, f): (Vec<String>, Vec<String>) = a[1..].iter().cloned().partition(|v| v.contains('=') && !std::path::Path::new(v).exists());
            let o = options(&k)?;
            known(&o, &["depth", "height", "height_err", "copy_err", "fast", "slow", "ask", "least", "clicks"])?;
            if f.is_empty() || !o.contains_key("depth") { return Err("ear needs sound and depth=M, the depth of the microphone".into()); }
            let g = |k: &str, d: f64| -> Res<f64> { o.get(k).map(|v| v.parse::<f64>().map_err(|_| format!("bad {k}: {v}").into())).unwrap_or(Ok(d)) };
            let d = ear::Set::default();
            let s = ear::Set { depth: g("depth", 0.0)?, height: g("height", d.height)?, height_err: g("height_err", d.height_err)?, copy_err: g("copy_err", d.copy_err)?, fast: g("fast", d.fast)?, slow: g("slow", d.slow)?, ask: g("ask", d.ask)?, least: g("least", d.least as f64)? as usize, ..d };
            if s.depth <= 0.0 || s.height <= 0.0 || s.least < 1 { return Err("depth, height and least must be above 0".into()); }
            let (mut fs, mut x) = (0.0, vec![]);
            for p in &f { let (r, y) = read(p)?; if fs > 0.0 && r != fs { return Err("the sounds have different sampling rates".into()); } fs = r; x.extend(y); }
            if fs < 16000.0 { return Err("ear needs 16,000 samples a second or more".into()); }
            let w = ear::whales(&x, fs, &s);
            if fs < 40000.0 || s.depth < 1300.0 { writeln!(out, "# CAUTION: proven only on microphones 1,360 to 1,690 m deep at 48,000 samples a second. On landers (400 to 870 m, 16,000) the measured shifts failed the seabed prediction. Origin unresolved. Do not use distance and depth")?; }
            writeln!(out, "# m/s down is not proven: 5 of 5 right against a second way (10 asked), but two microphones agreed in only 3 of 5. Length is a hint. Under about 10 degrees above the horizon the seabed copy hides in the click")?;
            writeln!(out, "# whale N score (4 or more = the seabed copy is clear) | m/s down 5% 50% 95% | head pulse ms, strength after click and surface echo, taken off or not, length m by two formulas")?;
            writeln!(out, "# N t surface_ms drift_ms_s copy_ms clicks distance 5% best 95% depth 5% best 95%")?;
            for (i, w) in w.iter().enumerate() {
                let (a, b) = ear::length(w.pulse);
                let sure = w.sure >= 8.0;
                writeln!(out, "whale {i} {:.2} | {:.2} {:.2} {:.2} | {:.2} {:.1} {:.1} {} {}", w.score, w.down[0], w.down[1], w.down[2], w.pulse, w.after_click, w.after_surface, if sure { "taken" } else { "unsure" }, if sure { format!("{a:.1} {b:.1}") } else { "- -".into() })?;
                for q in &w.minutes {
                    writeln!(out, "{i} {:.1} {:.1} {:.2} {:.3} {} {:.0} {:.0} {:.0} {:.0} {:.0} {:.0}", q.mid, q.ms, q.way, q.copy, q.at.len(), q.distance[0], q.distance[1], q.distance[2], q.depth[0], q.depth[1], q.depth[2])?;
                    if o.contains_key("clicks") { writeln!(out, "clicks {i} {:.1} {}", q.mid, q.at.iter().map(|t| format!("{t:.4}")).collect::<Vec<_>>().join(" "))?; }
                }
            }
        }
        _ => { eprintln!("{HELP}"); std::process::exit(2) }
    }
    Ok(())
}
