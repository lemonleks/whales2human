"""python3 -I tools/test_as_published.py    needs git. A throwaway repository stands in for this one."""
import hashlib
import runpy
import subprocess
import tempfile
import unittest
from pathlib import Path

HELPER = Path(__file__).resolve().with_name("as_published.py")
OLD, NEW = b"id,fault\na,1\n", b"id,fault\na,1\nb,2\n"
PIN = hashlib.sha256(OLD).hexdigest()


def git(folder, *args):
    command = ["git", "-C", str(folder), "-c", "user.name=t", "-c", "user.email=t", "-c", "commit.gpgsign=false",
               "-c", "core.autocrlf=false", *args]
    return subprocess.run(command, check=True, capture_output=True, text=True).stdout.strip()


def helper(root):
    module = runpy.run_path(str(HELPER))["as_published"].__globals__
    module["ROOT"] = root
    module["PUBLISHED"] = {PIN: ("list.csv", hashlib.sha1(b"blob %d\0" % len(OLD) + OLD).hexdigest())}
    return module["as_published"]


class AsPublished(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.top = Path(folder.name)
        self.repo = self.top / "repo"
        self.repo.mkdir()
        git(self.repo, "init", "-q")
        self.list = self.repo / "list.csv"
        for text in (OLD, NEW):
            self.list.write_bytes(text)
            git(self.repo, "add", "list.csv")
            git(self.repo, "commit", "-qm", "list")

    def test_a_grown_file_is_read_as_published(self):
        path = helper(self.repo)(self.list, PIN)
        self.assertEqual((path.name, path.read_bytes()), ("list.csv", OLD))
        self.list.write_bytes(NEW.replace(b"\n", b"\r\n"))
        self.assertEqual(helper(self.repo)(self.list, PIN).read_bytes(), OLD)

    def test_anything_else_is_left_to_the_study_check(self):
        read = helper(self.repo)
        self.assertEqual(read(self.list, "0" * 64), self.list)
        self.list.write_bytes(NEW + b"c,3\n")                             # never committed
        self.assertEqual(read(self.list, PIN), self.list)
        self.list.write_bytes(OLD)
        self.assertEqual(read(self.list, PIN), self.list)

    def test_a_shallow_clone_says_what_to_do(self):
        clone = self.top / "clone"
        git(self.top, "clone", "-q", "--depth", "1", self.repo.as_uri(), str(clone))
        with self.assertRaisesRegex(SystemExit, "git fetch --unshallow"):
            helper(clone)(clone / "list.csv", PIN)

    def test_a_partial_clone_does_not_fetch(self):
        clone = self.top / "partial"
        git(self.repo, "config", "uploadpack.allowFilter", "true")
        git(self.repo, "config", "uploadpack.allowAnySHA1InWant", "true")
        git(self.top, "clone", "-q", "--filter=blob:none", self.repo.as_uri(), str(clone))
        blob = hashlib.sha1(b"blob %d\0" % len(OLD) + OLD).hexdigest()
        with self.assertRaisesRegex(SystemExit, f"git cat-file -e {blob}"):
            helper(clone)(clone / "list.csv", PIN)
        git(clone, "cat-file", "-e", blob)                                # the advice fetches it
        self.assertEqual(helper(clone)(clone / "list.csv", PIN).read_bytes(), OLD)


if __name__ == "__main__":
    unittest.main()
