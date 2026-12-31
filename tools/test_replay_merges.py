"""Offline unit tests for tools/replay_merges.py.

Standard library only (Python 3.11+). Runs against synthetic temporary git
repositories and never touches the real repository or the network.

Usage:
    python3 -I tools/test_replay_merges.py
"""
from __future__ import annotations

import atexit
import csv
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent
if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import replay_merges as rm  # noqa: E402

LOG_HEADER = (
    "## Contributions\n\n"
    "| Date | Track | Owner | PR | Question | Result | Status | Sources |\n"
    "| --- | --- | --- | --- | --- | --- | --- | --- |\n"
)
LOG_BASE_ROW = "| 2026-12-26 | T-100 | @alice | #100 | Base? | Base. | Done. | None. |\n"

_MODULE_HOOKS_DIR: tempfile.TemporaryDirectory[str] | None = None
_MODULE_ENV_BACKUP: dict[str, str] | None = None


def _cleanup_hooks_dir() -> None:
    global _MODULE_HOOKS_DIR
    if _MODULE_HOOKS_DIR is not None:
        _MODULE_HOOKS_DIR.cleanup()
        _MODULE_HOOKS_DIR = None


atexit.register(_cleanup_hooks_dir)


def _ensure_hooks_dir() -> str:
    global _MODULE_HOOKS_DIR
    if _MODULE_HOOKS_DIR is None:
        _MODULE_HOOKS_DIR = tempfile.TemporaryDirectory(prefix="replay_merges_hooks_")
    return _MODULE_HOOKS_DIR.name


def _isolated_git_env(base_env: dict[str, str] | None = None) -> dict[str, str]:
    """Return an environment stripped of inherited GIT_* overrides and isolated from global config/hooks."""
    src = os.environ if base_env is None else base_env
    env = {k: v for k, v in src.items() if not k.startswith("GIT_")}
    env.update(
        {
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_ATTR_NOSYSTEM": "1",
            "GIT_TERMINAL_PROMPT": "0",
            "GIT_CONFIG_COUNT": "2",
            "GIT_CONFIG_KEY_0": "core.hooksPath",
            "GIT_CONFIG_VALUE_0": _ensure_hooks_dir(),
            "GIT_CONFIG_KEY_1": "init.templateDir",
            "GIT_CONFIG_VALUE_1": "",
        }
    )
    return env


def setUpModule() -> None:
    global _MODULE_ENV_BACKUP
    if _MODULE_ENV_BACKUP is None:
        _MODULE_ENV_BACKUP = os.environ.copy()
    isolated = _isolated_git_env(_MODULE_ENV_BACKUP)
    os.environ.clear()
    os.environ.update(isolated)


def tearDownModule() -> None:
    global _MODULE_ENV_BACKUP
    if _MODULE_ENV_BACKUP is not None:
        os.environ.clear()
        os.environ.update(_MODULE_ENV_BACKUP)
        _MODULE_ENV_BACKUP = None
    _cleanup_hooks_dir()


def _git_env(date: str = "2026-12-27T12:00:00Z") -> dict[str, str]:
    env = _isolated_git_env()
    env.update(
        {
            "GIT_AUTHOR_NAME": "Test User",
            "GIT_AUTHOR_EMAIL": "test@example.com",
            "GIT_COMMITTER_NAME": "Test User",
            "GIT_COMMITTER_EMAIL": "test@example.com",
            "GIT_AUTHOR_DATE": date,
            "GIT_COMMITTER_DATE": date,
        }
    )
    return env


def _run_git(
    repo: Path,
    *args: str,
    date: str = "2026-12-27T12:00:00Z",
    check: bool = True,
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", *args],
        cwd=repo,
        env=_git_env(date),
        capture_output=True,
        text=True,
        check=check,
    )


def _init_repo(repo: Path, files: dict[str, str], date: str = "2026-12-27T10:00:00Z") -> str:
    _run_git(repo, "init", "-b", "main", date=date)
    _run_git(repo, "config", "user.name", "Test User", date=date)
    _run_git(repo, "config", "user.email", "test@example.com", date=date)
    _run_git(repo, "config", "commit.gpgsign", "false", date=date)
    for rel, content in files.items():
        path = repo / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    _run_git(repo, "add", "-A", date=date)
    _run_git(repo, "commit", "-m", "Base commit", date=date)
    return _run_git(repo, "rev-parse", "HEAD", date=date).stdout.strip()


def _commit_files(
    repo: Path,
    files: dict[str, str | None],
    message: str,
    date: str = "2026-12-27T12:00:00Z",
) -> str:
    for rel, content in files.items():
        path = repo / rel
        if content is None:
            if path.exists():
                path.unlink()
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
    _run_git(repo, "add", "-A", date=date)
    _run_git(repo, "commit", "-m", message, date=date)
    return _run_git(repo, "rev-parse", "HEAD", date=date).stdout.strip()


def _make_merge_commit(
    repo: Path,
    target_branch: str,
    other_ref: str,
    resolved_files: dict[str, str | None] | None = None,
    message: str = "Merge",
    date: str = "2026-12-27T12:30:00Z",
) -> str:
    _run_git(repo, "checkout", target_branch, date=date)
    res = _run_git(repo, "merge", "--no-ff", "--no-commit", other_ref, date=date, check=False)
    if resolved_files is not None:
        for rel, content in resolved_files.items():
            path = repo / rel
            if content is None:
                if path.exists():
                    path.unlink()
                _run_git(repo, "rm", "-f", "--", rel, date=date, check=False)
            else:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content, encoding="utf-8")
                _run_git(repo, "add", "--", rel, date=date)
    elif res.returncode != 0:
        raise AssertionError(f"Expected clean merge, got conflict: {res.stdout} {res.stderr}")
    _run_git(repo, "commit", "-m", message, date=date)
    return _run_git(repo, "rev-parse", "HEAD", date=date).stdout.strip()


def _worst_outcome(files: list[tuple[str, str, str, list[str]]], rule: str) -> str:
    return max((x[2] for x in files if x[0] == rule), key=rm.BEST_TO_WORST.index, default="clean")


class TestPureHelpers(unittest.TestCase):
    def test_lines_strips_blank_and_whitespace_only_lines(self) -> None:
        self.assertEqual(rm.lines(""), [])
        self.assertEqual(rm.lines("\n   \n\t\n"), [])
        self.assertEqual(
            rm.lines("alpha\n\n  \n  beta \n\t\ngamma\n"),
            ["alpha", "  beta ", "gamma"],
        )

    def test_stops_same_sides_never_stops(self) -> None:
        self.assertFalse(rm.stops(["base\n", "same\n", "same\n"]))
        self.assertFalse(rm.stops(["", "both added\n", "both added\n"]))

    def test_stops_non_overlapping_edits_do_not_stop(self) -> None:
        base = "line1\nline2\nline3\nline4\nline5\nline6\nline7\n"
        main_text = "LINE1\nline2\nline3\nline4\nline5\nline6\nline7\n"
        branch_text = "line1\nline2\nline3\nline4\nline5\nline6\nLINE7\n"
        self.assertFalse(rm.stops([base, main_text, branch_text]))

    def test_stops_overlapping_conflict_stops(self) -> None:
        base = "alpha\nbeta\n"
        main_text = "alpha\nbeta\nfrom-main\n"
        branch_text = "alpha\nbeta\nfrom-branch\n"
        self.assertTrue(rm.stops([base, main_text, branch_text]))

    def test_stops_missing_or_deleted_side_stops(self) -> None:
        self.assertTrue(rm.stops(["", "main-only\n", "branch-only\n"]))
        self.assertTrue(rm.stops(["base\n", "edited\n", ""]))
        self.assertTrue(rm.stops(["base\n", "", "edited\n"]))

    def test_stops_binary_content_stops(self) -> None:
        self.assertTrue(rm.stops(["a\x00b", "a\x00c", "a\x00d"]))

    def test_worst_file_aggregation_follows_best_to_worst_order(self) -> None:
        self.assertEqual(
            rm.BEST_TO_WORST,
            ("clean", "same", "settled", "order", "other", "refused"),
        )
        self.assertEqual(_worst_outcome([], "added_lines"), "clean")
        self.assertEqual(
            _worst_outcome(
                [
                    ("added_lines", "a.md", "same", []),
                    ("added_lines", "b.md", "order", []),
                    ("edits", "a.md", "same", []),
                ],
                "added_lines",
            ),
            "order",
        )
        self.assertEqual(
            _worst_outcome(
                [
                    ("edits", "a.md", "same", []),
                    ("edits", "b.md", "order", []),
                    ("edits", "c.md", "other", ["+ x"]),
                ],
                "edits",
            ),
            "other",
        )
        self.assertEqual(
            _worst_outcome(
                [
                    ("edits", "a.md", "same", []),
                    ("edits", "b.md", "other", ["+ x"]),
                    ("edits", "c.md", "refused", ["conflict"]),
                ],
                "edits",
            ),
            "refused",
        )
        self.assertEqual(
            _worst_outcome(
                [
                    ("edits", "a.md", "clean", []),
                    ("edits", "b.md", "settled", []),
                ],
                "edits",
            ),
            "settled",
        )


class TestReplayOnSyntheticRepo(unittest.TestCase):
    def setUp(self) -> None:
        self._orig_cwd = os.getcwd()
        env_patch = unittest.mock.patch.dict(os.environ, _isolated_git_env(), clear=True)
        env_patch.start()
        self.addCleanup(env_patch.stop)
        tmp = tempfile.TemporaryDirectory(prefix="replay_merges_test_")
        self.addCleanup(tmp.cleanup)
        self.addCleanup(os.chdir, self._orig_cwd)
        self.repo = Path(tmp.name).resolve()

    def _enter_repo(self) -> None:
        os.chdir(self.repo)

    def test_show_existing_and_missing_file(self) -> None:
        _init_repo(self.repo, {"LOG.md": LOG_HEADER + LOG_BASE_ROW})
        self._enter_repo()
        self.assertEqual(rm.show("HEAD", "LOG.md"), LOG_HEADER + LOG_BASE_ROW)
        self.assertEqual(rm.show("HEAD", "does-not-exist.md"), "")

    def test_replay_clean_merge_has_no_stops(self) -> None:
        _init_repo(self.repo, {"LOG.md": LOG_HEADER + LOG_BASE_ROW, "notes.md": "hello\n"})
        _run_git(self.repo, "checkout", "-b", "pr-clean")
        branch_sha = _commit_files(self.repo, {"notes.md": "hello\nworld\n"}, "Branch edits notes")
        _run_git(self.repo, "checkout", "main")
        main_sha = _commit_files(
            self.repo,
            {"LOG.md": LOG_HEADER + LOG_BASE_ROW + "| 2026-12-27 | T-101 | @a | #101 | Q | R | S | N |\n"},
            "Main appends log",
        )
        merge_sha = _make_merge_commit(self.repo, "main", "pr-clean", message="Clean merge")
        self._enter_repo()
        name, found = rm.replay("main", merge_sha, main_sha, branch_sha)
        self.assertEqual(name, merge_sha)
        self.assertEqual(found, [])

    def test_replay_ledger_conflict_same_order_and_other(self) -> None:
        base_log = LOG_HEADER + LOG_BASE_ROW
        row_main = "| 2026-12-27 | T-201 | @alice | #201 | Main Q | Main R | Next: none. | None. |\n"
        row_branch = "| 2026-12-27 | T-202 | @bob | #202 | Branch Q | Branch R | Next: none. | None. |\n"
        row_extra = "| 2026-12-27 | T-203 | @carol | #203 | Extra Q | Extra R | Next: none. | None. |\n"

        cases = [
            # Blank lines are ignored when classifying "same".
            ("same", base_log + row_main + "\n\n" + row_branch, []),
            # Same lines in swapped order -> "order".
            ("order", base_log + row_branch + row_main, []),
            # Extra hand-added line -> "other" with "- ..." diff line.
            ("other", base_log + row_main + row_branch + row_extra, [f"- {row_extra.strip()}"]),
        ]
        for expected_outcome, resolved_text, expected_why in cases:
            with self.subTest(expected_outcome=expected_outcome):
                with tempfile.TemporaryDirectory(prefix="replay_case_") as tmp:
                    repo = Path(tmp).resolve()
                    _init_repo(repo, {"LOG.md": base_log})
                    _run_git(repo, "checkout", "-b", "pr-branch")
                    branch_sha = _commit_files(repo, {"LOG.md": base_log + row_branch}, "Branch log")
                    _run_git(repo, "checkout", "main")
                    main_sha = _commit_files(repo, {"LOG.md": base_log + row_main}, "Main log")
                    merge_sha = _make_merge_commit(
                        repo,
                        "main",
                        "pr-branch",
                        resolved_files={"LOG.md": resolved_text},
                        message=f"Merge {expected_outcome}",
                    )
                    os.chdir(repo)
                    name, found = rm.replay("main", merge_sha, main_sha, branch_sha)
                    self.assertEqual(name, merge_sha)
                    by_rule = {rule: (rel, outcome, why) for rule, rel, outcome, why in found}
                    for rule in rm.RULES:
                        self.assertEqual(by_rule[rule][0], "LOG.md")
                        self.assertEqual(by_rule[rule][1], expected_outcome)
                        self.assertEqual(by_rule[rule][2], expected_why)

    def test_replay_unresolvable_conflict_refused(self) -> None:
        base_page = "# Page\n\nOriginal sentence.\n"
        _init_repo(self.repo, {"notes.md": base_page})
        _run_git(self.repo, "checkout", "-b", "pr-conflict")
        branch_sha = _commit_files(
            self.repo, {"notes.md": "# Page\n\nOriginal sentence edited by branch.\n"}, "Branch edit"
        )
        _run_git(self.repo, "checkout", "main")
        main_sha = _commit_files(
            self.repo, {"notes.md": "# Page\n\nOriginal sentence edited by main.\n"}, "Main edit"
        )
        merge_sha = _make_merge_commit(
            self.repo,
            "main",
            "pr-conflict",
            resolved_files={"notes.md": "# Page\n\nOriginal sentence merged.\n"},
            message="Manual conflict resolution",
        )
        self._enter_repo()
        _, found = rm.replay("main", merge_sha, main_sha, branch_sha)
        by_rule = {rule: (rel, outcome, why) for rule, rel, outcome, why in found}
        for rule in rm.RULES:
            self.assertEqual(by_rule[rule][0], "notes.md")
            self.assertEqual(by_rule[rule][1], "refused")
            self.assertTrue(by_rule[rule][2] and by_rule[rule][2][0])

    def test_replay_non_markdown_and_deleted_file_refused(self) -> None:
        _init_repo(self.repo, {"data.txt": "alpha\n", "guide.md": "# Guide\n\nLine.\n"})
        _run_git(self.repo, "checkout", "-b", "pr-edge")
        branch_sha = _commit_files(
            self.repo,
            {"data.txt": "branch\n", "guide.md": None},
            "Branch edits txt and deletes guide",
        )
        _run_git(self.repo, "checkout", "main")
        main_sha = _commit_files(
            self.repo,
            {"data.txt": "main\n", "guide.md": "# Guide\n\nMain edited line.\n"},
            "Main edits both",
        )
        merge_sha = _make_merge_commit(
            self.repo,
            "main",
            "pr-edge",
            resolved_files={"data.txt": "merged\n", "guide.md": "# Guide\n\nMain edited line.\n"},
            message="Resolve edge conflicts",
        )
        self._enter_repo()
        _, found = rm.replay("main", merge_sha, main_sha, branch_sha)
        by_key = {(rule, rel): (outcome, why) for rule, rel, outcome, why in found}
        for rule in rm.RULES:
            self.assertEqual(by_key[(rule, "data.txt")], ("refused", ["not a Markdown file"]))
            self.assertEqual(by_key[(rule, "guide.md")], ("refused", ["added or deleted on one side"]))

    def test_replay_edits_resolves_non_ledger_page_when_added_lines_refuses(self) -> None:
        base_page = "| A | B |\n| --- | --- |\n| 1 | one |\n| 2 | two |\n"
        main_page = "| A | B |\n| --- | --- |\n| 1 | one main |\n| 2 | two |\n"
        branch_page = "| A | B |\n| --- | --- |\n| 1 | one |\n| 2 | two branch |\n"
        expected_merged = "| A | B |\n| --- | --- |\n| 1 | one main |\n| 2 | two branch |\n"
        _init_repo(self.repo, {"page.md": base_page})
        _run_git(self.repo, "checkout", "-b", "pr-edits")
        branch_sha = _commit_files(self.repo, {"page.md": branch_page}, "Branch edits row 2")
        _run_git(self.repo, "checkout", "main")
        main_sha = _commit_files(self.repo, {"page.md": main_page}, "Main edits row 1")
        merge_sha = _make_merge_commit(
            self.repo,
            "main",
            "pr-edits",
            resolved_files={"page.md": expected_merged},
            message="Merge page edits",
        )
        self._enter_repo()

        _, found_main = rm.replay("main", merge_sha, main_sha, branch_sha)
        by_rule = {rule: outcome for rule, _, outcome, _ in found_main}
        self.assertEqual(by_rule, {"added_lines": "refused", "edits": "same"})

        _, found_open = rm.replay("open", "999", main_sha, branch_sha)
        by_rule_open = {rule: outcome for rule, _, outcome, _ in found_open}
        self.assertEqual(by_rule_open, {"added_lines": "refused", "edits": "settled"})

    def test_replay_branches_skips_shared_ledgers_and_non_markdown(self) -> None:
        base_log = LOG_HEADER + LOG_BASE_ROW
        base_page = "| A | B |\n| --- | --- |\n| 1 | one |\n| 2 | two |\n"
        _init_repo(self.repo, {"LOG.md": base_log, "raw.txt": "x\n", "page.md": base_page})
        _run_git(self.repo, "checkout", "-b", "pr-sync")
        branch_sha = _commit_files(
            self.repo,
            {
                "LOG.md": base_log + "| 2026-12-27 | T-301 | @b | #301 | Q | R | S | N |\n",
                "raw.txt": "branch\n",
                "page.md": "| A | B |\n| --- | --- |\n| 1 | one |\n| 2 | two branch |\n",
            },
            "Branch changes",
        )
        _run_git(self.repo, "checkout", "main")
        main_sha = _commit_files(
            self.repo,
            {
                "LOG.md": base_log + "| 2026-12-27 | T-302 | @m | #302 | Q | R | S | N |\n",
                "raw.txt": "main\n",
                "page.md": "| A | B |\n| --- | --- |\n| 1 | one main |\n| 2 | two |\n",
            },
            "Main changes",
        )
        merge_sha = _make_merge_commit(
            self.repo,
            "pr-sync",
            "main",
            resolved_files={
                "LOG.md": base_log
                + "| 2026-12-27 | T-302 | @m | #302 | Q | R | S | N |\n"
                + "| 2026-12-27 | T-301 | @b | #301 | Q | R | S | N |\n",
                "raw.txt": "merged\n",
                "page.md": "| A | B |\n| --- | --- |\n| 1 | one main |\n| 2 | two branch |\n",
            },
            message="Sync main into branch",
        )
        self._enter_repo()
        _, found = rm.replay("branches", merge_sha, main_sha, branch_sha)
        files_seen = {rel for _, rel, _, _ in found}
        self.assertEqual(files_seen, {"page.md"})
        by_rule = {rule: outcome for rule, _, outcome, _ in found}
        self.assertEqual(by_rule, {"added_lines": "refused", "edits": "same"})

    def test_past_merges_distinguishes_main_branches_and_since(self) -> None:
        _init_repo(self.repo, {"a.md": "base\n"}, date="2026-12-20T10:00:00Z")

        # Old merge into main (before --since 2026-12-26)
        _run_git(self.repo, "checkout", "-b", "old-pr", date="2026-12-20T11:00:00Z")
        _commit_files(self.repo, {"old.md": "old\n"}, "Old PR", date="2026-12-20T11:00:00Z")
        _run_git(self.repo, "checkout", "main", date="2026-12-20T12:00:00Z")
        _commit_files(self.repo, {"m0.md": "m0\n"}, "Main 0", date="2026-12-20T12:00:00Z")
        old_merge = _make_merge_commit(
            self.repo, "main", "old-pr", message="Old merge", date="2026-12-20T13:00:00Z"
        )

        # Recent PR branch that merges main into itself, then merges into main
        _run_git(self.repo, "checkout", "-b", "new-pr", date="2026-12-26T10:00:00Z")
        pr_commit = _commit_files(self.repo, {"pr.md": "pr\n"}, "PR work", date="2026-12-26T10:00:00Z")
        _run_git(self.repo, "checkout", "main", date="2026-12-26T11:00:00Z")
        main_mid = _commit_files(self.repo, {"m1.md": "m1\n"}, "Main 1", date="2026-12-26T11:00:00Z")

        branch_merge = _make_merge_commit(
            self.repo, "new-pr", "main", message="Merge main into new-pr", date="2026-12-26T12:00:00Z"
        )
        _run_git(self.repo, "checkout", "main", date="2026-12-26T13:00:00Z")
        main_before_merge = _commit_files(
            self.repo, {"m2.md": "m2\n"}, "Main 2", date="2026-12-26T13:00:00Z"
        )
        main_merge = _make_merge_commit(
            self.repo, "main", "new-pr", message="Merge new-pr into main", date="2026-12-26T14:00:00Z"
        )

        self._enter_repo()
        main_cases = rm.past_merges("main", "2026-12-26", "main")
        self.assertEqual(main_cases, [("main", main_merge, main_before_merge, branch_merge)])
        self.assertNotIn(old_merge, [c[1] for c in main_cases])

        branch_cases = rm.past_merges("branches", "2026-12-26", "main")
        # For branches, main commit (parents[1]) comes first, branch commit (parents[0]) second.
        self.assertEqual(branch_cases, [("branches", branch_merge, main_mid, pr_commit)])

        all_main_cases = rm.past_merges("main", "2026-12-19", "main")
        self.assertEqual(len(all_main_cases), 2)


class TestReplayMergesCLI(unittest.TestCase):
    def _stage_tools(self, dst: Path) -> Path:
        for name in ("ledger_pilot.py", "replay_merges.py"):
            shutil.copy(TOOLS_DIR / name, dst / name)
        return dst / "replay_merges.py"

    def _run_cli(self, script: Path, args: list[str], cwd: Path) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, "-I", str(script), *args],
            cwd=cwd,
            env=_isolated_git_env(),
            capture_output=True,
            text=True,
            check=False,
        )

    def test_cli_help_and_invalid_args(self) -> None:
        script = TOOLS_DIR / "replay_merges.py"
        res_help = self._run_cli(script, ["--help"], cwd=TOOLS_DIR.parent)
        self.assertEqual(res_help.returncode, 0, res_help.stderr)
        for token in ("main", "branches", "open", "--since", "--ref", "--write"):
            self.assertIn(token, res_help.stdout)

        res_bad = self._run_cli(script, ["not-a-kind"], cwd=TOOLS_DIR.parent)
        self.assertEqual(res_bad.returncode, 2)

        res_missing = self._run_cli(script, [], cwd=TOOLS_DIR.parent)
        self.assertEqual(res_missing.returncode, 2)

    def test_cli_main_comparison_worst_file_refused_and_write(self) -> None:
        base_log = LOG_HEADER + LOG_BASE_ROW
        row_m1 = "| 2026-12-27 | T-401 | @a | #401 | M1 | R | S | N |\n"
        row_b1 = "| 2026-12-27 | T-402 | @b | #402 | B1 | R | S | N |\n"
        row_m2 = "| 2026-12-27 | T-403 | @c | #403 | M2 | R | S | N |\n"
        row_b2 = "| 2026-12-27 | T-404 | @d | #404 | B2 | R | S | N |\n"

        with tempfile.TemporaryDirectory(prefix="replay_cli_repo_") as tmp_repo, tempfile.TemporaryDirectory(
            prefix="replay_cli_tools_"
        ) as tmp_tools:
            repo = Path(tmp_repo).resolve()
            tools = Path(tmp_tools).resolve()
            script = self._stage_tools(tools)

            _init_repo(repo, {"LOG.md": base_log, "code.txt": "v0\n", "other.md": "o0\n"})

            # Merge 1: clean merge (no conflict)
            _run_git(repo, "checkout", "-b", "pr1")
            _commit_files(repo, {"other.md": "o1\n"}, "PR1 clean")
            _run_git(repo, "checkout", "main")
            _commit_files(repo, {"m_clean.md": "mc\n"}, "Main clean")
            _make_merge_commit(repo, "main", "pr1", message="Merge 1 clean")

            # Merge 2: ledger-only conflict resolved identically -> same
            _run_git(repo, "checkout", "-b", "pr2")
            _commit_files(repo, {"LOG.md": base_log + row_b1}, "PR2 log")
            _run_git(repo, "checkout", "main")
            _commit_files(repo, {"LOG.md": base_log + row_m1}, "Main log 1")
            merge_same = _make_merge_commit(
                repo,
                "main",
                "pr2",
                resolved_files={"LOG.md": base_log + row_m1 + row_b1},
                message="Merge 2 same",
            )

            # Merge 3: two conflicted files (LOG.md -> same, code.txt -> refused) => worst-file is refused
            cur_log = base_log + row_m1 + row_b1
            _run_git(repo, "checkout", "-b", "pr3")
            _commit_files(repo, {"LOG.md": cur_log + row_b2, "code.txt": "b\n"}, "PR3 mixed")
            _run_git(repo, "checkout", "main")
            _commit_files(repo, {"LOG.md": cur_log + row_m2, "code.txt": "m\n"}, "Main mixed")
            merge_refused = _make_merge_commit(
                repo,
                "main",
                "pr3",
                resolved_files={"LOG.md": cur_log + row_m2 + row_b2, "code.txt": "merged\n"},
                message="Merge 3 mixed",
            )

            table = tools / "replay-merges.csv"
            # Matching CSV -> exit 0
            table.write_text(
                "into,merge,tool_of_3499,added_lines,edits\n"
                f"main,{merge_same},same,same,same\n"
                f"main,{merge_refused},refused,refused,refused\n",
                encoding="utf-8",
            )
            cmd = ["main", "--ref", "main", "--since", "2026-12-26", "--jobs", "1"]
            res_ok = self._run_cli(script, cmd, cwd=repo)
            self.assertEqual(res_ok.returncode, 0, res_ok.stdout + res_ok.stderr)
            self.assertIn("3 merges, git stops in 2", res_ok.stdout)
            self.assertIn("added_lines: 1 refused, 1 same", res_ok.stdout)
            self.assertIn("edits: 1 refused, 1 same", res_ok.stdout)
            self.assertIn("2 of these merges are recorded in replay-merges.csv, 0 of them with another outcome", res_ok.stdout)

            # --refused prints the refused file and reason
            res_refused = self._run_cli(script, [*cmd, "--refused"], cwd=repo)
            self.assertEqual(res_refused.returncode, 0, res_refused.stdout + res_refused.stderr)
            self.assertIn(f"{merge_refused[:12]} code.txt: refused", res_refused.stdout)
            self.assertIn("not a Markdown file", res_refused.stdout)

            # Mismatched CSV -> exit 1 and reports differing merge
            table.write_text(
                "into,merge,tool_of_3499,added_lines,edits\n"
                f"main,{merge_same},same,order,same\n",
                encoding="utf-8",
            )
            res_diff = self._run_cli(script, cmd, cwd=repo)
            self.assertEqual(res_diff.returncode, 1, res_diff.stdout + res_diff.stderr)
            self.assertIn("1 of them with another outcome", res_diff.stdout)
            self.assertIn(merge_same, res_diff.stdout)

            # --write updates existing row and appends unrecorded merge
            res_write = self._run_cli(script, [*cmd, "--write"], cwd=repo)
            self.assertEqual(res_write.returncode, 0, res_write.stdout + res_write.stderr)
            with table.open(encoding="utf-8", newline="") as f:
                written = {row["merge"]: row for row in csv.DictReader(f)}
            self.assertEqual(
                written[merge_same],
                {
                    "into": "main",
                    "merge": merge_same,
                    "tool_of_3499": "same",
                    "added_lines": "same",
                    "edits": "same",
                },
            )
            self.assertEqual(
                written[merge_refused],
                {
                    "into": "main",
                    "merge": merge_refused,
                    "tool_of_3499": "",
                    "added_lines": "refused",
                    "edits": "refused",
                },
            )
            # Re-checking after --write passes cleanly
            res_after = self._run_cli(script, cmd, cwd=repo)
            self.assertEqual(res_after.returncode, 0, res_after.stdout + res_after.stderr)

    def test_cli_open_missing_head_prints_fetch_command(self) -> None:
        with tempfile.TemporaryDirectory(prefix="replay_open_miss_") as tmp_repo, tempfile.TemporaryDirectory(
            prefix="replay_open_tools_"
        ) as tmp_tools:
            repo = Path(tmp_repo).resolve()
            tools = Path(tmp_tools).resolve()
            script = self._stage_tools(tools)

            main_sha = _init_repo(repo, {"LOG.md": LOG_HEADER + LOG_BASE_ROW})
            missing_sha = "1234567890abcdef1234567890abcdef12345678"
            (tools / "replay-open-prs.csv").write_text(
                "pr,main,head,tool_of_3499,added_lines,edits\n"
                f"500,{main_sha},{missing_sha},refused,refused,refused\n",
                encoding="utf-8",
            )
            res = self._run_cli(script, ["open", "--jobs", "1"], cwd=repo)
            self.assertEqual(res.returncode, 1, res.stdout + res.stderr)
            self.assertIn("Fetch these heads first:", res.stdout)
            self.assertIn(missing_sha, res.stdout)

    def test_cli_open_present_heads_clean_settled_refused(self) -> None:
        base_log = LOG_HEADER + LOG_BASE_ROW
        row_main = "| 2026-12-27 | T-501 | @m | #501 | M | R | S | N |\n"
        row_pr = "| 2026-12-27 | T-502 | @p | #502 | P | R | S | N |\n"

        with tempfile.TemporaryDirectory(prefix="replay_open_repo_") as tmp_repo, tempfile.TemporaryDirectory(
            prefix="replay_open_tools_"
        ) as tmp_tools:
            repo = Path(tmp_repo).resolve()
            tools = Path(tmp_tools).resolve()
            script = self._stage_tools(tools)

            _init_repo(
                repo,
                {"LOG.md": base_log, "note.md": "Original sentence.\n", "extra.md": "e0\n"},
            )

            # PR 1: clean (touches extra.md only)
            _run_git(repo, "checkout", "-b", "open-clean")
            head_clean = _commit_files(repo, {"extra.md": "e1\n"}, "Open clean")

            # PR 2: settled (appends to LOG.md while main also appends to LOG.md)
            _run_git(repo, "checkout", "main")
            _run_git(repo, "checkout", "-b", "open-settled")
            head_settled = _commit_files(repo, {"LOG.md": base_log + row_pr}, "Open settled")

            # PR 3: refused (both sides edit the same sentence in note.md)
            _run_git(repo, "checkout", "main")
            _run_git(repo, "checkout", "-b", "open-refused")
            head_refused = _commit_files(
                repo, {"note.md": "Original sentence edited by branch.\n"}, "Open refused"
            )

            # Advance main
            _run_git(repo, "checkout", "main")
            main_sha = _commit_files(
                repo,
                {"LOG.md": base_log + row_main, "note.md": "Original sentence edited by main.\n"},
                "Main advances",
            )

            table = tools / "replay-open-prs.csv"
            table.write_text(
                "pr,main,head,tool_of_3499,added_lines,edits\n"
                f"10,{main_sha},{head_clean},clean,clean,clean\n"
                f"11,{main_sha},{head_settled},settled,settled,settled\n"
                f"12,{main_sha},{head_refused},refused,refused,refused\n",
                encoding="utf-8",
            )
            res = self._run_cli(script, ["open", "--jobs", "1"], cwd=repo)
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertIn("3 merges, git stops in 2", res.stdout)
            self.assertIn("added_lines: 1 clean, 1 refused, 1 settled", res.stdout)
            self.assertIn("edits: 1 clean, 1 refused, 1 settled", res.stdout)
            self.assertIn("3 of these merges are recorded in replay-open-prs.csv, 0 of them with another outcome", res.stdout)


class TestGitIsolation(unittest.TestCase):
    @staticmethod
    def _snapshot_repo(repo: Path) -> dict[str, object]:
        index_bytes = (repo / ".git" / "index").read_bytes()
        head_text = (repo / ".git" / "HEAD").read_text(encoding="utf-8")
        config_local = _run_git(repo, "config", "--local", "--list").stdout
        index_stage = _run_git(repo, "ls-files", "--stage").stdout
        status = _run_git(repo, "--no-optional-locks", "status", "--porcelain=v1").stdout
        refs = _run_git(repo, "show-ref").stdout
        working_files = {
            p.relative_to(repo).as_posix(): p.read_bytes()
            for p in sorted(repo.rglob("*"))
            if p.is_file() and ".git" not in p.parts
        }
        return {
            "config_local": config_local,
            "index_bytes": index_bytes,
            "index_stage": index_stage,
            "status": status,
            "refs": refs,
            "head": head_text,
            "working_files": working_files,
        }

    def test_inherited_git_env_and_hooks_leave_second_repo_unchanged(self) -> None:
        base_log = LOG_HEADER + LOG_BASE_ROW
        row_main = "| 2026-12-27 | T-601 | @m | #601 | Main | R | S | N |\n"
        row_branch = "| 2026-12-27 | T-602 | @b | #602 | Branch | R | S | N |\n"
        orig_cwd = os.getcwd()
        self.addCleanup(os.chdir, orig_cwd)

        with tempfile.TemporaryDirectory(prefix="replay_iso_other_") as tmp_other, tempfile.TemporaryDirectory(
            prefix="replay_iso_target_"
        ) as tmp_target, tempfile.TemporaryDirectory(
            prefix="replay_iso_tools_"
        ) as tmp_tools, tempfile.TemporaryDirectory(
            prefix="replay_iso_poison_"
        ) as tmp_poison:
            other_repo = Path(tmp_other).resolve()
            target_repo = Path(tmp_target).resolve()
            tools_dir = Path(tmp_tools).resolve()
            poison_dir = Path(tmp_poison).resolve()

            # Create a second disposable repository with distinctive config and files.
            _init_repo(other_repo, {"sentinel.txt": "untouched\n", "LOG.md": "other repo log\n"})
            _run_git(other_repo, "config", "user.name", "Sentinel Owner")
            _run_git(other_repo, "config", "custom.sentinel", "keep-me")
            before = self._snapshot_repo(other_repo)

            # Create a poison global config and pre-commit hook that would fail and leave a marker if invoked.
            poison_hooks = poison_dir / "hooks"
            poison_hooks.mkdir()
            hook_marker = poison_dir / "hook_ran"
            pre_commit = poison_hooks / "pre-commit"
            pre_commit.write_text(
                f"#!/bin/sh\necho ran > '{hook_marker}'\nexit 1\n",
                encoding="utf-8",
            )
            pre_commit.chmod(0o755)
            poison_gitconfig = poison_dir / "gitconfig"
            poison_gitconfig.write_text(
                f"[user]\n\tname = Poison Global\n[core]\n\thooksPath = {poison_hooks}\n",
                encoding="utf-8",
            )

            polluted_env = {
                "GIT_DIR": str(other_repo / ".git"),
                "GIT_WORK_TREE": str(other_repo),
                "GIT_INDEX_FILE": str(other_repo / ".git" / "index"),
                "GIT_COMMON_DIR": str(other_repo / ".git"),
                "GIT_OBJECT_DIRECTORY": str(other_repo / ".git" / "objects"),
                "GIT_CONFIG_GLOBAL": str(poison_gitconfig),
                "GIT_CONFIG_COUNT": "1",
                "GIT_CONFIG_KEY_0": "core.hooksPath",
                "GIT_CONFIG_VALUE_0": str(poison_hooks),
            }

            with unittest.mock.patch.dict(os.environ, polluted_env):
                # 1. Fixture helpers must target target_repo, not other_repo, and ignore poison hooks/config.
                _init_repo(target_repo, {"LOG.md": base_log})
                toplevel = _run_git(target_repo, "rev-parse", "--show-toplevel").stdout.strip()
                self.assertEqual(toplevel, str(target_repo))
                _run_git(target_repo, "checkout", "-b", "pr-iso")
                branch_sha = _commit_files(target_repo, {"LOG.md": base_log + row_branch}, "Branch log")
                _run_git(target_repo, "checkout", "main")
                main_sha = _commit_files(target_repo, {"LOG.md": base_log + row_main}, "Main log")
                merge_sha = _make_merge_commit(
                    target_repo,
                    "main",
                    "pr-iso",
                    resolved_files={"LOG.md": base_log + row_main + row_branch},
                    message="Merge isolated",
                )

                # 2. CLI runner must isolate subprocesses even when caller os.environ is polluted.
                cli_helper = TestReplayMergesCLI()
                script = cli_helper._stage_tools(tools_dir)
                (tools_dir / "replay-merges.csv").write_text(
                    f"into,merge,tool_of_3499,added_lines,edits\nmain,{merge_sha},same,same,same\n",
                    encoding="utf-8",
                )
                res_cli = cli_helper._run_cli(
                    script,
                    ["main", "--ref", "main", "--since", "2026-12-26", "--jobs", "1"],
                    cwd=target_repo,
                )
                self.assertEqual(res_cli.returncode, 0, res_cli.stdout + res_cli.stderr)
                self.assertIn("1 merges, git stops in 1", res_cli.stdout)

                # 3. End-to-end test module startup (setUpModule) under polluted inherited env.
                res_sub = subprocess.run(
                    [
                        sys.executable,
                        "-I",
                        str(Path(__file__).resolve()),
                        "TestReplayOnSyntheticRepo.test_show_existing_and_missing_file",
                    ],
                    cwd=TOOLS_DIR.parent,
                    env=os.environ.copy(),
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(res_sub.returncode, 0, res_sub.stdout + res_sub.stderr)

                # 4. Whole-process isolation protects direct in-process replay_merges calls.
                with unittest.mock.patch.dict(os.environ, _isolated_git_env(os.environ), clear=True):
                    os.chdir(target_repo)
                    self.assertEqual(rm.show("HEAD", "LOG.md"), base_log + row_main + row_branch)
                    self.assertEqual(rm.show("HEAD", "sentinel.txt"), "")
                    self.assertEqual(
                        rm.past_merges("main", "2026-12-26", "main"),
                        [("main", merge_sha, main_sha, branch_sha)],
                    )
                    _, found = rm.replay("main", merge_sha, main_sha, branch_sha)
                    by_rule = {rule: outcome for rule, _, outcome, _ in found}
                    self.assertEqual(by_rule, {"added_lines": "same", "edits": "same"})

            after = self._snapshot_repo(other_repo)
            self.assertEqual(after, before)
            self.assertFalse(hook_marker.exists(), "Poison pre-commit hook should never run")


if __name__ == "__main__":
    unittest.main()
