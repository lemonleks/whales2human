"""Offline tests for prior_studies.py, pr_snapshot.py and the options --plans and --prs. All texts are invented."""
from __future__ import annotations

import contextlib
import io
import json
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest import mock

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
import pr_snapshot  # noqa: E402
import prior_studies as ps  # noqa: E402
import prior_work_scan as pws  # noqa: E402

FILES = {
    "discoveries/README.md": "# Index of purple buoys\n",
    "discoveries/closing.md": "# A slowdown near the end\n\nT-11 · Long gaps come late.\n",
    "theories/current/tide-pace.md": "# Tide and pace\n\nT-21 · [Plan](../../experiments/tide-pace/plan.md)\n\nDoes the tide change the pace of clicks?\n",
    "theories/failed/moon.md": "# Moon phase\n\nT-31 · [Plan](../../experiments/lunar-plan.md) · Whales under a full moon.\n",
    "theories/failed/order.md": "# Order of forms\n\nT-41 · Which form comes first?\n",
    "experiments/tide-pace/plan.md": "# T-22 Plan for tide and pace\n\nCompare ebb and flood at one recorder.\n",
    "experiments/tide-pace/PLAN-2.md": "# Second plan\n\nThe same at slack water.\n",
    "experiments/lunar-plan.md": "# Plan\n\nIllumination of the lunar disc against hourly detections.\n",
    "experiments/purple-buoy/plan.md": "# Plan: purple buoys\n\nDo purple buoys keep recorders from drifting apart?\n",
    "experiments/purple-buoy/plan-2.md": "# Plan 2\n\nThe purple buoys again with a heavier anchor.\n",
    "experiments/purple-buoy/order-plan.md": "# Plan: sequence\n\nIn which sequence were anchors dropped?\n",
    "experiments/purple-buoy/README.md": "# Results on purple buoys\n",
    "experiments/purple-buoy/explanation.md": "# Not one of them\n",
}
PRS = [
    dict(number=71, title="[T-71] Kelp hides echoes", url="https://example.org/71", head="a" * 40, files=["experiments/kelp/plan.md"],
         plans=[dict(path="experiments/kelp/plan.md", text="# Plan: kelp\n\nDoes a kelp forest hide the seabed echo?\n")]),
    dict(number=72, title="[T-29] Tide and pace, a second look", url="https://example.org/72", head="b" * 40,
         files=["theories/current/tide-pace.md", "experiments/tide-pace/plan.md"],
         plans=[dict(path="experiments/tide-pace/plan.md", text="# T-22 Plan for tide and pace\n\nCompare ebb, flood and storm surge.\n")]),
    dict(number=73, title="Notes on\x1b[31m many\npages", url="https://example.org/73", head="c" * 40,
         files=["theories/failed/moon.md", "theories/failed/order.md"], plans=[]),
]
NOW = datetime(2026, 12, 31, 12, tzinfo=timezone.utc)


class Fixture(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = (Path(folder.name) / "repo").resolve()
        for name, text in FILES.items():
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        self.snap = self.root.parent / "open.json"
        self.save()

    def save(self, captured="2026-12-31T10:00:00Z", prs=PRS):
        self.snap.write_text(json.dumps(dict(repository="some/where", captured=captured, pull_requests=prs)), encoding="utf-8")

    def ask(self, query, plans=True, prs=True, top=3):
        return "\n".join(ps.report(self.root, query, top, plans, self.snap if prs is True else prs, NOW))


class Studies(Fixture):
    def test_a_study_with_only_a_plan_is_found_and_only_with_plans(self):
        self.assertIn("experiments/purple-buoy/plan.md", self.ask("do purple buoys keep recorders from drifting", prs=None).split("Top")[1].splitlines()[1])
        old = pws.query_prior_work(self.root, "purple buoys drifting anchors")[0]
        self.assertEqual(old, [])

    def test_a_partial_checkout_is_named(self):
        for args in (["init", "-q"], ["add", "."]):
            subprocess.run(["git", "-C", str(self.root), *args], check=True, capture_output=True)
        self.assertNotIn("not in this checkout", self.ask("purple buoys"))
        for name in ("experiments/purple-buoy/plan.md", "experiments/purple-buoy/plan-2.md", "experiments/purple-buoy/order-plan.md",
                     "experiments/purple-buoy/README.md", "theories/failed/moon.md"):
            (self.root / name).unlink()
        out = self.ask("purple buoys", prs=None)
        self.assertIn("NOT searched: 3 plans and 1 pages. Git lists them", out)
        self.assertIn("No match among studies with a plan and no page.", out)
        self.assertIn("NOT searched: 1 pages. Git lists them", self.ask("purple buoys", plans=False))

    def test_names_of_plans(self):
        for name in ("plan.md", "PLAN.md", "plan-2.md", "PLAN-2.md", "order-plan.md", "order_plan.md", "why-plan-2.md", "PLAN_50.md"):
            self.assertTrue(ps.is_plan(f"experiments/x/{name}"), name)
        for name in ("explanation.md", "plane.md", "planted.md", "plan.txt", "airplan.md", "README.md"):
            self.assertFalse(ps.is_plan(f"experiments/x/{name}"), name)
        self.assertFalse(ps.is_plan("tools/plan.md"))

    def test_page_plans_and_request_are_one_study(self):
        out = self.ask("tide and pace compare ebb flood storm surge", top=9)
        self.assertEqual(out.count("Tide and pace") + out.count("Plan for tide and pace") + out.count("Second plan"), 1)
        self.assertIn("open pull request #72 at bbbbbbbbbb: https://example.org/72", out)
        for name in ("theories/current/tide-pace.md", "experiments/tide-pace/plan.md", "experiments/tide-pace/PLAN-2.md"):
            self.assertIn(name, out)

    def test_different_ids_stay_visible(self):
        self.assertIn("its files give different IDs: T-21, T-22, T-29", self.ask("tide and pace"))
        self.assertNotIn("T-31, ", self.ask("illumination of the lunar disc", prs=None))

    def test_a_plan_goes_with_the_page_that_links_to_it(self):
        out = self.ask("illumination of the lunar disc", prs=None)
        self.assertIn("theories/failed/moon.md  |  Moon phase\n      same study: experiments/lunar-plan.md", out)

    def test_plans_of_one_folder(self):
        _, studies = ps.load(self.root, True, None)
        self.assertEqual(studies["experiments/purple-buoy/plan.md"]["files"], ["experiments/purple-buoy/plan-2.md", "experiments/purple-buoy/plan.md"])
        self.assertEqual(studies["experiments/purple-buoy/order-plan.md"]["files"], ["experiments/purple-buoy/order-plan.md"])
        self.assertEqual(studies["theories/failed/order.md"]["files"], ["theories/failed/order.md"])

    def test_the_text_of_a_plan_that_belongs_to_a_page_is_not_searched(self):
        """A known limit: "ebb" stands only in the plan of the tide page. The first lines have to say so."""
        out = self.ask("ebb", prs=None)
        self.assertIn("Searched: 4 pages, 3 plans without a page.\nText NOT searched: 3 plans that belong to a page.", out)
        self.assertIn("No match among studies with a page.", out)
        self.assertIn("No match among studies with a plan and no page.", out)
        self.assertNotIn("tide-pace", out)
        self.assertNotIn("Text NOT searched", self.ask("ebb", plans=False, prs=None))

    def test_no_file_is_in_two_studies(self):
        _, studies = ps.load(self.root, True, ps.read_snapshot(self.snap))
        files = [f for s in studies.values() for f in s["files"]]
        self.assertEqual(len(files), len(set(files)))
        self.assertEqual(sorted(p["number"] for s in studies.values() for p in s["prs"]), [71, 72, 73])

    def test_a_new_study_that_leaves_a_note_on_the_page_of_its_parent(self):
        self.save(prs=[dict(PRS[0], files=["experiments/kelp/plan.md", "theories/current/tide-pace.md"])])
        out = self.ask("does a kelp forest hide the seabed echo")
        self.assertIn("#71 experiments/kelp/plan.md  |  Plan: kelp", out.split("open pull requests on other studies")[1])
        self.assertNotIn("#71", self.ask("tide and pace", top=1).split("open pull requests on other studies")[0].split("Top 1")[1])

    def test_a_request_on_a_study_that_is_not_listed_above_is_still_shown(self):
        out = self.ask("storm surge", top=9)
        self.assertNotIn("tide-pace.md  |", out.split("open pull requests on other studies")[0])
        self.assertIn("#72 experiments/tide-pace/plan.md  |  T-22 Plan for tide and pace", out.split("open pull requests on other studies")[1])

    def test_the_list_of_pages_is_the_one_without_the_options(self):
        old, _, _ = pws.query_prior_work(self.root, "tide pace moon clicks", top_k=3)
        rows = self.ask("tide pace moon clicks").split("closest studies with a page")[1].split("\n\n")[0]
        self.assertEqual([h["path"] for h in old], [r.split("  ")[2] for r in rows.splitlines()[1:] if "tok=" in r])

    def test_the_query_leaves_out_its_own_study(self):
        out = self.ask("experiments/tide-pace/plan.md", top=20)
        self.assertIn("Left out as the study of the query itself: theories/current/tide-pace.md", out)
        self.assertNotIn("PLAN-2.md", out)

    def test_same_scores_as_the_old_search_on_pages(self):
        for query, short in (("tide and pace of clicks", True), ("which form comes first when whales click " * 8, False)):
            old, mode, _ = pws.query_prior_work(self.root, query, top_k=9)
            new = ps.rank(ps.words(ps.load(self.root, False, None)[0]), query, short)
            self.assertEqual([(h["path"], h["score"], h["shingle3"], h["token_score"]) for h in old],
                             [(h["study"], h["score"], h["shingle3"], h["token_score"]) for h in new])
            self.assertEqual(mode == pws.SHORT_MODE, short)


class Snapshots(Fixture):
    def test_an_open_plan_from_another_branch(self):
        self.assertFalse((self.root / "experiments/kelp").exists())
        out = self.ask("does a kelp forest hide the seabed echo")
        self.assertIn("#71 experiments/kelp/plan.md  |  Plan: kelp", out.split("Top")[1].splitlines()[1])
        self.assertIn("open pull request #71 at aaaaaaaaaa: https://example.org/71", out)

    def test_missing_snapshot_and_no_hit_read_differently(self):
        none = self.ask("slowdown", prs=None)
        gone = self.ask("slowdown", prs=self.root.parent / "gone.json")
        empty = self.ask("slowdown")
        self.assertIn("NOT searched, no snapshot given", none)
        self.assertIn("gone.json does not exist", gone)
        self.assertIn("Open pull requests: 3 of some/where searched, snapshot of 2026-12-31 10:00 UTC.", empty)
        self.assertIn("No match among open pull requests on other studies.", empty)
        self.assertNotIn("No match among open pull requests", none + gone)
        self.assertNotIn("requests: NOT searched", empty)

    def test_old_snapshot(self):
        self.assertNotIn("OLD", self.ask("tide"))
        self.save("2026-12-29T12:00:00Z")
        self.assertIn("OLD SNAPSHOT: 48 hours", self.ask("tide"))
        self.save("2027-01-02T12:00:00Z")
        self.assertIn("from the future", self.ask("tide"))

    def test_damaged_snapshot_stops(self):
        for text in ("{", "[]", '{"repository": "a/b", "captured": "2026-12-31T10:00:00", "pull_requests": []}',
                     '{"repository": "a/b", "captured": "2026-12-31T10:00:00Z", "pull_requests": [{"number": 1}]}'):
            self.snap.write_text(text, encoding="utf-8")
            with self.assertRaises(SystemExit):
                self.ask("tide")

    def test_a_title_cannot_draw_on_the_screen(self):
        out = self.ask("notes on many pages")
        self.assertIn("Notes on [31m many pages", out)
        self.assertNotIn("\x1b", out)

    def test_collector(self):
        asked = []

        def gh(*args):
            asked.append(args)
            if args[0] == "pr":
                return json.dumps([dict(number=5, title="[NEW] Kelp", url="https://example.org/5", headRefOid="d" * 40,
                                        files=[dict(path=p) for p in ("experiments/kelp/plan.md", "experiments/kelp/old-plan.md", "experiments/kelp/run.py", "LOG.md")])])
            if "old-plan" in args[-1]:
                raise RuntimeError("HTTP 404")
            return "# Plan: kelp\n"
        data, missing = pr_snapshot.snapshot("some/where", gh)
        self.assertEqual(data["pull_requests"][0]["plans"], [dict(path="experiments/kelp/plan.md", text="# Plan: kelp\n")])
        self.assertEqual(missing, ["#5 experiments/kelp/old-plan.md: HTTP 404"])
        self.assertFalse(any("run.py" in " ".join(a) for a in asked))
        self.snap.write_text(json.dumps(data), encoding="utf-8")
        out = self.ask("plan about kelp")
        self.assertIn("#5 experiments/kelp/plan.md", out)
        self.assertIn("INCOMPLETE SNAPSHOT: 1 items could not be read, first #5 experiments/kelp/old-plan.md: HTTP 404", out)

    def test_a_plan_that_is_too_long_is_cut_and_named(self):
        def gh(*args):
            if args[0] == "pr":
                return json.dumps([dict(number=5, title="Kelp", url="https://example.org/5", headRefOid="d" * 40,
                                        files=[dict(path=f"experiments/{n}/plan.md") for n in ("gone", "just", "long")])])
            if "gone" in args[-1]:
                raise RuntimeError("HTTP 404")
            return "kelp " * 4 + ("" if "just" in args[-1] else "walrus")
        with mock.patch.object(pr_snapshot, "LONGEST", 20):
            data, _ = pr_snapshot.snapshot("some/where", gh)
        self.assertEqual([len(p["text"]) for p in data["pull_requests"][0]["plans"]], [20, 20])
        self.assertEqual(data["cut"], ["#5 experiments/long/plan.md"])
        self.snap.write_text(json.dumps(data), encoding="utf-8")
        out = self.ask("walrus")
        self.assertIn("INCOMPLETE SNAPSHOT: 1 items could not be read, first #5 experiments/gone/plan.md", out)
        self.assertIn("INCOMPLETE SNAPSHOT: 1 plans are too long and were cut, the rest of them is not searched, first #5 experiments/long/plan.md", out)
        self.assertNotIn("INCOMPLETE", self.ask("walrus", prs=None))

    def test_a_dropped_connection_is_tried_again_and_saves_nothing(self):
        def ends(*results):
            return mock.patch.object(pr_snapshot.subprocess, "run", side_effect=list(results))
        bad = lambda why: subprocess.CompletedProcess([], 1, "", why + "\n")
        good = subprocess.CompletedProcess([], 0, "[]", "")
        with ends(bad("read: operation timed out"), subprocess.TimeoutExpired("gh", 90), good) as run:
            self.assertEqual((pr_snapshot.gh("x"), run.call_count), ("[]", 3))
        with ends(bad("gh: Not Found (HTTP 404)"), good) as run, self.assertRaises(RuntimeError):
            pr_snapshot.gh("x")
        self.assertEqual(run.call_count, 1)
        out = self.root.parent / "new.json"
        with ends(*[bad("read: operation timed out")] * 3), self.assertRaises(SystemExit):
            pr_snapshot.main([str(out)])
        self.assertFalse(out.exists())

    def test_collector_keeps_the_snapshot_out_of_the_repository(self):
        with mock.patch.object(pr_snapshot, "gh", side_effect=AssertionError("asked GitHub")), \
                contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            pr_snapshot.main([str(TOOLS / "open.json")])


class CommandLine(Fixture):
    def run_tool(self, *args):
        return subprocess.run([sys.executable, "-I", str(TOOLS / "prior_work_scan.py"), "--root", str(self.root), *args],
                              cwd=self.root.parent, capture_output=True, text=True, encoding="utf-8", check=False)

    def test_options(self):
        new = self.run_tool("--query", "purple buoys", "--plans", "--prs", "open.json")
        self.assertEqual(new.returncode, 0, new.stderr)
        self.assertIn("Searched: 4 pages, 3 plans without a page.", new.stdout)
        self.assertIn("experiments/purple-buoy/plan.md", new.stdout)
        self.assertEqual(self.run_tool("--plans").returncode, 2)

    def test_without_the_options_nothing_changes(self):
        """The whole output of the program as it was before the options, at 7114388b01."""
        self.assertEqual(self.run_tool("--query", "tide pace moon clicks").stdout, """\
Top 2 closest prior studies (0.5*3-gram containment + 0.5*IDF-weighted token containment):
  0.3750 (3g=0.0000, tok=0.7500)  theories/current/tide-pace.md  |  Tide and pace
  0.1250 (3g=0.0000, tok=0.2500)  theories/failed/moon.md  |  Moon phase
""")
        self.assertEqual(self.run_tool("--query", "theories/current/tide-pace.md").stdout, """\
Top 2 closest prior studies (0.7*3-gram Jaccard + 0.3*token Jaccard):
  0.0600 (3g=0.0000, tok=0.2000)  theories/failed/moon.md  |  Moon phase
  0.0200 (3g=0.0000, tok=0.0667)  theories/failed/order.md  |  Order of forms
""")


if __name__ == "__main__":
    unittest.main()
