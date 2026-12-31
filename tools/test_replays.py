"""Run with python3 -I tools/test_replays.py."""

import runpy
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

checker = runpy.run_path(str(Path(__file__).with_name("check_replays.py")))
guide_errors = checker["guide_errors"]
source_errors = checker["source_errors"]
GUIDE = """## Spectral entry test
```sh
python3 -I experiments/spectral_entry.py
```
## Paired opening test
~~~bash
python3 -I experiments/paired_opening.py
~~~
"""
FILES = {
    "experiments/spectral_entry.py",
    "experiments/paired_opening.py",
    "experiments/waveforms.py",
}


class TestEncoding(unittest.TestCase):
    def test_utf8_checkout_and_base_on_a_cp1251_system(self):
        # The ledger contains Ø (C3 98 in UTF-8). CP1251 cannot decode byte 0x98.
        guide = "## Ø\n```unknown\n".encode("utf-8")
        ledger = "## S01 Ø\n".encode("utf-8")

        def read(path, encoding="cp1251"):
            return (ledger if path.name == "SOURCES.md" else guide).decode(encoding)

        def git(args, *, cwd, encoding="cp1251", **kwargs):
            if args[1] == "ls-tree":
                return ""
            return read(Path(args[-1].split(":", 1)[1]), encoding)

        check = checker["check"]
        with (
            patch.dict(checker["EXPECTED"], clear=True),
            patch.object(Path, "read_text", read),
            patch("subprocess.check_output", git),
            redirect_stdout(StringIO()) as output,
        ):
            check(Path("README.md"), "origin/main")
        self.assertIn("Already present on base: Unexpected fence in Ø", output.getvalue())
        self.assertIn("No new guide errors", output.getvalue())


class TestSources(unittest.TestCase):
    ledger = "## S-AZORES-ECHO Surface returns\n## S-AZORES-ECHO Foraging clicks\n"

    def test_strict_reports_duplicate_with_multiple_hyphens(self):
        self.assertIn("S-AZORES-ECHO", " ".join(source_errors(self.ledger)))

    def test_base_allows_existing_count_but_not_another_copy(self):
        with redirect_stdout(StringIO()) as output:
            self.assertFalse(source_errors(self.ledger, self.ledger))
        self.assertIn("S-AZORES-ECHO", output.getvalue())
        errors = source_errors(self.ledger + "## S-AZORES-ECHO\n", self.ledger)
        self.assertIn("S-AZORES-ECHO", " ".join(errors))
        self.assertFalse(source_errors("## S-AZORES-ECHO\n", self.ledger))

    def test_fixing_one_duplicate_cannot_hide_a_different_one(self):
        for key in ("S01", "SP1", "S-LR", "S-Schulz-2008"):
            with self.subTest(key=key):
                errors = source_errors(f"## {key} First\n## {key}\n", self.ledger)
                self.assertIn(key, " ".join(errors))

    def test_missing_ids_fail_even_with_base(self):
        errors = source_errors("## Use log\n## Adding credit\n", self.ledger)
        self.assertIn("Missing", " ".join(errors))


class TestGuide(unittest.TestCase):
    def test_section_inserted_in_shell_example(self):
        text = GUIDE + "```sh\n## Human control\n```sh\n```\n"
        self.assertIn(
            "Heading inside shell block: Human control", guide_errors(text, FILES)
        )

    def test_inline_paths(self):
        text = (
            GUIDE + "For details use `python3 -I experiments/waveforms.py --details`."
        )
        self.assertEqual(guide_errors(text, FILES), set())
        self.assertEqual(
            guide_errors(text, FILES - {"experiments/waveforms.py"}),
            {"Unfenced or missing command: waveforms.py"},
        )

    def test_wrapped_inline_command(self):
        text = GUIDE + "Use `python3 -I experiments/waveforms.py\n--details` here."
        self.assertEqual(guide_errors(text, FILES), set())
        self.assertIn(
            "Unfenced or missing command: waveforms.py",
            guide_errors(text, FILES - {"experiments/waveforms.py"}),
        )

    def test_bare_command_next_to_example(self):
        text = GUIDE + "Try `--details`. python3 -I experiments/waveforms.py"
        self.assertEqual(
            guide_errors(text, FILES), {"Unfenced or missing command: waveforms.py"}
        )

    def test_inline_is_not_a_replay_block(self):
        text = GUIDE.replace(
            "```sh\npython3 -I experiments/spectral_entry.py\n```",
            "`python3 -I experiments/spectral_entry.py`",
        )
        self.assertEqual(
            guide_errors(text, FILES), {"Missing command under Spectral entry test"}
        )

    def test_nested_script_paths(self):
        files = FILES | {"experiments/sub/run.py"}
        valid = GUIDE + "```sh\npython3 -I experiments/sub/run.py\n```\n"
        self.assertEqual(guide_errors(valid, files), set())
        missing = GUIDE + "```sh\npython3 -I experiments/sub/missing.py\n```\n"
        self.assertEqual(
            guide_errors(missing, files),
            {"Unfenced or missing command: sub/missing.py"},
        )
        inline = GUIDE + "Run `python3 -I experiments/sub/run.py --check`.\n"
        self.assertEqual(guide_errors(inline, files), set())
        bare = GUIDE + "python3 -I experiments/sub/run.py\n"
        self.assertEqual(
            guide_errors(bare, files),
            {"Unfenced or missing command: sub/run.py"},
        )


if __name__ == "__main__":
    unittest.main()
