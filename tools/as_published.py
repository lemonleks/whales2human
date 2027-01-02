"""A shared file of this repository as it was when a study was published.

A study pins the SHA-256 of a shared file and stops on any other content. The shared file grows later, so the study
stops although nothing is wrong with it. as_published(path, sha256) gives that study a path to the version it pinned,
read from the history of this repository. The study's own check runs after it, unchanged.

The path comes back untouched, so the study's check decides, unless all of these hold: sha256 is in PUBLISHED, the file
differs from it, and the file is a version of that shared file which is committed in the history of HEAD.
Line ends are read as LF.
"""
import atexit
import hashlib
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
# pinned SHA-256: shared file, git blob with exactly that content
PUBLISHED = {
    "54864a47240eaf80df818539d0e5b7bc33b62a68853243b73a6e3b44582fd1fb": ("tools/known-faults.csv", "6becc407e52773e656d9699189c8efcea7a084f1"),
    "c3da4f79ec00c3c7a4d67dbc02cc7f1e74b727e817de44e3d68b1fb64b58d1b0": ("tools/known-faults.csv", "fe15d25c9f9f6905e2b02aa1968d9846478e0e27"),
    "ed537ed2999cc279830cafca421fe6d26ceda0210f13296c2ba57771d68d4049": ("tools/known-faults.csv", "d3f73385fc2e56e02d4aa0fe21149502b647b8a2"),
    "7dfe2926e01b40ab0552cba2aaf760402dd727e9675e2101cb70e132d12fd139": ("tools/s06.py", "38e501dc144dc17870d261506bb619ed9f178783"),
    "8b8f1088ce7c7d3f60a476c839350a12c2680c49f4d7087fe890307aaebb742e": ("experiments/inputs.sha256", "2ca525a5127ac0554baa6b31da005111811aa941"),
    "fcee32a0aad62fc88d7bd7cd75db8f8ff3fb4c261dc82912148551de8bac3b82": ("experiments/whale-minutes/days.csv", "979bb811468db14a08badaf42c1a185fb8d970ed"),
    "637fe5fc14e8ea93b43a0b6aef68ae3355b984a856d78b776a1943786c976da1": ("experiments/whale-minutes/recorders.csv", "78bdab48614f40a2277bdffbb958859fdcb62e4d"),
}


def git(*args):
    """Git on this clone alone: a missing object is an error, and a partial clone does not fetch it."""
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, env={**os.environ, "GIT_NO_LAZY_FETCH": "1"})


def as_published(path, sha256):
    path = Path(path)
    if sha256 not in PUBLISHED:
        return path
    now = path.read_bytes().replace(b"\r\n", b"\n")
    if hashlib.sha256(now).hexdigest() == sha256:
        return path
    name, blob = PUBLISHED[sha256]
    mine = hashlib.sha1(b"blob %d\0" % len(now) + now).hexdigest()
    log = ("log", "-m", "--format=", "--raw", "--no-abbrev", "HEAD", "--", name)       # slow for a file with many versions
    if mine.encode() != git("rev-parse", f"HEAD:{name}").stdout.strip() and mine.encode() not in git(*log).stdout.split():
        return path
    old = git("cat-file", "blob", blob)
    if old.returncode or hashlib.sha256(old.stdout).hexdigest() != sha256:
        raise SystemExit(f"{name} as published (git blob {blob}) is not in this clone. "
                         f"In a shallow clone run: git fetch --unshallow. In a partial clone run: git cat-file -e {blob}")
    folder = Path(tempfile.mkdtemp())
    atexit.register(shutil.rmtree, folder, True)
    (folder / path.name).write_bytes(old.stdout)
    return folder / path.name
