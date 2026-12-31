import importlib.util
import io
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch


spec = importlib.util.spec_from_file_location("audit", Path(__file__).with_name("analyze.py"))
audit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(audit)


class SummaryBytes(unittest.TestCase):
    def test_roundtrip_and_no_write(self):
        text = "first ω\nsecond\n"
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "summary.txt"
            with (patch.object(audit, "ROOT", Path(tmp)),
                  patch.object(audit, "SUMMARY_PATH", path),
                  patch.object(audit, "build_summary_text", return_value=text),
                  patch.object(sys, "argv", ["analyze.py"]),
                  redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO())):
                self.assertEqual(audit.main(), 0)
                self.assertEqual(path.read_bytes(), text.encode())
                sys.argv.append("--no-write")
                self.assertEqual(audit.main(), 0)
                for raw in (text.replace("\n", "\r\n").encode(), text[:-1].encode(),
                            b"changed", b"\xff"):
                    path.write_bytes(raw)
                    self.assertEqual(audit.main(), 1)
                    self.assertEqual(path.read_bytes(), raw)


if __name__ == "__main__":
    unittest.main()
