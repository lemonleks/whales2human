"""Lets GPT-6.3 Astra (astra) or Gemini 4 Neon (neon) hear the sounds of moments.csv, each alone, and counts. The rule is in plan.md, public before the count

    python3 ear.py cut FOLDER            12 s for each moment, as ../by-ear/listen.py makes them. Fetches 801 recordings from NOAA's archive
    python3 ear.py ask FOLDER WHO WHICH  asks through omp (https://omp.sh), a new session for each sound, no tools, no examples. WHICH: pilot, all (the others) or again (200 of these a second time). Goes on where it stopped
    python3 ear.py table FOLDER          heard.csv from what was said
    python3 ear.py count WHO [pilot]     what it heard
    python3 ear.py both [pilot]          do the two hear the same?

Needs numpy and soundfile; count needs only numpy"""

import csv
import itertools
import json
import pathlib
import re
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
MODELS = {"astra": "openai-codex/gpt-6.3-astra", "neon": "antigravity-cli/gemini-4-neon"}
EFFORT, AT_ONCE, AGAIN = "medium", {"astra": 5, "neon": 3}, 200
SYSTEM = "You are a careful listener. You judge by what you hear in the sound that is given to you, and you answer in the form that is asked for."
ASK = """You get a sound of 12 seconds from a recorder on the sea floor.
A sperm whale hunts in the dark by sound. It clicks about once a second or somewhat faster. When it closes in on prey, the clicks run together into a buzz, like a creaking door: clicks so quick that they rattle, for about a second or longer. Several whales can click at the same time, each at its own pace: that is no buzz. A gap or a fade alone is no buzz. The hiss is the background, the sea and the recorder.
Is there a buzz in this sound, and when? In some sounds there is one or more, in others there is none.
Answer with one line of JSON and nothing else: {"answer": "buzz" or "no buzz" or "cannot tell", "chance": your chance in percent that there is a buzz in it, "buzzes": a list of [second at which it begins, second at which it ends] for each buzz that you hear, or [], "heard": what you hear, in at most 20 words}"""
WORDS, SLACK, NEAR = ("buzz", "no buzz", "cannot tell"), 0.5, 1  # s by which a heard buzz may miss the row, and its beginning the mark
LONG = 192000  # samples, 12 s


def table(path):
    with open(path) as f:
        return list(csv.DictReader(f))


def cut(folder):
    sys.path.insert(0, str(HERE.parent / "by-ear"))
    import listen

    keys = [f"late{k}_us" for k in range(1, 5)]
    listen.clips(folder, [dict(buzz=r["moment"], recording=r["recording"], second_in_recording=float(r["starts_s"]) + listen.BEFORE) | {k: r[k] for k in keys} for r in table(HERE / "moments.csv")])


def good(a):
    """An answer in the form that was asked for"""
    return a.get("answer") in WORDS and isinstance(a.get("chance"), (int, float)) and isinstance(a.get("buzzes"), list) and all(len(b) == 2 and all(isinstance(v, (int, float)) for v in b) for b in a["buzzes"])


def one(clip, model):
    import soundfile

    with tempfile.TemporaryDirectory() as d:
        x, fs = soundfile.read(clip)
        assert fs == 16000 and abs(len(x) - LONG) < 100, clip  # rounding, and one recording that ends 4 ms early
        soundfile.write(f"{d}/sound.wav", np.pad(x[:LONG], (0, max(0, LONG - len(x)))), fs, subtype="PCM_16")  # all equally long, and nothing in the name tells what it is
        pathlib.Path(d, "alone.yml").write_text("retry:\n  modelFallback: false\n")  # else another model answers when this one is busy, and does not say so
        for wait in (5, 30, 120, 600, None):
            r = subprocess.run(["omp", "-p", "--config", "alone.yml", "--mode", "json", "--model", model, "--thinking", EFFORT, "--no-tools", "--no-session", "--no-skills", "--no-rules", "--no-context-files", "--no-extensions", "--no-title", "--no-lsp", "--offline",
                                "--system-prompt", SYSTEM, "@sound.wav", ASK], capture_output=True, text=True, cwd=d, stdin=subprocess.DEVNULL)
            a, tokens = said(r.stdout, model)
            if good(a):
                return a | {"tokens": tokens}
            if wait is None:
                raise SystemExit(f"{clip}: no answer after five tries: {(r.stdout + r.stderr)[-500:]}")
            time.sleep(wait)


def said(lines, model):
    """The answer, and how many tokens went in: they are always the same if the sound has reached the model"""
    for q in lines.splitlines():
        m = json.loads(q).get("message", {}) if q.startswith('{"type":"message_end"') else {}
        if m.get("role") == "assistant" and f"{m['provider']}/{m['model']}" == model:
            words = re.search(r"\{.*\}", "".join(c.get("text", "") for c in m["content"]), re.S)
            try:
                return json.loads(words[0]) if words else {}, m["usage"]["input"] + m["usage"]["cacheRead"]
            except json.JSONDecodeError:
                pass
    return {}, 0


def log_of(folder, who, which):
    return folder / f"{who}-{which}.jsonl"


def ask(folder, who, which):
    log = log_of(folder, who, which)
    done = {json.loads(q)["moment"] for q in log.read_text().splitlines()} if log.exists() else set()
    rows = [r for r in table(HERE / "moments.csv") if (r["pilot"] == "yes") == (which == "pilot")]
    if which == "again":
        rows = rows[:AGAIN]  # moments.csv is in an order by lot

    def hear(r):
        a = one(folder / f"{r['moment']}.flac", MODELS[who])
        with open(log, "a") as f:
            f.write(json.dumps({"moment": r["moment"], "asked": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())} | a) + "\n")
    with ThreadPoolExecutor(AT_ONCE[who]) as pool:
        list(pool.map(hear, [r for r in rows if r["moment"] not in done]))


def keep(folder):
    import soundfile

    def fades(name):
        """How much louder the last 4 s are than the first 3, dB: what a listener could go by that does not hear a buzz"""
        x, fs = soundfile.read(folder / f"{name}.flac")
        return 10 * np.log10(np.mean(x[8 * fs:] ** 2) / np.mean(x[:3 * fs] ** 2))
    with open(HERE / "heard.csv", "w", newline="") as f:
        o = csv.writer(f, lineterminator="\n")
        o.writerow("who which moment asked tokens end_to_start_db answer chance buzzes_s heard".split())
        for who, which in itertools.product(MODELS, ("pilot", "all", "again")):
            log = log_of(folder, who, which)
            for a in sorted(map(json.loads, log.read_text().splitlines() if log.exists() else []), key=lambda a: int(a["moment"])):
                o.writerow([who, which, a["moment"], a["asked"][:16] + "Z", a["tokens"], f"{fades(a['moment']):.2f}", a["answer"], a["chance"], " ".join(f"{max(b, 0)}-{min(e, 12)}" for b, e in a["buzzes"] if b < e and b < 12 and e > 0), a.get("heard", "")])


def hit(r):
    """The heard buzz that lies over the row, or over the place in an empty sound at which its twin has the row"""
    if r["answer"] != "buzz":
        return None
    a, b = float(r["mark_s"]) - SLACK, float(r["mark_s"]) + float(r["lasts_s"]) + SLACK
    return min((q for q in r["buzzes"] if q[0] <= b and q[1] >= a), key=lambda q: abs(q[0] - float(r["mark_s"])), default=None)


def share(values, dates, rng):
    """A share and its 95% range: whole dates of a place are drawn again"""
    names, k = np.unique(dates, return_inverse=True)
    top, all_ = np.bincount(k, values), np.bincount(k)
    w = rng.multinomial(len(names), np.full(len(names), 1 / len(names)), 4000)
    low, high = np.percentile(w @ top / np.maximum(w @ all_, 1), (2.5, 97.5))
    return f"{np.mean(values):.0%} ({low:.0%} to {high:.0%}), {int(np.sum(values))} of {len(values)}", np.mean(values), low, high


def rows_of(who, pilot):
    """The sounds that count, each with what this model says"""
    readers = {r["buzz"]: r for r in table(HERE.parent / "buzzes.csv")}
    said_ = [r for r in table(HERE / "heard.csv") if r["who"] == who]
    heard = {r["moment"]: r for r in said_ if r["which"] == ("pilot" if pilot else "all")}
    rows = []
    for r in table(HERE / "moments.csv"):
        if (r["pilot"] == "yes") != pilot or r["stands"] != "yes":  # the same sound in another beam does not stand
            continue
        b = readers[r["buzz"]]
        r |= heard[r["moment"]]
        r["end_to_start_db"] = float(r["end_to_start_db"])
        r["buzzes"] = [tuple(map(float, q.split("-"))) for q in r["buzzes_s"].split()]
        word = b["reader_one"] + b["reader_two"]
        r |= dict(word=word, over=hit(r), any=r["answer"] == "buzz", date=b["place"] + b["start_utc"][:10], db=float(b["db_over_noise"] or 0), firm=b["firm"],
                  what="empty" if r["kind"] == "empty" else {"BB": "both a buzz", "NN": "both none"}.get(word, "between"))
        rows.append(r)
    return rows, said_, heard


def both(pilot):
    """The likely buzzes that both hear at the place, and the empty moments in which both hear a buzz at the same seconds"""
    rng = np.random.default_rng(1)
    one, two = ({r["moment"]: r for r in rows_of(who, pilot)[0]} for who in MODELS)
    even = {r["moment"]: float(r["more_even_than"]) >= .95 for r in table(HERE / "even.csv")}
    for name, inside in (("the likely buzzes", lambda r: True), ("  of Blake Escarpment", lambda r: r["date"].startswith("Blake")), ("  of the other places", lambda r: not r["date"].startswith("Blake")),
                         ("  with an even row", lambda r: even[r["moment"]]), ("  without", lambda r: not even[r["moment"]])):
        k = [(r["over"] is not None, two[m]["over"] is not None, r["date"]) for m, r in one.items() if r["what"] == "both a buzz" and inside(r)]
        if len(k) > 4:
            tell = lambda f: share(np.array([f(a, b) for a, b, _ in k], float), [d for *_, d in k], rng)[0]
            print(f"{name}, {len(k)}: both hear one at the place {tell(lambda a, b: a and b)}, one of the two {tell(lambda a, b: a != b)}, neither {tell(lambda a, b: not (a or b))}")
    empty = [m for m, r in one.items() if r["what"] == "empty"]
    spans = lambda r: r["buzzes"] if r["answer"] == "buzz" else []
    meet = lambda a, b: any(x[0] < y[1] and y[0] < x[1] for x in spans(one[a]) for y in spans(two[b]))
    recorder = np.array([one[m]["buzz"].split("_")[0] for m in empty])
    seen, lots = sum(meet(m, m) for m in empty), []
    for _ in range(1000):  # the answers of the second exchanged among the empty moments of the same recorder
        other = np.arange(len(empty))
        for q in np.unique(recorder):
            k = np.flatnonzero(recorder == q)
            other[k] = rng.permutation(k)
        lots.append(sum(meet(m, empty[j]) for m, j in zip(empty, other)))
    print(f"{len(empty)} empty moments: a buzz to the first in {sum(bool(spans(one[m])) for m in empty)}, to the second in {sum(bool(spans(two[m])) for m in empty)}, to both at the same seconds in {seen}. "
          f"With the answers of the second exchanged among those of the same recorder {np.mean(lots):.1f} on average, {np.percentile(lots, 97.5):.0f} or more in 1 of 40")


def count(who, pilot):
    rng = np.random.default_rng(1)
    rows, said_, heard = rows_of(who, pilot)
    odd = sum((r["answer"] == "buzz") != bool(r["buzzes"]) for r in rows)
    print(f"{len(rows)} sounds. Answers that name no seconds for a buzz, or some without one: {odd}")
    out = {}

    def tell(name, k):
        if k:
            dates = [r["date"] for r in k]
            out[name] = share(np.array([r["over"] is not None for r in k], float), dates, rng)
            print(f"{name}: a buzz at the place of the row in {out[name][0]}; a buzz anywhere in {share(np.array([r['any'] for r in k], float), dates, rng)[0]}; cannot tell {sum(r['answer'] == 'cannot tell' for r in k)}")
    of = lambda what: [r for r in rows if r["what"] == what]
    starts = lambda r, mark: r["answer"] == "buzz" and any(abs(b - float(mark)) <= NEAR for b, _ in r["buzzes"])

    def begins(name, k):
        """Is the second named at which the buzz begins, and how often would the same answers do for the marks of the others: these are by lot"""
        dates, marks = [r["date"] for r in k], [r["mark_s"] for r in k]
        true = np.array([starts(r, r["mark_s"]) for r in k], float)
        chance = (np.array([sum(starts(r, m) for m in marks) for r in k]) - true) / (len(k) - 1)  # without its own mark
        more = share(true - chance, dates, rng)
        print(f"{name}: a buzz that begins within {NEAR} s of the mark in {share(true, dates, rng)[0]}, for the marks of the others in {chance.mean():.0%}. More by {more[1]:.0%} ({more[2]:.0%} to {more[3]:.0%})")
        return more
    for what in ("both a buzz", "between", "both none", "empty"):
        tell(what, of(what))
    more = begins("both a buzz", of("both a buzz"))
    begins("  of them away from Blake Escarpment", [r for r in of("both a buzz") if not r["date"].startswith("Blake")])
    begins("empty", of("empty"))
    print("A listener that hears no buzz and says one from second 4 to 8 whenever the end is quieter than the beginning:")
    deaf = {what: [r | dict(answer="buzz" if r["end_to_start_db"] < 0 else "no buzz", buzzes=[(4., 8.)] if r["end_to_start_db"] < 0 else []) for r in of(what)] for what in ("both a buzz", "empty")}
    for what, k in deaf.items():
        print(f"  {what}: at the place in {share(np.array([hit(r) is not None for r in k], float), [r['date'] for r in k], rng)[0]}")
        begins(f"  {what}", k)
    print("By what reader one, GPT-6.3 Astra, and reader two, Claude Fable 5.2, had said of the clicks (B a buzz, P perhaps, N none):")
    for word in ("BB", "BP", "PB", "NB", "PP", "PN", "NP", "NN"):
        tell(f"  {word}", [r for r in rows if r["kind"] == "row" and r["word"] == word])
    sure = of("both a buzz")
    print("Of those that both call a buzz:")
    tell("  firm, the loud clicks of the whale stop meanwhile", [r for r in sure if r["firm"] == "yes"])
    tell("  not firm", [r for r in sure if r["firm"] != "yes"])
    for low, high in ((0, 11), (11, 14), (14, 99)):
        tell(f"  {low} to {high} dB over the noise", [r for r in sure if low <= r["db"] < high])
    twin = {r["buzz"]: r for r in of("empty")}
    pairs = [(r, twin[r["buzz"]]) for r in sure if r["buzz"] in twin]
    if pairs:
        less = np.array([(a["over"] is not None) - (b["over"] is not None) for a, b in pairs], float)
        print(f"{len(pairs)} pairs of a row and an empty moment on the same track: only in the row {int((less > 0).sum())}, only in the empty moment {int((less < 0).sum())}, in both {sum(a['over'] is not None and b['over'] is not None for a, b in pairs)}")
    k = [r for r in sure if r["any"] and r["buzzes"]]
    if len(k) > 2:
        mark = np.array([float(r["mark_s"]) for r in k])
        near = np.array([min(r["buzzes"], key=lambda q: abs(q[0] - float(r["mark_s"])))[0] for r in k])
        one_ = np.array([len(r["buzzes"]) == 1 for r in k])
        off = near - mark
        print(f"When: the row begins between seconds {mark.min():.1f} and {mark.max():.1f}, by lot. The model says so many s later: {np.median(off):+.1f} in the middle, half of them {np.percentile(off, 25):+.1f} to {np.percentile(off, 75):+.1f}. "
              f"Of {one_.sum()} with a single buzz heard, rank correlation of the two times {np.corrcoef(*(np.argsort(np.argsort(v[one_])) for v in (mark, near)))[0, 1]:.2f}")
    twice = [(heard[r["moment"]]["answer"], r["answer"]) for r in said_ if r["which"] == "again" and r["moment"] in heard]
    if twice and not pilot:
        print(f"The same sound a second time: the same answer in {sum(a == b for a, b in twice)} of {len(twice)}")
    says_none = share(np.array([r["answer"] == "no buzz" for r in sure], float), [r["date"] for r in sure], rng)
    print(f"It says \"no buzz\" of {says_none[0]} that both call a buzz")
    if {"both a buzz", "empty", "both none"} <= set(out) and not pilot:
        h, e = out["both a buzz"], out["empty"]
        assert sum(sum(r["what"] == w for r in rows) for w in ("both a buzz", "between", "both none")) == sum(r["kind"] == "row" for r in rows)
        print("By the rule:", "THE EAR AGREES" if h[2] > .5 and h[2] > e[3] and more[2] >= .25 else "THE EAR SPEAKS AGAINST IT" if says_none[2] > .5 else "OPEN")
        for name in ("empty", "both none"):
            print(f"  If it called what is no buzz one as often as in \"{name}\", at least {(h[1] - out[name][1]) / (1 - out[name][1]):.0%} of the sounds that both call a buzz would hold one")


if __name__ == "__main__":
    what, rest = sys.argv[1] if len(sys.argv) > 1 else "", sys.argv[2:]
    if what == "cut":
        cut(pathlib.Path(rest[0]))
    elif what == "ask":
        ask(pathlib.Path(rest[0]), *rest[1:])
    elif what == "table":
        keep(pathlib.Path(rest[0]))
    elif what == "count":
        count(rest[0], "pilot" in rest)
    elif what == "both":
        both("pilot" in rest)
    else:
        sys.exit(__doc__)
