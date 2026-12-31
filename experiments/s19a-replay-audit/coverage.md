# What ran and what failed

[Study results and replay](README.md) · [File ledger](screen.csv) · [Attempt ledger](attempts.csv)

These historical logs describe a local execution screen. They are **not**
1,128 independent scientific tests. Stage one had 38 files (19 paired
scorers and checkers) among 1,383 added experiment Python files. Of the
rest, 144 contained a direct S19A token and 1,201 did not. Indirect reads
can be missed. Stage two combines the 144 with 984 older entries marked
“does not run here” by [#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592).
Of the older entries 303 had a direct reference. Others were in the wider
candidate set. The two revisions are identified in the [plan](plan.md).

| File group | S19A opened, exit 0 | Other exit 0 | Help only | Failed or limited | Skipped |
|---|---:|---:|---:|---:|---:|
| 7432, IDs 0–143 | 58 | 2 | 10 | 52 | 22 |
| c311, IDs 144–1127 | 3 | 0 | 3 | 978 | 0 |

All 1,128 compiled. 14 helpers lacked a CLI and eight files had prior
coverage in #4576, #4604 or #4910. The remaining 1,106 had 2,100
attempt records including retries and alternative tables. Join by id.
The ledger omits local paths, command arguments, error text and data.
An opening was observed by a Python audit hook or known from a targeted
command. This can miss native reads and includes integrity checks.
The screen retains successful attempts ahead of failures. The attempts
table preserves failures even when recovered. Negative return codes can
indicate resource limits. The failure categories reflect local runs,
including missing inputs, dependencies, blocked writes, networking or
subprocesses, command arguments, timeouts and input assertions.

Among 61 successful S19A opens, full repair yielded 14 identical outputs,
21 different and 26 without paired outputs. The S01 clock yielded the
same counts. For clicks alone the counts were 29, 22 and 10. Comparison
uses captured stdout and top-level output file digests. Even one changed
hash counts. These totals cannot tell how many decisions changed.
An empty variant cell means no recorded comparison. No inference follows
from a failed command. Early runs had incomplete inputs. Later retries
used additional inputs and dependencies, temporary copies with revised
data hashes, and in selected cases rebuilt links or revised count checks.
The local environment and its sequence of retries are not recreated by
replay.sh. Only the research tables named in that script are its targets.

## Additional observations retained from the screen

The [diagnostic replay](#replay-the-nine-diagnostics) covers every row
below. The table contrasts original with full repair. The [expected
output](diagnostics.txt) also includes duplicate-only and S01-clock
variants. These diagnostics do not enter the 19 five-test decisions.

| Program or ID | Original to full repair |
|---|---|
| first-turn-time (28) | Other marks 2,353 to 2,369. Still 57 selected calls across 11 dates, 16 acts after vs 25 before. Ratio 0.65 (0.27 to 1.55). |
| magnetic-twist (51) | 456 used in both. Reversible cases 87 to 88, nominal fraction 0.505388 to 0.507935. Both sensitivity ranges span 0.5. |
| overlap-background (64) | Temporary count assertions adjusted to the new sample. Cells 20 to 21, bouts 17 to 18, T 84 to 95, C 34 to 36. Advantage false in both. Adjusted assertions do not independently verify sample sizes. |
| paired-cue-credit-pace (67) | Stable improvement criterion missed in both. |
| surface-to-search (109) | Zero linked B dives in both. |
| third-listener-depth (119) | Leaving out 31 March gives +1.668 to +1.822. Leaving out 19 March gives −22.879 to −22.724. Direction still depends on date. |
| approach_independent.py (151) | Selecting the 27 S04 sheets listed in the pinned manifest restored the run. All four outputs have the same 827 lines. |
| descent-coordination/inputs.py (315) | Original hash accepted. Changed table rejected. Integrity check only. |
| next_role_april.py (758) | On sw103a only evidence.s22Sha256 changed in the final JSON. |

The #4340 branch is reported in [#5066](https://github.com/DenisSergeevitch/whales2human/pull/5066).
No raw audio, source rows or claims about a silent listener are included.

## Replay the nine diagnostics

Start with [the five-table replay](README.md#replay-from-the-repository-root)
in a clone with both study revisions. Keep the directory printed after
`Temporary outputs`. Use the same S01 file. Additional inputs are

* [S04](../../SOURCES.md#s04-may-recordings), a directory containing the
  27 XLS files listed under S04 in experiments/inputs.sha256 at c311.
  Other sheets are ignored. The original 29-file manifest including
  S01 and S19A must match the study's original digest.
* [S06](../../SOURCES.md#s06-depth-and-posture), a directory containing
  the 22 MAT files in experiments/heard-call.sha256 at 7432 plus
  sw15_061aprh10.mat, sw15_061cprh10.mat and sw15_090cprh10.mat.
  The runner checks these against experiments/inputs.sha256 at 7432.
* [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales),
  clall.txt. Keep this and all other source data outside git.

Use the main replay environment with xlrd 2.0.1. From the repository root
substitute the actual paths and run

```bash
d=experiments/s19a-replay-audit
bash "$d/diagnostics.sh" /path/to/first-replay-directory \
  /path/sperm-whale-dialogues.csv /path/S04 /path/S06 /path/clall.txt
```

[The launcher](diagnostics.sh) extracts the specific source programs
from both git commits to a new temporary directory. [The driver](diagnostics.py)
executes nine programs for each of original, clicks, both and exact.
These were the four tables used for these observations. Omission remains
a separate sensitivity analysis in the main replay. Per-program stdout
and stderr stay in the temporary directory and may contain private data.
The final line should read `Nine diagnostic comparisons match`. A differing
summary, unexpected exit code or input version stops the command.

### Reading the output

Each block starts with a table version. Leading numbers are ledger IDs.
The replay keeps the original algorithms and edits only temporary copies
of input hashes, dependent manifest hashes and the documented sample
count guard for 64. Its five counts are rows, T, C, cells and bouts.
The program recomputes them before comparison. This guard checks
repeatability against the earlier run, without independently validating
its selection rule. For 51 the all-row fields are sample size, reversible
cases, weighted fraction, lower, nominal and upper. For 67 the two
lines cover 5 and 10 ms in order. The first run uses historical links.
The additional 67-relinked run replaces these with the reconstructed
links from the main replay to check for stale row numbers.

151 reports the line count and SHA-256 of stdout. For 315 a rejection
of repaired bytes is the **expected** outcome. The driver requires
exit 1, a size or checksum diagnostic and zero passing files on each
changed input, with no fetch. For 758 it verifies the embedded input
digest, removes only that field and hashes the sorted final JSON.
The output comparisons cover the listed observations, not every line
of every program.

[Ledger recount](ledger.py) runs automatically. To check the historical
counts without data or study execution, run

```bash
python3 -I experiments/s19a-replay-audit/ledger.py > /tmp/s19a-ledger.txt
diff -u experiments/s19a-replay-audit/ledger.txt /tmp/s19a-ledger.txt
```

This re-aggregates published statuses. It cannot reconstruct the machine
state of the 2,100 original attempts or infer outcomes for missing inputs.

## Replay 28 additional output differences

The original ledger flags changed output even if only an input count changed.
This supplement reports the remaining 16 programs with differences under
the three repair columns, after setting aside the studies described above
and in the main report. These 28 pairs of successful runs were selected
**because** output changed. Multiple programs can cover one experiment.
They cannot estimate a rate of scientific reversals.

C = clicks (recount only), B = both (split with summed clock), E = exact
(split with S01 clock). A missing version makes no claim of invariance.
See [screen.csv](screen.csv) for equal outputs, failures and gaps.
The numbers are excerpts from each program's own diagnostics. They can
refer to development data or one setting only.

| ID and program | Comparisons | Example from the replay |
|---|---|---|
| 11 caller-own-reorient | B E | Development sw061b own calls 407 → 413, sw078a 70 → 71. |
| 17 coda-clock-transfer | C | Row 2 eligible counts 66/67 → 66/68. Linked stays 48. |
| 20 deep-coda-gap-attribution | C B E | Cross-tag equal-count contour pairs 1,745 → 1,766 in all three. |
| 24 dialogue-switch | C B E | April 16 whole counts 167 → 169 / 170 / 172 respectively. |
| 33 hear_who_residual_check | C B E | Development tau .5 decisions 69 → 71, agreements 32 → 33. |
| 88 s19a-calendar-patches | C B E | #4169 primary last column .675917 → .699462 / .708644 / .707294. |
| 98 shared-arrivals | C | Invalid 212 → 169, valid 3,147 → 3,190. |
| 100 shared-denominator | B E | Only input rows change, 3,933 → 3,960. Fixed ledger still supplies 461 links. |
| 111 switch-margin | B E | At setting 2 the first count rises from 2,888 to 2,910. |
| 127 turn-edges matrix | C | Main chains 24 → 25, any match stays 14. |
| 128 turn-edges support | C | Main length-five count 14 → 15. |
| 129 turn-edges turns | C | Main invalid losses 46 → 8. |
| 130 turn-edges verify | C | Main chains 1,993 → 2,014, interior 24 → 25, nonzero stays one. |
| 132 unanswered-pitch-screen | B E | Parent wearer codas 497 → 498. Both-wearer exclusions stay 102. |
| 134 voice-margin coverage | C | First fixed initial/delete/insert counts 68/13/8 → 75/14/9. |
| 135 voice-margin score | C | Matched rows 334 → 341. Final line still reports no initial direction. |

Start with the [core replay](README.md#replay-from-the-repository-root).
Pass its printed directory, the same S01 file, the S06 folder used above
and a **new** output directory. Review the pinned programs before running.

```bash
python3 -I experiments/s19a-replay-audit/outputs.py /path/to/first-replay-directory \
  /path/sperm-whale-dialogues.csv /path/S06 /path/to/new-output
```

[outputs.py](outputs.py) extracts the programs at 74327d6b, checks S01
and the four S19A hashes, substitutes the corresponding full and short
S19A pins in scratch Python and checksum files, and runs the
[44 commands](outputs.csv) with one numerical thread. DATA and OUT
denote external inputs and the fresh output directory. ID 100 deliberately
keeps the original cross-tag ledger. A changed input can make an inherited
link or label stale. This is a replay of the screen, not an endorsement
of downstream assignments.

Expected output is “Matched 44 outputs and generated 28 comparisons”.
Each original is reused for its variants. The runner compares complete
stdout SHA-256 values with the local audit captures and also checks the
three development exports from ID 11. Inspect each ID-version.diff for
all changed lines. A difference in floating point formatting can also
break a byte match. Source files and scratch output stay outside Git.

## What changed when six more S06 files became available?

Two development runs used fewer observations because
a missing file did not stop the command. Both programs logged the
skips. We compared the first successful capture with the expanded run
for IDs 6 and 11 in [attempts.csv](attempts.csv). The later successful
retries matched the expanded captures. We held the original
[S19A](../../SOURCES.md#s19a-retagged-deployment) table and both scorers
fixed and varied only which [S06](../../SOURCES.md#s06-depth-and-posture)
motion files they could read.

| Development comparison | Seven files | Thirteen files |
|---|---:|---:|
| 6 · caller-ascent-stay, pooled relative reduction in squared error of log surface stay | −.0364 | −.0832 |
| Eligible units, cue present, dates with positive gain | 26, 5, 3/5 | 37, 6, 1/6 |
| 11 · caller-own-reorient, C1 mean gain in squared degrees, positive dates | −1.479, 4/7 | −.636, 4/7 |
| Same model, C3 mean gain in squared degrees, positive dates | −1.028, 1/4 | −.623, 3/7 |

The [ascent scorer](../caller-ascent-stay/plan.md) pools held-out
errors across development dates. The [reorientation scorer](../caller-own-reorient/plan.md)
predicts the next ten seconds. C1 uses a wearer coda starting in the
last five seconds. C3 also requires no annotated wearer start in the
preceding 60 seconds before that coda. Each scorer leaves out one
development date at a time. Negative gains favor the respective baseline.
The change in available files alters the training and evaluation samples,
including the eligible dates for C3. Comparing these numbers cannot
isolate the effect of any single tag. No held-out confirmation sets
were opened for this comparison. The 19 study decisions are unchanged.

Use the main replay environment, original retagged CSV and a flat directory
of Jacobs et al. S06 MAT files. The seven initial files are sw15_061b,
sw15_078a, sw15_085a, sw15_090b, sw14_106a, sw14_114b and sw14_119a.
Add sw15_078b, sw15_078c, sw15_090a, sw14_106b, sw14_114a and sw14_119b.
Append prh10.mat to each stem. Other files are ignored. Supply a new
output directory outside the checkout.

```bash
python3 -I experiments/s19a-replay-audit/availability.py /path/retag.csv /path/S06 /path/new-comparison
```

[The runner](availability.py) checks the source hashes, extracts the
unchanged scorers and S06 reader at 74327d6b, and links the two subsets
in fresh directories. It checks all four standard outputs and both
development exports against [the original hashes](availability.sha256).
Expect “Both development comparisons match the historical captures.”
The sensor reader may also print its usual fault warnings on stderr.
