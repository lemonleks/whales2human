"""Offline tests for borrowed_faults.py. The programs are invented, or stand in tools/answer-faults-trial. None of them is run."""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
import borrowed_faults as bf  # noqa: E402

TRIAL = TOOLS / "answer-faults-trial"
LAST = "Your code does not name the columns of these."
S19A = "dswp-2014-2016-retagged-maor-2025.csv"
FRAME = """import argparse
import csv
import json
import sys
parser = argparse.ArgumentParser()
parser.add_argument("table")
parser.add_argument("--out")
args = parser.parse_args()
"""
OPENED, WATCH = [], [False]


def note(event, args):
    """Python calls this before it opens a file or lists a folder, whoever asks for it."""
    if WATCH[0] and event in ("open", "os.scandir", "os.listdir"):
        OPENED.append(args[0])


sys.addaudithook(note)


class Borrowed(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.dir = Path(folder.name).resolve()
        (self.dir / "old").mkdir()

    def write(self, name, text):
        path = self.dir / name
        path.write_text(text, encoding="utf-8")
        return path

    def ask(self, path, parent=None, source=(), against=None, folder=()):
        text = Path(path).read_text(encoding="utf-8")
        args = argparse.Namespace(parent=str(parent) if parent else None, source=list(source), against=against or self.dir / "old", folder=list(folder))
        OPENED.clear()
        WATCH[0] = True
        try:
            return "\n".join(bf.report(Path(path).resolve(), bf.Program(text), args))
        finally:
            WATCH[0] = False
            self.opened = {os.path.realpath(p) for p in OPENED if isinstance(p, (str, os.PathLike))}

    def test_a_faulty_variant_is_asked_about_both_planted_faults(self):
        out = self.ask(TRIAL / "without-1.py", TRIAL / "start.py")
        self.assertIn("coda-two-dates, line 13 (borrowed)", out)
        self.assertIn("\n  coda-second-tag\n", out)
        self.assertNotIn("Your answer", out)

    def test_the_parent_is_found_without_being_named(self):
        self.write("old/start.py", (TRIAL / "start.py").read_text(encoding="utf-8"))
        self.write("old/other.py", "x = 1\ny = 2\nz = 3\n" * 3)
        out = self.ask(TRIAL / "without-1.py")
        self.assertIn("That is a lead and no proof", out)
        self.assertIn("old/start.py: your lines", out)
        self.assertNotIn("other.py", out)

    def test_programs_missing_from_a_partial_checkout_are_named(self):
        gone = self.write("old/start.py", (TRIAL / "start.py").read_text(encoding="utf-8"))
        self.write("old/other.py", "x = 1\n")
        for args in (["init", "-q"], ["add", "old"]):
            subprocess.run(["git", "-C", str(self.dir), *args], check=True, capture_output=True)
        self.assertNotIn("NOT searched", self.ask(TRIAL / "without-1.py"))
        gone.unlink()
        out = self.ask(TRIAL / "without-1.py")
        self.assertIn("NOT searched: 1 programs. Git lists them", out)
        self.assertLess(out.index("NOT searched"), out.index("Parent: unknown"))
        self.assertNotIn("NOT searched", self.ask(TRIAL / "without-1.py", TRIAL / "start.py"))       # the parent is named

    def test_the_program_is_not_its_own_parent(self):
        mine = self.write("old/mine.py", (TRIAL / "start.py").read_text(encoding="utf-8"))
        self.assertIn("Parent: unknown", self.ask(mine))

    def test_a_corrected_variant_shows_its_own_answers(self):
        out = self.ask(TRIAL / "with-1.py", TRIAL / "start.py")
        self.assertIn("Your answer: Hebrew month names become numbers before grouping, so one day counts once.", out)
        self.assertNotIn("word for word", out)
        self.assertNotIn("error", out.lower().replace("take its error", ""))

    def test_answers_that_were_copied_are_no_evidence(self):
        mine = self.write("mine.py", (TRIAL / "with-1.py").read_text(encoding="utf-8").replace("CLICKS = 5", "CLICKS = 7"))
        out = self.ask(mine, TRIAL / "with-1.py")
        line = next(x for x in out.splitlines() if "word for word" in x)
        self.assertIn("no evidence for your program", line)
        self.assertIn("coda-two-dates", line)

    def test_a_program_written_from_nothing(self):
        mine = self.write("mine.py", f'import csv\nrows = list(csv.DictReader(open("{S19A}")))\nprint(len({{r["Date"] for r in rows}}))\n')
        out = self.ask(mine)
        self.assertIn("Parent: unknown", out)
        self.assertIn(f"S19A: your code names {S19A}", out)
        self.assertIn("coda-two-dates, line 3\n", out)
        self.assertIn("  coda-ipi-of-others\n", out.split(LAST)[1])
        self.assertNotIn("coda-ipi-of-others", out.split(LAST)[0])

    def test_shared_imports_and_arguments_are_called_that(self):
        self.write("old/a.py", FRAME + "print(1)\n")
        mine = self.write("mine.py", FRAME + "print('other')\n")
        out = self.ask(mine)
        self.assertIn("only imports and reading of arguments", out)
        self.assertNotIn("borrowed)", out)
        self.assertIn("Tables: unknown", out)

    def test_a_table_that_only_a_module_names(self):
        (self.dir / "shelf").mkdir()
        self.write("beside.py", f'TABLE = "{S19A}"\ndef load(rows):\n    return [r["Date"] for r in rows]\n')
        self.write("shelf/deep.py", 'def ipi(r):\n    return r["IPI"]\n')
        mine = self.write("mine.py", 'import sys\nfrom pathlib import Path\nsys.path.insert(0, str(Path(__file__).parent / "shelf"))\nimport beside, deep\nprint(beside.TABLE)\n')
        out = self.ask(mine, folder=[self.dir])
        self.assertIn(f"S19A: the module beside.py names {S19A}", out)
        self.assertIn("coda-two-dates, through beside.py", out)
        self.assertIn("coda-ipi-of-others, through deep.py", out)

    def repository(self):
        """An invented repository, and beside it a folder with a program that names S19A and reads IPI."""
        listed = (bf.ROOT / "experiments/inputs.sha256").read_text(encoding="utf-8")
        (self.dir / "repo/experiments").mkdir(parents=True)
        (self.dir / "private").mkdir()
        self.write("repo/experiments/inputs.sha256", listed)
        self.write("private/secret.py", f'T = "{S19A}"\ndef f(r):\n    return r["IPI"]\n')
        self.addCleanup(setattr, bf, "ROOT", bf.ROOT)
        bf.ROOT = self.dir / "repo"

    def closed(self, mine):
        """Nothing in the private folder is opened or listed, and nothing of it is in the report."""
        out = self.ask(mine, against=bf.ROOT / "experiments")
        self.assertIn(str(bf.ROOT / "experiments/inputs.sha256"), self.opened)          # the watch works
        self.assertEqual([p for p in self.opened if p.startswith(str(self.dir / "private"))], [])
        self.assertIn("Tables: unknown", out)
        self.assertNotIn("S19A", out)
        self.assertNotIn("coda-ipi-of-others", out)
        return out

    def allowed(self, mine):
        out = self.ask(mine, folder=[self.dir / "private"], against=bf.ROOT / "experiments")
        self.assertIn(str(self.dir / "private/secret.py"), self.opened)
        self.assertIn("coda-ipi-of-others, through secret.py", out)
        return out

    def test_a_path_that_leaves_the_repository(self):
        self.repository()
        for name in ("../../private/secret.py", str(self.dir / "private/secret.py")):
            mine = self.write("repo/experiments/mine.py", f'import runpy\nrunpy.run_path("{name}")\n')
            self.assertIn(f"NOT read, outside the repository: {name}.", self.closed(mine))
            self.allowed(mine)
        for name in ("../../private", str(self.dir / "private")):          # a folder for imports
            mine = self.write("repo/experiments/mine.py", f'import sys\nsys.path.insert(0, "{name}")\nimport secret\n')
            self.closed(mine)
            self.allowed(mine)

    def test_a_module_that_leaves_the_repository(self):
        self.repository()
        self.write("repo/experiments/middle.py", 'import runpy\nrunpy.run_path("../../private/secret.py")\n')
        self.assertIn("NOT read, outside the repository: ../../private/secret.py.", self.closed(self.write("repo/experiments/mine.py", "import middle\n")))

    def test_a_link_that_leaves_the_repository(self):
        self.repository()
        try:
            (self.dir / "repo/experiments/link.py").symlink_to(self.dir / "private/secret.py")
            (self.dir / "repo/experiments/shelf").symlink_to(self.dir / "private", target_is_directory=True)
            (self.dir / "repo/experiments/ring.py").symlink_to(self.dir / "repo/experiments/ring.py")
        except OSError:
            self.skipTest("no links here")
        self.closed(self.write("repo/experiments/mine.py", "import link\nimport ring\n"))
        self.assertIn("NOT read, outside the repository: shelf/secret.py.", self.closed(self.write("repo/experiments/mine.py", 'print("shelf/secret.py")\n')))
        mine = self.write("repo/experiments/mine.py", 'import sys\nsys.path.insert(0, "shelf")\nimport secret\n')
        self.closed(mine)
        self.allowed(mine)
        body = "a = 1\nb = 2\nc = 3\nd = 4\ne = 5\nf = 6\n"                 # the search for a parent meets the link too
        self.write("private/secret.py", body)
        mine = self.write("repo/experiments/mine.py", body)
        self.assertIn("Parent: unknown", self.closed(mine))
        self.write("repo/experiments/twin.py", body)
        self.assertIn("experiments/twin.py: your lines", self.closed(mine))

    def test_a_program_outside_the_repository(self):
        """Only the program itself was named, not what lies beside it."""
        self.repository()
        mine = self.write("private/mine.py", "import secret\n")
        out = self.ask(mine, against=bf.ROOT / "experiments")
        self.assertIn("Modules beside your program were NOT read", out)
        self.assertNotIn("S19A", out)
        self.assertEqual([p for p in self.opened if p.startswith(str(self.dir / "private"))], [str(mine)])
        self.assertNotIn("NOT read", self.allowed(mine))

    def test_no_note_for_an_address_or_a_long_string(self):
        self.repository()
        mine = self.write("repo/experiments/mine.py", f'A = "https://example.org/a/b.py"\nB = "{"x" * 5000}"\nC = "{"y" * 5000}.py"\n')
        self.assertNotIn("NOT read", self.closed(mine))

    def test_a_table_that_only_the_parent_names(self):
        old = self.write("old/a.py", f'T = "{S19A}"\nx = 1\ny = 2\nz = 3\n')
        out = self.ask(self.write("mine.py", "x = 1\ny = 2\nz = 3\n"), old)
        self.assertIn("S19A: only the parent names", out)

    def test_a_comment_is_not_code(self):
        mine = self.write("mine.py", f'"""Reads {S19A} by Date."""\n# r["Focal"]\nprint(r["IPI"])\n')
        out = self.ask(mine)
        self.assertIn(f"S19A: only a comment names {S19A}", out)
        self.assertIn("coda-ipi-of-others, line 3", out)
        self.assertIn("  coda-two-dates\n", out.split(LAST)[1])

    def test_unknown_stays_unknown_and_can_be_asked(self):
        mine = self.write("mine.py", 'import sys\nprint(open(sys.argv[1]).read().count("Date"))\n')
        self.assertIn("Tables: unknown", self.ask(mine))
        self.assertIn("coda-two-dates, line 2", self.ask(mine, source=["S19A"]))
        self.assertIn("S999: no known fault on the list. Nobody may have looked.", self.ask(mine, source=["S999"]))

    def test_a_file_name_of_several_sources(self):
        known = {"retag.csv": {"S01", "S19A"}}
        self.assertEqual(bf.Program('open("retag.csv")').names(known), (known, {}))
        self.assertEqual(bf.Program('# open("retag.csv")').names(known), ({}, known))

    def test_an_older_version_of_the_parent(self):
        def git(*args):
            subprocess.run(["git", "-C", str(self.dir), "-c", "user.name=x", "-c", "user.email=x", "-c", "commit.gpgsign=false", *args], check=True, capture_output=True)
        git("init", "-q")
        body = "a = 1\nb = 2\nday = row['Date']\nc = 3\n"
        self.write("old/a.py", body)
        git("add", "old/a.py")
        git("commit", "-q", "-m", "first")
        self.write("old/a.py", body.replace("row['Date']", "parse(row['Date'])"))
        self.assertEqual(bf.version("HEAD:old/a.py", self.dir), (body, body.replace("row['Date']", "parse(row['Date'])")))
        with self.assertRaises(SystemExit):
            bf.version("HEAD:old/none.py", self.dir)
        with self.assertRaises(SystemExit):
            bf.version("--output=x:old/a.py", self.dir)
        with tempfile.TemporaryDirectory() as far:                      # now a link that leads out of the repository
            Path(far, "a.py").write_text("far = 1\n", encoding="utf-8")
            (self.dir / "old/a.py").unlink()
            try:
                (self.dir / "old/a.py").symlink_to(Path(far, "a.py"))
                self.assertEqual(bf.version("HEAD:old/a.py", self.dir), (body, ""))
                (self.dir / "old/a.py").unlink()
            except OSError:
                pass                                                    # no links here
        self.write("old/a.py", body.replace("row['Date']", "parse(row['Date'])"))
        root, bf.ROOT = bf.ROOT, self.dir
        try:
            (self.dir / "experiments").mkdir()
            self.write("experiments/inputs.sha256", "")
            out = self.ask(self.write("mine.py", body), "HEAD:old/a.py")
        finally:
            bf.ROOT = root
        self.assertIn("These lines have changed in the parent since: 3. Look why.", out)

    def test_every_fault_of_the_table_is_shown_once(self):
        """The short list missed too much, so nothing may be left out (tools/borrowed-faults.md)."""
        mine = self.write("mine.py", f'T = "{S19A}"\nprint(r["Date"])\n')
        lines = self.ask(mine).splitlines()
        for r in bf.load():
            self.assertEqual(sum(x == f"  {r['id']}" or x.startswith(f"  {r['id']}, line") for x in lines), "S19A" in r["sources"].split(), r["id"])

    def test_columns_of_the_list(self):
        self.assertEqual(bf.columns("ICI1 to ICI40"), ("ICI",))
        self.assertEqual(bf.columns("nClicks and ICI1 to ICI40"), ("nClicks", "ICI"))
        self.assertEqual(bf.columns("Focal"), ("Focal", "Whale"))
        self.assertEqual(bf.columns("TagOnTime tagondt codadt"), ("TagOnTime", "tagondt", "codadt"))
        for words in ("rows", "a missing row", "all", "published notebook", "clicks of rows 52 and 129"):
            self.assertEqual(bf.columns(words), (), words)

    def test_a_program_that_python_cannot_read(self):
        out = self.ask(self.write("mine.py", f'open("{S19A}"\n  x = """ r["Date"]\n'))
        self.assertIn("coda-two-dates", out)

    def test_command_line_runs_nothing(self):
        mine = self.write("mine.py", f'open("{self.dir}/ran", "w")\nT = "{S19A}"\n')
        done = subprocess.run([sys.executable, "-I", str(TOOLS / "borrowed_faults.py"), str(mine), "--against", str(self.dir / "old")], capture_output=True, text=True, check=False)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("coda-second-tag", done.stdout)
        self.assertFalse((self.dir / "ran").exists())


if __name__ == "__main__":
    unittest.main()
