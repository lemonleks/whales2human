"""Offline tests for tools/run_checks.py.

Usage:
    python3 -I tools/test_run_checks.py
"""
from __future__ import annotations

import importlib.util
import subprocess
import sys
import tempfile
from pathlib import Path

TOOL = Path(__file__).resolve().with_name("run_checks.py")
REPO_ROOT = Path(__file__).resolve().parents[1]


def load_run_checks():
    spec = importlib.util.spec_from_file_location("run_checks", TOOL)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run(cmd: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(cmd, capture_output=True, text=True, check=False)


def main() -> None:
    # 1. --list prints curated checks
    ls = run([sys.executable, "-I", str(TOOL), "--list"])
    assert ls.returncode == 0
    listed = ls.stdout.splitlines()
    for expected in (
        "tools/check_guide_numbers.py --accepted --note-numbers",
        "tools/test_affected.py",
        "tools/test_answer_faults.py",
        "tools/test_blinded_pilot.py",
        "tools/test_check_guide_numbers.py",
        "tools/test_check_skill_sources.py",
        "tools/test_coda_rows.py",
        "tools/test_coda_pairs.py",
        "tools/test_contrast_check.py",
        "tools/test_corpus_hygiene.py",
        "tools/test_cutoff_check.py",
        "tools/test_encounters.py",
        "tools/test_five_questions.py",
        "tools/test_ledger_pilot.py",
        "tools/test_listener_family.py",
        "tools/test_no_answer.py",
        "tools/test_onset_bench.py",
        "tools/test_originals.py",
        "tools/test_pair_inventory.py",
        "tools/test_post_merge.py",
        "tools/test_pr_hygiene.py",
        "tools/test_prior_work_scan.py",
        "tools/test_recheck.py",
        "tools/test_relations.py",
        "tools/test_replay_merges.py",
        "tools/test_replays.py",
        "tools/test_shared_clicks.py",
        "tools/test_source_wear.py",
        "tools/test_try_faults.py",
        "tools/test_who_was_asked.py",
    ):
        assert listed.count(expected) == 1, f"expected exactly one {expected} in {listed}"

    # 2. --only filters cleanly and returns 2 on no match
    filt = run([sys.executable, "-I", str(TOOL), "--root", str(REPO_ROOT), "--only", "check_whale_guides"])
    assert filt.returncode == 0 and "1/1 curated offline checks passed (partial list)." in filt.stdout, f"{filt.stdout} {filt.stderr}"

    nomatch = run([sys.executable, "-I", str(TOOL), "--only", "no-such-check-xyz"])
    assert nomatch.returncode == 2

    # 3. Missing script fails nonzero
    with tempfile.TemporaryDirectory() as tmp:
        miss = run([sys.executable, "-I", str(TOOL), "--root", tmp, "--only", "check_whale_guides"])
        assert miss.returncode == 1 and "MISSING" in miss.stderr

    # 4. Failing check script returns exit code 1
    with tempfile.TemporaryDirectory() as tmp2:
        tdir = Path(tmp2) / "tools"
        tdir.mkdir()
        (tdir / "check_whale_guides.py").write_text("import sys; sys.exit(3)\n", encoding="utf-8")
        fail = run([sys.executable, "-I", str(TOOL), "--root", tmp2, "--only", "check_whale_guides"])
        assert fail.returncode == 1 and "FAIL" in fail.stderr and "0/1 curated offline checks passed" in fail.stdout

    # 5. An entry with arguments passes them on. Lines of a passing check that begin with "NOTE: "
    #    are repeated under its PASS line, its other lines are not, and the run still passes.
    with tempfile.TemporaryDirectory() as tmp3:
        tdir = Path(tmp3) / "tools"
        tdir.mkdir()
        (tdir / "check_guide_numbers.py").write_text(
            "import sys\nprint('a line of the report')\nprint('NOTE: got ' + ' '.join(sys.argv[1:]))\nprint('  NOTE: not at the start')\n",
            encoding="utf-8")
        noted = run([sys.executable, "-I", str(TOOL), "--root", tmp3, "--only", "check_guide_numbers.py --accepted"])
        assert noted.returncode == 0 and "1/1 curated offline checks passed" in noted.stdout, f"{noted.stdout} {noted.stderr}"
        assert "tools/check_guide_numbers.py --accepted --note-numbers\n      NOTE: got --accepted --note-numbers\n" in noted.stdout, noted.stdout
        assert "a line of the report" not in noted.stdout and "not at the start" not in noted.stdout, noted.stdout
        # A failing check with arguments is reported whole, as any failing check.
        (tdir / "check_guide_numbers.py").write_text("import sys\nprint('NOTE: a note')\nprint('the report')\nsys.exit(1)\n", encoding="utf-8")
        failed = run([sys.executable, "-I", str(TOOL), "--root", tmp3, "--only", "check_guide_numbers.py --accepted"])
        assert failed.returncode == 1 and "the report" in failed.stderr and "0/1 curated offline checks passed" in failed.stdout, f"{failed.stdout} {failed.stderr}"

    # 6. Every tools/test_*.py file must be either wired in CURATED_CHECKS or explicitly listed in EXCLUDED_TOOL_TESTS.
    mod = load_run_checks()
    curated_scripts = {entry.split()[0] for entry in mod.CURATED_CHECKS}
    excluded = mod.EXCLUDED_TOOL_TESTS
    assert isinstance(excluded, dict) and all(isinstance(k, str) and isinstance(v, str) and v.strip() for k, v in excluded.items()), (
        "EXCLUDED_TOOL_TESTS must map script paths to non-empty reason strings"
    )
    overlap = curated_scripts & set(excluded)
    assert not overlap, f"tools/test_*.py listed in both CURATED_CHECKS and EXCLUDED_TOOL_TESTS: {sorted(overlap)}"
    on_disk = {p.relative_to(REPO_ROOT).as_posix() for p in (REPO_ROOT / "tools").glob("test_*.py")}
    untracked = sorted(on_disk - curated_scripts - set(excluded))
    assert not untracked, (
        f"tools/test_*.py files silently omitted from run_checks.py (add to CURATED_CHECKS or EXCLUDED_TOOL_TESTS): {untracked}"
    )
    stale_excluded = sorted(set(excluded) - on_disk)
    assert not stale_excluded, f"EXCLUDED_TOOL_TESTS references missing files: {stale_excluded}"

    print("All run_checks tests passed.")


if __name__ == "__main__":
    main()
