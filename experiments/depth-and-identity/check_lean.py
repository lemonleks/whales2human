"""Verify the conditional algebra and input vector, following the T-5012 isolated SDK check."""

from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
import hashlib
import re
import subprocess
import json
import os

HERE = Path(__file__).resolve().parent
SHA = {
    "Depth": "9ce24f2752612b9e0364347efbaf3a1ae2c308f4d57ba81af56840f8b0262f88",
    "CheckDepth": "82d96460a75f7884292e53429652a8f4fd29aa022e210d1ba27408a1e37aa94f",
}
NAMES = [
    "timeShift",
    "leaveOut",
    "swap",
    "coordinate",
    "envelope",
    "oneFile",
    "aggregate",
    "numbers",
    "below",
]


def match_inputs(text, report):
    nums = json.loads(text.split("def caps : List Int := ", 1)[1].split("set_option", 1)[0])
    assert len(nums) == 167 and sum(nums) == -608482
    assert nums == report["measured"]["caps"] and all(type(v) is int for v in nums)
    assert report["measured"]["select_billionths"]["max"][1] < 32_750_000


def check(bin_dir, report):
    sdk = bin_dir.resolve(strict=True)
    with TemporaryDirectory(prefix="Two depths ") as work:
        root = Path(work)
        env = dict(
            PATH=str(sdk) + os.pathsep + "/usr/bin:/bin",
            HOME=work,
            TMPDIR=work,
            LEAN_PATH=work,
            LEAN_SYSROOT=str(sdk.parent),
            LAKE_ARTIFACT_CACHE="false",
            LC_ALL="C",
        )

        def run(*args, reject=False):
            proc = subprocess.run(
                [str(sdk / args[0]), *args[1:]],
                capture_output=True,
                text=True,
                cwd=root,
                env=env,
                timeout=160,
            )
            out = proc.stdout + proc.stderr
            if bool(proc.returncode) != reject or re.search(
                "sorryAx|warning:|panic|uncaught exception", out, re.I
            ):
                raise ValueError(out)
            return out

        version = run("lean", "--version")
        assert "4.33.1" in version and "819816b2e0a3bf405af45ae5c7af2491d8f5bee6" in version
        print(version.strip())
        for mod, h in SHA.items():
            f = mod + ".lean"
            code = (HERE / f).read_bytes()
            assert hashlib.sha256(code).hexdigest() == h
            assert not re.search(rb"\b(unsafe|sorry|admit|axiom|native_decide)\b", code)
            if mod == "Depth":
                match_inputs(code.decode(), report)
            (root / f).write_bytes(code)
            for path in run("lean", "--deps", f).splitlines():
                q = Path(path)
                file = (q if q.is_absolute() else root / q).resolve()
                assert file.is_relative_to(sdk.parent / "lib/lean") or file == root / "Depth.olean"
            output = run("lean", "-j1", "-o", mod + ".olean", f)
            if mod == "Depth":
                assert not output.strip()
        pattern = (
            r"'(Depth\.\w+)' (?:depends on axioms:\s*\[([^\]]+)\]|does not depend on any axioms)"
        )
        results = re.findall(pattern, output)
        assert [n for n, _ in results] == ["Depth." + x for x in NAMES], output
        for _, items in results:
            assert all(
                v.strip() in {"Classical.choice", "propext", "Quot.sound"}
                for v in items.split(",")
                if v
            )
        print(output.strip())
        lines = run("leanchecker", "-v", *SHA).splitlines()
        assert sorted(lines) == sorted("replaying " + s for s in SHA), lines
        print(*lines, sep="\n")
        original = (root / "CheckDepth.lean").read_text()
        parts = [
            ("131 * total loss", "130 * total loss"),
            ("-608482", "-608483"),
            ("1048000*(u*w)", "1048001*(u*w)"),
        ]
        for before, after in parts:
            assert original.count(before) == 1
            (root / "Negative.lean").write_text(original.replace(before, after))
            failure = run("lean", "-j1", "Negative.lean", reject=True)
            assert re.search("type mismatch", failure, re.I), failure
        print("Three altered type probes rejected. All 167 integer caps matched.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Please enable assertions")
    cli = argparse.ArgumentParser()
    cli.add_argument("bin_dir", type=Path)
    cli.add_argument("exact_report", type=Path)
    args = cli.parse_args()
    check(args.bin_dir, json.loads(args.exact_report.read_text()))
