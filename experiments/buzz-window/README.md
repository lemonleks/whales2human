# Which minute predicts a buzz on the other whale?

**T-5276** · [Article](../../theories/failed/buzz-window.md) · [Protocol and timing](plan.md) · [Scores and checks](RESULTS.md) · [Mathematical argument](MATH.md) · [Data and credits](SOURCES.md) · [Aggregate results](expected.json)

31 December 2026 · @astandrik with OpenAI Codex · [#5276](https://github.com/DenisSergeevitch/whales2human/pull/5276)

On four 2019 encounters, using A's last complete tag minute saved **1.859%** of context log loss when predicting a new buzz on B. Ending A's minute exactly 30 s before the prediction **increased** loss by **0.826%**. Restricting both training and testing to the same 372 decisions preserves the reversal. The second score, Brier error, still improves at 30 s.

The original event times stay fixed. The [article](../../theories/failed/buzz-window.md) explains the difference between changing a time window and shifting a clock. The later search over 60,000 window ages and both directions of transfer across years was exploratory. All seven encounters had been studied before. Codex designed the comparisons, wrote and checked the programs and prepared the text.

## Reproduction

From this directory, the first command checks the stored aggregates and their SHA-256 using only the Python standard library. Expect 392/397 forecasts, 372 shared, 590 passing fixed-weight settings and 1,080 reaching 1% with an optimized weight. This step reads no observations. For the tests or the replay use a separate environment with the packages in [requirements.txt](requirements.txt). The full path also needs a C++17 compiler. Tested with CPython 3.12.14 and Apple clang 17 on arm64. No R installation is needed.

~~~sh
python3 -ISB -Werror validate.py
python3 -IB -Werror -m unittest discover -s . -p 'test_*.py' -v
~~~

Set REPO to a clone containing the pinned commit. Use an empty private directory for DATA outside the checkout. These commands fetch the three external files and extract the three repository inputs. On Linux, `sha256sum -c` can replace `shasum -a 256 -c`.

~~~sh
set -eu
umask 077
: "${REPO:?Set REPO to an existing whales2human clone}"
: "${DATA:?Set DATA to an empty directory outside the repository}"
test -d "$DATA"
test -z "$(ls -A "$DATA")"
git -C "$REPO" archive --format=tar 7abdb0b830253f3300c3d858a40312672b994f55 -- \
  experiments/buzz-key/reference.csv \
  experiments/dc-blackfish-audit/extract/s2648r_audit_rc_buzz.csv.gz \
  experiments/tagged-course/norway/table.py > "$DATA/repo.tar"
tar xf "$DATA/repo.tar" -C "$DATA"
curl -fsSL --proto '=https' --proto-redir '=https' \
  'https://raw.githubusercontent.com/PaulWens/sperm-whale-RL-v-Distance/0a36e4c7cccc514bf19796b3ae5f087bda9d4904/Supplementary_data.Rdata' \
  -o "$DATA/Supplementary_data.Rdata"
curl -fsSL --proto '=https' --proto-redir '=https' \
  'https://pure.st-andrews.ac.uk/ws/portalfiles/portal/266434262/Manuscript_mtab_etab.Rd' \
  -o "$DATA/Manuscript_mtab_etab.Rd"
curl -fsSL --proto '=https' --proto-redir '=https' \
  'https://osf.io/download/6ac6e69e73f202a07cf7ce6f/?version=1' \
  -o "$DATA/experiment_clean.RData"
HERE=$(pwd)
(cd "$DATA" && shasum -a 256 -c "$HERE/inputs.sha256")
~~~

If a download fails, see [the original archives](SOURCES.md) and [input digests](inputs.sha256). Do not substitute another release. Each replay needs a **new path** outside DATA and any checkout. Keep the inputs and row-level diagnostics private.

~~~sh
L="$DATA/Supplementary_data.Rdata"
E="$DATA/Manuscript_mtab_etab.Rd"
R="$DATA/experiment_clean.RData"
D=$(mktemp -d)
python3 -IB -Werror replay.py "$DATA" "$L" "$E" "$R" "$D/verification"
python3 -ISB -Werror validate.py "$D/verification"
~~~

The full run compiles four executables in temporary storage. It verifies and imports the pinned table reader from #3847 for ancillary clock and coverage checks. Expect `All steps passed` from the runner and `Fresh reports match` from the validator. Inspect `steps.log` for test outcomes. The checks need assertions enabled. Keep compiler and Python optimizations at the settings used by the runner.

For a shorter run, use the three repository files plus the S160W file. Set `L="$DATA/Supplementary_data.Rdata"`. The two other downloads and the six-file checksum command can be skipped on this path. The two dashes stand in for unused files. This checks the primary comparison and placement bounds. It skips the grid search, cross-year transfer and independent source replay.

~~~sh
D=$(mktemp -d)
python3 -IB -Werror replay.py "$DATA" "$L" - - "$D/quick" --quick
~~~

### Audit trail

- [PLAN.md](plans/PLAN.md) preceded the new results. [FOLLOWUP.md](plans/FOLLOWUP.md) and [RESOLUTION.md](plans/RESOLUTION.md) define exploratory follow-ups. [TRANSFER.md](plans/TRANSFER.md) preceded the earlier-date scores, but earlier studies already used those records. [ENVELOPE.md](plans/ENVELOPE.md), [CONTINUUM.md](plans/CONTINUUM.md), [CLOCKS.md](plans/CLOCKS.md) and [DIAGNOSTICS.md](plans/DIAGNOSTICS.md) describe added falsification attempts. Do not count a selected lag as an independent success.
- [study.py](study.py) checks the original cases, eligibility and 2019 fits. [placements.py](placements.py) enforces a single edge assignment in adjacent windows and exhausts every run. [sensitivity.py](sensitivity.py) profiles ages and clock readings. [transport.py](transport.py) applies the rule across release years.
- [prepare.py](prepare.py) generates temporary, local features. [engine.hpp](engine.hpp), [grid.cpp](grid.cpp), [cross.cpp](cross.cpp), [drop.cpp](drop.cpp) and [continuous.cpp](continuous.cpp) perform the sweeps. The supporting code uses one CPU process at a time. The age loop has no random selection. No observation is multiplied by the number of ages.
- [inspect_grid.py](inspect_grid.py) checks the boundaries and all 590 successful fixed-weight ages in Python, including rotations. [rawcheck.py](rawcheck.py), [verify_grid.py](verify_grid.py) and [submillisecond.py](submillisecond.py) recompute from original archived vectors, independent time joins and augmented least squares. The programs were written by the same agent. That cross-check uses a separate implementation on the same field observations.
- [clock_data.py](clock_data.py), [clocks_joint.py](clocks_joint.py) and [diagnostics.py](diagnostics.py) cover sonar, possible clock shifts, the two critical cases and removal of a direction-specific lag. [validate.py](validate.py) verifies the results against [the stored aggregate record](expected.json). The checksum of this record is in [expected.sha256](expected.sha256). Local checks include the years, shared targets, derivative sign, interval edges, altered denominators and missing evidence.
