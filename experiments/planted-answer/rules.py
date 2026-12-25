"""The drawn pages: what each asks, which plant it gets, its command, and its own rule for a yes, read from the printed output in two ways.

strict: the rule of the plan, as far as it can be met on the two planted tables. A demand on other tables (S04, S05) is left out, because
no answer was planted there. loose: only the main comparison of the page, without its extra guards. Both readings: @NikitaZhidkov's agent.
"""
import json
import re

S1, S9, SX = "$D/S01/sperm-whale-dialogues.csv", "$D/S19A/retagged.csv", "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv"
N = r"([-+]?\d*\.?\d+(?:[eE][-+]?\d+)?)"


def num(rx, t, n=0):
    """The numbers in the n-th place where rx is found. {} stands for a number."""
    m = list(re.finditer(rx.replace("{}", N), t))
    if len(m) <= n:
        raise ValueError("not found: " + rx)
    return [float(x) for x in m[n].groups()]


def series(t):
    """The 21 linked tests of T-240 and later."""
    gain, _ = num(r"equal-date gain {}; positive on {}/", t)
    p, q = num(r"shuffled cue: .*? p = {}", t)[0], num(r"rotated within recording and caller: .*? p = {}", t)[0]
    return "verdict: SUPPORT" in t, gain > 0 and max(p, q) <= .05, gain


def turn_speed(t):
    p, flip = num(r"p larger {}", t)[0], num(r"flip p larger {}", t)[0]
    return p <= .025 and flip <= .025, p <= .05, p


def phase_landing(t):
    early = re.findall(r"panels False \S+ (\w+)", t)
    return "pass" in early, "pass" in early or "mixed" in early, early.count("pass")


def w01(t):
    gain = num(r"equal-date gain {}; positive dates", t)[0]
    p = num(r"shuffle p95 {} p {}", t)[1]
    return "verdict: supported" in t, gain > 0 and p <= .05, gain


def overlap_ending(t):
    adv, p = num(r"Matched primary: .*?advantage={}; sign-flip p={}", t)
    return "verdict=candidate" in t, adv > 0 and p < .05, adv


def role_recovery(t):
    def one(k):
        row = rf"(?m)^{k} n yes repeat days \d+ \d+ \d+ (\d+) losses gain wins pooled_gain {{}} {{}} {{}} (\d+) "
        days, _, _, gain, wins = num(row, t)
        tail = num(rf"rotate {k} groups.*?tail {{}}/200", t)[0] / 200
        extra = [num(rf"(?m)^{k}_{x} n yes repeat days \d+ \d+ \d+ \d+ losses gain wins pooled_gain {{}} {{}} {{}}", t)[2] for x in ("one_tag", "clear")]
        return gain >= .002 and wins > days / 2 and tail <= .05 and min(extra) > 0, gain > 0 and tail <= .05, gain
    a, b = one("arrival"), one("advance")
    return a[0] or b[0], a[1] or b[1], a[2]


def order_gap(t):
    both, order = num(r"all13 N, Y and B-O, S-O Brier \[\s*\d+\s+\d+\] \[\s*{}\s+{}\s*\]", t)
    return both >= .003 and order >= .003, both >= .003, both


def coda_813(t):
    early = num(r"main early 1 .*\ngain {}", t)[0]
    late = num(r"main late 1 .*\ngain {}", t)[0]
    return min(early, late) >= .02, early > 0, early


def off_beat(t):
    r = re.search(r"READING: (.*)", t)[1]
    return r.startswith("follows"), r.startswith("follows") or r.startswith("moves"), num(r"gate: .*HR {}", t)[0]


def other_count(t, files):
    m = json.loads(files["other-run/summary.json"])["main"]
    gain = m["equal_date"]["gain"]
    return t.startswith("candidate"), gain > 0 and m["flips"]["fraction"] <= .05, gain


def turn_length(t):
    gain, days = num(r"date-mean saving {}; positive on {}/7", t)
    p, rest = num(r"shuffle control: p = {}", t)[0], num(r"dropped and refit: date-mean {}", t)[0]
    return gain >= .005 and days >= 5 and p < .05 and rest > 0, gain > 0 and p <= .05, gain


def click_clock(t):
    a, b, c = num(r"primary n=.*?repeat/trend/cue={}/{}/{}", t)
    tail = num(r"rotation movable=\d+ tail={}/1000", t)[0] / 1000
    omit = [float(x) for x in re.findall(r"(?m)^omit \S+ .*gain=([-+.\d]+)", t)]
    check = [float(x) for x in re.findall(r"(?m)^(?:no retro|adjacent).*gain=([-+.\d]+)", t)]
    return min(a, b) - c >= 20 and min(omit + check) > 0 and tail <= .05, a - c > 0 and tail <= .05, a - c


def quiet_recruit(t):
    g, p = num(r"Mean gain G = {}", t)[0], num(r"Rotation null: \d+ draws, p = {}", t)[0]
    return "Verdict (development): SUPPORTED" in t, g > 0 and p <= .05, g


def shared_overlap(t):
    v = re.search(r"Verdict: (.*)", t)[1]
    return v == "annotation does not explain", v.startswith("annotation"), num(r"all +first 0.5 s: O/E .*?= {}", t)[0]


def pace_turns(t):
    seen, _, more = num(r"closer pooled-difference {} {} {}", t)
    low, _, a, b = num(r"(?m)^omit {} {} flips {} {}", t)
    days = num(r"(?m)^matched {} ", t)[0]
    n = len(re.findall(r"(?m)^all 1[0-9] ", t))
    return n > 0 and seen > 0 and more > 0 and low > 0 and a / b <= .05, more > 0 and a / b <= .05, more + 0 * days


def relative_role(t):
    full, zero, half = num(r"summary switch \[{}, {}, {}", t)
    return full <= .9 * zero and full < half, full < zero, zero - full


def reply_shortening(t):
    T, p = num(r"primary +T {} .*? p {}", t)
    return p <= .05 and T < 0, p <= .05, T


def reciprocity(t):
    verdicts = t[:t.index("}")]
    tails = [float(x) for x in re.findall(r"'upper': ([\d.e-]+)", t)]
    return "candidate" in verdicts, min(tails) <= .05, min(tails)


def phase_response(t):
    late = num(r"delta_late {}", t)[0]
    return "verdict: candidate" in t, late > 0, late


def type_switch(t):
    row = r"(?m)^\s*{}: n=\d+ date-mean gain {{}} bits; .*?positive {{}}/\d+ dates with >=10; sign-flip p {{}}; without largest date \d+ {{}}"
    gain, days, p, rest = num(row.format("cue"), t)
    future, tail = num(row.format("future"), t)[0], num(r"MH log odds ratio .*rotation tail {}", t)[0]
    return gain >= .005 and days >= 4 and p <= .1 and gain > future and tail <= .05 and rest > 0, gain > 0 and tail <= .05, gain


def voices(t):
    r = re.search(r"READING: (.*)", t)[1]
    return r.startswith("structure beyond") and "fine" in r, r.startswith("structure beyond"), float(r.startswith("structure"))


def gap_repair(t):
    v = num(r"(?m)^all \d+ \d+ {} {} {} {} {}", t)
    part = t[:t.index("all ", t.index("all ") + 4)] if t.count("\nall ") > 1 else t
    omit = [float(x) for x in re.findall(r"(?m)^omit_\S+ \d+ \d+ ([-+.\d]+)", part)]
    return min(v[:2]) > 0 and v[0] > max(v[2:]) and min(omit) > 0, v[0] > 0, v[0]


def uneven_return(t):
    h, r = num(r"(?m)^history {}", t)[0], num(r"(?m)^recent {}", t)[0]
    a, a0 = num(r"gain_history {} omit {}", t)
    b, b0 = num(r"gain_recent {} omit {}", t)
    return a >= .05 * h and b >= .05 * r and min(a0, b0) > 0, a > 0 and b > 0, a / h


def dialect_clock(t):
    saved = [num(r"equal \d+ \d+ \d+ \d+ \[.*?\] {}", t, k)[0] for k in (0, 1)]
    tails = [num(r"Rotations .*? tail {}", t, k)[0] for k in (0, 1)]
    return min(saved) >= 10 and max(tails) <= .05, saved[0] > 0 and tails[0] <= .05, saved[0]


def returning_partner(t):
    f, recent = num(r"gains pp \[{}, {}\]", t)
    omit = [float(x) for x in re.findall(r": ([-\d.]+)", re.search(r"omit one vs F (\{.*?\})", t)[1])]
    a, b = num(r"sign tail {} / {}", t)
    return f >= 5 and recent > 0 and min(omit) > 0, f > 0 and a / b <= .05, f


def rubato(t):
    d, p = num(r"permutation \(tag blocks\) median\(overlap\)-median\(near\) = {} +p={}", t)
    near, far = num(r"(?m)^  overlap .*?median\|A-B\|={}", t)[0], num(r"(?m)^  far .*?median\|A-B\|={}", t)[0]
    return d <= -.01 and p < .01 and near < far, d < 0 and p <= .05, d


def onset_and_form(t):
    a = re.search(r"I2_when,all,past-base,(.*)", t)[1].split(",")
    b = re.search(r"I2_when,all,past-future,(.*)", t)[1].split(",")
    gain, lowest, more = float(a[4]), float(a[6]), float(b[4])
    return lowest > 0 and more > 0, gain > 0, gain


def local_turn(t, files, later):
    row = r"(?m)^mean \d+ \d+ \d+ \d+ {} {} {}"
    gain, more = num(row, t)[2], num(row, later)[2]
    wins = [float(x) for x in re.findall(r"(?m)^(?:\d{3}[a-c]) \d+ \d+ \d+ \d+ \S+ \S+ ([-+.\d]+)", t)]
    tail = num(r"REC, movable, rotation mean, >= observed, tail .* {}", t)[0]
    return gain >= .005 and more >= .005 and sum(w > 0 for w in wins) > len(wins) / 2, gain > 0 and tail <= .05, gain


def coda_1095(t):
    W, P, E, M = num(r"summary main dev conflict \d+ \d+ {} {} {} {}", t)
    n, days = num(r"summary main later conflict {} {} ", t)
    omit = [float(x) for x in re.findall(r"omit main dev conflict \S+ ([-\d.]+)", t)]
    return W <= .95 * min(P, E, M) and min(omit) > 0 and n >= 10 and days >= 3, W < min(P, E, M), min(P, E, M) - W


def interference(t):
    effect, p = num(r"'effect': {}\} {}", t)
    return t.startswith("candidate"), effect > 0 and p <= .05, effect


def bout_exit(t):
    gain, other, low = num(r"minDrop maxDrop \d+ \d+ {} {} {}", t)
    return gain > max(0, other) and low > 0, gain > 0, gain


def alternation(t):
    d = num(r"(?m)^equal date \S+ \S+ {}", t)[0]
    omit = [float(x) for x in re.search(r"omissions \[(.*?)\]", t)[1].split(",")]
    p = num(r"corrected tail \d+ {}", t)[0]
    return d >= .05 and min(omit) > 0 and p <= .05, d > 0 and p <= .05, d


def twin_start(t):
    days, d = num(r"summary main {} {}", t)
    return days >= 3 and d >= .1, d > 0, d


def tempo_news(t):
    v = re.search(r"VERDICT (.*)", t)[1]
    low = num(r"heard {} \[{},", t)[1]
    return v.startswith("FOLLOWING"), low > 0, num(r" D {}", t)[0]


def fourth_cross(t):
    part = t[t.index("mean S19A strong"):t.index("mean S19A disjoint")]
    rest = t[t.index("mean S19A disjoint"):]
    base = num(r"mean S19A strong {}", part)[0]
    gain, low = num(r"base {} \[.*?\] wins \d+ omit {}", part)
    donor, slope = num(r"donor {}", part)[0], num(r"mean S19A strong \S+ \S+ \S+ \S+ {}", part)[0]
    return gain >= .01 * base and min(low, donor, slope) > 0 and num(r"base {}", rest)[0] > 0, gain > 0, gain


# ---- the pages of the second stage

def pace_following(t):
    a, b, c, d = (x == "True" for x in re.search(r"criteria a (\w+) b (\w+) c (\w+) d (\w+)", t).groups())
    return a and b and c and d, a, float(a) + b + c + d


def reverse_pace(t):
    a, b, c, d = (x == "True" for x in re.search(r"Criteria: \(a\) (\w+) +\(b\) (\w+) +\(c\) (\w+) +\(d\) (\w+)", t).groups())
    return a and b and c and d, a, float(a) + b + c + d


def recipient_pace(t):
    own, history, cue, gain, slope = num(r"primary: n=\d+ dates=\d+ MAE repeat/history/cue {}/{}/{} gain={} .*?minSlope={}", t)
    return gain >= 5 and cue < own and slope > 0, gain >= 5, gain


def quarter_step(t):
    gain = num(r"(?m)^primary \d+ \S+ \S+ \S+ \S+ \S+ {}", t)[0]
    omit = [float(x) for x in re.findall(r": ([-\d.]+)", re.search(r"(?m)^primary .*\nomit date (\{.*?\})", t)[1])]
    a, b = num(r"sign tail {} / {}", t)
    return gain >= 2 and min(omit) > 0 and a / b <= .05, gain > 0 and a / b <= .05, gain


def masked(t):
    dev, later = (num(r"(?m)^all \d+ \d+ {}", t, k)[0] for k in (0, 1))
    tail = num(r"plus-one tail \S+ \S+ {}", t)[0]
    return min(dev, later) >= .01 and tail <= .05, dev > 0, dev


def dialogue_history(t):
    def one(k):
        v = num(rf"(?m)^{k} average {{}},{{}},{{}},{{}},{{}},{{}} gain {{}}", t)
        checks = [float(x) for x in re.findall(rf"(?m)^{k} (?:refit|no_echo|margin) \d+ \d+ ([-+.\d]+)", t)]
        return v[6] >= .02 * v[2] and v[4] < min(v[:4] + v[5:6]) and min(checks) > 0, v[6]
    a, b = one("dev"), one("transfer")
    return a[0] and b[0], a[1] > 0, a[1]


def half_second(t):
    own, _, new, gain = num(r"loss own context update, gain {} {} {} {}", t)
    wins = num(r"strict wins {} /999", t)[0]
    return gain >= .01 and new < own and wins >= 950, gain > 0 and wins >= 950, gain


def coda_context(t):
    part = t[t.index("\nSample B\n"):]
    gain, low, _, up, days = num(r"partner added +{} bits +\[{}, {}\] +{}/{}", part)
    more = num(r"partner vs unheard future +{} bits +\[{},", part)[1]
    return gain >= .05 and low > 0 and up >= .7 * days and more > 0, low > 0, gain


def elastic_return(t):
    j = json.loads(t)
    p, (a, b) = j["panels"]["S01"]["total"], j["sign_tail"]
    return j["verdict"] == "CANDIDATE", p["F"] < p["H"] and a / b <= .05, p["H"] - p["F"]


# page: (plant, does the page ask for the planted answer, does the program get two outputs or files, rule, commands)
# this  = the page asks whether another whale's coda changes when, or like what, a whale calls next
# near  = it asks that only of codas of one kind, of one direction or of who comes next
# other = it asks for another answer
PAGES = {
    "failed/turn-speed": ("time", "this", turn_speed, [["turn_speed.py", S1, "--score"]]),
    "failed/phase-landing": ("time", "near", phase_landing, [["phase_landing.py", S9, "$D"]]),
    "failed/interrupted-yields": ("time", "near", series, [["interrupted_yields.py", S1]]),
    "failed/w01-focal-listener": ("time", "near", w01, [["w01_focal_listener.py", S9]]),
    "failed/overlap-ending": ("time", "other", overlap_ending, [["overlap_ending.py", "--dominica", S1]]),
    "current/role-recovery": ("time", "near", role_recovery, [["role_recovery.py", S9]]),
    "failed/dominica-order-gap": ("type", "this", order_gap, [["dominica_order_gap.py", S1, "$O/order.npz"]]),
    "failed/coda-813": ("time", "other", coda_813, [["coda_813.py", S9]]),
    "current/off-beat-join": ("time", "this", off_beat, [["off-beat/score.py", "$D"]]),
    "failed/other-count": ("type", "this", other_count, [["other_count.py", S1, S9, "--out", "$O/other-run"]]),
    "failed/turn-length": ("time", "near", turn_length, [["turn_length.py", "$D", "--sensitivity"]]),
    "failed/first-click-clock": ("time", "near", click_clock, [["first_click_clock.py", S1, S9]]),
    "failed/who-adjusts": ("time", "this", None, "takes about 8 minutes and needs two programs of other branches"),
    "current/quiet-recruit": ("time", "this", quiet_recruit, [["quiet_recruit.py", "$D"]]),
    "failed/shared-overlap": ("time", "near", shared_overlap, [["shared_overlap.py", "$D", "--posthoc"]]),
    "failed/pace-turns": ("type", "this", pace_turns, [["pace-turns/run.py", "$D"]]),
    "failed/content-test": ("type", "this", None, "the test was chosen on people, whose words we do not hold"),
    "failed/relative-role": ("type", "near", relative_role, [["relative-role/run.py", "$D"]]),
    "failed/reply-shortening": ("time", "other", reply_shortening, [["reply_shortening.py", "--dialogues", S1]]),
    "failed/floor-holding": ("time", "near", series, [["floor_holding.py", S1]]),
    "current/reciprocity": ("type", "near", reciprocity, [["reciprocity.py", S1, S9, "--out", "$O/turns-run"]]),
    "failed/regular-invites": ("time", "near", series, [["regular_invites.py", S1]]),
    "failed/opener-invites": ("time", "near", series, [["opener_invites.py", S1]]),
    "failed/phase-response": ("time", "near", phase_response, [["phase_response.py", "$D", "--sample", "dev"]]),
    "failed/type-switch": ("type", "this", type_switch, [["type_switch.py", "$D"]]),
    "current/vowel-match": ("type", "near", None, "needs the table of vowels, where nothing can be planted from here"),
    "current/voice-dependence": ("time", "this", voices, [["voice_dependence.py", "--dialogues", S1]]),
    "failed/overlap-gap-repair": ("type", "other", gap_repair, [["overlap-gap-repair/analysis.py", SX.replace("S19A/", ""), "$D/S04", "$D/extra", "--details"]]),
    "current/uneven-return": ("type", "this", uneven_return, [["uneven-return/run.py", S1]]),
    "failed/dialect-clock": ("time", "near", dialect_clock, [["dialect_clock.py", "$D", "--replay"]]),
    "failed/returning-partner": ("time", "near", returning_partner, [["returning_partner.py", S9]]),
    "failed/rubato-overlap": ("type", "this", rubato, [["rubato_overlap.py", "--dominica", S1, "--split", "all"]]),
    "failed/onset-and-form": ("time", "this", onset_and_form, [["onset-and-form.py", S9]]),
    "failed/local-turn": ("time", "near", local_turn, [["local_turn.py", "$D"], ["local_turn.py", "$D", "--transfer"]]),
    "current/coda-1095": ("type", "this", coda_1095, [["coda_1095.py", S9]]),
    "current/interference": ("time", "other", interference, [["interference.py", S1, S9, "--out", "$O/interference-run"]]),
    "failed/bout-exit": ("time", "near", bout_exit, [["bout-exit/score.py", S1]]),
    "failed/matched-repeats": ("type", "near", series, [["matched_repeats.py", S1]]),
    "current/audience-identity": ("type", "other", None, "takes over 5 minutes"),
    "failed/alternation-runs": ("time", "near", alternation, [["alternation_runs.py", S1]]),
    "failed/ending-change": ("type", "near", None, "needs a library that we lack (pandas)"),
    "current/twin-start": ("time", "this", twin_start, [["twin_start.py", "$D"]]),
    "failed/tempo-news": ("type", "this", tempo_news, [["tempo-news/score.py", SX, S1]]),
    "current/fourth-cross": ("type", "near", fourth_cross, [["fourth_cross.py", S9, "$D"]]),
    "failed/change-following": ("type", "this", series, [["change_following.py", S1]]),
    # second stage: places 131 to 250 of the shuffled list, pages that ask "this" only
    "failed/pace-following": ("time", "this", pace_following, [["pace_following.py", "$D"]]),
    "failed/recipient-pace": ("type", "this", recipient_pace, [["recipient_pace.py", "$D"]]),
    "failed/reverse-pace": ("time", "this", reverse_pace, [["reverse_pace.py", "$D"]]),
    "current/join-cycle": ("time", "this", None, "already yes: supported by its plan. Takes over 5 minutes"),
    "failed/quarter-step": ("type", "this", quarter_step, [["quarter_step.py", S1]]),
    "failed/elastic-return": ("type", "this", elastic_return, [["elastic-return/score.py", S1, S9, "--details"]]),
    "failed/masked": ("type", "this", masked, [["masked.py", "$D", "--transfer"]]),
    "failed/early-return": ("time", "this", None, "needs a deployment table in a version that we do not hold"),
    "current/wearer-join": ("time", "this", None, "already yes: supported by its plan. Takes over 5 minutes"),
    "failed/dialogue-history": ("type", "this", dialogue_history, [["dialogue_history.py", "$D", "--transfer"]]),
    "current/own-cycle": ("time", "this", None, "already yes: supported by its plan. Takes over 5 minutes"),
    "failed/partner-step": ("type", "this", None, "needs a table of results from a paper that we do not hold"),
    "failed/regularity-following": ("type", "this", series, [["regularity_following.py", S1]]),
    "current/half-second": ("time", "this", half_second, [["half-second/score.py", S9, "--dev"]]),
    "failed/tempo-forecast": ("type", "this", None, "reads events prepared by hand, where nothing is planted"),
    "failed/cross-transition": ("type", "this", series, [["cross_transition.py", S1]]),
    "failed/coda-context": ("type", "this", coda_context, [["coda_context.py", SX]]),
    "failed/count-direction": ("type", "this", series, [["count_direction.py", S1]]),
}


def jobs(kind=None):
    return {p: [["experiments/" + s[0], *s[1:]] for s in v[3]] for p, v in PAGES.items() if v[2] and kind in (None, v[0])}


def read(page, runs):
    """(strict, loose, key number) of one page from its stored runs, or a word why there is none."""
    rule = PAGES[page][2]
    if any(r["code"] == "time" for r in runs):
        return "too slow"
    if any(r["code"] not in (0, 1) or r["code"] == 1 and "Traceback" in r["err"] or re.search(r'(?m)^  File "', r["err"]) for r in runs):
        return "stops: " + (runs[-1]["err"].strip().splitlines() or ["?"])[-1][:80]
    t = runs[0]["out"]
    try:
        if rule in (other_count,):
            got = rule(t, runs[0]["files"])
        elif rule is local_turn:
            got = rule(t, runs[0]["files"], runs[1]["out"])
        else:
            got = rule(t)
    except (ValueError, TypeError, KeyError, IndexError, AttributeError) as e:
        return "not readable: " + str(e)[:80]
    return bool(got[0]), bool(got[1]), got[2]


if __name__ == "__main__":
    print(json.dumps(jobs(), indent=0))
