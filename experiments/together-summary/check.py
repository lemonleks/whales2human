"""Looks up every number of the guide on the pages linked in the same row, bullet or paragraph.

python3 check.py [guide.md]     from the root of the repository. Prints what it cannot find, and a count.
"""
import os
import re
import sys

GUIDE = "theories/current/together-summary.md"
NUM = re.compile(r"(?<![\w.#/-])([+\-−–]?)(\d{1,3}(?:,\d{3})+|\d*\.?\d+)(%?)")


def clean(s):
    s = re.sub(r"\]\([^)]*\)", "]", s)                    # targets of links
    s = re.sub(r"\[?#\d+\]?|\b[TS]-?\d[\w-]*|\bS\d+\w*", " ", s)   # names of studies and sources
    return s.replace("−", "-").replace("–", " to ").replace("\u2009", "")


def numbers(s):
    out = []
    for sign, n, _ in NUM.findall(clean(s)):
        out.append((sign.strip("+"), str(float(n.replace(",", "")))))
    return out


def units(text):
    for block in re.split(r"\n\s*\n", text):
        lines = block.split("\n")
        if lines[0].startswith("|") or re.match(r"\s*([-*]|\d+\.) ", lines[0]):
            unit = []
            for line in lines:
                if unit and (line.startswith("|") or re.match(r"\s*([-*]|\d+\.) ", line)):
                    yield "\n".join(unit)
                    unit = []
                unit.append(line)
            yield "\n".join(unit)
        else:
            yield block


def main():
    guide = sys.argv[1] if len(sys.argv) > 1 else GUIDE
    here = os.path.dirname(guide)
    text = open(guide, encoding="utf-8").read()
    total = missing = alone = 0
    for u in units(text):
        want = numbers(u)
        links = [os.path.normpath(os.path.join(here, x)) for x in re.findall(r"\]\(([^)#\s]+\.(?:md|txt|csv))", u)]
        if want and not links:
            alone += len(want)
            print("no page linked:", " ".join(a + b for a, b in want), "|", u[:80].replace("\n", " "))
            continue
        pages = "\n".join(open(x, encoding="utf-8").read() for x in links if os.path.exists(x))
        have = numbers(pages)
        plain = {n for _, n in have}
        signed = set(have)
        for sign, n in want:
            total += 1
            if n not in plain:
                missing += 1
                print(f"NOT FOUND {sign}{n} | {len(links)} pages | {u[:110]!r}")
            elif sign == "-" and ("-", n) not in signed:
                print(f"sign?     {sign}{n} | {u[:110]!r}")
    print(f"{total} numbers, {missing} not found on the pages linked beside them, {alone} more in lines without a link")


if __name__ == "__main__":
    main()
