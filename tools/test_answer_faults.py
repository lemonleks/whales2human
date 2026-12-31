"""Offline tests of tools/answer_faults.py: python3 -I tools/test_answer_faults.py"""
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from answer_faults import answered, changed, tables, unanswered, used  # noqa: E402
from known_faults import load  # noqa: E402

A, B = "a" * 64, "b" * 64
KNOWN = tables(f"{A}  S1/calls.csv\n{B}  S2X/calls.csv\n{'c' * 64}  other/readme.txt\n")
ROWS = [{"id": "two-dates", "sources": "S1 S3"}, {"id": "twice", "sources": "S2X"}]


def ids(text):
    return [r["id"] for r in unanswered(text, ROWS, KNOWN)]


class Answers(unittest.TestCase):
    def test_a_table_is_known_by_name_or_fingerprint(self):
        self.assertEqual(used("open('calls.csv')", KNOWN), {"S1", "S2X"})
        self.assertEqual(used(f"PIN = '{A}'", KNOWN), {"S1"})
        self.assertEqual(used("open('readme.txt')", KNOWN), set())

    def test_only_faults_of_the_named_tables_are_asked(self):
        self.assertEqual(ids(f"'{A}'"), ["two-dates"])
        self.assertEqual(ids("print(1)"), [])

    def test_an_answer_needs_a_comment_line_with_four_words(self):
        for line, good in (("# fault two-dates: dates are parsed before grouping", True), ("    # fault two-dates: dates are parsed first", True),
                           ("# fault two-dates: ok", False), ("# fault two-dates:", False), ("fault two-dates: dates are parsed before", False),
                           ("# fault two-dates-more: dates are parsed before grouping", False),
                           ("# fault two-dates:\nand then four more words", False)):
            self.assertEqual(answered("two-dates", f"x = 1\n{line}\n"), good, line)

    def test_the_real_list_asks_about_the_dominica_table(self):
        known = tables((ROOT / "experiments/inputs.sha256").read_text(encoding="utf-8"))
        asked = [r["id"] for r in unanswered("open('DominicaCodas.csv')", load(), known)]
        self.assertTrue(asked)
        text = "open('DominicaCodas.csv')\n" + "".join(f"# fault {i}: looked at and handled here\n" for i in asked)
        self.assertEqual(unanswered(text, load(), known), [])

    def test_new_edited_and_renamed_programs_of_a_branch(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)

            def git(*a):
                subprocess.run(["git", "-C", folder, "-c", "user.name=t", "-c", "user.email=t@example.org", "-c", "commit.gpgsign=false", *a],
                               check=True, capture_output=True)

            def write(name, text):
                (root / name).parent.mkdir(parents=True, exist_ok=True)
                (root / name).write_text(text)

            git("init", "-b", "main")
            for name in ("old", "edited", "gone"):
                write(f"experiments/{name}.py", f"{name} = 1\n")
            write("experiments/original.py", "data = open('calls.csv')\nprint(data.read())\n")
            git("add", "."), git("commit", "-m", "1"), git("checkout", "-b", "mine")
            git("mv", "experiments/original.py", "experiments/moved.py")
            write("experiments/moved.py", "data = open('calls.csv')\nprint(data.read())\ndata.close()\n")
            write("experiments/edited.py", "edited = 2\n")
            write("experiments/x/new.py", "new = 1\n")
            write("experiments/x/test_new.py", "")
            write("experiments/x/page.md", "text")
            write("tools/tool.py", "")
            (root / "experiments/gone.py").unlink()
            git("add", "-A"), git("commit", "-m", "2")
            self.assertEqual(sorted(p.name for p in changed("main", root)), ["edited.py", "moved.py", "new.py"])


if __name__ == "__main__":
    unittest.main()
