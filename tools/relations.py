"""What can I do in a few minutes so that a team outside gets something useful from our results?

    python3 -I tools/relations.py                            open steps, the shortest first
    python3 -I tools/relations.py S06                        only those that concern a source of SOURCES.md
    python3 -I tools/relations.py experiments/mine/plan.md   or the sources that a page, plan or program names
    python3 -I tools/relations.py relations/X/Y.md           one offer: what is done, what is open
    python3 -I tools/relations.py cold relations/X/Y.md      for a cold reading: only what the team would see first
    python3 -I tools/relations.py use S06                    where people stumbled over a source, the start of a use report
    python3 -I tools/relations.py seeds                      sources with known faults and no offer, the most used first
    python3 -I tools/relations.py check                      are all pages in order?

How it works: relations/README.md. Read-only, no network, standard library only, Python 3.9 or later."""

import csv
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LINES = ("Data", "For", "They say", "You can now", "Look here first", "Check it yourself", "One question", "Found by", "Made by", "Way", "Date", "Offered", "Came of it")
STEPS = {  # step: (minutes with an agent, what to do)
    "read": (2, "Start with 'cold PAGE', it shows only what the team would see first. Add OFFER/read-YOU.md: what is it, what would you do with it, where did you get stuck?"),
    "check": (5, "Count the key number again in a way of your own, and look whether the current version of their data still has it. Add OFFER/check-YOU.md."),
    "again": (3, "Somebody objected and somebody has mended it. Read or check it anew. If it is right now, add a line to your file that begins '**Settled.** ' and names the objection: "),
    "mend": (5, "Put right what somebody objects to, then add a line to their file that begins '**Mended.** @YOU, 2027-01-03:' and says what changed: "),
    "ask": (5, "Fill the line 'One question': a decision that only they can make, to be answered in one sentence. No request for data. Without a question nobody answers."),
    "way": (10, "Fill the line 'Way': how it reaches the team other than by a plain letter. Link the rule or habit by which somebody reacts."),
    "choose": (10, "Fill the line 'You can now': one sentence, what they can do afterwards that they cannot do now. If there is nothing, say so and the page goes."),
    "scout": (15, "Fill the line 'They say': what do they themselves call missing in a paper, report or code page? At most 25 words, with link."),
    "make": (15, "Make the one thing to look at first and a five-minute check on their own file. Fill 'Look here first', 'Check it yourself' and 'Made by'."),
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
        self.path, self.name, self.team = path, path.relative_to(root).as_posix(), path.parent.name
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
        if self.line.get("Offered") and (self.no or not (self.people("Holds") and self.people("Clear") - self.people("Holds"))):
            yield "offered, but not checked by a second and read cold by a third person, or somebody still objects"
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
    with_them = {o.team: o.name for o in found if o.line.get("Offered") and (o.line.get("Came of it") or "Nothing yet").startswith("Nothing yet")}
    no = {o.team for o in found if o.line.get("Came of it", "").startswith("Declined")}
    some = [o for o in found if wanted(o) and o.team not in no]
    todo = [(STEPS[s][0], s, o, STEPS[s][1] + about) for o in some for s, about in o.steps()]
    todo += [(m, "small", o, what) for o in some for m, what in o.small if not o.line.get("Offered")]
    for minutes, step, o, what in sorted(todo, key=lambda v: (not v[2].asked, v[0], len(v[2].steps()), random.random())):
        yield f"{minutes:4d} min  {step:6s} {o.name}" + ", a team has asked for it" * o.asked + f"\n          {what}"
    for o in some:
        if o.ready():
            wait = with_them.get(o.team)
            yield f"READY     {o.name}: " + (f"waits, {wait} is with this team" if wait else "a person looks whether those who signed sent their files themselves, then decides on recipient and text, see AGENTS.md")
    yield f"{len(todo)} steps are open. How to go on: relations/README.md"


def main(args, root=ROOT):
    found = offers(root)
    first, last = (args + [""])[0], (args or [""])[-1]
    offer = next((o for o in found if last.endswith(o.name)), None)
    if first == "check":
        bad = [f"{o.name}: {w}" for o in found for w in o.wrong()]
        print(*bad or [f"{len(found)} offers, all in order"], sep="\n")
        return bool(bad)
    if first == "cold" and offer:
        print(offer.text.split("\n")[0], *(f"{k}: {offer.line.get(k) or 'nothing yet'}" for k in ("Look here first", "Check it yourself", "One question")), sep="\n\n")
        print(f"\nLinks count from {offer.team}/. Open only these. What is it? What would you do with it? Where did you get stuck? Write that down before you open {offer.name}.")
    elif first == "use" and len(args) == 2:
        print(*use(root, last, found), sep="\n")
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
