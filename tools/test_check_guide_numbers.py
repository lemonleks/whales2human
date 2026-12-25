"""Offline tests for tools/check_guide_numbers.py on a made-up guide.

Usage:
    python3 -I tools/test_check_guide_numbers.py
"""
from __future__ import annotations

import contextlib
import io
import subprocess
import sys
import tempfile
from decimal import Decimal
from pathlib import Path

sys.dont_write_bytecode = True  # the test leaves nothing behind either
sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_guide_numbers as cgn  # noqa: E402

TOOL = Path(__file__).resolve().with_name("check_guide_numbers.py")

STUDY = """# T-1 · A study

## The result

The wearer joined in 87 of 254 pairs, against 66.7 expected (p = .002).
The ratio was 2.546 (2.06\u20133.13) on 1,944 turns, a gain of \u22120.0158 clicks, or 34.25%.
It was scored on 6.58 hours. See [#77](https://example.org/pull/4321).

## The result

A second heading of the same name.

<a id="by-hand"></a>
<a name="old-name"></a>
"""

# The marks of the numbered lists are no values of this page: 1 to 3, also after a line that
# wraps, and the 1 and 2 of the list inside the first item. A number that begins a wrapped line
# of prose is one: 1390 and 293, and the 4 after the paragraph that ended the list.
# Its code counts: the 0.25 between backticks, the 77 in the block and the 9 that begins a line there.
OTHER = """# T-2 · Another study

Here 12 of 40 cases, and 0.5 s, with `0.25` between backticks.

The clips 1204 to 1422 (no
  1390) are joined, and the score worsened
293. M and R each missed one.

1. A first point that wraps
   onto a second line.
   1. A point inside the first.
   2. Another one inside.
2. A second point.
3. A third point.

A later paragraph ends the list, so the count
4. is a number here.

```
77 in a block
9. a line of the block, not a list item
```
"""

# A comma separates cells here. Read as prose, the second line would hold 87,254 and no 87 or 254,
# and the third would lose its 87 before ",254".
# The address in the last cell is no number of the file.
CELLS = 'tag,first,second,note\nsw1,87,254,"1,944 turns"\nsw2,87,2546,x\nsw3,88,255,https://example.org/pull/4321\n'

# A text file that is neither Markdown nor a table: a comma groups thousands, and "1." is a number.
NOTES = "1. 1,200 clicks on 87,254 turns\n2. no more\n"

LEDGER = "# Ledger\n\n" + " ".join(str(n) for n in range(5000, 5000 + cgn.MAX_NUMBERS + 1)) + "\n"

HINTS = {"h1.md": "# Hint one\n\n909 and 808.\n", "h2.md": "# Hint two\n\n909.\n",
         "h3.md": "# Hint three\n\n909.\n", "h4.md": "# Hint four\n\n909, 808 and 707.\n"}

GUIDE = """# A guide

Written 24 December 2026 on the tags of 2014\u20132016, see [the study](pages/study.md).

| Prediction | Result |
| --- | --- |
| Joins | [T-1](pages/study.md#the-result) found 87 of 254 pairs, 66.7 expected, p = 0.002 |
| Ratio | [2.55 (2.06\u20133.13)](pages/study.md#the-result-1) on 1,944 turns and \u22120.016 clicks, 34% of [#12](pages/study.md) |
| Wrong | [T-1](pages/study.md) found 88 of 254 pairs and 7 hours |
| Other | [T-1](pages/study.md) and [T-2](pages/other.md#no-such-heading) had 12 of 40 |
| Dead | [T-3](pages/missing.md) had 5 of 9 |
| Ledger | [credit](pages/ledger.md) names 5001 whales |

1. A list item with `99 in code` and 3 whales but no linked file.

```
123456 in a fenced block
```

Tag sw14_119a, track T-1402, version 3.11.1 and [a run](https://example.org/runs/555) gave 41%, [by hand](pages/study.md#by-hand).
Outside: [far](../../outside.md) says 8.

Folder [here](pages/) and picture ![chart](pages/chart.png), drawing ![sketch](pages/sketch.svg) and big [dump](pages/big.txt) with 6 whales.
Itself: [this guide](guide.md) and [top](#a-guide) say 4.
Table file: [cells](pages/cells.csv) has 87 and 254 and 1,944 but not 87,254.
Lists: [T-2](pages/other.md) has 2 points, 77 in a block and 12 cases.

```sh
111 first command
```sh
222 [T-1](pages/study.md) inside the same block
```

After the block: [T-1](pages/study.md#old-name) found 87.
Odds of 3:1 at 14:36 for [T-1](pages/study.md).
Hints: [a](pages/h2.md), [b](pages/h3.md), [c](pages/h1.md) and [d](pages/h4.md).
Lost: [T-2](pages/other.md) had 909 and 808.

A line of the guide that wraps before its number
1390. So that number is no list mark.
"""

# What a found number is worth on the made-up guide, counted by hand from the texts above.
# The guide links seven files that are read: study, other, cells and the four hint pages.
# 26 numbers are looked up, 14 of one or two digits and 12 longer. Each is tried on the files
# of other lines: six files, or five for the 12 and the 40 of line 10, which has two files.
#   short, wrong page: 87 (line 7) on cells, 88 on cells, 87 (line 25) on study, 87 (line 34) on cells.
#   short, slip: only the 87 of line 25 becomes 88, which cells has.
#   long, wrong page: 254 and 1,944 of study on cells (3), 254 and 1,944 of cells on study (2),
#                     909 on four hint pages, 808 on two.
#   long, slip: only the 254 of line 25 becomes 255, which cells has.
WORTH = {"short": {"wrong_page": [4, 12 * 6 + 2 * 5], "slip": [1, 14]},
         "long": {"wrong_page": [11, 12 * 6], "slip": [1, 12]}}


def build(root: Path) -> Path:
    pages = root / "guides" / "pages"
    pages.mkdir(parents=True)
    (pages / "study.md").write_text(STUDY, encoding="utf-8")
    (pages / "other.md").write_text(OTHER, encoding="utf-8")
    (pages / "ledger.md").write_text(LEDGER, encoding="utf-8")
    (pages / "cells.csv").write_text(CELLS, encoding="utf-8")
    (pages / "notes.txt").write_text(NOTES, encoding="utf-8")
    for name, text in HINTS.items():
        (pages / name).write_text(text, encoding="utf-8")
    (pages / "chart.png").write_bytes(b"\x89PNG\r\n\x1a\n\xff\xfe")  # not text
    (pages / "sketch.svg").write_text('<svg><text x="6" y="87">6 whales</text></svg>\n', encoding="utf-8")  # text, but a picture
    (pages / "big.txt").write_bytes(b"6 " * (cgn.MAX_BYTES // 2 + 1))  # over the limit; holds the 6 of line 23
    guide = root / "guides" / "guide.md"
    guide.write_text(GUIDE, encoding="utf-8")
    # A page with nothing to look at: its folder and its picture are there, only not read.
    (root / "guides" / "clean.md").write_text(
        "[T-1](pages/study.md#the-result) found 87 of 254. See [the folder](pages/), ![chart](pages/chart.png) and ![sketch](pages/sketch.svg).\n", encoding="utf-8")
    return guide


def index(root: Path, text: str) -> None:
    (root / cgn.INDEX).parent.mkdir(parents=True)
    (root / cgn.INDEX).write_text(text, encoding="utf-8")


def snapshot(top: Path) -> dict[str, bytes | None]:
    """Every file under a folder with its bytes, and every folder."""
    return {p.relative_to(top).as_posix(): p.read_bytes() if p.is_file() else None for p in sorted(top.rglob("*"))}


def stopped(root: Path) -> tuple[int | None, str]:
    """The exit code and the message with which default_pages refuses an index."""
    said = io.StringIO()
    try:
        with contextlib.redirect_stderr(said):
            cgn.default_pages(root)
    except SystemExit as stop:
        return stop.code, said.getvalue()
    return None, said.getvalue()


def main() -> None:
    # 1. Reading numbers: signs, commas, percent, dates, IDs, digits joined by a colon.
    texts = [n["text"] for n in cgn.numbers("In 2014\u20132016, 1,944 turns, \u22120.0158, .002, 34%, T-1402, sw14_119a, #2704, 3.11.1, 2nd, 091a, 14:36:04 UTC.")]
    assert texts == ["2014", "2016", "1,944", "-0.0158", ".002", "34%"], texts
    ranged = [n["text"] for n in cgn.numbers("40-54 km, 5.32-22.79 km and \u22120.7\u2013+16.9 on 2026-12-24, tag sw16-134 and T-401.")]
    assert ranged == ["40", "54", "5.32", "22.79", "-0.7", "+16.9"], ranged
    dated = [(n["text"], n["date"]) for n in cgn.numbers("On 24 December 2026 and December 25: 24 files, 2,026 calls, 1850 clicks.")]
    assert dated == [("24", "day"), ("2026", "year"), ("25", "day"), ("24", ""), ("2,026", ""), ("1850", "")], dated
    # A ratio written with a colon is skipped like a time of day. Written apart it is two numbers.
    joined = [n["text"] for n in cgn.numbers("Odds of 3:1 at 14:36, or 3 : 1.")]
    assert joined == ["3", "1"], joined

    # 2. Matching: exact, rounded for decimals only, sign and percent ignored.
    values = {Decimal("2.546"), Decimal("6.58"), Decimal("34.25"), Decimal("0.0158"), Decimal("87")}
    one = lambda text: cgn.numbers(text)[0]
    assert cgn.match(one("87"), values) == "exact"
    assert cgn.match(one("+87%"), values) == "exact"
    assert cgn.match(one("+8.0%"), {Decimal(8)}) == "exact"  # 8.0 equals 8
    assert cgn.match(one("2.55"), values) == "rounded"
    assert cgn.match(one("\u22120.016"), values) == "rounded"
    assert cgn.match(one("34.3%"), values) == "rounded"
    assert cgn.match(one("34.2%"), values) == "rounded"  # half to even
    assert cgn.match(one("2.54"), values) == ""  # cut off, not rounded
    assert cgn.match(one("7"), values) == ""  # a whole number is never a rounded one
    assert cgn.match(one("34%"), values) == ""

    # 3. Headings as GitHub names them, an id and a name in HTML, and where a fenced block ends.
    heads = cgn.anchors("# T-1 · A study\n## The result\n## The result\n### What it *could* [see](x.md)?\n<a id=\"by-hand\"></a>\n<a name=\"by-name\"></a>\n```\n# not a heading\n```\n")
    assert heads == {"t-1--a-study", "the-result", "the-result-1", "what-it-could-see", "by-hand", "by-name"}, heads
    # A second ```sh does not close the block. Neither does a shorter fence or one of the other character.
    fenced = cgn.anchors("```sh\none\n```sh\n# In the block\n```\n# After it\n"
                         "````\n```\n# In the long block\n````\n# After the long one\n"
                         "~~~\n```\n# In the tilde block\n~~~\n# After the tildes\n")
    assert fenced == {"after-it", "after-the-long-one", "after-the-tildes"}, fenced
    kinds = [kind for _, kind in cgn.marked("a\n```sh\nb\n```sh\nc\n```\nd")]
    assert kinds == ["text", "fence", "code", "code", "code", "fence", "text"], kinds
    # The mark of a numbered list goes only where a list item begins: at the start, after a heading
    # or a fenced block, with the number 1, or as the next number of an open list. A heading ends a list.
    lines = [line for line, _ in cgn.unlisted("5. first of the file\nprose that wraps\n1390) kept\n## Steps\n7. after a heading\n"
                                              "```\n9. code\n```\n30. after a block\n1. one\n## Next\n  indented\n2. kept too")]
    assert lines == ["first of the file", "prose that wraps", "1390) kept", "## Steps", "after a heading",
                     "```", "9. code", "```", "after a block", "one", "## Next", "  indented", "2. kept too"], lines

    with tempfile.TemporaryDirectory() as tmp:
        top = Path(tmp).resolve()
        root = top / "repo"
        guide = build(root)
        pages = root / "guides" / "pages"
        (top / "outside.md").write_text("8\n", encoding="utf-8")
        table = "| Question | Read first |\n| --- | --- |\n| One | [a](one-summary.md), then [b](two-map.md#x) |\n| Two | [a](one-summary.md) and [web](https://example.org/x.md) |\n"
        index(root, f"# Index\n\n{cgn.INDEX_HEADING}\n\n{table}\n## Open tracks\n\n| [c](not-a-guide.md) |\n")
        index(top / "indented", f"# Index\n\n{cgn.INDEX_HEADING}\n\n" + "".join(f" {row}\n" for row in table.splitlines()))
        index(top / "no-table", f"# Index\n\n{cgn.INDEX_HEADING}\n\nSee [a](one-summary.md).\n\n## Open tracks\n\n| [c](not-a-guide.md) |\n")
        index(top / "no-heading", "# Index\n\n| [a](one-summary.md) |\n")
        elsewhere = top / "cwd"  # the commands run here, so a file written beside them would show
        elsewhere.mkdir()
        before = snapshot(top)

        sources = cgn.Sources(root)
        result = cgn.check_page(guide, sources)
        c = result["counts"]
        by_kind: dict[str, list] = {}
        for f in result["findings"]:
            by_kind.setdefault(f["kind"], []).append((f["line"], f["text"]))

        # 4. The made-up guide.
        assert by_kind["missing"] == [(8, "34%"), (9, "88"), (9, "7"), (20, "41%"), (25, "87,254"), (26, "2"), (37, "909"), (37, "808")], by_kind["missing"]
        assert by_kind["rounded"] == [(8, "2.55"), (8, "-0.016")], by_kind["rounded"]
        # A link that does not lead where it says: a wrong heading, a missing file, a file outside.
        whys = {f["text"]: f["why"] for f in result["findings"] if f["kind"] == "link"}
        assert whys == {"pages/other.md#no-such-heading": "no heading #no-such-heading",
                        "pages/missing.md": "no such file", "../../outside.md": "outside the repository"}, whys
        # A link that leads where it says but is not read: a folder, two pictures, a file over the limit.
        unread = {f["text"]: f["why"] for f in result["findings"] if f["kind"] == "unread"}
        assert unread == {"pages/": "a folder", "pages/chart.png": "not text", "pages/sketch.svg": "a picture",
                          "pages/big.txt": "too large to read"}, unread
        # Neither kind is read, and neither are a ledger and the guide itself,
        # so the numbers beside them have no linked file.
        # Line 14 begins a list item, so its "1." is a mark. Line 40 continues a sentence, so its 1390 is a number.
        assert by_kind["unlinked"] == [(11, "5"), (11, "9"), (12, "5001"), (14, "3"), (21, "8"), (23, "6"), (24, "4"), (40, "1390")], by_kind["unlinked"]
        assert (c["links"], c["bad_links"], c["unread"], c["ledgers"]) == (24, 3, 4, 1), c
        assert c["dates"] == 4 and c["lines"] == 9, c
        assert c["looked_up"] == c["exact"] + c["rounded"] + c["missing"] == 26, c
        assert (c["exact"], c["rounded"], c["missing"]) == (16, 2, 8), c
        # The 12 and 40 of line 10 are found on other.md although its heading is wrong.
        assert not any(line == 10 for line, _ in by_kind["missing"])
        # What a linked file holds: cells of a table file, code, no list marks of a page, no addresses.
        assert sources.values(pages / "cells.csv") == {Decimal(n) for n in (87, 254, 1944, 2546, 88, 255)}
        assert sources.values(pages / "other.md") == {Decimal(n) for n in ("12", "40", "0.5", "0.25", "1204", "1422", "1390", "293", "4", "77", "9")}
        assert sources.values(pages / "notes.txt") == {Decimal(n) for n in (1, 1200, 87254, 2)}
        assert not {Decimal(77), Decimal(4321)} & sources.values(pages / "study.md")
        # The block of lines 28 to 32 is one block: its 222 is not looked up, the 87 after it is.
        assert not any(28 <= f["line"] <= 32 for f in result["findings"]) and (34, "87") not in by_kind["missing"]
        # The ratio and the time of line 35 are in no count.
        assert not any(f["line"] == 35 for f in result["findings"])

        # 5. Where else a missing number stands: at most three files, the cut said, the likeliest first.
        hints = {(f["line"], f["text"]): f["hint"] for f in result["findings"] if f["kind"] == "missing"}
        assert hints[(9, "88")] == "guides/pages/cells.csv, linked on line 25", hints
        assert hints[(9, "7")] == "" and hints[(26, "2")] == "", hints
        # h1 and h4 hold both missing numbers of line 37, so they come before h2 and h3, linked earlier.
        assert hints[(37, "909")] == ("guides/pages/h1.md, linked on line 36; guides/pages/h4.md, linked on line 36; "
                                      "guides/pages/h2.md, linked on line 36; and 1 more"), hints
        assert hints[(37, "808")] == "guides/pages/h1.md, linked on line 36; guides/pages/h4.md, linked on line 36", hints

        # 6. What a found number is worth, against the count made by hand.
        assert cgn.chance(result, sources) == WORTH, cgn.chance(result, sources)
        assert cgn.nudged(one("2.59"))["value"] == Decimal("2.50") and cgn.nudged(one("87"))["value"] == 88
        assert cgn.short(one("0.05")) and cgn.short(one("36%")) and not cgn.short(one("2.54")) and not cgn.short(one("254"))

        # 7. Command line: a report by default, exit 1 only with --strict, 2 for a page that is no file.
        def run(*a, at=root):
            return subprocess.run([sys.executable, "-I", str(TOOL), "--root", str(at), *a],
                                  capture_output=True, text=True, check=False, cwd=elsewhere)
        plain = run(str(guide))
        assert plain.returncode == 0 and "16 found, 2 found rounded, 8 not found" in plain.stdout, plain.stdout + plain.stderr
        assert "3 do not lead where they say, 4 lead to a folder or to a file that is not read, 1 lead to a file with more" in plain.stdout, plain.stdout
        assert "11 numbers or links to look at by hand" in plain.stdout, plain.stdout
        assert "line 9: 88 not on guides/pages/study.md  (but on guides/pages/cells.csv, linked on line 25)" in plain.stdout, plain.stdout
        assert "; and 1 more)" in plain.stdout, plain.stdout
        everything = run(str(guide), "--all").stdout
        assert "rounds to it" not in plain.stdout and "rounds to it" in everything
        assert "a folder, not read" not in plain.stdout and "line 23: link pages/: a folder, not read" in everything, everything
        worth = run(str(guide), "--chance").stdout
        assert "numbers of one or two digits: on a file linked on another line of the guide 4 of 82 (5%); still found with the last digit raised by one 1 of 14 (7%)" in worth, worth
        assert "numbers of three digits or more: on a file linked on another line of the guide 11 of 72 (15%); still found with the last digit raised by one 1 of 12 (8%)" in worth, worth
        assert run(str(guide), "--strict").returncode == 1
        assert run(str(root / "nothing.md")).returncode == 2
        # A folder and two pictures are no reason to fail: they lead where they say.
        clean = run(str(root / "guides" / "clean.md"), "--strict")
        assert clean.returncode == 0 and "0 do not lead where they say, 3 lead to a folder or to a file that is not read" in clean.stdout, clean.stdout

        # 8. The default pages come from the table under the index heading, also when its rows are indented.
        assert [p.name for p in cgn.default_pages(root)] == ["one-summary.md", "two-map.md"]
        assert [p.name for p in cgn.default_pages(top / "indented")] == ["one-summary.md", "two-map.md"]
        # No page from the index is no clean result: exit 2, also with --strict, and no report.
        for name, said in (("no-table", "links no page"), ("no-heading", "has no heading")):
            code, message = stopped(top / name)
            assert code == 2 and said in message, (name, code, message)
            refused = run("--strict", at=top / name)
            assert refused.returncode == 2 and said in refused.stderr and "pages," not in refused.stdout, (name, refused)

        # 9. Nothing was written, changed or removed: every file and folder is as before the runs.
        assert snapshot(top) == before, sorted(set(snapshot(top)) ^ set(before))

    print("All check_guide_numbers tests passed.")


if __name__ == "__main__":
    main()
