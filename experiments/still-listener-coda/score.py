"""Score the frozen still-listener coda plan. Depth is read only after the plan commit."""
import csv
import hashlib
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import s06

RETAG_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DATES = {
    "16-04-2014": "2014-04-16",
    "24-04-2014": "2014-04-24",
    "29-04-2014": "2014-04-29",
    "02-03-2015": "2015-03-02",
    "02-מרץ-2015": "2015-03-02",
    "19-03-2015": "2015-03-19",
    "19-מרץ-2015": "2015-03-19",
    "26-מרץ-2015": "2015-03-26",
    "31-03-2015": "2015-03-31",
    "31-מרץ-2015": "2015-03-31",
    "01-04-2015": "2015-04-01",
    "07-04-2015": "2015-04-07",
    "10-04-2015": "2015-04-10",
    "12-04-2016": "2016-04-12",
    "24-04-2016": "2016-04-24",
    "12-05-2016": "2016-05-12",
    "12-מאי-2016": "2016-05-12",
    "13-05-2016": "2016-05-13",
}
FILES = {
    "sw061b": "sw15_061bprh10.mat",
    "sw078a": "sw15_078aprh10.mat",
    "sw078b": "sw15_078bprh10.mat",
    "sw078c": "sw15_078cprh10.mat",
    "sw085a": "sw15_085aprh10.mat",
    "sw090a": "sw15_090aprh10.mat",
    "sw090b": "sw15_090bprh10.mat",
    "sw091a": "sw15_091aprh10.mat",
    "sw091b": "sw15_091bprh10.mat",
    "sw097a": "sw15_097aprh10.mat",
    "sw100a": "sw15_100aprh10.mat",
    "sw100b": "sw15_100bprh10.mat",
    "sw103a": "sw16_103aprh10.mat",
    "sw106a": "sw14_106aprh10.mat",
    "sw106b": "sw14_106bprh10.mat",
    "sw114a": "sw14_114aprh10.mat",
    "sw114b": "sw14_114bprh10.mat",
    "sw115b": "sw16_115bprh10.mat",
    "sw119a": "sw14_119aprh10.mat",
    "sw119b": "sw14_119bprh10.mat",
    "sw133a": "sw16_133aprh10.mat",
    "sw134a": "sw16_134aprh13.mat",
}
PINS = {
    "sw15_061bprh10.mat": "3d3e087e4a81676b1d643f9f92687da0fd6879458521642f6cadafb7111f8861",
    "sw15_078aprh10.mat": "d5ddb1935a153bfd8e9d95d2ba59e22f3a9465989e3c7f15a3b68f5ace7a011c",
    "sw15_078bprh10.mat": "d72d1eebd2433a8ec2594ce3c06d864895f837611302fbe4b8da32d82c13d2ef",
    "sw15_078cprh10.mat": "88f7fb43f9a8c70a68f669f66cdd297755e5afd86631bfeb2da7005da54e9704",
    "sw15_085aprh10.mat": "4eb203ba4c8e54d6a8531677f4bcaae9f7388c2899bfa65f1e012993b87491bc",
    "sw15_090aprh10.mat": "3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371",
    "sw15_090bprh10.mat": "277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8",
    "sw15_091aprh10.mat": "f8a49612a76605918ee1876c7d5b16911c81ad5a3e2c3ced080f019aa879d82e",
    "sw15_091bprh10.mat": "b7baa5cc481c90b2492d3cb0ade81c56fd33735ef0a8d885e965e5388c059853",
    "sw15_097aprh10.mat": "10bc24d323132cfc7db2fbde61b60b9dd98e6ec460ed84d7e96b86cac378aac5",
    "sw15_100aprh10.mat": "7e86b54c24c9d9d19a9d8ab12951967abaf66274f92c1cb2a211cdc46cc46792",
    "sw15_100bprh10.mat": "4d379bf111dc7341e2115b9fc4dc101b877f0358a546630e89f8c696a008467b",
    "sw16_103aprh10.mat": "5a6a8e10032a2e332dacbd10a29df5ffca0023308f6287500fb1381a1717171d",
    "sw14_106aprh10.mat": "22565bea4ff573ea949fd30f37bd0ce32a242f5a995c503c2feaa39929d7460c",
    "sw14_106bprh10.mat": "88b6b45e4ea385677e16b4f85fd9c6f33e454b238437f91028de92d14ac9d8ae",
    "sw14_114aprh10.mat": "f01720a148eed19fbffafa9a29f5d683de84a584b377b4bb96771f73d7bb6d51",
    "sw14_114bprh10.mat": "f0a42b091984a804904e307dec6a76041d9007ec9c511731f23d9bd554a1fee6",
    "sw16_115bprh10.mat": "e15234d27247d4f55229e7116210c88b654761db105df60cff16fb31ef0fe274",
    "sw14_119aprh10.mat": "1b7cfcc18195c63bcd6e800f76269859ed84606be88e7f3a7a2a66c3b5648f48",
    "sw14_119bprh10.mat": "782295a97a144402a26f8b107704b21247c3b68ade1e96912a7e33f5c5942c4e",
    "sw16_133aprh10.mat": "06f68cfe256c7cb2e5f8cc4cab128b8bb4d399bf58aebb8ddd2094a639066261",
    "sw16_134aprh13.mat": "c325460e2ad22bbdc32c7c736cf769d5f2fdedbf7959d04efdc71ea652349ed6",
}


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def depth_at(p, fs, t):
    i = int(np.floor(t * fs))
    if i < 0 or i >= len(p):
        return None
    return float(p[i])


def window_depths(p, fs, a, b):
    vals = []
    t = int(np.ceil(a - 1e-12))
    last = int(np.floor(b + 1e-12))
    while t <= last:
        if t + 1e-12 >= a and t - 1e-12 <= b:
            d = depth_at(p, fs, float(t))
            if d is None or not np.isfinite(d):
                return None
            vals.append(d)
        t += 1
    return vals


def still(vals):
    return vals is not None and max(vals) - min(vals) <= 2.0


def in_band(vals):
    return vals is not None and all(10.0 <= d <= 400.0 for d in vals)


def load_tag(folder, tag):
    name = FILES[tag]
    path = Path(folder) / "S06" / name
    if sha256(path) != PINS[name]:
        raise SystemExit("checksum " + name)
    m = s06.loadmat(path)
    p = np.asarray(m["p"], float).ravel()
    fs = float(np.asarray(m["fs"]).ravel()[0])
    end = float(s06.END.get(s06.tag_of(path), len(p) / fs))
    return p, fs, end


def parse_rows(path):
    if sha256(path) != RETAG_SHA:
        raise SystemExit("checksum retag")
    rows = []
    with open(path, newline="") as f:
        for r in csv.DictReader(f):
            if r["Tag"] == "sw133b" or r["Tag"] not in FILES:
                continue
            if r["Date"] not in DATES:
                raise SystemExit("date " + r["Date"])
            try:
                start = float(r["TsTo"])
                dur = float(r["Duration"])
                n = int(float(r["nClicks"]))
            except (TypeError, ValueError):
                continue
            rows.append(
                dict(
                    tag=r["Tag"],
                    date=DATES[r["Date"]],
                    start=start,
                    end=start + dur,
                    n=n,
                    focal=r["Focal"],
                )
            )
    return rows


def nearby(codas, t0):
    for c in codas:
        if t0 - 30 < c["end"] < t0:
            return True
        if t0 < c["start"] <= t0 + 30:
            return True
    return False


def eligible_still(p, fs, end, t0):
    if t0 - 30 < 0 or t0 + 30 > end:
        return "uncovered"
    before = window_depths(p, fs, t0 - 30, t0)
    after = window_depths(p, fs, t0, t0 + 30)
    if before is None or after is None:
        return "uncovered"
    d0 = depth_at(p, fs, t0)
    if d0 is None or not (10.0 <= d0 <= 400.0):
        return "band"
    if not in_band(before) or not in_band(after):
        return "band"
    if not still(before):
        return "moved"
    return None


def change(p, fs, t0):
    return depth_at(p, fs, t0 + 30) - depth_at(p, fs, t0)


def matches(p, fs, end, t0, cue_times, coda_ends):
    d0 = depth_at(p, fs, t0)
    found = []
    u = 30
    last = int(np.floor(end - 30))
    while u <= last:
        if all(abs(u - t) >= 60 for t in cue_times) and all(abs(u - e) >= 60 for e in coda_ends):
            why = eligible_still(p, fs, end, u)
            du = depth_at(p, fs, u)
            if why is None and du is not None and abs(du - d0) <= 20:
                found.append((abs(du - d0), u, change(p, fs, u)))
        u += 10
    found.sort()
    return found[:8]


def score_shift(p, fs, end, t0, cue_times, coda_ends, codas):
    shifted = t0 + 120
    if nearby_shift(codas, shifted):
        return None
    if eligible_still(p, fs, end, shifted) is not None:
        return None
    m = matches(p, fs, end, shifted, cue_times, coda_ends)
    if not m:
        return None
    return change(p, fs, shifted) - float(np.mean([x[2] for x in m]))


def nearby_shift(codas, t0):
    return nearby(codas, t0)


def main():
    folder = Path(sys.argv[1] if len(sys.argv) > 1 else "/tmp/w2h-data")
    retag = folder / "S19A" / "retag.csv"
    if not retag.exists():
        retag = folder / "S19A" / "dswp-2014-2016-retagged-maor-2025.csv"
    rows = parse_rows(retag)
    by_tag = defaultdict(list)
    for r in rows:
        by_tag[r["tag"]].append(r)

    abstain = defaultdict(int)
    cases = []
    shifts = []
    focal0 = 0
    separated = 0

    for tag in sorted(by_tag):
        p, fs, end = load_tag(folder, tag)
        codas = sorted(by_tag[tag], key=lambda c: (c["start"], c["end"]))
        coda_ends = [c["end"] for c in codas]
        raw = [c for c in codas if c["focal"] in ("0", "0.0") and c["n"] >= 3]
        focal0 += len(raw)
        kept = []
        last = -1e9
        for c in raw:
            t0 = c["end"]
            if tag == "sw106a" and t0 > 30625:
                abstain["tag_off"] += 1
                continue
            if nearby(codas, t0):
                abstain["nearby_coda"] += 1
                continue
            if t0 - last < 60:
                abstain["spacing"] += 1
                continue
            kept.append(c)
            last = t0
        separated += len(kept)
        cue_times = [c["end"] for c in kept]
        date = kept[0]["date"] if kept else (codas[0]["date"] if codas else "")
        for c in kept:
            t0 = c["end"]
            why = eligible_still(p, fs, end, t0)
            if why:
                abstain[why] += 1
                continue
            m = matches(p, fs, end, t0, cue_times, coda_ends)
            if not m:
                abstain["no_match"] += 1
                continue
            cue_change = change(p, fs, t0)
            match_change = float(np.mean([x[2] for x in m]))
            cases.append(
                dict(
                    tag=tag,
                    date=c["date"],
                    t0=t0,
                    depth=depth_at(p, fs, t0),
                    cue_change=cue_change,
                    match_change=match_change,
                    excess=cue_change - match_change,
                    n_match=len(m),
                )
            )
            sh = score_shift(p, fs, end, t0, cue_times, coda_ends, codas)
            if sh is not None:
                shifts.append(dict(tag=tag, date=c["date"], excess=sh))

    out = Path(__file__).resolve().parent
    with open(out / "cases.csv", "w", newline="") as f:
        w = csv.DictWriter(
            f,
            fieldnames=["tag", "date", "t0", "depth", "cue_change", "match_change", "excess", "n_match"],
        )
        w.writeheader()
        for row in cases:
            w.writerow(row)

    tag_means = defaultdict(list)
    for row in cases:
        tag_means[(row["date"], row["tag"])].append(row["excess"])
    date_tags = defaultdict(list)
    for (date, tag), vals in tag_means.items():
        date_tags[date].append(float(np.mean(vals)))
    date_means = {d: float(np.mean(v)) for d, v in date_tags.items()}
    dates = sorted(date_means)
    primary = float(np.mean([date_means[d] for d in dates])) if dates else float("nan")

    rng = np.random.default_rng(0)
    boots = []
    if dates:
        arr = np.array([date_means[d] for d in dates])
        for _ in range(4000):
            draw = rng.choice(arr, size=len(arr), replace=True)
            boots.append(float(np.mean(draw)))
        lo, hi = np.percentile(boots, [2.5, 97.5])
    else:
        lo = hi = float("nan")

    n = len(cases)
    nd = len(dates)
    if n < 20 or nd < 4:
        verdict = "inconclusive"
    elif primary >= 2.0 and lo > 0:
        verdict = "supported"
    elif primary <= 0:
        verdict = "failed"
    else:
        verdict = "inconclusive"

    busiest = max(dates, key=lambda d: sum(1 for c in cases if c["date"] == d)) if dates else ""
    without = [date_means[d] for d in dates if d != busiest]
    without_mean = float(np.mean(without)) if without else float("nan")

    shift_tag = defaultdict(list)
    for row in shifts:
        shift_tag[(row["date"], row["tag"])].append(row["excess"])
    shift_dates = defaultdict(list)
    for (date, tag), vals in shift_tag.items():
        shift_dates[date].append(float(np.mean(vals)))
    shift_mean = (
        float(np.mean([float(np.mean(v)) for v in shift_dates.values()])) if shift_dates else float("nan")
    )

    lines = [
        f"focal0_eligible_clicks {focal0}",
        f"separated_cues {separated}",
        f"scored_cues {n}",
        f"scored_dates {nd}",
        f"primary {primary:.6f}",
        f"interval {lo:.6f} {hi:.6f}",
        f"without_busiest {busiest} {without_mean:.6f}",
        f"shift_cues {len(shifts)}",
        f"shift_mean {shift_mean:.6f}",
        f"VERDICT {verdict}",
        "abstain " + " ".join(f"{k}={abstain[k]}" for k in sorted(abstain)),
        "dates " + " ".join(f"{d}:{sum(1 for c in cases if c['date']==d)}:{date_means[d]:.6f}" for d in dates),
    ]
    text = "\n".join(lines) + "\n"
    (out / "output.txt").write_text(text)
    print(text, end="")


if __name__ == "__main__":
    main()
