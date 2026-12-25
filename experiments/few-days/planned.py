"""T-2775: the planned rows of the discoveries that rest on a redrawn band, with the usual and the fairer band.
    python3 HERE/planned.py WORK[,WORK2...] > planned.csv      from the root of the audited checkout, after audit.py run
Every rule of a plan is listed that takes such a band and that a program printed here, passed or failed."""
import csv, glob, json, os, re, subprocess, sys
N = r"[-+x]?\d*\.?\d+%?"
BAND = re.compile(rf"({N})(?: squared error less)?(?: whales)?\s+(?:95% )?[\[(](?:95% )?({N})(?:,| to) ({N})[\])]")
UNIT = re.compile(r"(\d+) (station-days|encounters|weeks|days|tags)")
UP, DOWN = ("above 0", lambda lo, hi: lo > 0), ("below 0", lambda lo, hi: hi < 0)
def under(x, name): return name, lambda lo, hi: hi < x
def inside(a, b, name): return name, lambda lo, hi: a <= lo and hi <= b
D = "discoveries/"
# page, rule, program, its arguments, the line, which time that line comes, what the rule asks, what the page says
ROWS = [
 ("shared-course", "1. shared velocity", "adeon/heading_tables.py", "replay", "  all pairs ", 0, UP, "held"),
 ("shared-course", "1. whales on opposite sides, mean product", "adeon/heading_tables.py", "replay", "  product, opposite sides", 0, DOWN, "held"),
 ("shared-course", "2. forecast, as planned, looks a few seconds ahead", "adeon/heading_tables.py", "replay", "  neighbours  ", 0, UP, "taken back"),
 ("shared-course", "2. forecast, nothing from the future", "adeon/heading_tables.py", "replay", "  neighbours, gain", 0, UP, "not confirmed"),
 ("shared-course", "3. still there at 0 to 1.5 h", "adeon/heading_tables.py", "replay", "  0-1.5 h apart", 0, UP, "held"),
 ("shared-course-hatteras", "first test at other sites, 2018-2019", "adeon/far_first.py", "far-first-test", "  score +0.0", 0, UP, "not confirmed"),
 ("shared-course-hatteras", "second test at other sites, 2017-2018", "adeon/far_first.py", "far-first-test", "  score +0.5", 0, UP, "held"),
 ("shared-depth", "1. depth in the same minute", "adeon/vertical_tables.py", "replay", "  all pairs ", 0, UP, "held"),
 ("shared-depth", "1. the same, range removed", "adeon/vertical_tables.py", "replay", "  range removed", 0, UP, "held"),
 ("shared-depth", "3b. neighbours' depth and the next two minutes, nothing from the future", "adeon/vertical_tables.py", "replay", "  neighbours' depth", 0, UP, "held"),
 ("shared-depth-elsewhere", "two whales of one recording, less strangers at the place", "depth-elsewhere/elsewhere.py", "score elsewhere.csv", "less strangers", 0, UP, "held"),
 ("group-keeps-course", "A. neighbours given the older course", "adeon/season_tables.py", "replay", "  given the older course", 0, UP, "held"),
 ("group-keeps-course", "B. neighbours' depth given the older depth", "adeon/season_tables.py", "replay", "  given the older depth", 0, UP, "not confirmed"),
 ("group-keeps-course", "C. shared velocity", "adeon/season_tables.py", "replay", "  common velocity", 0, UP, "held"),
 ("group-keeps-course", "C. shared depth", "adeon/season_tables.py", "replay", "  depth, same minute", 0, UP, "held"),
 ("group-keeps-course", "C. neighbours given the own movement", "adeon/season_tables.py", "replay", "  given own movement", 0, UP, "held"),
 ("shared-pace", "1. likeness at Blake Escarpment, the main test", "adeon/pace.py", "pace-test-ble", "  whales that hunt at the same time", 0, UP, "not confirmed"),
 ("shared-pace", "2. likeness at other sites", "adeon/pace.py", "pace-test-other", "  whales that hunt at the same time", 0, UP, "held"),
 ("shared-pace", "3. forecast against the season, test 1", "adeon/pace.py", "pace-test-ble", "  forecast, neighbours against", 0, UP, "not confirmed"),
 ("shared-pace", "3. forecast beyond the own pace, test 1", "adeon/pace.py", "pace-test-ble", "  forecast, neighbours beyond", 0, UP, "not confirmed"),
 ("shared-pace", "third test, other recorders", "adeon/pace.py", "pace-test-third", "  whales that hunt at the same time", 0, UP, "held"),
 ("shared-pace", "length 1. whales of one company are of similar length", "adeon/length.py", "length-test", "  length  ", 0, UP, "not confirmed"),
 ("shared-pace", "length 2. longer whales click more slowly", "adeon/length.py", "length-test", "  the click interval grows", 0, UP, "not confirmed"),
 ("shared-pace", "length 3. pace with length taken out", "adeon/length.py", "length-test", "  pace, length taken out", 0, UP, "held"),
 ("shared-pace-north", "2023, 1. course", "aeon/aeon.py", "score tracks.csv.gz", "  1. shared course", 0, UP, "not confirmed"),
 ("shared-pace-north", "2023, 2. pace", "aeon/aeon.py", "score tracks.csv.gz", "  2. shared pace", 0, UP, "held"),
 ("shared-pace-north", "2023, 3. neighbours tell the pace ahead", "aeon/aeon.py", "score tracks.csv.gz", "  3. ", 0, UP, "not confirmed"),
 ("shared-pace-north", "2022, near minus far side", "aeon/sides.py", "score sides-pace", "  1. near minus far", 0, UP, "not confirmed"),
 ("shared-pace-north", "2022, pace on one side", "aeon/sides.py", "score sides-pace", "  2. near", 0, UP, "held"),
 ("shared-pace-north", "2024-2025, near minus far side", "aeon/sides.py", "score last-pace", "  1. near minus far", 0, UP, "not confirmed"),
 ("shared-pace-north", "2024-2025, pace on one side", "aeon/sides.py", "score last-pace", "  2. near", 0, UP, "held"),
 ("shared-pace-north", "inside the Gulf of Maine, 1. pace", "aeon/inner.py", "inner-tracks", "  2. shared pace", 0, UP, "not confirmed"),
 ("shared-pace-north", "inside the Gulf of Maine, 2. course", "aeon/inner.py", "inner-tracks", "  1. shared course", 0, UP, "held"),
 ("pacific-pace", "1. whales heard together", "pacific-pace/score.py", "held-out.csv", "  whales heard together", 0, UP, "held"),
 ("pacific-pace", "2. neighbours beyond length", "pacific-pace/score.py", "held-out.csv", "    neighbours beyond length", 0, UP, "held"),
 ("pacific-pace", "3. longer whales click more slowly", "pacific-pace/score.py", "held-out.csv", "    length alone", 0, UP, "held"),
 ("pace-of-the-hour", "A. heard at once", "gulf-pace/more.py", "score", "A  two whales at once", 0, UP, "held"),
 ("pace-of-the-hour", "A. the same without the heaviest day", "gulf-pace/more.py", "score", "   without the heaviest day", 0, UP, "held"),
 ("pace-of-the-hour", "B. changes within five minutes are not taken up", "gulf-pace/more.py", "score", "B  changes of five minutes", 0, under(.15, "below .15"), "not confirmed"),
 ("pace-of-the-hour", "C. the others, 15 minutes ahead", "gulf-pace/more.py", "score", "C  the others beside", 0, UP, "held"),
 ("pace-of-the-hour", "sound 1. what goes of A with the sound taken out", "gulf-pace/sound.py", "score", "TEST  how much goes", 0, under(.52 / 2, "below half of .52"), "held"),
 ("shared-hour", "going down or up in the same three minutes", "moves-together/replay.py", "", "vertical  within 3 min", 0, UP, "held"),
 ("shared-hour", "1. deeper whales click faster", "moves-together/cause.py", "test-whales", "  a whale's pace and its own depth", 0, DOWN, "held"),
 ("shared-hour", "2. pace at 0.2 to 1.5 h, depth taken out", "moves-together/cause.py", "test-whales", "  0.2 to 1.5 hours: pace, own depth", 0, UP, "held"),
 ("shared-hour", "3. not the clock, depth", "moves-together/cause.py", "test-whales", "  three days or more, same time of day: depth", 0, under(.12, "below .12"), "held"),
 ("shared-hour", "3. not the clock, pace", "moves-together/cause.py", "test-whales", "  three days or more, same time of day: pace", 0, under(.12, "below .12"), "not confirmed"),
 ("slow-click-listeners", "1. listeners go on hunting", "slow-listeners/slow.py", "score 2022 2024", "  1. listeners", 0, inside(-.04, .04, "within .04 of 0"), "held"),
 ("slow-click-listeners", "2. not answered, another slow clicker less the next recording", "slow-listeners/slow.py", "score 2022 2024", "  2. another slow clicker", 0, under(.143 / 2, "below half of .143"), "held"),
 ("slow-click-listeners", "no strong steering", "slow-listeners/steer.py", "score 2022 2024", "  same recording as the slow clicks", 0, inside(-.25, .25, "within .25 of 0"), "held"),
 ("slow-click-audience", "odds of slow clicks for each other whale", "slow-audience/audience.py", "score 2023 2024", "  decides", 0, inside(1 / 1.25, 1.25, "between /1.25 and x1.25"), "held"),
 ("slow-click-audience", "other whales 1 to 3 h after less before, share", "slow-audience/hours.py", "score 2023 2024", "  1 to 3 hours, after less before", 1, inside(-25, 25, "within 25% of 0"), "held"),
 ("drifting-posture", "the tag itself moves, nose to the side", "nose-axis/slide.py", "$D/S06", "  nose, to the side", 0, under(.34, "below .34"), "held"),
 ("crowd-pace", "Gulf of Mexico, interval for each doubling", "crowd-pace/crowd.py", "score", "MAIN", 0, DOWN, "held"),
 ("crowd-pace", "Northeast Channel", "crowd-pace/crowd.py", "score", "Northeast Channel", 0, DOWN, "not confirmed"),
 ("crowd-pace", "inside the Gulf of Maine", "crowd-pace/crowd.py", "score", "Inside the Gulf of Maine", 0, DOWN, "not confirmed"),
 ("crowd-pace", "off Virginia to Florida", "crowd-pace/crowd.py", "score", "Off Virginia to Florida", 0, DOWN, "held"),
 ("whales-or-instruments", "course, 1. earlier whales beyond the instruments", "instruments/forecast.py", "hours-other", "   earlier whales beyond all", 1, DOWN, "held"),
 ("whales-or-instruments", "course, 2. all instruments", "instruments/forecast.py", "hours-other", "   all instruments  ", 1, ("end above -15%", lambda lo, hi: hi > -15), "held"),
 ("whales-or-instruments", "pace, 1. earlier whales beyond the instruments", "instruments/forecast.py", "hours-other", "   earlier whales beyond all", 0, DOWN, "not confirmed"),
 ("whales-or-instruments", "pace, 2. all instruments", "instruments/forecast.py", "hours-other", "   all instruments  ", 0, ("end above -15%", lambda lo, hi: hi > -15), "held"),
]

def runs(works):
    """program and arguments -> output as published and output with the fairer band, the latest folder that has both"""
    out = {}
    for w in works:
        for f in sorted(glob.glob(os.path.join(w, "runs", "*.json"))):
            b = json.load(open(f))
            two = b["passes"].get("1", [])
            for n, s in enumerate(b["steps"]):
                a = b["passes"]["0"][n]
                if a["code"] != 0: continue
                c = two[n]["out"] if n < len(two) and two[n]["code"] == 0 else None
                k = s["program"].removeprefix("experiments/"), a["args"]
                if c is not None or k not in out: out[k] = a["out"], c
    return out

def again(program, args):
    """programs whose bands all come from more than 40 units have one output, so the fairer one is made here"""
    here = os.path.dirname(os.path.abspath(__file__)); folder, name = os.path.split(os.path.join("experiments", program))
    env = dict(os.environ, MENDED_LOG=os.devnull)
    return subprocess.run([sys.executable, "-B", os.path.join(here, "wider.py"), "1", name, *args.split()], cwd=folder, env=env, capture_output=True, text=True).stdout

def read(text, start, nth, which):
    whole = text.split("\n")
    lines = [l for l in whole if l.lstrip().startswith(start.strip()) and BAND.search(l)]
    if "forecast.py" in which or not nth: l = lines[nth if "forecast.py" in which else 0]; m = BAND.findall(l)[0]
    else: l = lines[0]; m = BAND.findall(l)[nth]
    u = UNIT.findall(l) or next(u for u in map(UNIT.findall, reversed(whole[:whole.index(l)])) if u)      # else the heading above it
    return l, [float(x.strip("x%")) for x in m], u, "%" in m[0]

def main():
    seen, made = runs(sys.argv[1].split(",")), {}
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow("discovery,rule,program,arguments,units,value,low,high,fairer_low,fairer_high,unit,rule_asks,page_says,meets_as_published,meets_with_fairer_band".split(","))
    for page, rule, program, part, start, nth, (asks, ok), says in ROWS:
        k = [k for k in seen if k[0] == program and (part in k[1] if program != "nose-axis/slide.py" else k[1].endswith("S06"))]
        if not k: print("no run of", program, part, file=sys.stderr); continue
        a, c = seen[k[0]]
        if c is None: c = made.setdefault(k[0], again(*k[0]))
        l, (v, lo, hi), u, per = read(a, start, nth, program)
        _, (v2, lo2, hi2), _, _ = read(c, start, nth, program)
        assert v == v2, (l, v2)
        units = " ".join(min(u, key=lambda x: int(x[0]))) if u else ""
        w.writerow([page, rule, "experiments/" + program, k[0][1], units, v, lo, hi, lo2, hi2, "%" if per else "", asks, says, *("yes" if ok(*e) else "no" for e in ((lo, hi), (lo2, hi2)))])

if __name__ == "__main__":
    main()
