"""Offline stdlib unit tests for tools/prior_work_scan.py."""
from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

TOOL = Path(__file__).resolve().with_name("prior_work_scan.py")
sys.path.insert(0, str(Path(__file__).resolve().parent))
import prior_work_scan as pws


class PriorWorkScanTests(unittest.TestCase):
    def _make_repo(self, tmp: Path) -> Path:
        for d in ("discoveries", "theories/current", "theories/failed", "experiments"):
            (tmp / d).mkdir(parents=True, exist_ok=True)
        (tmp / "discoveries/README.md").write_text("# Index\n", encoding="utf-8")
        (tmp / "discoveries/closing.md").write_text(
            "# A slowdown near the end\n\nIn fast sequences, a long gap from click nine onward often leaves at most two more clicks.\n",
            encoding="utf-8",
        )
        (tmp / "theories/current/dive-intention.md").write_text(
            "# Dive intentions\n\nDoes a fast five-click opening predict a deep dive by the listening sperm whale?\n",
            encoding="utf-8",
        )
        (tmp / "theories/failed/monterey-codas.md").write_text(
            "# Monterey codas\n\nQuiet Monterey Bay samples show no excess of coda-like patterns over shuffled controls.\n",
            encoding="utf-8",
        )
        (tmp / "theories/failed/tempo-mismatch.md").write_text(
            "# Tempo mismatch\n\nDoes a tempo mismatch within five seconds predict a reply in sperm whale codas?\n",
            encoding="utf-8",
        )
        (tmp / "experiments/a.py").write_text(
            "def load(p):\n    rows = []\n    for x in open(p):\n        rows.append(x.strip())\n    return rows\n\ndef score(rows):\n    return len(rows)\n",
            encoding="utf-8",
        )
        (tmp / "experiments/b.py").write_text(
            "def load(p):\n    rows = []\n    for x in open(p):\n        rows.append(x.strip())\n    return rows\n\ndef other():\n    return 42\n",
            encoding="utf-8",
        )
        return tmp

    def test_query_finds_closest_study_and_excludes_readme(self):
        with tempfile.TemporaryDirectory() as td:
            root = self._make_repo(Path(td))
            hits, mode, _ties = pws.query_prior_work(root, "fast five-click opening predict deep dive listening sperm whale", top_k=5)
            self.assertTrue(hits)
            self.assertIn("IDF", mode)
            self.assertEqual(hits[0]["path"], "theories/current/dive-intention.md")
            self.assertFalse(any(h["path"].endswith("README.md") for h in hits))

    def test_query_idf_prefers_rare_terms(self):
        with tempfile.TemporaryDirectory() as td:
            root = self._make_repo(Path(td))
            hits, _mode, _ties = pws.query_prior_work(root, "sperm whale tempo mismatch", top_k=5)
            self.assertEqual(hits[0]["path"], "theories/failed/tempo-mismatch.md")

    def test_query_from_file_excludes_self(self):
        with tempfile.TemporaryDirectory() as td:
            root = self._make_repo(Path(td))
            q = root / "theories/current/dive-intention.md"
            hits, mode, _ties = pws.query_prior_work(root, str(q), top_k=5)
            self.assertIn("Jaccard", mode)
            self.assertFalse(any(h["path"] == "theories/current/dive-intention.md" for h in hits))

    def test_long_query_does_not_raise_oserror(self):
        with tempfile.TemporaryDirectory() as td:
            root = self._make_repo(Path(td))
            long_q = ("deep dive listening sperm whale opening clicks " * 12).strip()
            self.assertGreater(len(long_q), 400)
            hits, _mode, _ties = pws.query_prior_work(root, long_q, top_k=3)
            self.assertTrue(hits)
            self.assertEqual(hits[0]["path"], "theories/current/dive-intention.md")

    def test_stdlib_clone_scan_and_missing_against_fails(self):
        with tempfile.TemporaryDirectory() as td:
            root = self._make_repo(Path(td))
            hits = pws.stdlib_clone_scan(root / "experiments/a.py", root / "experiments", threshold=0.2)
            self.assertEqual(len(hits), 1)
            self.assertTrue(hits[0]["file"].endswith("b.py"))
            with self.assertRaises(SystemExit):
                pws.stdlib_clone_scan(root / "experiments/a.py", root / "does-not-exist", threshold=0.2)

    def test_stdlib_clone_scan_opens_no_link_that_leads_out(self):
        with tempfile.TemporaryDirectory() as td, tempfile.TemporaryDirectory() as far:
            root = self._make_repo(Path(td))
            text = (root / "experiments/b.py").read_text(encoding="utf-8")
            Path(far, "secret.py").write_text(text, encoding="utf-8")
            (root / "aside.py").write_text(text, encoding="utf-8")
            try:
                (root / "experiments/link.py").symlink_to(Path(far, "secret.py"))
                (root / "experiments/up.py").symlink_to(root / "aside.py")
                (root / "experiments/ring.py").symlink_to(root / "experiments/ring.py")
                (root / "experiments/gone.py").symlink_to(root / "experiments/not-there.py")
                (root / "experiments/same.py").symlink_to(root / "experiments/b.py")
            except OSError:
                self.skipTest("no links here")
            with mock.patch.object(pws, "_norm_lines", wraps=pws._norm_lines) as read:
                hits = pws.stdlib_clone_scan(root / "experiments/a.py", root / "experiments", threshold=0.2)
            self.assertEqual(sorted(Path(c.args[0]).name for c in read.call_args_list), ["a.py", "b.py", "same.py"])
            self.assertEqual([Path(h["file"]).name for h in hits], ["b.py", "same.py"])
            named = pws.stdlib_clone_scan(root / "experiments/a.py", root / "experiments/link.py", threshold=0.2)
            self.assertEqual(len(named), 1)         # a link that the user names is meant

    def test_a_partial_checkout_is_named(self):
        def git(*args):
            subprocess.run(["git", "-C", str(root), "-c", "user.name=x", "-c", "user.email=x", "-c", "commit.gpgsign=false", *args], check=True, capture_output=True)

        def ask(*args):
            return subprocess.run([sys.executable, "-I", str(TOOL), "--root", str(root), *args], capture_output=True, text=True, check=True).stdout
        with tempfile.TemporaryDirectory() as td:
            root = self._make_repo(Path(td))
            (root / "experiments/deep").mkdir()
            (root / "experiments/deep/c.py").write_text("x = 1\n", encoding="utf-8")
            query, clones = ("--query", "dive intentions of a listening whale"), ("--clones", str(root / "experiments/a.py"))
            before = ask(*query), ask(*clones)                       # no git here: as it was
            git("init", "-q")
            git("add", ".")
            git("commit", "-q", "-m", "all")
            self.assertEqual((ask(*query), ask(*clones)), before)    # nothing is missing: as it was
            self.assertNotIn("NOT searched", "".join(before))
            git("config", "core.sparseCheckout", "true")
            (root / ".git/info").mkdir(exist_ok=True)
            (root / ".git/info/sparse-checkout").write_text("/*\n!/theories/failed/\n!/experiments/deep/\n", encoding="utf-8")
            git("read-tree", "-mu", "HEAD")
            self.assertFalse((root / "theories/failed/tempo-mismatch.md").exists())
            line = "NOT searched: {}. Git lists them, but they are not in this checkout. See git sparse-checkout list.\n"
            self.assertTrue(ask(*query).startswith(line.format("2 pages")))
            self.assertTrue(ask(*clones).startswith(line.format("1 programs")))
            (root / "experiments/b.py").unlink()                     # removed by hand counts too
            self.assertTrue(ask(*clones).startswith(line.format("2 programs")))
            with mock.patch.object(pws.subprocess, "run", side_effect=FileNotFoundError):
                self.assertEqual(pws.absent(root, pws.is_page), 0)

    def test_cli_query_relative_path_out_of_tree(self):
        with tempfile.TemporaryDirectory() as td_repo, tempfile.TemporaryDirectory() as td_other:
            root = self._make_repo(Path(td_repo))
            proc = subprocess.run(
                [
                    sys.executable,
                    "-I",
                    str(TOOL),
                    "--root",
                    str(root),
                    "--query",
                    "theories/current/dive-intention.md",
                    "--top",
                    "5",
                ],
                cwd=td_other,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stderr)
            self.assertIn("Jaccard", proc.stdout)
            self.assertNotIn("theories/current/dive-intention.md", proc.stdout)
            self.assertIn("theories/failed/tempo-mismatch.md", proc.stdout)

    def test_cli_clones_relative_paths_out_of_tree(self):
        with tempfile.TemporaryDirectory() as td_repo, tempfile.TemporaryDirectory() as td_other:
            root = self._make_repo(Path(td_repo))
            other = Path(td_other)

            # Default --against should resolve to <root>/experiments even when CWD has a decoy experiments/.
            (other / "experiments").mkdir()
            (other / "experiments/decoy.py").write_text(
                (root / "experiments/a.py").read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            proc = subprocess.run(
                [
                    sys.executable,
                    "-I",
                    str(TOOL),
                    "--root",
                    str(root),
                    "--clones",
                    "experiments/a.py",
                    "--threshold",
                    "0.2",
                ],
                cwd=td_other,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, msg=proc.stderr)
            self.assertIn("(1 shown)", proc.stdout)
            self.assertIn("b.py", proc.stdout)
            self.assertNotIn("decoy.py", proc.stdout)

            # Explicit relative --against should also resolve against <root> when not in CWD.
            proc_explicit = subprocess.run(
                [
                    sys.executable,
                    "-I",
                    str(TOOL),
                    "--root",
                    str(root),
                    "--clones",
                    "experiments/a.py",
                    "--against",
                    "experiments/b.py",
                    "--threshold",
                    "0.2",
                ],
                cwd=td_other,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc_explicit.returncode, 0, msg=proc_explicit.stderr)
            self.assertIn("(1 shown)", proc_explicit.stdout)
            self.assertIn("b.py", proc_explicit.stdout)

            # A local draft script in CWD should still be found in CWD and compared against <root>/experiments.
            (other / "local_draft.py").write_text(
                (root / "experiments/a.py").read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            proc_local = subprocess.run(
                [
                    sys.executable,
                    "-I",
                    str(TOOL),
                    "--root",
                    str(root),
                    "--clones",
                    "local_draft.py",
                    "--threshold",
                    "0.2",
                ],
                cwd=td_other,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc_local.returncode, 0, msg=proc_local.stderr)
            self.assertIn("(2 shown)", proc_local.stdout)
            self.assertIn("a.py", proc_local.stdout)
            self.assertIn("b.py", proc_local.stdout)


if __name__ == "__main__":
    unittest.main()
