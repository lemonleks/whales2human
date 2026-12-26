"""Tests for relations.py. python3 -I tools/test_relations.py"""

import contextlib
import importlib.util
import io
import tempfile
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location("relations", Path(__file__).with_name("relations.py"))
r = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r)

FULL = {
    "Data": "[S06](../../SOURCES.md)", "For": "keepers of tags", "They say": "[missing](https://a.example)", "You can now": "see it", "Look here first": "Function: x",
    "Check it yourself": "run it", "One question": "keep it?", "Found by": "@finder", "Made by": "@Maker, 2027-01-02", "Way": "Program: tagtools, then archive: Dryad",
}  # fmt: skip


class Relations(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.root = Path(t.name)

    def write(self, name, words):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(words, encoding="utf-8")

    def offer(self, name="tags/faults", small="", **lines):
        table = {k: "" for k in r.LINES} | FULL | lines
        self.write(f"relations/{name}.md", "\n".join(["# T", "| | |", "| --- | --- |", *(f"| {k} | {v} |" for k, v in table.items()), "", small]) + "\n")
        return r.Offer(self.root, self.root / f"relations/{name}.md")

    def say(self, word, who, more="How I did it.", name="tags/faults"):
        self.write(f"relations/{name}/{'check' if 'old' in word else 'read'}-{who}.md", f"**{word}.** @{who}, 2027-01-03\n\n{more}\n")

    def steps(self, **lines):
        return [step for step, _ in self.offer(**lines).steps()]

    def run_tool(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = r.main(list(args), self.root)
        return code, out.getvalue()

    def test_what_is_open_follows_from_what_is_there(self):
        for lines, want in (
            ({"They say": "", "You can now": ""}, ["scout"]),
            ({"You can now": ""}, ["choose"]),
            ({"Made by": ""}, ["make"]),
            ({"Made by": "", "Way": ""}, ["make", "way"]),
            ({}, ["read", "check"]),
            ({"One question": "", "Way": ""}, ["ask", "read", "check", "way"]),
        ):
            self.assertEqual(self.steps(**lines), want)

    def test_ready_needs_three_people(self):
        self.say("Holds", "maker")
        self.say("Clear", "maker")
        self.assertEqual(self.steps(), ["read", "check"])  # nobody judges what he made
        self.say("Holds", "b")
        self.say("Clear", "b")
        self.assertEqual(self.steps(), ["read"])  # nor reads cold what he checked
        self.say("Clear", "c")
        self.assertTrue(self.offer().ready())
        self.assertIn("READY     relations/tags/faults.md: a person looks whether", self.run_tool()[1])
        self.assertEqual(self.steps(**{"Made by": "@maker, 2027-01-05"}), ["read", "check"])  # they saw the old version

    def test_an_objection_stands_until_somebody_else_has_looked_again(self):
        for no, kind, yes in (("Does not hold", "check", "Holds"), ("Not clear", "read", "Clear")):
            with self.subTest(no):
                self.say("Holds", "b")
                self.say("Clear", "c")
                self.say(no, "d")
                self.assertEqual(self.offer().steps(), [("mend", f"{kind}-d.md")])
                self.say(yes, "f", f"**Settled.** {kind}-d.md")
                self.assertEqual(self.steps(), ["mend"])  # nothing was mended
                (self.root / f"relations/tags/faults/{kind}-f.md").unlink()
                self.say(no, "d", "**Mended.** @e, 2027-01-03: the title names it")
                self.assertEqual(self.steps(), ["again"])
                self.say(yes, "e", f"**Settled.** {kind}-d.md")
                self.say(yes, "f", f"I have not looked at {kind}-d.md")
                self.assertEqual(self.steps(), ["again"])  # who mended it cannot settle it
                self.offer(Offered="2027-01-05")
                self.assertIn("still objects", self.run_tool("check")[1])
                self.offer()
                self.say(yes, "f", f"**Settled.** {kind}-d.md")
                self.assertTrue(self.offer().ready())
                for p in (self.root / "relations/tags/faults").iterdir():
                    p.unlink()

    def test_one_voice_and_a_no_holds_for_all(self):
        for name in ("tags/clocks", "whales/north"):
            self.say("Holds", "b", name=name)
            self.say("Clear", "c", name=name)
            self.offer(name)
        self.offer(Offered="2027-01-05 @d")
        self.assertIn("relations/tags/clocks.md: waits, relations/tags/faults.md is with this team", self.run_tool()[1])
        self.offer(**{"Offered": "2027-01-05 @d", "Came of it": "Used: in their program"})
        self.assertNotIn("waits", self.run_tool()[1])
        self.offer(**{"Offered": "2027-01-05 @d", "Came of it": "Declined"})
        self.assertNotIn("tags/", self.run_tool()[1])
        self.assertIn("READY     relations/whales/north.md", self.run_tool()[1])

    def test_what_a_team_asked_for_comes_first(self):
        self.offer()
        self.offer("codas/question", **{"They say": "[how many?](https://github.com/DenisSergeevitch/whales2human/issues/9)", "Look here first": ""})
        first = self.run_tool()[1].split("\n")[0]
        self.assertIn("make   relations/codas/question.md, a team has asked for it", first)

    def test_the_cold_reader_does_not_see_the_answer(self):
        self.offer()
        out = self.run_tool("cold", "relations/tags/faults.md")[1]
        for shown in ("Function: x", "run it", "keep it?"):
            self.assertIn(shown, out)
        self.assertNotIn("see it", out)

    def test_steps_for_a_source_or_for_a_plan_that_names_it(self):
        self.offer("tags/faults")
        self.offer("codas/twice", Data="[S060](../../SOURCES.md)")
        self.write("plan.md", "We use S06 and no other.")
        for what in ("S06", "plan.md"):
            out = self.run_tool(what)[1]
            self.assertIn("tags/faults", out)
            self.assertNotIn("codas/twice", out)

    def test_check_names_what_is_not_in_order(self):
        self.write("relations/tags/list.csv", "a")
        self.offer(**{"Look here first": "Corrected list: [these](list.csv)"})
        self.assertEqual(self.run_tool("check"), (False, "1 offers, all in order\n"))
        for lines, word in (
            ({"Offered": "2027-01-05"}, "not checked by a second"),
            ({"They say": "it is missing"}, "no link"),
            ({"For": ""}, "'For' is empty"),
            ({"Made by": "@maker"}, "no date"),
            ({"Way": "Archive: someone@uni.example"}, "mail address"),
            ({"Came of it": "they wrote"}, "begins with one of"),
            ({"Look here first": "Corrected list: [these](#the-list)"}, "a thing of its own"),
            ({"Look here first": "Corrected list: [these](faults.md#the-list)"}, "a thing of its own"),
            ({"Look here first": "Corrected list: [these](lost.csv)"}, "a thing of its own"),
        ):
            self.offer(**lines)
            code, out = self.run_tool("check")
            self.assertTrue(code)
            self.assertIn(word, out)
        self.offer()
        self.write("relations/tags/faults/check-b.md", "It holds, I think")
        self.assertIn("check-b.md: must be", self.run_tool("check")[1])

    def test_use_counts_the_owner_of_a_record_and_his_pull_request_only(self):
        pull = "[#{0}](https://github.com/o/r/pull/{0})".format
        rows = (f"| 2026-12-21 | @a · {pull(1)} (plan @c · {pull(2)}) | T | Reuse S06 |", f"| 2026-12-22 | @a · {pull(3)}, replaces {pull(4)} | T | S06 |",
                f"| 2026-12-23 | @b · {pull(5)} | T | S060 |", "| 2026-12-23 | @o · launch | T | S06 |")  # fmt: skip
        self.write("SOURCES.md", "## S06 Tags\n\n## S060 Other\n\n## Use log\n\n" + "\n".join(rows) + "\n\n## Next\n")
        self.write("tools/known-faults.csv", "sources,fault,do,evidence,found_by\nS060,skips,leave out,p,@x\n")
        self.write("discoveries/one.md", "S06")
        self.offer()
        out = self.run_tool("use", "S06")[1]
        self.assertIn("S06: 2 pull requests by 1 people name it in the use log, 2026-12-21 to 2026-12-22", out)
        self.assertIn("discoveries/one.md", out)
        self.assertIn("S060: named by 1 pull requests, 1 known faults, no offer. First: skips", self.run_tool("seeds")[1])


if __name__ == "__main__":
    unittest.main()
