"""What can I do in a few minutes so that somebody outside gets something useful from our results?

    python3 -I tools/relations.py                            open steps, the shortest first
    python3 -I tools/relations.py S06                        only those that concern a source of SOURCES.md
    python3 -I tools/relations.py experiments/mine/plan.md   or the sources that a page, plan or program names
    python3 -I tools/relations.py relations/X/Y.md           one offer: what is done, what is open
    python3 -I tools/relations.py cold relations/X/Y.md      for a cold reading: only what they would see first
    python3 -I tools/relations.py use S06                    where people stumbled over a source, the start of a use report
    python3 -I tools/relations.py seeds                      sources with known faults and no offer, the most used first
    python3 -I tools/relations.py week [FOLDER ...]          for the keeper of a track: what moved, what waits, which form was answered
    python3 -I tools/relations.py check                      are all pages in order?

How it works: relations/README.md. Read-only, no network, standard library only, Python 3.9 or later."""

import csv
import random
import re
import subprocess
import sys
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LINES = ("Data", "For", "They say", "You can now", "Look here first", "Check it yourself", "One question", "Found by", "Made by", "Way", "Date", "Offered", "Came of it")
STEPS = {  # step: (minutes with an agent, what to do)
    "read": (2, "Start with 'cold PAGE', it shows only what they would see first. Add OFFER/read-YOU.md: what is it, what would you do with it, where did you get stuck?"),
    "check": (5, "Count the key number again in a way of your own, and look whether the current version of the data still has it. Add OFFER/check-YOU.md."),
    "again": (3, "Somebody objected and somebody has mended it. Read or check it anew. If it is right now, add a line to your file that begins '**Settled.** ' and names the objection: "),
    "mend": (5, "Put right what somebody objects to, then add a line to their file that begins '**Mended.** @YOU, 2027-01-03:' and says what changed: "),
    "ask": (5, "Fill the line 'One question': a decision that only they can make, to be answered in one sentence. No request for data. Without a question nobody answers."),
    "way": (10, "Fill the line 'Way': how it reaches them other than by a plain letter. Link the rule or habit by which somebody reacts."),
    "choose": (10, "Fill the line 'You can now': one sentence, what they can do afterwards that they cannot do now. If there is nothing, say so and the page goes."),
    "scout": (15, "Fill the line 'They say': what do they themselves call missing or look for, in a paper, report, code page, call or article? At most 25 words, with link."),
    "make": (15, "Make the one thing to look at first and a five-minute check with their own file or a public link. Fill 'Look here first', 'Check it yourself' and 'Made by'."),
}
VERDICT = re.compile(r"\*\*(Holds|Does not hold|Clear|Not clear)\.\*\* @([A-Za-z0-9-]+), (\d{4}-\d\d-\d\d)")
MENDED = re.compile(r"^\*\*Mended\.\*\* @([A-Za-z0-9-]+)", re.MULTILINE)
CAME = ("Nothing yet", "Answer", "Corrected", "Used", "Declined")
HANDLE, DAY = re.compile(r"@([A-Za-z0-9-]+)"), re.compile(r"\d{4}-\d\d-\d\d")
SMALL = re.compile(r"^- \[ \] (\d+) min: (.+)$", re.MULTILINE)


def text(path):
    return path.read_text(encoding="utf-8")


def named(source, words):
    """Does a text name this source? S06 is not in S060 or XS06"""
    return re.search(rf"(?<![A-Za-z0-9-]){re.escape(source)}(?![A-Za-z0-9-])", words) is not None


class Offer:
    def __init__(self, root, path):
        self.path, self.name, self.whom = path, path.relative_to(root).as_posix(), path.parent.name
        self.text = text(path)
        self.line = {k.strip(): v.strip() for k, v in re.findall(r"^\|([^|\n]+)\|(.*)\|[ \t]*$", self.text, re.MULTILINE) if k.strip() in LINES}
        self.asked = "/whales2human/issues/" in self.line.get("They say", "")
        self.small = [(int(m), what) for m, what in SMALL.findall(self.text)]
        self.files = {p.name: text(p) for p in sorted(path.with_suffix("").glob("*.md")) if p.name.startswith(("check-", "read-"))}
        self.said = {name: m.groups() for name, t in self.files.items() if (m := VERDICT.match(t))}
        self.makers = {h.lower() for h in HANDLE.findall(self.line.get("Made by", ""))}
        self.made = max(DAY.findall(self.line.get("Made by", "")), default="")
        # nobody judges what he made or mended, and a verdict counts for the version that it saw
        hands = self.makers | {h.lower() for t in self.files.values() for h in MENDED.findall(t)}
        self.yes = {name: who.lower() for name, (word, who, day) in self.said.items() if word in ("Holds", "Clear") and day >= self.made and who.lower() not in hands}
        # an objection stands until it is mended and somebody else has looked again and settles it
        self.no = [n for n, (word, _, _) in self.said.items() if word not in ("Holds", "Clear") and not self.settled(n)]

    def settled(self, objection):
        return MENDED.search(self.files[objection]) and any(re.search(rf"^\*\*Settled\.\*\* {re.escape(objection)}", self.files[y], re.MULTILINE) and y[:4] == objection[:4] for y in self.yes)

    def people(self, word):
        return {who for name, who in self.yes.items() if self.said[name][0] == word}

    def steps(self):
        """(step, what it is about) for everything that is open now"""
        has, checked = self.line.get, self.people("Holds")
        if has("Came of it", "").startswith("Declined"):
            return []
        for line, step in (("They say", "scout"), ("You can now", "choose")):
            if not has(line):
                return [(step, "")]
        if not (self.makers and has("Look here first") and has("Check it yourself")):
            return [("make", "")] + [("way", "")] * (not has("Way"))
        if self.no:
            return [("again" if MENDED.search(self.files[n]) else "mend", n) for n in self.no]
        open_now = (("ask", not has("One question")), ("read", not self.people("Clear") - checked), ("check", not checked), ("way", not has("Way")))
        return [(step, "") for step, is_open in open_now if is_open]

    def ready(self):
        """Made by one, holds for a second, clear to a third, and there is a question and a way"""
        return not self.steps() and not self.line.get("Offered") and not self.line.get("Came of it")

    def wrong(self):
        """What is not in order"""
        if tuple(self.line) != LINES:
            yield f"the lines of the table must be: {', '.join(LINES)}"
        for k in ("Data", "For", "Found by"):
            if not self.line.get(k):
                yield f"'{k}' is empty"
        if self.line.get("They say") and "](http" not in self.line["They say"]:
            yield "'They say' has no link"
        for link in re.findall(r"\]\(([^)\s]+)", self.line.get("Look here first", "")):
            target = self.path.parent / link.split("#")[0]
            if not link.startswith("http") and (link.startswith("#") or target.resolve() == self.path.resolve() or not target.exists()):
                yield f"'Look here first' leads to {link}: who reads it cold needs a thing of its own"
        if self.makers and not self.made:
            yield "'Made by' has no date"
        if self.line.get("Offered") and not DAY.search(self.line["Offered"]):
            yield "'Offered' has no date"
        if self.line.get("Offered") and self.steps():
            yield f"offered, but not finished: {', '.join(dict.fromkeys(step for step, _ in self.steps()))}"
        if self.line.get("Came of it") and not self.line["Came of it"].startswith(CAME):
            yield f"'Came of it' begins with one of: {', '.join(CAME)}"
        for name in self.files:
            word, who, _ = self.said.get(name, ("", "", ""))
            if name.lower() != f"{'check' if 'old' in word else 'read'}-{who}.md".lower():
                yield f"{name}: must be check-NAME.md or read-NAME.md and begin like '**Holds.** @NAME, 2027-01-03'"
        for name, t in {self.path.name: self.text, **self.files}.items():
            if re.search(r"[\w.+-]+@[\w-]+\.\w{2,}", t):
                yield f"{name}: a mail address, no private contacts here"


def offers(root):
    return [Offer(root, p) for p in sorted((root / "relations").glob("*/*.md"))]


def uses(root):
    """source -> pull requests and people whose record in the use log of SOURCES.md names it, and the days"""
    words = text(root / "SOURCES.md")
    ids = set(re.findall(r"^## (S[A-Z0-9-]+)\b", words, re.MULTILINE))
    log = words[words.index("## Use log") :]
    out = defaultdict(lambda: (set(), Counter(), set()))
    for day, by, rest in re.findall(r"^\| (\d{4}-\d\d-\d\d) \|([^|]*)\|(.*)$", log[: log.find("\n## ", 5)], re.MULTILINE):
        pull, who = re.search(r"/pull/(\d+)", by), HANDLE.search(by)  # the first ones, a record can name others after them
        for s in set(re.findall(r"(?<![A-Za-z0-9-])S[A-Z0-9-]*[A-Z0-9]", rest)) & ids if pull and who else ():
            if pull[1] not in out[s][0]:
                out[s][0].add(pull[1])
                out[s][1][who[1]] += 1
            out[s][2].add(day)
    return out


def faults(root):
    out = defaultdict(list)
    with open(root / "tools" / "known-faults.csv", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            for s in r["sources"].split():
                out[s].append(r)
    return out


def use(root, source, found):
    """What the owner of a source could be told: who names it in the use log and where people stumbled"""
    prs, people, days = uses(root)[source]
    if not prs:
        yield f"{source}: not in the use log of SOURCES.md"
        return
    yield f"{source}: {len(prs)} pull requests by {len(people)} people name it in the use log, {min(days)} to {max(days)}"
    yield "most often: " + ", ".join(f"@{h} {n}" for h, n in people.most_common(8))
    pages = [p.relative_to(root).as_posix() for p in sorted((root / "discoveries").glob("*.md")) if p.name != "README.md" and named(source, text(p))]
    yield f"findings that name it: {len(pages)}" + (": " + ", ".join(pages[:6]) if pages else "")
    some = faults(root).get(source, [])
    yield f"where people stumbled, {len(some)} known faults:"
    for r in some:
        yield f"  {r['fault']} What to do: {r['do']} ({r['evidence']}, {r['found_by']})"
    yield "offers: " + (", ".join(o.name for o in found if named(source, o.line.get("Data", ""))) or "none yet")


def seeds(root, found):
    """(uses, source, its faults) without an offer"""
    have, by = " ".join(o.line.get("Data", "") for o in found), uses(root)
    return sorted(((len(by[s][0]), s, rows) for s, rows in faults(root).items() if not named(s, have)), key=lambda v: (-v[0], v[1]))


def board(found, wanted=lambda o: True):
    """The open steps, as lines. The offer nearest to its end first, by lot among equals, or everybody who starts now takes the same one"""
    with_them = {o.whom: o.name for o in found if o.line.get("Offered") and (o.line.get("Came of it") or "Nothing yet").startswith("Nothing yet")}
    no = {o.whom for o in found if o.line.get("Came of it", "").startswith("Declined")}
    some = [o for o in found if wanted(o) and o.whom not in no]
    todo = [(STEPS[s][0], s, o, STEPS[s][1] + about) for o in some for s, about in o.steps()]
    todo += [(m, "small", o, what) for o in some for m, what in o.small if not o.line.get("Offered")]
    for minutes, step, o, what in sorted(todo, key=lambda v: (not v[2].asked, v[0], len(v[2].steps()), random.random())):
        yield f"{minutes:4d} min  {step:6s} {o.name}" + ", they have asked for it" * o.asked + f"\n          {what}"
    for o in some:
        if o.ready():
            wait = with_them.get(o.whom)
            yield f"READY     {o.name}: " + (f"waits, {wait} is with the same people" if wait else "a person looks whether those who signed sent their files themselves, then decides on recipient and text, see AGENTS.md")
    yield f"{len(todo)} steps are open. How to go on: relations/README.md"


def hands(root, folders, since):
    """Who changed something in these folders since then, by the history of git. A filled line or a ticked step counts as well as a check"""
    paths = [f"relations/{f}" for f in folders] or ["relations"]
    p = subprocess.run(["git", "-C", str(root), "log", "--no-merges", f"--since={since}", "--format=%an", "--", *paths], capture_output=True, text=True)
    return Counter(p.stdout.splitlines())


def week(found, today, changed=None):
    """What moved in seven days, what waits for an answer, and which form gets one. For the keeper's line in relations/KEEPERS.md"""
    since = (today - timedelta(7)).isoformat()
    came = lambda o: not (o.line.get("Came of it") or "Nothing yet").startswith("Nothing yet")
    form = lambda o: o.line.get("Look here first", "").split(":")[0]
    done = [(who, o.name) for o in found for _, who, day in o.said.values() if day >= since]
    sent = [o for o in found if DAY.search(o.line.get("Offered", ""))]
    yield f"{len(found)} offers: {sum(o.ready() for o in found)} ready, {len(sent)} sent, {sum(map(came, sent))} answered"
    yield f"since {since}: {sum(o.made >= since for o in found)} made or changed, {len(done)} checks and readings" + (" by " + ", ".join(f"@{who} {n}" for who, n in Counter(who for who, _ in done).most_common()) if done else "")
    if changed:
        yield "changes in the history of git: " + ", ".join(f"{who} {n}" for who, n in changed.most_common())
    for o in sent:
        if not came(o):
            days = (today - date.fromisoformat(DAY.search(o.line["Offered"])[0])).days
            more = ". What would you do differently next time?" if days >= 28 else ". One reminder may go out, by the person who sent it" if days >= 14 and "reminded" not in o.line["Offered"] else ""
            yield f"  no answer for {days} days: {o.name}{more}"
    for kind, n in Counter(map(form, sent)).most_common():
        some = [o for o in sent if form(o) == kind]
        yield f"  {kind}: {n} sent, {sum(map(came, some))} answered, {sum(o.line.get('Came of it', '').startswith(('Corrected', 'Used')) for o in some)} corrected or used"
    still = sorted((max([o.made, *(day for _, _, day in o.said.values())]), o.name) for o in found if o.steps())
    yield "still for the longest time: " + ", ".join(f"{name} ({day or 'never'})" for day, name in still[:3])


def main(args, root=ROOT):
    found = offers(root)
    first, last = (args + [""])[0], (args or [""])[-1]
    offer = next((o for o in found if last.endswith(o.name)), None)
    if first == "check":
        bad = [f"{o.name}: {w}" for o in found for w in o.wrong()]
        print(*bad or [f"{len(found)} offers, all in order"], sep="\n")
        return bool(bad)
    if first == "cold" and offer:
        print(offer.text.split("\n")[0], *(f"{k}: {(offer.line.get(k) or 'nothing yet').replace(chr(92) + '|', '|')}" for k in ("Look here first", "Check it yourself", "One question")), sep="\n\n")
        print(f"\nLinks count from {offer.whom}/. Open only these. What is it? What would you do with it? Where did you get stuck? Write that down before you open {offer.name}.")
    elif first == "use" and len(args) == 2:
        print(*use(root, last, found), sep="\n")
    elif first == "week":
        print(*week([o for o in found if o.whom in args[1:] or not args[1:]], date.today(), hands(root, args[1:], date.today() - timedelta(7))), sep="\n")
    elif first == "seeds":
        for n, s, rows in seeds(root, found):
            print(f"{s}: named by {n} pull requests, {len(rows)} known faults, no offer. First: {rows[0]['fault'][:120]} ({rows[0]['evidence']})")
    elif offer:
        print(*(f"{k}: {offer.line.get(k) or '-'}" for k in LINES), *(f"{name}: {word}, @{who}, {day}" for name, (word, who, day) in offer.said.items()), "", sep="\n")
        print(*board(found, lambda o: o is offer), sep="\n")
    elif not first:
        print(*board(found), sep="\n")
    elif len(args) == 1 and (root / first).is_file():
        words = text(root / first)
        print(*board(found, lambda o: any(named(s, words) for s in re.findall(r"\[(S[A-Z0-9-]+)\]", o.line.get("Data", "")))), sep="\n")
    elif len(args) == 1 and re.fullmatch(r"S[A-Z0-9-]+", first):
        print(*board(found, lambda o: named(first, o.line.get("Data", ""))), sep="\n")
    else:
        print(__doc__)
        return True
    return False


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
