"""Offline checks for the post-merge report."""

import importlib.util
import json
import subprocess
import unittest
from pathlib import Path
from unittest.mock import patch

spec = importlib.util.spec_from_file_location(
    "post_merge", Path(__file__).with_name("post_merge.py")
)
pm = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pm)

SINCE = "2026-12-29T00:00:00Z"
MERGE = "2026-12-28T22:00:00Z"
AFTER = "2026-12-29T09:37:56Z"
URL = pm.WEB + "/pull/2698#issuecomment-8181183293"
ORIGINAL = (2698, MERGE, "closed", None)


class Comments(unittest.TestCase):
    def test_exact_backlinks_are_hints_even_when_closed(self):
        items = [
            ORIGINAL,
            (4913, None, "open", f"[example]({URL}) {URL}"),
            (4958, None, "closed", URL),
            (5000, None, "open", URL + "0"),
        ]
        rows = pm.review(SINCE, [(URL, AFTER)] * 2, items)
        self.assertEqual(
            rows, [(AFTER, 2698, "issuecomment-8181183293", [(4913, "open"), (4958, "closed")])]
        )
        self.assertIn(URL, pm.report(SINCE, rows))

    def test_reject_premerge_edits_and_timestamp_ties(self):
        for created in (SINCE, AFTER):
            self.assertEqual(pm.review(SINCE, [(URL, created)], [(2698, AFTER, "closed", "")]), [])

    def test_only_merged_pulls(self):
        for state in ("closed", "open"):
            self.assertEqual(pm.review(SINCE, [(URL, AFTER)], [(2698, None, state, "")]), [])

    def test_window_on_creation_time(self):
        self.assertFalse(pm.review(SINCE, [(URL, "2026-12-28T23:59:59Z")], [ORIGINAL]))
        self.assertTrue(pm.review(SINCE, [(URL, SINCE)], [ORIGINAL]))

    def test_inline_and_conversation_links_stay_separate(self):
        url = pm.WEB + "/pull/2698#discussion_r8181183293"
        rows = pm.review(
            SINCE,
            [(url, SINCE), (URL, AFTER)],
            [ORIGINAL, (8, None, "open", url.replace("#", "/files#"))],
        )
        self.assertEqual([r[3] for r in rows], [[(8, "open")], []])
        self.assertIn("inline", pm.report(SINCE, rows))

    def test_omit_untrusted_text_and_other_repositories(self):
        bad = URL.replace(pm.REPO, "other/repo")
        rows = pm.review(
            SINCE,
            [(bad, AFTER), (URL, AFTER), (URL + "](malicious)", AFTER)],
            [ORIGINAL, (5, None, "open", bad + " @someone " + URL.split("#")[0])],
        )
        self.assertEqual(len(rows), 1)
        text = pm.report(SINCE, rows)
        self.assertIn("Check", text)
        self.assertNotIn("@someone", text)
        self.assertNotIn("other/repo", text)
        self.assertNotIn("[#5]", text)

    @patch.object(pm.subprocess, "run")
    def test_paginated_reads_for_both_comment_feeds_and_all_states(self, run):
        def page(*rows):
            return subprocess.CompletedProcess(
                [], 0, stdout="".join(json.dumps(r) + "\n" for r in rows)
            )

        run.side_effect = [page([URL, AFTER]), page(), page(ORIGINAL, [4913, None, "open", URL])]
        self.assertEqual(pm.collect(SINCE)[0][3], [(4913, "open")])
        for call, endpoint in zip(
            run.call_args_list, ("issues/comments?", "pulls/comments?", "issues?state=all&")
        ):
            cmd = call.args[0]
            self.assertIn("--paginate", cmd)
            self.assertIn(endpoint + "since=2026-12-28T23:59:59Z", " ".join(cmd))
            self.assertTrue(call.kwargs["check"])

    @patch.object(pm.subprocess, "run", side_effect=subprocess.CalledProcessError(1, ["gh"]))
    def test_api_failure_cannot_look_like_empty_queue(self, run):
        with self.assertRaises(subprocess.CalledProcessError):
            pm.collect(SINCE)


if __name__ == "__main__":
    unittest.main()
