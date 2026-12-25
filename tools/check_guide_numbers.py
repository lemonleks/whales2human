"""Look up each number of a question guide on the pages linked beside it. Read-only.

A guide is a summary page such as theories/current/pause-summary.md. For every line
(a paragraph, a table row or a list item) that links at least one file of this
repository, each number on the line must stand on one of the files linked on that line.

Standard library only (Python 3.11+). No network, no datasets. Nothing is written.

Usage, from the repository root:
    python3 -I tools/check_guide_numbers.py                 # the guides of "Start with a question"
    python3 -I tools/check_guide_numbers.py PAGE.md ...     # other pages
    python3 -I tools/check_guide_numbers.py --all           # also list rounded and unlinked numbers and links not read
    python3 -I tools/check_guide_numbers.py --strict        # exit 1 if anything is not found
    python3 -I tools/check_guide_numbers.py --chance        # how much is a found number worth?

Exit 2 means the tool could not start: a page that is no file here, or an index without pages.

A number that is found is on the linked page. The tool cannot tell whether it means
the same thing there. See tools/guide-numbers.md for the rules and their limits.
"""
from __future__ import annotations

import argparse
import csv
import io
import re
import sys
from decimal import ROUND_HALF_EVEN, ROUND_HALF_UP, Decimal
from pathlib import Path

INDEX = "theories/current/README.md"
INDEX_HEADING = "## Start with a question"
MAX_BYTES = 5_000_000  # larger linked files are not read
MAX_NUMBERS = 1000  # a file with more different numbers would confirm almost any number
HINT_FILES = 3  # other files named beside a number that was not found
MONTHS = "January|February|March|April|May|June|July|August|September|October|November|December"

# What became of a link. A broken link does not lead where it says. An unread one leads to
# something that is there but holds no text to look numbers up in.
BROKEN, UNREAD = "broken", "unread"

FENCE = re.compile(r"^\s*(`{3,}|~{3,})(.*)$")
CODE = re.compile(r"`[^`]*`")
LINK = re.compile(r"!?\[((?:[^\[\]]|\[[^\]]*\])*)\]\(\s*<?([^)\s>]*)>?(?:\s+\"[^\"]*\")?\s*\)")
BARE_URL = re.compile(r"https?://[^\s)>\]]+")
LIST_MARK = re.compile(r"^(\s*)(\d+)[.)]\s")
TABLE_ROW = re.compile(r"^ {0,3}\|")
# A number: optional sign, digits with optional thousands commas or a decimal part, optional %.
# Not inside a word, an ID (T-1402, sw14_119a, #2704), a longer dotted number (3.11.1)
# or digits joined by a colon: a time of day (14:36:04) or a ratio (3:1).
NUMBER = re.compile(r"(?<![\w#.-])(?<!\d:)([+-]?)((?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?|\.\d+)(%?)(?![\w]|\.\d|,\d{3}|:\d)")
DAY_BEFORE = re.compile(rf"\s(?:{MONTHS})\b")
DAY_AFTER = re.compile(rf"\b(?:{MONTHS})\s$")
ISO_DATE = re.compile(r"(?<![\w-])\d{4}-\d{2}-\d{2}(?![\w-])")
HYPHEN_RANGE = re.compile(r"(?<![\w.#-])(\d[\d.,]*)-(?=\d)")
HEADING = re.compile(r"^ {0,3}#{1,6}\s+(.*?)\s*#*\s*$")
HTML_ID = re.compile(r"<\w[^<>\n]{0,200}?\s(?:id|name)\s*=\s*[\"']([^\"'\n]+)[\"']")

# A cell of a linked .csv file may be as long as the largest file that is read.
csv.field_size_limit(MAX_BYTES)


def plain(text: str) -> str:
    """One spelling for minus signs, ranges and odd spaces. 40-54 km is a range, 2026-12-24 a date."""
    for dash in "\u2013\u2014":
        text = text.replace(dash, " to ")
    for space in "\u00a0\u2009\u202f":
        text = text.replace(space, " ")
    return HYPHEN_RANGE.sub(r"\1 to ", ISO_DATE.sub(" ", text)).replace("\u2212", "-")


def numbers(text: str) -> list[dict]:
    """Numbers of a text, each with its value, the decimals written, and whether it is a date."""
    text = plain(text)
    found = []
    for m in NUMBER.finditer(text):
        sign, digits, percent = m.groups()
        bare = digits.replace(",", "")
        value = Decimal(bare)
        decimals = len(bare.split(".")[1]) if "." in bare else 0
        date = ""
        if not sign and not percent and decimals == 0:
            if "," not in digits and len(bare) == 4 and 1900 <= value <= 2099:
                date = "year"
            elif 1 <= value <= 31 and (DAY_BEFORE.match(text, m.end()) or DAY_AFTER.search(text[max(0, m.start() - 12):m.start()])):
                date = "day"
        found.append({"text": m.group(0), "value": value, "decimals": decimals, "date": date})
    return found


def marked(text: str):
    """Each line of a Markdown text with what it is: 'fence', 'code' or 'text'.

    A fenced block closes as Markdown closes it: on a fence of the same character, at least
    as long as the opening one, with nothing after it. So a line such as ```sh inside an open
    block is code, not a second fence.
    """
    opened = ""
    for line in text.split("\n"):
        m = FENCE.match(line)
        if opened:
            closes = bool(m) and m.group(1)[0] == opened[0] and len(m.group(1)) >= len(opened) and not m.group(2).strip()
            if closes:
                opened = ""
            yield line, "fence" if closes else "code"
        elif m and not (m.group(1)[0] == "`" and "`" in m.group(2)):
            opened = m.group(1)
            yield line, "fence"
        else:
            yield line, "text"


def unlisted(text: str):
    """The lines of marked(), each text line without the mark of a numbered list.

    "12. " at the start of a line is a mark only where Markdown would begin a list item:
    at the start of the file, after an empty line, a heading or a fenced block; when the
    number is 1; or when it is the next number of a numbered list that is open at the same
    indentation. A list stays open until a heading, or until a line that starts at the margin
    after an empty line and is no item. Anywhere else the digits are a number of the text:
    a sentence that wraps before "1390) are joined" keeps its 1390.
    """
    fresh = True  # nothing, an empty line, a heading or a fenced block stands before this line
    open_lists: dict[int, int] = {}  # indentation of an open numbered list -> its next number
    for line, kind in marked(text):
        if kind != "text" or not line.strip():
            fresh = True
            yield line, kind
            continue
        m = LIST_MARK.match(line)
        if m and (fresh or int(m.group(2)) == 1 or open_lists.get(len(m.group(1))) == int(m.group(2))):
            indent = len(m.group(1))
            open_lists = {at: number for at, number in open_lists.items() if at < indent}
            open_lists[indent] = int(m.group(2)) + 1
            fresh = False
            yield line[m.end():], kind
            continue
        heading = bool(HEADING.match(line))
        if heading or (fresh and not line[0].isspace()):
            open_lists = {}
        fresh = heading
        yield line, kind


def slug(heading: str) -> str:
    """The anchor GitHub gives a heading."""
    heading = LINK.sub(lambda m: m.group(1), heading)
    heading = re.sub(r"<[^>]+>", "", heading).strip().lower()
    return re.sub(r"[^\w\- ]", "", heading).replace(" ", "-")


def anchors(text: str) -> set[str]:
    seen: dict[str, int] = {}
    out = set(HTML_ID.findall(text))
    for line, kind in marked(text):
        m = HEADING.match(line) if kind == "text" else None
        if m:
            base = slug(m.group(1))
            n = seen.get(base, 0)
            seen[base] = n + 1
            out.add(base if n == 0 else f"{base}-{n}")
    return out


def source_text(path: Path, text: str) -> str:
    """The text of a linked file as it is searched for numbers."""
    if path.suffix.lower() == ".csv":
        # A comma separates cells there, it does not group thousands: 87,254 is 87 and 254.
        # A quoted cell such as "1,944" stays one number.
        text = "\n".join(" ".join(row) for row in csv.reader(io.StringIO(text, newline="")))
    if path.suffix.lower() == ".md":
        # The mark of a numbered list is not a number, as in the guide. Code stays: a value
        # in a code block or between backticks of a study page is often the evidence itself.
        text = "\n".join(line for line, _ in unlisted(text))
    # Numbers inside addresses are no evidence: pull/2708 is not a count.
    return BARE_URL.sub(" ", LINK.sub(lambda m: f" {m.group(1)} ", text))


class Sources:
    """Linked files, read once: the numbers on each and the headings of each."""

    def __init__(self, root: Path):
        self.root = root.resolve()
        self.cache: dict[Path, tuple[str, str, set[Decimal], set[str]]] = {}

    def load(self, path: Path) -> tuple[str, str, set[Decimal], set[str]]:
        """Return (state, why, values, anchors). state is '' when the file was read, else BROKEN or UNREAD."""
        if path not in self.cache:
            self.cache[path] = self._read(path)
        return self.cache[path]

    def _read(self, path: Path) -> tuple[str, str, set[Decimal], set[str]]:
        if not path.is_relative_to(self.root):
            return BROKEN, "outside the repository", set(), set()
        if path.is_dir():
            return UNREAD, "a folder", set(), set()
        if not path.is_file():
            return BROKEN, "no such file", set(), set()
        if path.suffix.lower() == ".svg":
            # Text, but a picture: its coordinates and font sizes are no numbers of a study.
            return UNREAD, "a picture", set(), set()
        if path.stat().st_size > MAX_BYTES:
            return UNREAD, "too large to read", set(), set()
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            return UNREAD, "not text", set(), set()
        values = {abs(n["value"]) for n in numbers(source_text(path, text))}
        return "", "", values, anchors(text) if path.suffix.lower() == ".md" else set()

    def values(self, path: Path) -> set[Decimal]:
        return self.load(path)[2]

    def proves(self, path: Path) -> bool:
        """False for a ledger such as SOURCES.md, where almost any number can be found."""
        return len(self.values(path)) <= MAX_NUMBERS


def match(number: dict, values: set[Decimal]) -> str:
    """'exact', 'rounded' (a longer number on the page rounds to it) or ''.

    Only a number written with decimals may be a rounded one: 0.03 for 0.0312, not 7 for 6.58.
    """
    value = abs(number["value"])
    if value in values:
        return "exact"
    if not number["decimals"]:
        return ""
    step = Decimal(1).scaleb(-number["decimals"])
    for v in values:
        if -v.as_tuple().exponent > number["decimals"] and abs(v - value) <= step:
            if value in (v.quantize(step, ROUND_HALF_UP), v.quantize(step, ROUND_HALF_EVEN)):
                return "rounded"
    return ""


def check_page(page: Path, sources: Sources) -> dict:
    """Look up the numbers of one guide. Returns counts and the findings, in page order."""
    root = sources.root
    page = page.resolve()
    rel = lambda p: p.relative_to(root).as_posix() if p.is_relative_to(root) else p.name
    counts = dict.fromkeys(("lines", "looked_up", "exact", "rounded", "missing", "dates", "unlinked",
                            "links", "bad_links", "unread", "ledgers"), 0)
    findings: list[dict] = []
    per_line: list[tuple[int, list[dict], list[Path]]] = []
    looked: list[tuple[dict, list[Path]]] = []
    linked_anywhere: dict[Path, int] = {}
    for lineno, (raw, kind) in enumerate(unlisted(page.read_text(encoding="utf-8")), 1):
        if kind != "text" or not raw.strip():
            continue
        line = CODE.sub(" ", raw)
        targets: list[Path] = []
        for m in LINK.finditer(line):
            address = m.group(2)
            if not address or address.startswith("#") or re.match(r"[A-Za-z][A-Za-z0-9+.-]*:", address):
                continue
            file_part, _, fragment = address.partition("#")
            target = (page.parent / file_part).resolve()
            if target == page:
                continue
            counts["links"] += 1
            state, why, _, heads = sources.load(target)
            if not state and fragment and target.suffix.lower() == ".md" and fragment.lower() not in heads:
                # The file itself was read, so its numbers still count below.
                counts["bad_links"] += 1
                findings.append({"line": lineno, "kind": "link", "text": address, "why": f"no heading #{fragment}"})
            elif state == BROKEN:
                counts["bad_links"] += 1
                findings.append({"line": lineno, "kind": "link", "text": address, "why": why})
            elif state == UNREAD:
                counts["unread"] += 1
                findings.append({"line": lineno, "kind": "unread", "text": address, "why": why})
            if state:
                continue
            if not sources.proves(target):
                counts["ledgers"] += 1
                continue
            if target not in targets:
                targets.append(target)
            linked_anywhere.setdefault(target, lineno)
        # The words of a link stay, its address goes. The mark of a numbered list is gone already.
        shown = BARE_URL.sub(" ", LINK.sub(lambda m: f" {m.group(1)} ", line))
        per_line.append((lineno, numbers(shown), targets))

    for lineno, found, targets in per_line:
        if not found:
            continue
        if not targets:
            counts["unlinked"] += sum(not n["date"] for n in found)
            findings += [{"line": lineno, "kind": "unlinked", "text": n["text"], "why": ""} for n in found if not n["date"]]
            continue
        counts["lines"] += any(not n["date"] for n in found)
        values = set().union(*(sources.values(t) for t in targets))
        missing: list[dict] = []
        for n in found:
            if n["date"]:
                counts["dates"] += 1
                continue
            counts["looked_up"] += 1
            looked.append((n, targets))
            how = match(n, values)
            if how:
                counts[how] += 1
                if how == "rounded":
                    findings.append({"line": lineno, "kind": "rounded", "text": n["text"], "why": ""})
                continue
            counts["missing"] += 1
            missing.append({"line": lineno, "kind": "missing", "text": n["text"], "value": abs(n["value"]),
                            "why": "not on " + ", ".join(rel(t) for t in targets), "hint": ""})
            findings.append(missing[-1])
        # Where else the guide links a file with exactly this number. A file that holds more of
        # the numbers missing on this line comes first: it is the likelier source of the line.
        wanted = {f["value"] for f in missing}
        holds = {t: wanted & sources.values(t) for t in linked_anywhere if t not in targets}
        for f in missing:
            files = sorted((t for t in holds if f["value"] in holds[t]), key=lambda t: -len(holds[t]))
            named = [f"{rel(t)}, linked on line {linked_anywhere[t]}" for t in files[:HINT_FILES]]
            if len(files) > HINT_FILES:
                named.append(f"and {len(files) - HINT_FILES} more")
            f["hint"] = "; ".join(named)
    return {"page": rel(page), "counts": counts, "findings": findings, "looked": looked,
            "files": list(linked_anywhere)}


def short(number: dict) -> bool:
    """One or two digits, as in 7, 36%, 0.05 or 2.5: the kind most pages hold somewhere."""
    return len(str(abs(number["value"])).replace(".", "").lstrip("0")) <= 2


def nudged(number: dict) -> dict:
    """The same number with its last written digit raised by one (9 becomes 0)."""
    step = Decimal(1).scaleb(-number["decimals"])
    last = int(abs(number["value"]) / step) % 10
    value = abs(number["value"]) + (step if last < 9 else -9 * step)
    return {**number, "value": value}


def chance(result: dict, sources: Sources) -> dict:
    """Two measures of what the lookup is worth, for numbers of one or two digits and for longer ones.

    wrong_page: each number against every file the guide links on another line.
    slip: each number with its last digit raised by one, against the files of its own line.
          One slip a number. Other slips, such as a lowered digit, are not tried.
    Each entry is [found, tried]. A lookup is worth more the lower both shares are.
    """
    out = {kind: {"wrong_page": [0, 0], "slip": [0, 0]} for kind in ("short", "long")}
    for number, targets in result["looked"]:
        kind = "short" if short(number) else "long"
        for other in result["files"]:
            if other not in targets:
                out[kind]["wrong_page"][0] += bool(match(number, sources.values(other)))
                out[kind]["wrong_page"][1] += 1
        values = set().union(*(sources.values(t) for t in targets))
        out[kind]["slip"][0] += bool(match(nudged(number), values))
        out[kind]["slip"][1] += 1
    return out


def stop(message: str) -> None:
    """The tool cannot start. Exit 2, so that it is not taken for the exit 1 of --strict."""
    print(message, file=sys.stderr)
    raise SystemExit(2)


def default_pages(root: Path) -> list[Path]:
    """The pages linked in the table under 'Start with a question'."""
    index = root / INDEX
    text = index.read_text(encoding="utf-8")
    if INDEX_HEADING not in text:
        stop(f"{INDEX} has no heading {INDEX_HEADING!r}; name the pages to check")
    section = text.split(INDEX_HEADING, 1)[1].split("\n## ", 1)[0]
    pages = []
    for line in section.split("\n"):
        if TABLE_ROW.match(line):
            for m in LINK.finditer(line):
                address = m.group(2).partition("#")[0]
                if address.endswith(".md") and ":" not in address:
                    target = (index.parent / address).resolve()
                    if target not in pages:
                        pages.append(target)
    if not pages:
        # No page is no clean result: the table may have moved or changed its form.
        stop(f"{INDEX} links no page in a table under {INDEX_HEADING!r}; name the pages to check")
    return pages


def report(result: dict, show_all: bool) -> str:
    c = result["counts"]
    out = [result["page"],
           f"  {c['looked_up']} numbers on {c['lines']} lines with a linked file: "
           f"{c['exact']} found, {c['rounded']} found rounded, {c['missing']} not found",
           f"  not looked up: {c['dates']} years or days of a date, {c['unlinked']} numbers on lines without a linked file",
           f"  {c['links']} links to files and folders here: {c['bad_links']} do not lead where they say, "
           f"{c['unread']} lead to a folder or to a file that is not read, "
           f"{c['ledgers']} lead to a file with more than {MAX_NUMBERS} different numbers, which is not used"]
    for f in result["findings"]:
        if f["kind"] == "missing":
            hint = f"  (but on {f['hint']})" if f["hint"] else ""
            out.append(f"  line {f['line']}: {f['text']} {f['why']}{hint}")
        elif f["kind"] == "link":
            out.append(f"  line {f['line']}: link {f['text']}: {f['why']}")
        elif not show_all:
            continue
        elif f["kind"] == "rounded":
            out.append(f"  line {f['line']}: {f['text']} found only as a longer number that rounds to it")
        elif f["kind"] == "unread":
            out.append(f"  line {f['line']}: link {f['text']}: {f['why']}, not read")
        else:
            out.append(f"  line {f['line']}: {f['text']} has no linked file on its line")
    return "\n".join(out)


def report_chance(results: list[dict], sources: Sources) -> str:
    total = {kind: {"wrong_page": [0, 0], "slip": [0, 0]} for kind in ("short", "long")}
    for result in results:
        for kind, measures in chance(result, sources).items():
            for name, (found, tried) in measures.items():
                total[kind][name][0] += found
                total[kind][name][1] += tried
    share = lambda pair: f"{pair[0]} of {pair[1]} ({100 * pair[0] / pair[1]:.0f}%)" if pair[1] else "none to try"
    out = ["\nWhat a found number is worth"]
    for kind, label in (("short", "numbers of one or two digits"), ("long", "numbers of three digits or more")):
        out.append(f"  {label}: on a file linked on another line of the guide {share(total[kind]['wrong_page'])}; "
                   f"still found with the last digit raised by one {share(total[kind]['slip'])}")
    return "\n".join(out)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Look up each number of a question guide on the pages linked beside it. Read-only.")
    ap.add_argument("pages", nargs="*", type=Path, help="Guide pages. Default: the pages linked under 'Start with a question'.")
    ap.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1], help="Repository root.")
    ap.add_argument("--all", action="store_true", help="Also list rounded numbers, numbers without a linked file and links that are not read.")
    ap.add_argument("--chance", action="store_true", help="Also print how often a number is found on the wrong page or with its last digit raised by one.")
    ap.add_argument("--strict", action="store_true", help="Exit 1 if a number is not found or a link does not lead where it says.")
    args = ap.parse_args(argv)

    root = args.root.resolve()
    pages = [p.resolve() for p in args.pages] or default_pages(root)
    sources = Sources(root)
    open_items = 0
    results = []
    for page in pages:
        if not page.is_file() or not page.is_relative_to(root):
            print(f"{page}: not a file of this repository", file=sys.stderr)
            return 2
        result = check_page(page, sources)
        open_items += result["counts"]["missing"] + result["counts"]["bad_links"]
        results.append(result)
        print(report(result, args.all))
    if args.chance:
        print(report_chance(results, sources))
    print(f"\n{len(pages)} pages, {open_items} numbers or links to look at by hand.")
    return 1 if args.strict and open_items else 0


if __name__ == "__main__":
    raise SystemExit(main())
