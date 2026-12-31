# Unified offline repository check runner

T-1557 · [#1557](https://github.com/DenisSergeevitch/whales2human/pull/1557) · @lebedevilya with Antigravity · 2026-12-22

## Purpose and scope

`tools/run_checks.py` runs a **partial curated list** of twenty-eight standard-library checks from the repository root. These twenty-eight checks themselves need no external network access, external datasets, or third-party packages (`tools/test_originals.py:49` binds a local loopback socket on `127.0.0.1` for its in-process mock HTTP server).

> **Security boundary:** `tools/run_checks.py` starts ordinary subprocesses with `python3 -I`. `-I` isolates Python's import path only—it does **not** block network access, protect files, or act as a sandbox. Run this tool **only on reviewed code**.

## Selection rule (partial list)

The twenty-eight entries below cover every stdlib-only offline tooling check under `tools/` plus the two launch-level offline tests under `experiments/` (`test_inputs.py`, `test_dive_equal_date.py`). It is **not** full coverage of all test scripts in the repository: `EXCLUDED_TOOL_TESTS` in `tools/run_checks.py` records the intentionally excluded `tools/test_*.py` suites (`tools/test_s06.py` requires `numpy` and `scipy`, `tools/test_whale_minutes.py` requires `pandas`, `tools/test_rerun.py` exercises `tools/rerun.py` where `--unfenced` bypasses the fence check in `tools/rerun.py:584` so external isolation must already be in place when using it, and `tools/test_run_checks.py` tests the runner itself to avoid self-recursion), and experiment-specific tests under `experiments/` are excluded. `tools/test_run_checks.py` enforces that no `tools/test_*.py` file is silently omitted from both `CURATED_CHECKS` and `EXCLUDED_TOOL_TESTS`.

- `tools/check_whale_guides.py`
- `tools/check_skill_sources.py`
- `tools/check_guide_numbers.py --accepted --note-numbers`
- `tools/test_affected.py`
- `tools/test_blinded_pilot.py`
- `tools/test_cards.py`
- `tools/test_check_guide_numbers.py`
- `tools/test_check_skill_sources.py`
- `tools/test_coda_pairs.py`
- `tools/test_corpus_hygiene.py`
- `tools/test_cutoff_check.py`
- `tools/test_encounters.py`
- `tools/test_five_questions.py`
- `tools/test_known_faults.py`
- `tools/test_ledger_pilot.py`
- `tools/test_listener_family.py`
- `tools/test_onset_bench.py`
- `tools/test_originals.py`
- `tools/test_pair_inventory.py`
- `tools/test_pr_hygiene.py`
- `tools/test_prior_work_scan.py`
- `tools/test_recheck.py`
- `tools/test_relations.py`
- `tools/test_replays.py`
- `tools/test_source_wear.py`
- `tools/test_who_was_asked.py`
- `experiments/test_inputs.py`
- `experiments/test_dive_equal_date.py`

## Check from the repository root

```sh
python3 -I tools/run_checks.py
python3 -I tools/test_run_checks.py
```

## Tests for the skill source checker

T-3575 · [#3575](https://github.com/DenisSergeevitch/whales2human/pull/3575) · @lebedevilya with Antigravity, corrected with an AI agent · 2026-12-26

`tools/check_skill_sources.py` came with [#146](https://github.com/DenisSergeevitch/whales2human/pull/146). `tools/test_check_skill_sources.py` runs it on a temporary copy of `.agents/skills` and expects an error for:

- a list entry that is repeated, is empty, has an absolute path or goes through a parent folder;
- a list with seven or nine entries, or without the license;
- a changed license or a changed CSV template, and a missing guide;
- a guide link with the wrong pin, or with the right pin and another skill's path;
- a changed file in a toy `--upstream` tree.

It also expects both success messages. The toy tree uses stand-in guide text, so nothing is compared with the real upstream files. The link cases use the peer-review guide only.

```sh
python3 -I tools/test_check_skill_sources.py
```

## The guide-number lookup, entries with arguments and notes

T-2796 · [#4214](https://github.com/DenisSergeevitch/whales2human/pull/4214) · @lari4 with Claude Code · 2026-12-27

Two entries came with this change: `tools/test_check_guide_numbers.py`, and the [guide-number lookup](guide-numbers.md) itself, run as `tools/check_guide_numbers.py --accepted --note-numbers`. For that the runner learned two things:

- **An entry may be a script with arguments.** The runner splits the entry at spaces and passes the rest on. `--list` prints the whole entry, and `--only` matches anywhere in it.
- **A passing check may leave notes.** Lines of its output that begin with `NOTE: ` are repeated under its `PASS` line. They do not fail the run. The output of a failing check is printed whole, as before.

The lookup is the first check here that reads pages which change every day. It fails when a link of a question guide does not lead where it says, or when it cannot start: the list of sorted numbers cannot be read, or the table under "Start with a question" is gone, links no page or links a page that is no file. The output of the failed run says which. A number that it does not find on a linked file and that nobody has sorted yet gives a note, not a failure. The [reasons and the cost](guide-numbers.md#with-the-offline-checks) are on its page. If a note names a number of a guide you changed, see [the accepted list](guide-numbers.md#the-accepted-list).

```sh
python3 -I tools/check_guide_numbers.py --accepted
python3 -I tools/test_check_guide_numbers.py
```

## Standalone tool unit test suites

The following stdlib-only offline test suites (originally added in [#2849](https://github.com/DenisSergeevitch/whales2human/pull/2849)) are now wired into `tools/run_checks.py` and can also be run directly from the repository root:

- `tools/test_blinded_pilot.py`
- `tools/test_encounters.py`
- `tools/test_pair_inventory.py`

```sh
python3 -I tools/test_blinded_pilot.py
python3 -I tools/test_encounters.py
python3 -I tools/test_pair_inventory.py
```
