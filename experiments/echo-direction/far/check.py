"""Recounts the far-microphone scores of T-2800 from the tables beside this file. Standard library only.
python3 -I experiments/echo-direction/far/check.py"""
import csv, re
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
read = lambda p: list(csv.DictReader(open(p, newline="")))
num = lambda s: float(s) if s else None

# 1. Bahamas, 30 March 2002, one whale: does the echo's drift have the sign of the change of depth?
rows = [(r["microphone"], float(r["start_s"]), float(r["depth_rate_m_s"]), float(r["delay_drift_ms_s"])) for r in read(HERE/"bahamas-direction.csv")]
moving = [r for r in rows if abs(r[2]) >= .2]
right = lambda R: f"{sum(r[2]*r[3] > 0 for r in R)} of {len(R)}"
print(f"Bahamas direction, {len(rows)} pieces of 2 min, .2 m/s or more: {right(moving)}")
print("  diving", right([r for r in moving if r[2] > 0]), "| rising", right([r for r in moving if r[2] < 0]))
print("  by microphone", {k: right([r for r in moving if r[0] == k]) for k in "GHIJ"})
print("  pieces that do not overlap", right([r for r in moving if (r[1]-10)//60 % 2 == 0]))

# 2. Atlantic landers: only files and recorder days that T-1545 does not hold
held = [r for r in read(HERE.parents[1]/"adeon-coupling-files.csv") if r["split"] == "held"]
key = lambda n: (re.search(r"AMAR\d+", n)[0], re.search(r"20\d{6}", n)[0])
files = {r["path"].split("/")[-1] for r in held}
days = {(re.search(r"AMAR\d+", r["path"])[0], re.search(r"20\d{6}", r["path"].split("/")[-1])[0]) for r in held}
tracks = read(HERE/"landers.csv")
bad = [t for t in tracks if t["file"] in files or key(t["file"]) in days]
print(f"Landers: {len(tracks)} tracks, {len(bad)} on held files or days")
assert not bad

def surface(t):
    s, b = num(t["miss_surface_deg"]), num(t["miss_seabed_deg"])
    return s is not None and s <= 3 and not (b is not None and b < s)

deep = [t for t in tracks if float(t["recorder_depth_m"]) > 700]
shallow = [t for t in tracks if float(t["recorder_depth_m"]) <= 700]
S = [t for t in tracks if surface(t)]
print(f"  echo angle fits the surface route: deep {sum(map(surface, deep))} of {len(deep)}, shallow {sum(map(surface, shallow))} of {len(shallow)}")
long = [t for t in S if float(t["span_s"]) >= 60]
clear = [t for t in long if num(t["depth_slope_m_s"]) is not None and abs(float(t["depth_slope_m_s"])) > 2*float(t["slope_error_m_s"])]
same = sum(float(t["depth_slope_m_s"])*float(t["delay_drift_ms_s"]) > 0 for t in clear)
print(f"  direction, tracks of 60 s or more with a clear slope: {same} of {len(clear)} (of {len(long)} long ones)")

# 3. Can the upside-down check see a real surface echo?
by = {}
for t in S:
    by.setdefault((t["file"].split(".")[0], t["file"].split(".")[1][:8]), []).append(float(t["upside_down_share"]))
print(f"  upside down on {len(S)} tracks that fit the surface, mean over {len(by)} recorder days: {mean(map(mean, by.values())):.2f}")
sign = read(HERE/"bahamas-sign.csv")
for kind in ("echo", "moved", "planted"):
    q = [r for r in sign if r["kind"] == kind]
    print(f"Bahamas sign, {kind}: {len(q)} pieces, {sum(int(r['pairs']) for r in q)} pairs, upside down {mean(int(r['upside_down'])/int(r['pairs']) for r in q):.2f}")
