"""Offline reproduction of T-5218 with T-5195's input ledger. Python 3.11+."""
from hashlib import sha256
from pathlib import Path
from shutil import copyfile
import subprocess
import sys
from tempfile import TemporaryDirectory

PARENT = "d6988d7ea09e5add7ec72f5912852089bfcd2ac4"
PIN = "ed537ed2999cc279830cafca421fe6d26ceda0210f13296c2ba57771d68d4049"
STUDY = Path("experiments/echo-opportunities")


def replay(root):
    # Both original readers still check both plans and all nine digests.
    # Only the ledger comes from the historical commit.
    plan = Path("experiments/dual-echo-dive/plan.md")
    inputs = [plan, Path("experiments/deep-gulf/positions.csv"),
              Path("experiments/gulf-fast-start/deployments.csv")]
    for panel in ("new", "known"):
        for name in ("encounters", "moments", "pieces"):
            inputs.append(Path("experiments/group-turns") / panel / (name+".csv"))
    for path in inputs + [STUDY / name for name in
                          ("plan.md", "audit.py", "check.py", "influence.py", "summary.txt")]:
        (root / path).parent.mkdir(parents=True, exist_ok=True)
        copyfile(path, root / path)

    ledger = "tools/known-faults.csv"
    data = subprocess.check_output(["git", "show", PARENT+":"+ledger])
    if sha256(data).hexdigest() != PIN:
        raise ValueError("T-5195 ledger digest mismatch")
    (root / "tools").mkdir()
    (root / ledger).write_bytes(data)

    def run(program, *args, stdin=b""):
        cmd = [sys.executable, "-I", "-B", str(STUDY/program), *args]
        return subprocess.check_output(cmd, cwd=root, input=stdin).replace(b"\r\n", b"\n")

    def compare(result, expected):
        if result != (STUDY/expected).read_bytes().replace(b"\r\n", b"\n"):
            raise ValueError("Different result in "+expected)
        print(expected, "OK")

    compare(run("audit.py"), "summary.txt")
    compare(run("check.py"), "verify.txt")
    a = run("audit.py", "--pairs")
    b = run("check.py", "--pairs")
    if sorted(a.splitlines()) != sorted(b.splitlines()) or len(a.splitlines()) != 853:
        raise ValueError("Pair CSV mismatch")
    print("852 pair records OK")
    compare(run("influence.py", stdin=a), "influence.txt")


if __name__ == "__main__":
    with TemporaryDirectory(prefix="echo-opportunities-") as tmp:
        replay(Path(tmp))
