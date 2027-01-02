"""Run all curated offline standard-library repository checks in isolated Python (-I).

Python 3.11+ (standard library) and Git. Some tests create temporary repositories
or bind a loopback socket. No external network access or datasets are needed.

Usage:
    python3 -I tools/run_checks.py [--list] [--only PATTERN]

An entry is a script, or a script and its arguments. A check that passes may print lines
that begin with "NOTE: ". They are repeated under its PASS line and do not fail the run.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
import time
from pathlib import Path

CURATED_CHECKS = (
    "tools/check_whale_guides.py",
    "tools/check_skill_sources.py",
    "tools/check_guide_numbers.py --accepted --note-numbers",
    "tools/test_affected.py",
    "tools/test_answer_faults.py",
    "tools/test_as_published.py",
    "tools/test_audio_overlap.py",
    "tools/test_audio_coverage.py",
    "tools/test_blinded_pilot.py",
    "tools/test_borrowed_faults.py",
    "tools/test_cards.py",
    "tools/test_check_guide_numbers.py",
    "tools/test_check_skill_sources.py",
    "tools/test_coda_rows.py",
    "tools/test_coda_pairs.py",
    "tools/test_contrast_check.py",
    "tools/test_corpus_hygiene.py",
    "tools/test_cutoff_check.py",
    "tools/test_encounters.py",
    "tools/test_five_questions.py",
    "tools/test_known_faults.py",
    "tools/test_ledger_pilot.py",
    "tools/test_listener_family.py",
    "tools/test_no_answer.py",
    "tools/test_onset_bench.py",
    "tools/test_originals.py",
    "tools/test_pair_inventory.py",
    "tools/test_post_merge.py",
    "tools/test_pr_hygiene.py",
    "tools/test_prior_studies.py",
    "tools/test_prior_work_scan.py",
    "tools/test_recheck.py",
    "tools/test_relations.py",
    "tools/test_replay_merges.py",
    "tools/test_replays.py",
    "tools/test_shared_clicks.py",
    "tools/test_source_wear.py",
    "tools/test_try_faults.py",
    "tools/test_who_was_asked.py",
    "experiments/test_inputs.py",
    "experiments/test_dive_equal_date.py",
)
EXCLUDED_TOOL_TESTS: dict[str, str] = {
    "tools/test_rerun.py": "exercises tools/rerun.py, whose --unfenced flag bypasses the fence check (in its main()) and requires external isolation",
    "tools/test_run_checks.py": "tests tools/run_checks.py itself (excluded to avoid self-recursion)",
    "tools/test_s06.py": "requires third-party packages (numpy, scipy)",
    "tools/test_tag_onset_bench.py": "requires a third-party package (numpy)",
    "tools/test_whale_minutes.py": "requires a third-party package (pandas)",
}
NOTE = "NOTE: "


def run_suite(root: Path, checks: list[str]) -> int:
    passed = 0
    failed = 0
    for rel in checks:
        name, *arguments = rel.split()
        script = root / name
        if not script.exists():
            print(f"MISSING  {rel}", file=sys.stderr)
            failed += 1
            continue
        t0 = time.monotonic()
        res = subprocess.run(
            [sys.executable, "-I", str(script), *arguments],
            cwd=root,
            capture_output=True,
            text=True,
            check=False,
        )
        dt = time.monotonic() - t0
        if res.returncode == 0:
            print(f"PASS  {dt:5.2f}s  {rel}")
            for line in res.stdout.splitlines():
                if line.startswith(NOTE):
                    print(f"      {line}")
            passed += 1
        else:
            print(f"FAIL  {dt:5.2f}s  {rel} (exit {res.returncode})", file=sys.stderr)
            if res.stdout.strip():
                print(res.stdout.strip(), file=sys.stderr)
            if res.stderr.strip():
                print(res.stderr.strip(), file=sys.stderr)
            failed += 1

    print(f"\nSummary: {passed}/{passed + failed} curated offline checks passed (partial list).")
    return 0 if failed == 0 else 1


def main() -> int:
    parser = argparse.ArgumentParser(description="Run curated offline repository checks in isolated Python (-I).")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--list", action="store_true", help="List curated offline checks without running them.")
    parser.add_argument("--only", default=None, help="Run only checks whose entry (script and arguments) contains this substring.")
    args = parser.parse_args()

    selected = [c for c in CURATED_CHECKS if not args.only or args.only in c]
    if not selected:
        print(f"No curated checks match --only {args.only!r}", file=sys.stderr)
        return 2
    if args.list:
        for c in selected:
            print(c)
        return 0
    return run_suite(args.root.resolve(), selected)


if __name__ == "__main__":
    raise SystemExit(main())
