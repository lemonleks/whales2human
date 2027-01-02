use echo_forensics::{head, call, count, ear, gate, mark, model, place, reflect, ship, signal, track, water};
use rayon::prelude::*;
use std::io::{BufRead, Write};
type Res<T> = Result<T, Box<dyn std::error::Error>>;
const HELP: &str = "echo-forensics check [from=MS upto=MS lo=HZ hi=HZ draws=N] < 'sound-file id t1 t2 ...'
                                                          START HERE for calls: has each call of ONE collection an echo of its own? Runs the controls, the correction for many calls and the known traps, and gives one word per call
echo-forensics mark SOUND [lo=HZ hi=HZ] < 'id t1 t2 ...'   which clicks of a group are only echoes of an earlier click? Then what chance marks. Look before naming a rhythm
echo-forensics ear SOUND [SOUND ...] depth=M [height=M height_err=M fast=M_S slow=M_S ask=N least=MIN clicks=1]
                                                          a microphone near the seabed, minutes long: every whale with its distance, depth, up or down and head pulse. depth: of the microphone
echo-forensics calibrate water=FILE|speed=M_S [predict=1] < rows: [seconds] source_m target_m range_m [return_depth_m return_range_m]. Omit seconds for prediction.
echo-forensics place MICS seabed=FILE speed=M_S [from=S to=S clicks=FILE found=FILE half=M areas=FILE]
                                                          THREE microphones over a known seabed: where was each clicking whale? Finds and sorts the clicks itself. MICS: rows 'name second x y depth sound-file[,second-channel]', more rows per name if it drifts. seabed: rows 'x y depth', even grid. Metres; one clock. Always runs the control
echo-forensics clicks SOUND [lo hi min_dB]            t,level,sharp for every click
echo-forensics size SOUND < rows of click times          one line of 200 values (0 to 20 ms) for each row
echo-forensics count [key=value ...] < 'id t level' rows  id, whales at once, rows, delays
echo-forensics verdict [key=value ...] < 'id t level' rows  id t kind P delay click-it-echoes (click, echo, loose; machine for a clockwork row)
echo-forensics lines SOUND [most] < rows of click times   echo lines in the sound: strength:delay ms:drift ms/s, then the control before the clicks
echo-forensics paths DELAY_MS WATER HEIGHT [SPEED FAR]    what one echo delay can and cannot be
echo-forensics locate LINE_MS BOUNCE_MS WATER HEIGHT [SPEED]  depth and range from a line and the short seabed bounce
echo-forensics track depth=M [seabed=FILE] [water=FILE | speed=M_S] [far=M] [height=LO-HI] [late=CHANCE] [shared=SHARE] < 't line_ms bounce_ms [angle=DEG:ERR] [echo_angle=DEG:ERR] [range=M:ERR] [depth=M:ERR]'
                                                          where the whale can have been (- = not known). depth: of the microphone's seabed. seabed: rows of distance and depths by direction. water: rows of depth and speed of sound
echo-forensics ipi SOUND < 'id t1 t2 ...'                  check pulse spacing against the envelope, halves and shifted controls. 12 usable clicks, 48–384 kHz
echo-forensics head SOUND < 'id t1 t2 ...'                 has a group of 6 or more hunting clicks a second pulse at one delay, 2.5 to 9.5 ms: the head of a large whale, and a length as a hint
echo-forensics tag [water=FILE | speed=M_S] < delays ms     depth of a recorder that rides on the CALLING whale. If another whale calls it is only a least depth for both whales
echo-forensics call SOUND [from=MS upto=MS lo=HZ hi=HZ draws=N shift=S curve=1 steady=1] < 'id t1 t2 ...'  id p delay_ms strength_db limit_db click_db: has this call an echo of its own? shift = control: look away from the call
echo-forensics follow [rate=MS_PER_S gap=S draws=N] < rows of `call ... curve=1` with the time in seconds put in front   group p, then for each call t id delay_ms share_of_limit: calls of ONE whale, linked by how fast it can move
echo-forensics ship SOUND depth=M [height=M seabed=FILE water=FILE source=M near=M far=M start=S] < 't bearing [distance]'
                                                          distance of ONE loud ship at a deep microphone from its seabed echoes. bearing: degrees from north, seen from the microphone, must be known. distance: if known, checks the program. start: time of the first sample
echo-forensics model DEPTH RANGE WATER HEIGHT [SPEED]      echo delays in ms";

/// Streams mono blocks: (first sample, samples)
fn read(path: &str) -> Res<(f64, Vec<f32>)> {
    if path.ends_with(".flac") {
        let mut r = claxon::FlacReader::open(path)?;
        let i = r.streaminfo();
        let (c, k) = (i.channels as usize, 1.0 / (1i64 << (i.bits_per_sample - 1)) as f32);
        // room for all samples at once: a list that grows by doubling took twice the memory on long files
        let mut x = Vec::with_capacity(i.samples.unwrap_or(0) as usize);
        for v in r.samples().step_by(c) { x.push(v? as f32 * k); }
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
/// Only the stretches `r` (seconds from, to) of a sound, first channel. Reads through the file once and keeps nothing else.
fn stretches(path: &str, r: &[(f64, f64)]) -> Res<(f64, Vec<signal::Part>)> {
    fn keep(it: impl Iterator<Item = Res<f32>>, n: usize, fs: f64, r: &[(f64, f64)]) -> Res<Vec<signal::Part>> {
        let mut p: Vec<(usize, usize, Vec<f32>)> = r.iter().map(|&(a, b)| { let a = ((a.max(0.0) * fs) as usize).min(n); (a, ((b.max(0.0) * fs) as usize + 1).clamp(a, n), vec![]) }).collect();
        for q in &mut p { q.2.reserve_exact(q.1 - q.0); }
        let mut by: Vec<usize> = (0..p.len()).collect();
        by.sort_by_key(|&i| p[i].0);
        let (mut next, mut open): (usize, Vec<usize>) = (0, vec![]);
        for (k, v) in it.enumerate() {
            let v = v?;
            while next < by.len() && p[by[next]].0 <= k { open.push(by[next]); next += 1; }
            if open.is_empty() { if next == by.len() { break; } continue; }
            let mut done = false;
            for &i in &open { if k < p[i].1 { p[i].2.push(v); } else { done = true; } }
            if done { open.retain(|&i| k < p[i].1); }
        }
        if p.iter().any(|q| q.2.len() != q.1 - q.0) { return Err("the sound ends before its header says".into()); }
        Ok(p.into_iter().map(|(from, _, x)| signal::Part { x, from, n }).collect())
    }
    if path.ends_with(".flac") {
        let mut f = claxon::FlacReader::open(path)?;
        let i = f.streaminfo();
        let Some(n) = i.samples else { let (fs, x) = read(path)?; let n = x.len(); return Ok((fs, keep(x.into_iter().map(Ok), n, fs, r)?)) };
        let (c, k, fs) = (i.channels as usize, 1.0 / (1i64 << (i.bits_per_sample - 1)) as f32, i.sample_rate as f64);
        let p = keep(f.samples().step_by(c).map(|v| Ok(v? as f32 * k)), n as usize, fs, r)?;
        Ok((fs, p))
    } else {
        let mut f = hound::WavReader::open(path)?;
        let (i, n) = (f.spec(), f.duration() as usize);
        let (c, fs) = (i.channels as usize, i.sample_rate as f64);
        let p = if i.sample_format == hound::SampleFormat::Float { keep(f.samples::<f32>().step_by(c).map(|v| Ok(v?)), n, fs, r)? }
            else { let k = 1.0 / (1i64 << (i.bits_per_sample - 1)) as f32; keep(f.samples::<i32>().step_by(c).map(|v| Ok(v? as f32 * k)), n, fs, r)? };
        Ok((fs, p))
    }
}
/// 5 minute pieces with 3 s of real sound on both sides
fn pieces(n: usize, fs: f64) -> Vec<(usize, usize, usize, usize)> {
    let (b, p) = ((300.0 * fs) as usize, (3.0 * fs) as usize);
    (0..n.div_ceil(b)).map(|i| (i * b, ((i + 1) * b).min(n), (i * b).saturating_sub(p), ((i + 1) * b + p).min(n))).collect()
}
/// 'id t level' rows from standard input, by id
fn groups() -> Res<Vec<(String, Vec<f64>, Vec<f64>)>> {
    let mut g: Vec<(String, Vec<f64>, Vec<f64>)> = vec![];
    for l in std::io::stdin().lock().lines() {
        let l = l?;
        let mut w = l.split_whitespace();
        let (Some(i), Some(t), Some(v)) = (w.next(), w.next(), w.next()) else { continue };
        if g.last().map(|q| q.0 != i).unwrap_or(true) { g.push((i.into(), vec![], vec![])); }
        let q = g.last_mut().unwrap();
        q.1.push(t.parse()?);
        q.2.push(v.parse()?);
    }
    Ok(g)
}
fn numbers<'a>(w: impl Iterator<Item = &'a str>, l: &str) -> Res<Vec<f64>> { let mut t: Vec<f64> = w.map(|v| v.parse().map_err(|_| format!("bad click time {v} in: {l}"))).collect::<Result<_, _>>()?; t.sort_by(f64::total_cmp); Ok(t) }
/// 'id t1 t2 ...' rows from standard input
fn named() -> Res<Vec<(String, Vec<f64>)>> {
    let mut o = vec![];
    for l in std::io::stdin().lock().lines() { let l = l?; let mut w = l.split_whitespace(); let Some(id) = w.next() else { continue }; o.push((id.to_string(), numbers(w, &l)?)); }
    Ok(o)
}
/// 'sound-file id t1 t2 ...' rows. With tabs between file, id and times, the file name may hold spaces.
fn filed() -> Res<Vec<(String, String, Vec<f64>)>> {
    let mut o = vec![];
    for l in std::io::stdin().lock().lines() {
        let l = l?;
        if l.trim().is_empty() { continue; }
        let (f, r) = if l.contains('\t') { l.split_once('\t').unwrap() } else { l.trim_start().split_once(' ').ok_or_else(|| format!("expected sound-file id times: {l}"))? };
        let mut w = r.split_whitespace();
        let id = w.next().ok_or_else(|| format!("no id: {l}"))?.to_string();
        o.push((f.to_string(), id, numbers(w, &l)?));
    }
    Ok(o)
}
/// key=value words
fn options(a: &[String]) -> Res<std::collections::HashMap<String, String>> { a.iter().map(|v| v.split_once('=').map(|(k, v)| (k.into(), v.into())).ok_or_else(|| format!("expected key=value, got {v}").into())).collect() }
fn known(o: &std::collections::HashMap<String, String>, k: &[&str]) -> Res<()> { match o.keys().find(|x| !k.contains(&x.as_str())) { Some(x) => Err(format!("unknown setting {x}; known: {}", k.join(" ")).into()), None => Ok(()) } }
fn profile(o: &std::collections::HashMap<String, String>) -> Res<water::Water> {
    Ok(match (o.get("water"), o.get("speed")) { (Some(f), _) => water::Water::parse(&std::fs::read_to_string(f)?)?, (_, Some(c)) => water::Water::even(c.parse()?), _ => water::Water::even(1500.0) })
}
fn main() -> Res<()> {
    let a: Vec<String> = std::env::args().skip(1).collect();
    let num = |i: usize, d: f64| a.get(i).and_then(|v| v.parse().ok()).unwrap_or(d);
    let mut out = std::io::BufWriter::new(std::io::stdout().lock());
    match a.first().map(|s| s.as_str()) {
        Some("calibrate") => {
            use echo_forensics::calibration::{fit, Path};
            let o = options(&a[1..])?;
            known(&o, &["speed", "water", "predict"])?;
            if o.contains_key("water") == o.contains_key("speed") {
                return Err("give exactly one of water=FILE or speed=M_S".into());
            }
            let water = profile(&o)?;
            if water.0.iter().any(|(_, v)| !(1350.0..1700.0).contains(v)) {
                return Err("invalid sound speed".into());
            }
            let predict = match o.get("predict").map(String::as_str) {
                Some("1") => true, None | Some("0") => false, _ => return Err("use predict=0 or 1".into())
            };
            let mut rows = Vec::new();
            for (i, line) in std::io::stdin().lock().lines().enumerate() {
                let line = line?;
                let line = line.split('#').next().unwrap().trim();
                if line.is_empty() { continue; }
                let v = line.split_whitespace().map(str::parse::<f64>).collect::<Result<Vec<_>, _>>()
                    .map_err(|_| format!("invalid number on line {}", i+1))?;
                let path = Path::parse(&v[usize::from(!predict)..]).map_err(|e| format!("line {}: {e}", i+1))?;
                rows.push((path, v[0]));
            }
            if rows.is_empty() { return Err("no transmission rows".into()); }
            if predict {
                let times = rows.par_iter().map(|(p, _)| p.seconds(&water)).collect::<Result<Vec<_>,_>>()?;
                for t in times { writeln!(out, "{t:.12}")?; }
            } else {
                let (fitted, scale, mad) = fit(&water, &rows)?;
                eprintln!("{} shots, speed factor {scale:.9}, median absolute deviation {mad:.9}. Validate on later shots before use.",rows.len());
                for (z, v) in fitted.0 { writeln!(out, "{z} {v:.9}")?; }
            }
        }
        Some("clicks") if a.len() > 1 => {
            let (fs, x) = read(&a[1])?;
            let (lo, hi, min) = (num(2, 1800.0), num(3, 4800.0), num(4, 11.0));
            let r: Vec<Vec<signal::Click>> = pieces(x.len(), fs).par_iter().map(|&(s, e, u, v)| {
                let off = u as f64 / fs;
                signal::clicks(&x[u..v], fs, lo, hi, min, 0.02).into_iter().map(|c| signal::Click { t: c.t + off, ..c }).filter(|c| c.t >= s as f64 / fs && c.t < e as f64 / fs).collect()
            }).collect();
            for c in r.iter().flatten() { writeln!(out, "{:.4},{:.2},{:.3}", c.t, c.level, c.sharp)?; }
        }
        Some("ipi") => {
            if a.len()!=2 { return Err("use ipi SOUND < groups.txt".into()); }
            let (fs,x) = read(&a[1])?;
            writeln!(out,"# id usable result | diagnostic ms: ensemble envelope odd even earlier later. Candidate spacing only. No length or species inference.")?;
            for (id, times) in named()? {
                let v=echo_forensics::ipi::verify(&x,fs,&times).map_err(|e|format!("{id}: {e}"))?;
                write!(out,"{id} {} {} |",v.used,v.reason)?;
                for d in v.ms {
                    if d.is_finite() {write!(out," {d:.5}")?;} else {write!(out," -")?;}
                }
                writeln!(out)?;
            }
        }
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
        Some("size") if a.len() > 1 => {
            let (fs, x) = read(&a[1])?;
            let rows: Vec<Vec<f64>> = std::io::stdin().lock().lines().map(|l| Ok(l?.split_whitespace().map(|v| v.parse()).collect::<Result<_, _>>()?)).collect::<Res<_>>()?;
            let r: Vec<Vec<f64>> = rows.par_iter().map(|at| {
                if at.is_empty() { return vec![0.0; 200]; }
                let u = ((at[0] - 0.3).max(0.0) * fs) as usize;
                let v = (((at[at.len() - 1] + 0.4) * fs) as usize).min(x.len());
                if u >= v { return vec![0.0; 200]; }
                let off = u as f64 / fs;
                signal::pulse(&x[u..v], fs, &at.iter().map(|t| t - off).collect::<Vec<_>>(), 1500.0, 4800.0)
            }).collect();
            if a.get(2).map(|v| v != "flat").unwrap_or(true) { eprintln!("careful: without the word flat this curve favours 7 to 11 ms even in white noise"); }
            let even = if a.get(2).map(|v| v == "flat").unwrap_or(false) { signal::flat(fs, 1500.0, 4800.0) } else { vec![1.0; 200] };
            for l in r { let l: Vec<f64> = l.iter().zip(&even).map(|(v, e)| v / e.max(1e-9)).collect(); writeln!(out, "{}", l.iter().map(|v| format!("{v:.5}")).collect::<Vec<_>>().join(","))?; }
        }
        Some("count") => {
            let mut s = count::Settings::default();
            let mut edge = 2.0;
            for kv in &a[1..] {
                let (k, v) = kv.split_once('=').ok_or("key=value")?;
                let v: f64 = v.parse()?;
                match k { "gmin" => s.gap.0 = v, "gmax" => s.gap.1 = v, "wander" => s.wander = v, "loud" => s.loud = v, "lost" => s.lost = v, "score" => s.score = v, "least" => s.least = v as usize, "echo" => s.echo = v, "tol" => s.tol = v, "copy" => s.copy = v, "edge" => edge = v, _ => return Err(format!("unknown {k}").into()) }
            }
            let g = groups()?;
            let r: Vec<String> = g.par_iter().map(|(i, t, v)| {
                let r = count::rows(t, v, &s);
                let n = count::at_once(t, &r, edge);
                let d: Vec<String> = r.iter().map(|q| format!("{}:{}:{:.1}:{:.4}:{:.2}:{:.2}:{}", q.family, q.idx.len(), q.score, q.delay, t[q.idx[0]], t[*q.idx.last().unwrap()], q.idx.iter().map(|i| i.to_string()).collect::<Vec<_>>().join("+"))).collect();
                format!("{i} {n} {}", if d.is_empty() { "-".into() } else { d.join(";") })
            }).collect();
            for l in r { writeln!(out, "{l}")?; }
        }
        Some("verdict") => {
            let (s, mut j) = (count::Settings::default(), reflect::Judge::default());
            for kv in &a[1..] {
                let (k, v) = kv.split_once('=').ok_or("key=value")?;
                let v: f64 = v.parse()?;
                match k { "from" => j.from = v, "upto" => j.upto = v, "tol" => j.tol = v, "hits" => j.hits = v as usize, "times" => j.times = v, "sure" => j.sure = v, "louder" => j.louder = v, "piece" => j.piece = v, "share" => j.share = v, "free" => j.free = v > 0.0, _ => return Err(format!("unknown {k}").into()) }
            }
            let g = groups()?;
            let r: Vec<String> = g.par_iter().map(|(i, t, v)| {
                let (w, rows) = reflect::judge(t, v, &s, &j);
                let mut m = vec![false; t.len()];
                for r in &rows { if reflect::machine(t, r) { for &q in &r.idx { m[q] = true; } } }
                w.iter().enumerate().map(|(k, q)| {
                    let n = if m[k] { "machine" } else { match q.kind { reflect::Kind::Click => "click", reflect::Kind::Echo => "echo", reflect::Kind::Loose => "loose" } };
                    if q.kind == reflect::Kind::Echo { format!("{i} {:.4} {n} {:.2} {:.4} {:.4}\n", t[k], q.p, q.delay, t[q.of]) } else { format!("{i} {:.4} {n} {:.2} - -\n", t[k], q.p) }
                }).collect()
            }).collect();
            for l in r { write!(out, "{l}")?; }
        }
        Some("lines") if a.len() > 1 => {
            let (fs, x) = read(&a[1])?;
            let most = num(2, 2.0) as usize;
            let r: Vec<Vec<f64>> = std::io::stdin().lock().lines().map(|l| Ok(l?.split_whitespace().map(|v| v.parse()).collect::<Result<_, _>>()?)).collect::<Res<_>>()?;
            let o: Vec<String> = r.par_iter().map(|at| {
                if at.len() < 5 { return "-".into(); }
                let (u, v) = (((at[0] - 3.0).max(0.0) * fs) as usize, (((at[at.len() - 1] + 3.0) * fs) as usize).min(x.len()));
                if u >= v { return "-".into(); }
                let l = reflect::per_ms(&x[u..v], fs, 1800.0, 4800.0);
                let f = |s: f64| reflect::lines(&l, u as f64 / fs, at, at, s, 0.03, 1.25, most).iter().map(|q| format!("{:.2}:{:.0}:{:.1}", q.strength, q.delay * 1e3, q.drift)).collect::<Vec<_>>().join(" ");
                format!("{} | {}", f(1.0), f(-1.0))
            }).collect();
            for l in o { writeln!(out, "{l}")?; }
        }
        Some("paths") if a.len() > 3 => {
            let (d, w, h, c, far) = (num(1, 0.0) / 1e3, num(2, 0.0), num(3, 10.0), num(4, 1490.0), num(5, 20000.0));
            let p = reflect::paths(d, w, h, c, far);
            if p.surface_possible { writeln!(out, "surface: possible, the whale is then at least {:.0} m deep", p.least_depth)?; } else { writeln!(out, "surface: impossible, the water is too shallow for this delay")?; }
            match p.seabed_range { Some((a, b)) => writeln!(out, "seabed then surface: possible at ANY depth, {:.1} to {:.1} km away. The least depth is not safe.", a / 1e3, b / 1e3)?, None => writeln!(out, "seabed then surface: impossible within {:.0} km{}", far / 1e3, if d < p.earliest_seabed { ", too early. The least depth is safe." } else { "." })? }
        }
        Some("locate") if a.len() > 4 => {
            for (n, late) in [("surface", false), ("seabed then surface", true)] {
                let r = reflect::locate(num(1, 0.0) / 1e3, num(2, 0.0) / 1e3, num(3, 0.0), num(4, 10.0), num(5, 1490.0), late);
                writeln!(out, "if the line is {n}: {}", if r.is_empty() { "no place fits".into() } else { r.iter().map(|q| format!("{:.0} m deep, {:.0} m away", q.0, q.1)).collect::<Vec<_>>().join(" or ") })?;
            }
        }
        Some("place") if a.len() > 1 => {
            let o = options(&a[2..])?;
            known(&o, &["seabed", "speed", "from", "to", "clicks", "half", "areas", "found"])?;
            let f = |k: &str, d: f64| -> Res<f64> { Ok(o.get(k).map(|v| v.parse()).transpose()?.unwrap_or(d)) };
            let (Some(sea), Some(_)) = (o.get("seabed"), o.get("speed")) else { return Err("place needs seabed=FILE and speed=M_S (the speed of sound there; tested at 1472)".into()) };
            let s = place::Set { speed: f("speed", 0.0)?, half: (f("half", 2000.0)? / 100.0).round().max(5.0) * 100.0, ..Default::default() };
            let mut r = vec![];
            for l in std::fs::read_to_string(sea)?.lines() { let v: Vec<f64> = l.split_whitespace().map(|v| v.parse()).collect::<Result<_, _>>().map_err(|_| format!("bad seabed row: {l}"))?; if v.len() == 3 { r.push([v[0], v[1], v[2]]); } }
            let map = place::Map::rows(&r)?;
            let mut m: Vec<(String, String, f64, Vec<(f64, f64, f64)>)> = vec![];
            for l in std::fs::read_to_string(&a[1])?.lines() {
                let w: Vec<&str> = l.split_whitespace().collect();
                if w.is_empty() || w[0].starts_with('#') { continue; }
                if w.len() != 6 { return Err(format!("a microphone row is 'name second x y depth sound-file', got: {l}").into()); }
                let v: Vec<f64> = w[1..5].iter().map(|v| v.parse()).collect::<Result<_, _>>().map_err(|_| format!("bad microphone row: {l}"))?;
                match m.iter_mut().find(|q| q.0 == w[0]) { Some(q) => q.3.push((v[0], v[1], v[2])), None => m.push((w[0].into(), w[5].into(), v[3], vec![(v[0], v[1], v[2])])) }
            }
            if m.len() != 3 { return Err(format!("{} microphones: give exactly three. One or two cannot place a whale (two leave a mirror place on the other side). With four, leave one out and compare its answer: that is the best check there is", m.len()).into()); }
            let (from, to) = (f("from", 0.0)?, f("to", f64::INFINITY)?);
            let (mut mics, mut rate) = (vec![], 0.0);
            for q in &mut m {
                q.3.sort_by(|a, b| a.0.total_cmp(&b.0));
                let mut p = vec![];
                for c in q.1.split(',') {
                    let (fs, x) = if to.is_finite() || from > 0.0 { let (fs, mut v) = stretches(c, &[(from, to.min(1e7))])?; (fs, v.remove(0).x) } else { read(c)? };
                    if fs < 48_000.0 { return Err(format!("{c}: {fs} samples a second; the method uses 3 to 20 kHz and needs 48,000 or more").into()); }
                    if rate == 0.0 { rate = fs; } else if rate != fs { return Err("all sounds must have the same sample rate".into()); }
                    if !p.is_empty() && p.len() != x.len() { return Err(format!("{c}: the channels of one microphone have different lengths").into()); }
                    place::add_power(&mut p, &x, fs, &s);
                }
                mics.push(place::Mic { way: q.3.iter().map(|w| (w.0 - from, w.1, w.2)).collect(), depth: q.2, power: p });
            }
            let mics: [place::Mic; 3] = mics.try_into().map_err(|_| "three microphones")?;
            let sec = mics.iter().map(|q| q.power.len()).min().unwrap() as f64 / rate;
            let at = |t: f64| -> (f64, f64) { let p = mics.iter().map(|q| q.at(t)).collect::<Vec<_>>(); (p.iter().map(|v| v.0).sum::<f64>() / 3.0, p.iter().map(|v| v.1).sum::<f64>() / 3.0) };
            let mid = at(sec / 2.0);
            let mut g: Vec<(String, f64, Vec<[f64; 3]>)> = vec![];
            if let Some(c) = o.get("clicks") {
                for l in std::fs::read_to_string(c)?.lines() {
                    let w: Vec<&str> = l.split_whitespace().collect(); if w.is_empty() { continue; }
                    if w.len() != 4 { return Err(format!("a click row is 'id t1 t2 t3', in the order of the microphones, got: {l}").into()); }
                    let v: Vec<f64> = w[1..].iter().map(|v| v.parse::<f64>().map(|t| t - from)).collect::<Result<_, _>>().map_err(|_| format!("bad click row: {l}"))?;
                    match g.iter_mut().find(|q| q.0 == w[0]) { Some(q) => q.2.push([v[0], v[1], v[2]]), None => g.push((w[0].into(), 0.0, vec![[v[0], v[1], v[2]]])) }
                }
                for q in &mut g { q.1 = signal::median(&mut q.2.iter().map(|v| v[0]).collect::<Vec<_>>()); }
            } else {
                let c: Vec<Vec<place::Click>> = mics.iter().map(|q| place::clicks(&q.power, rate)).collect();
                let w: Vec<f64> = (0..(sec / s.every) as usize).map(|k| k as f64 * s.every).collect();
                let v: Vec<Vec<Vec<[f64; 3]>>> = w.par_iter().map(|&t| {
                    let x = [0, 1, 2].map(|k: usize| c[k].iter().filter(|q| q.t >= t && q.t < t + s.every + 1.0).copied().collect::<Vec<_>>());
                    let b = [0, 1, 2].map(|k: usize| { let p = mics[k].at(t + s.every / 2.0); (p.0, p.1, mics[k].depth) });
                    place::sort(x, &b, &s)
                }).collect();
                for (t, v) in w.iter().zip(v) { for (k, c) in v.into_iter().enumerate() { g.push((format!("{:.0}.{}", t + from, k + 1), t + s.every / 2.0, c)); } }
            }
            if let Some(p) = o.get("found") { let mut f = std::io::BufWriter::new(std::fs::File::create(p)?); for q in &g { for t in &q.2 { writeln!(f, "{} {:.5} {:.5} {:.5}", q.0, t[0] + from, t[1] + from, t[2] + from)?; } } }
            let v = place::whales(&g.iter().map(|q| (q.1, q.2.clone())).collect::<Vec<_>>(), &mics, rate, &map, mid, &s);
            writeln!(out, "# {} groups of clicks; searched {:.0} m each way from x {:.0} y {:.0}", g.len(), s.half, mid.0, mid.1)?;
            let (mut off, mut dry, mut all) = (0, 0, 0);
            let k = (s.half / 100.0) as i64;
            for i in -k..=k { for j in -k..=k { let (x, y) = (mid.0 + 100.0 * i as f64, mid.1 + 100.0 * j as f64); all += 1; if !map.inside(x, y) { off += 1 } else if map.at(x, y) <= 0.0 { dry += 1 } } }
            if off * 100 > all { writeln!(out, "# CAUTION: {:.0}% of the searched square lies off the seabed map. No whale can be placed there, and one that is there gets a WRONG place inside the map. Give a larger map or a smaller half=", 100.0 * off as f64 / all as f64)?; }
            if dry * 100 > all { writeln!(out, "# {:.0}% of the searched square is land or has no depth in the map", 100.0 * dry as f64 / all as f64)?; }
            writeln!(out, "# id second clicks | x y area_km2 (with echoes) | x y (arrival times alone) | x y (control: sound before the clicks) | note")?;
            writeln!(out, "# Supplied clicks only, one Norwegian fjord system (11 Jan 2024 / 29 Dec 2023), tracks weighted equally. Within 200 m of the four-buoy reference on a 5 m grid:")?;
            writeln!(out, "# Rust with echoes 93/98%, arrivals alone 65/80%. Python with echoes 97/98%, arrivals alone 65/81%. Automatic sorting accuracy remains unverified.")?;
            writeln!(out, "# area_km2 covers 90% of Rust model mass. Exact-cell coverage of 99/83% was measured for Python only. No depth estimate. Multiple rows may describe one whale.")?;
            let mut areas = o.get("areas").map(|p| std::fs::File::create(p).map(std::io::BufWriter::new)).transpose()?;
            let n = (2.0 * s.half / s.step).round() as usize + 1;
            for (q, w) in g.iter().zip(&v) {
                let Some(w) = w else { writeln!(out, "{} {:.0} {} | - - - | - - | - - | no answer: fewer than 8 usable clicks at a microphone or no valid position on the seabed grid", q.0, q.1 + from, q.2.len())?; continue };
                let (e, l, c) = (w.echoes, w.alone, w.control);
                let far = |a: place::Spot, b: place::Spot| (a.x - b.x).hypot(a.y - b.y);
                let note = if e.edge { "EDGE: the whale may be outside, raise half=" } else if far(e, l) < 200.0 { "echoes agree with the arrival times" } else if far(e, c) < 200.0 { "careful: the control moves the place just as far" } else { "echoes move the place" };
                writeln!(out, "{} {:.0} {} | {:.0} {:.0} {:.3} | {:.0} {:.0} | {:.0} {:.0} | {}", q.0, w.t + from, w.clicks, e.x, e.y, e.area, l.x, l.y, c.x, c.y, note)?;
                if let Some(f) = &mut areas { for (i, p) in w.map.iter().enumerate().filter(|v| *v.1 > 0.0) { writeln!(f, "{} {:.0} {:.0} {:.6}", q.0, mid.0 - s.half + s.step * (i / n) as f64, mid.1 - s.half + s.step * (i % n) as f64, p)?; } }
            }
        }
        Some("ship") if a.len() > 1 => {
            let o = options(&a[2..])?;
            known(&o, &["depth", "height", "seabed", "water", "speed", "source", "near", "far", "start", "lo", "hi"])?;
            let g = |k: &str, d: f64| -> Res<f64> { Ok(match o.get(k) { Some(v) => v.parse()?, None => d }) };
            if !o.contains_key("depth") { return Err("ship needs depth=M, the depth of the seabed under the microphone".into()); }
            let d = ship::Set::default();
            let s = ship::Set { depth: g("depth", 0.0)?, height: g("height", d.height)?, source: g("source", d.source)?, lo: g("lo", d.lo)?, hi: g("hi", d.hi)?, near: g("near", d.near)?, far: g("far", d.far)?, step: d.step };
            if s.near < 100.0 || s.far <= s.near + 1000.0 || s.lo < 0.0 || s.hi <= s.lo + 20.0 || s.height < 0.0 || s.height >= s.depth { return Err("near, far, lo, hi or height make no sense".into()); }
            let bed = match o.get("seabed") { Some(f) => track::Seabed::parse(&std::fs::read_to_string(f)?)?, None => track::Seabed::default() };
            let (start, flat) = (g("start", 0.0)?, bed.d.is_empty());
            let mut v: Vec<(f64, f64, f64)> = vec![];
            for l in std::io::stdin().lock().lines() { let l = l?; if l.trim().is_empty() || l.starts_with('#') { continue; } let w: Vec<f64> = l.split_whitespace().map(|x| x.parse()).collect::<Result<_, _>>()?; if w.len() < 2 || w.iter().any(|x| !x.is_finite()) { return Err(format!("expected: t bearing [distance], got {l}").into()); } v.push((w[0], w[1], *w.get(2).unwrap_or(&f64::NAN))); }
            if v.len() < 2 || v.windows(2).any(|w| w[1].0 <= w[0].0) { return Err("give two or more rows of 't bearing [distance]', times rising".into()); }
            let (fs, x) = read(&a[1])?;
            if fs < 2.0 * s.hi { return Err(format!("{fs} samples a second is too few for {} Hz", s.hi).into()); }
            let e = ship::stripes(&x, fs, &s);
            let mid = |i: usize| start + (i as f64 + 0.5) * ship::BLOCK;
            let k: Vec<usize> = (0..e.len()).filter(|&i| mid(i) >= v[0].0 && mid(i) <= v[v.len() - 1].0).collect();
            if k.len() < 19 { return Err("need 5 minutes or more of sound between the first and the last row".into()); }
            let at = |t: f64| { let j = v.partition_point(|q| q.0 <= t).clamp(1, v.len() - 1); let (a, b) = (v[j - 1], v[j]); let f = (t - a.0) / (b.0 - a.0); let turn = (b.1 - a.1 + 540.0).rem_euclid(360.0) - 180.0; ((a.1 + turn * f).rem_euclid(360.0), a.2 + (b.2 - a.2) * f) };
            let place: Vec<(f64, f64)> = k.iter().map(|&i| at(mid(i))).collect();
            let sea = ship::Sea::new(bed, &profile(&o)?, &s);
            let tab = ship::table(&place.iter().map(|p| p.0).collect::<Vec<_>>(), &sea);
            let (n, k0) = (k.len(), k[0]);
            let (r, score) = ship::path(&e[k0..k0 + n], &tab, &sea);
            let all: Vec<usize> = (0..=e.len() - n).filter(|&z| z.abs_diff(k0) >= 19).collect();
            let shifts: Vec<usize> = if all.is_empty() { vec![] } else { (0..20).map(|i| all[i * (all.len() - 1) / 19]).collect() };
            let best = |f: &(dyn Fn(usize) -> f64 + Sync)| shifts.par_iter().map(|&z| f(z)).reduce(|| f64::MIN, f64::max);
            let say = |own: f64, b: f64| if shifts.len() < 20 || all.len() < 60 { "cannot tell: too little other sound".to_string() } else { format!("{} ({own:.2}, best of 20 other times {b:.2})", if own > b { "yes" } else { "NO" }) };
            writeln!(out, "# EXPERIMENTAL. Fresh test on four ships: only 2 heard, none passed. Most ships draw no stripes. Do not use a distance when heard = NO.")?;
            if flat { writeln!(out, "# no seabed map: a flat seabed was up to 27% wrong at Monterey")?; }
            if !o.contains_key("water") { writeln!(out, "# no water profile of the month: one speed of sound everywhere, up to 11 ms wrong at 10 km")?; }
            writeln!(out, "# heard, distance not used: {}", say(score, best(&|z| ship::path(&e[z..z + n], &tab, &sea).1)))?;
            if place.iter().all(|p| p.1.is_finite()) {
                let d: Vec<[f64; 2]> = place.par_iter().map(|p| sea.delays(p.1, p.0)).collect();
                let mut m: Vec<f64> = r.iter().zip(&place).map(|(a, p)| (a / p.1 - 1.0).abs()).collect(); m.sort_by(f64::total_cmp);
                writeln!(out, "# heard, at the known distance: {} | median distance error {:.0}%", say(ship::along(&e[k0..k0 + n], &d), best(&|z| ship::along(&e[z..z + n], &d))), 100.0 * m[m.len() / 2])?;
            }
            writeln!(out, "# t bearing distance_m")?;
            for i in 0..n { writeln!(out, "{:.0} {:.0} {:.0}", mid(k[i]), place[i].0, r[i])?; }
        }
        Some("track") => {
            let o = options(&a[1..])?;
            let g = |k: &str, d: f64| -> Res<f64> { o.get(k).map(|v| v.parse::<f64>().map_err(|_| format!("bad {k}: {v}").into())).unwrap_or(Ok(d)) };
            known(&o, &["depth", "seabed", "water", "speed", "far", "height", "late", "shared", "line", "bounce", "deep"])?;
            if !o.contains_key("depth") { return Err("track needs depth=M, the depth of the seabed under the microphone".into()); }
            let b = match o.get("seabed") { Some(f) => track::Seabed::parse(&std::fs::read_to_string(f)?)?, None => track::Seabed::default() };
            let w = profile(&o)?;
            let mut s = track::Set { water: g("depth", 0.0)?, far: g("far", 8000.0)?, late: g("late", 0.5)?, line: g("line", 8.0)? / 1e3, bounce: g("bounce", 0.55)? / 1e3, deep: g("deep", 1700.0)?, ..Default::default() };
            s.shared = g("shared", if w.0.len() > 1 { 0.03 } else { 0.08 })?;
            if let Some(h) = o.get("height") { let (x, y) = h.split_once('-').unwrap_or((h, h)); let (x, y): (f64, f64) = (x.parse()?, y.parse()?); s.heights = (0..=((y - x).max(0.0) as usize)).map(|i| x + i as f64).collect(); }
            let mut v: Vec<track::Moment> = vec![];
            for l in std::io::stdin().lock().lines() {
                let l = l?;
                let mut q = l.split_whitespace();
                let Some(t) = q.next() else { continue };
                let mut ms = || -> Res<f64> { match q.next() { None | Some("-") => Ok(f64::NAN), Some(x) => Ok(x.parse::<f64>().map_err(|_| format!("bad row: {l}"))? / 1e3) } };
                let mut m = track::Moment::new(t.parse().map_err(|_| format!("bad row: {l}"))?, ms()?, ms()?);
                for x in q {
                    let e = || format!("bad row: {l}");
                    let (k, x) = x.split_once('=').ok_or_else(e)?;
                    let (x, y) = x.split_once(':').ok_or_else(e)?;
                    let x: (f64, f64) = (x.parse().map_err(|_| e())?, y.parse().map_err(|_| e())?);
                    if !(x.1 > 0.0) { return Err(e().into()); }
                    match k { "angle" => m.angle = x, "echo_angle" => m.echo_angle = x, "range" => m.range = x, "depth" => m.depth = x, _ => return Err(e().into()) }
                }
                v.push(m);
            }
            if v.is_empty() { return Err("no rows".into()); }
            if s.heights.len() == 1 && v.iter().any(|m| !m.bounce.is_nan()) { eprintln!("caution: one exact height with a bounce makes the ranges too narrow (held the truth in 7 of 10, with height=4-7 in 10 of 10)"); }
            if v.windows(2).any(|w| w[1].t <= w[0].t) { return Err("times must rise".into()); }
            let r = track::solve(&v, &b, &w, &s);
            if !r.fit.is_finite() { return Err("nothing fits: check the depth of the microphone, far= and the given constraints".into()); }
            let f = |v: &[f64]| v.iter().map(|x| format!("{x:.3}")).collect::<Vec<_>>().join(",");
            writeln!(out, "# surface {:.3} fit {:.2} direction {} height {}", r.surface, r.fit, f(&r.az), f(&r.heights))?;
            writeln!(out, "# t depth 5% 50% 95% distance 5% 50% 95% angle 5% 50% 95% echo_angle 5% 50% 95% | limits: depth lo hi distance lo hi angle lo hi echo_angle lo hi")?;
            for (i, m) in v.iter().enumerate() { writeln!(out, "{} {}", m.t, [r.z[i], r.r[i], r.angle[i], r.echo_angle[i]].iter().flatten().chain(r.limits[i].iter().flatten()).map(|x| format!("{x:.1}")).collect::<Vec<_>>().join(" "))?; }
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
            if fs < 40000.0 || s.depth < 1300.0 { writeln!(out, "# CAUTION: proven only on microphones 1,360 to 1,690 m deep at 48,000 samples a second. On landers (400 to 870 m, 16,000) the late copies as a group did not follow the seabed when the height changed; why is open. Do not use distance and depth")?; }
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
        Some("tag") => {
            let o = options(&a[1..])?;
            known(&o, &["water", "speed"])?;
            let w = profile(&o)?;
            writeln!(out, "# delay_ms depth_m. The depth of the recorder only if its own whale calls. If another whale may have called: both whales were at least this deep, and a match with one of them does not say whose depth it is")?;
            for l in std::io::stdin().lock().lines() { let l = l?; if l.trim().is_empty() { continue; } let d: f64 = l.trim().parse().map_err(|_| format!("bad delay: {l}"))?; writeln!(out, "{d} {:.1}", w.depth_of(d / 1e3))?; }
        }
        Some("mark") if a.len() > 1 => {
            let o = options(&a[2..])?;
            known(&o, &["lo", "hi"])?;
            let g = |k: &str, d: f64| -> Res<f64> { o.get(k).map(|v| v.parse::<f64>().map_err(|_| format!("bad {k}: {v}").into())).unwrap_or(Ok(d)) };
            let (lo, hi) = (g("lo", 2000.0)?, g("hi", 20000.0)?);
            let rows = named()?;
            let want: Vec<(f64, f64)> = rows.iter().map(|(_, t)| if t.len() < 3 { (0.0, 0.0) } else { (t[0] - 3.1, t[t.len() - 1] + 3.1) }).collect();
            let (fs, x) = stretches(&a[1], &want)?;
            let r: Vec<_> = rows.par_iter().zip(&x).map(|((_, t), x)| if t.len() < 3 { None } else { mark::group(x, fs, t, lo, hi) }).collect();
            writeln!(out, "# id clicks that_are_echoes(number:ms after the click it copies) chance(share of 4 moved distances that also mark). For looking, not for proof: 71 of 87 marks of known origin were echoes, 118 more marks had no known origin. Unmarked is not proven to be a click: the rule finds one echo in four")?;
            let (mut n, mut hit, mut luck) = (0, 0, 0.0);
            for ((id, t), r) in rows.iter().zip(&r) {
                let Some(r) = r else { writeln!(out, "{id} {} - -", t.len())?; continue };
                let c = r[1..].iter().filter(|v| !v.is_empty()).count() as f64 / 4.0;
                n += 1; hit += !r[0].is_empty() as usize; luck += c;
                let mut m = r[0].clone(); m.sort_unstable(); m.dedup_by_key(|v| v.0);
                writeln!(out, "{id} {} {} {c:.2}", t.len(), if m.is_empty() { "none".into() } else { m.iter().map(|(b, d)| format!("{}:{d}", b + 1)).collect::<Vec<_>>().join(",") })?;
            }
            writeln!(out, "# groups {n}, marked {hit}, by chance {luck:.1}{}", if hit as f64 <= 2.0 * luck { ". CAUTION: chance alone marks half as many or more. Look at each marked group, do not count them" } else { "" })?;
        }
        Some("check") => {
            let o = options(&a[1..])?;
            known(&o, &["from", "upto", "lo", "hi", "draws"])?;
            let g = |k: &str, d: f64| -> Res<f64> { o.get(k).map(|v| v.parse::<f64>().map_err(|_| format!("bad {k}: {v}").into())).unwrap_or(Ok(d)) };
            let d = gate::Set::default();
            let s = gate::Set { from: g("from", d.from as f64)? as usize, upto: g("upto", d.upto as f64)? as usize, lo: g("lo", d.lo)?, hi: g("hi", d.hi)?, draws: g("draws", d.draws as f64)? as usize, ..d };
            if s.from < 7 || s.upto.min(700) <= s.from + 100 || s.draws < 100 { return Err("check: from 7 ms or more, upto 100 ms above from, draws 100 or more".into()); }
            let rows = filed()?;
            let mut files: Vec<&str> = rows.iter().map(|r| r.0.as_str()).collect();
            files.sort_unstable(); files.dedup();
            let mut v: Vec<Option<gate::Look>> = vec![None; rows.len()];
            for f in files {
                let i: Vec<usize> = (0..rows.len()).filter(|&i| rows[i].0 == f).collect();
                let (b, e) = s.around();
                let want: Vec<(f64, f64)> = i.iter().map(|&i| { let t = &rows[i].2; if t.len() < 3 { (0.0, 0.0) } else { (t[0] - b, t[t.len() - 1] + e) } }).collect();
                let (fs, x) = stretches(f, &want).map_err(|e| format!("{f}: {e}"))?;
                let l: Vec<_> = i.par_iter().zip(&x).map(|(&i, x)| gate::look(x, fs, &rows[i].2, &s, 1_000_003 * (i as u64 + 1))).collect();
                for (i, l) in i.into_iter().zip(l) { v[i] = l; }
            }
            let (w, k) = gate::words(&v);
            writeln!(out, "# id word p delay_ms strength_db limit_db click_db. undecided = no echo found, which is not \"no echo\". An echo alone gives neither depth nor distance")?;
            for ((_, id, _), (w, l)) in rows.iter().zip(w.iter().zip(&v)) { match l { Some(l) => writeln!(out, "{id} {} {:.5} {:.0} {:.1} {:.1} {:.1}", w.text(), l.p, l.delay, l.over, l.limit, l.click)?, None => writeln!(out, "{id} {} - - - - -", w.text())? } }
            let n = |q: gate::Word| w.iter().filter(|&&v| v == q).count();
            writeln!(out, "# calls {}: echo {}, tail {}, next-click {}, undecided {}, not-in-sound {}, too-short {}", w.len(), n(gate::Word::Echo), n(gate::Word::Tail), n(gate::Word::NextClick), n(gate::Word::Undecided), n(gate::Word::NotInSound), n(gate::Word::TooShort))?;
            writeln!(out, "# control: {} looks 4 s away, {} of them under .01, {:.1}% (at most 2%, 50 looks or more): {}", k.controls, k.under, 100.0 * k.share, if k.pass { "passed" } else { "FAILED, no verdict for this collection. Do not use single calls of it" })?;
        }
        Some("call") if a.len() > 1 => {
            let o = options(&a[2..])?;
            known(&o, &["from", "upto", "lo", "hi", "draws", "shift", "curve", "steady"])?;
            let g = |k: &str, d: f64| -> Res<f64> { o.get(k).map(|v| v.parse::<f64>().map_err(|_| format!("bad {k}: {v}").into())).unwrap_or(Ok(d)) };
            let (from, upto, lo, hi, draws, shift) = (g("from", 16.0)? as usize, g("upto", 1200.0)? as usize, g("lo", 2000.0)?, g("hi", 20000.0)?, g("draws", 1000.0)? as usize, g("shift", 0.0)?);
            if from < 7 || upto <= from + 100 || draws < 100 { return Err("call: from 7 ms or more, upto 100 ms above from, draws 100 or more".into()); }
            let steady = o.contains_key("steady");
            let (fs, x) = read(&a[1])?;
            let end = x.len() as f64 / fs;
            let rows: Vec<(String, Vec<f64>)> = std::io::stdin().lock().lines().filter_map(|l| { let l = l.ok()?; let mut w = l.split_whitespace(); let i = w.next()?.to_string(); Some((i, w.filter_map(|v| v.parse().ok()).collect::<Vec<f64>>())) }).collect();
            let r: Vec<String> = rows.par_iter().enumerate().map(|(n, (id, t))| {
                if t.len() < 3 { return format!("{id} - - - - -"); }
                let q: Vec<f64> = t.iter().map(|v| v + shift).collect();
                let (s, e) = ((q[0] - 3.0).max(0.0), (q[q.len() - 1] + upto as f64 / 1e3 + 3.0).min(end));
                if q[0] < 0.05 || q[q.len() - 1] + from as f64 / 1e3 + 0.1 > end { return format!("{id} - - - - -"); }
                let i = (s * fs) as usize;
                let v = call::envelope(&x[i..(e * fs) as usize], fs, lo, hi);
                let s = i as f64 / fs;
                let z = call::echo(&v, &q.iter().map(|t| t - s).collect::<Vec<_>>(), from, upto, draws, 1_000_003 * (n as u64 + 1), steady);
                let mut o2 = format!("{id} {:.5} {:.0} {:.1} {:.1} {:.1}", z.p, z.delay, z.over, z.limit, z.click);
                if o.contains_key("curve") { o2 += &format!(" {from}"); for c in call::strength(&v, &q.iter().map(|t| t - s).collect::<Vec<_>>(), from, upto, steady) { o2 += &format!(" {c:.1}"); } }
                o2
            }).collect();
            for l in r { writeln!(out, "{l}")?; }
        }
        Some("follow") => {
            let o = options(&a[1..])?;
            known(&o, &["rate", "gap", "draws"])?;
            let g = |k: &str, d: f64| -> Res<f64> { o.get(k).map(|v| v.parse::<f64>().map_err(|_| format!("bad {k}: {v}").into())).unwrap_or(Ok(d)) };
            let (rate, gap, draws) = (g("rate", 3.4)?, g("gap", 60.0)?, g("draws", 500.0)? as usize);
            let mut v: Vec<(f64, String, f64, usize, Vec<f32>)> = vec![];
            for l in std::io::stdin().lock().lines() {
                let l = l?;
                let w: Vec<&str> = l.split_whitespace().collect();
                if w.len() < 21 || w[2] == "-" { continue; }
                v.push((w[0].parse()?, w[1].into(), w[5].parse()?, w[7].parse()?, w[8..].iter().map(|x| x.parse()).collect::<Result<_, _>>()?));
            }
            v.sort_by(|a, b| a.0.total_cmp(&b.0));
            writeln!(out, "# t id delay_ms share_of_limit p. A delay that grows means going down OR coming nearer; only fast changes (.3 ms/s or more) mostly show depth")?;
            let mut s = 0;
            while s < v.len() {
                let mut e = s + 1;
                while e < v.len() && v[e].0 - v[e - 1].0 <= gap && v[e].4.len() == v[s].4.len() { e += 1; }
                if e - s > 1 {
                    let q: Vec<(f64, Vec<f32>)> = v[s..e].iter().map(|x| (x.0, x.4.clone())).collect();
                    let (p, d) = call::follow(&q, &v[s..e].iter().map(|x| x.2).collect::<Vec<_>>(), rate, draws, 77 + s as u64);
                    writeln!(out, "# group {} calls p {p:.4}", e - s)?;
                    for (x, d) in v[s..e].iter().zip(&d) { writeln!(out, "{} {} {} {:.2} {p:.4}", x.0, x.1, d.0 + x.3, d.1)?; }
                }
                s = e;
            }
        }
        Some("model") if a.len() > 4 => {
            let e = model::echoes(num(1, 0.0), num(2, 0.0), num(3, 0.0), num(4, 10.0), num(5, 1490.0));
            writeln!(out, "surface {:.1} ms, seabed {:.2} ms, seabed then surface {:.1} ms", e.surface * 1e3, e.seabed * 1e3, e.seabed_surface * 1e3)?;
        }
        _ => writeln!(out, "{HELP}")?,
    }
    Ok(())
}
