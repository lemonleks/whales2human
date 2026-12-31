# T-5100 · Whose depth do the other clicks predict?

[Article](../../theories/failed/depth-and-identity.md) · [PR #5100](https://github.com/DenisSergeevitch/whales2human/pull/5100) · [Plan and decisions](plan.md) · [Data and overlap](sources.md) · [Mathematics](method.md) · [Additional results](results.md)

Reproduce [#4784](https://github.com/DenisSergeevitch/whales2human/pull/4784), then ask whether the forecast can distinguish simultaneous targets. Adding neighbouring depths saves 23.65% of the original squared error. When targets can enter one another’s source means, the squared error of individual deviations rises 36.19% on simultaneous measured tracks. [Excluding all issued targets](results.md#excluding-targets-from-the-source-means) leaves too little evidence to generalize this result. The separate paired rule using both recent depth histories cannot save 5%, even after selective recovery of missing labels.

## Short check

Run from the repository root. Only Python 3.12 and the included files are needed.

~~~sh
python3 -ISB -Werror experiments/depth-and-identity/verify.py
~~~

Expect 2,085 measured outcomes, 115 cross-recorder links, 82 checks on another instrument and 167 file bounds. This checks the consistency of the [aggregate scores](evidence/results.json), [exact certificate](evidence/exact.json) and Lean input list. Reconstructing them from source is a separate step.

## Exact calculation from the repository

[Fourteen of the sixteen inputs](inputs.sha256) are in this repository. The files match [a2d0c5bac7](https://github.com/DenisSergeevitch/whales2human/tree/a2d0c5bac73e0e59e1694f3c26297547ede41d2e/experiments/whale-minutes). Leave them in the original directory structure. No audio or Parquet downloads and no third-party Python packages are needed for the rational check.

~~~sh
set -eu
umask 077
X=experiments/depth-and-identity
D=$(mktemp -d)
python3 -ISB -Werror "$X/exact.py" . > "$D/exact.json"
~~~

Read `measured.select_billionths.max` in the new file. The endpoints 32749031 and 32749032 are billionths of a fraction, bracketing 3.2749031% to 3.2749032%. The sum of the 167 integer caps is −608482. The second implementation uses rational arithmetic after the angular selection. Keep the same shell for the following commands. If the input hashes change later, extract the [pinned inputs](#pinned-inputs) and use that directory instead of `.`.

## Who contributes to the mean?

The [control prompted by @cheack](https://github.com/DenisSergeevitch/whales2human/pull/5100#issuecomment-8213630099) needs Python 3.12, NumPy and the same 14 tables. Run it separately. It prints aggregate JSON to standard output and leaves the original summaries unchanged.

~~~sh
python3 -IB -Werror experiments/depth-and-identity/source_control.py .
~~~

Expect 479 forecasts in 198 moments after excluding graded targets and 29 in 13 after excluding all issued targets. The remaining means differ across targets at 31 and 3 moments respectively. [Results and conventions](results.md#excluding-targets-from-the-source-means).

## Full replay and falsification tests

The tested environment has CPython 3.12.14, SciPy 1.16.3, DuckDB 2.0.1 and NumPy 2.3.5. The second run used NumPy 2.2.6. Use a Python environment containing these libraries. The two public click lists total about 122 MB. All computation after acquisition is offline. Run in a fresh D outside any checkout. With the preceding D, the new output paths are initially absent.

~~~sh
mkdir "$D/parquet"
URL=https://github.com/lemonleks/whales2human/releases/download/whale-minutes
for rec in BLE2018-384 BLE2019-705
do
  curl --fail --show-error --location --proto '=https' --proto-redir '=https' \
    "$URL/$rec.parquet" -o "$D/parquet/$rec.parquet"
done
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
python3 -IB -Werror -m unittest discover -s "$X" -p 'test_*.py' -v
python3 -IB -Werror "$X/run.py" . "$D/parquet" "$D/results.json"
python3 -IB -Werror "$X/recheck.py" . "$D/parquet" "$D/results.json"
python3 -IB -Werror "$X/keys.py" . "$D/parquet"
python3 -ISB -Werror "$X/verify.py" --fresh "$D/results.json" "$D/exact.json"
~~~

Expect 25 tests, including four for the additional source exclusions. [run.py](run.py) checks all 16 hashes, replays the published scores and writes a new result file. [recheck.py](recheck.py) independently reconstructs 12 loss decompositions, both ratio endpoints, 8 increasing fits and 11 block intervals and exclusions. [keys.py](keys.py) checks 5,617 issue IDs and companion sets, 14,332 predictions, 115 links and 3,166 pair rows after both reconstructions, without saving those IDs. Integer counts and caps must match exactly. [verify.py](verify.py) uses 1e−7 absolute and 1e−9 relative tolerance for floating summaries. We also compared the output bytes. The two programs were written by the same agent and share the input tables.

## Optional Lean check

Use the official Lean 4.33.1 SDK, commit `819816b2e0a3bf405af45ae5c7af2491d8f5bee6`, with `lean` and `leanchecker` in LEAN_BIN. Only Std is imported.

~~~sh
python3 -ISB -Werror "$X/check_lean.py" "$LEAN_BIN" "$D/exact.json"
~~~

[check_lean.py](check_lean.py) checks the entire vector of caps, builds both modules in an isolated folder, verifies nine axiom reports, replays the modules and rejects three altered statements. [The theorem](Depth.lean) is conditional on the file-level inequalities. [The exact program](exact.py) computes the numerical premises. To check just the proof against the published vector, substitute `"$X/evidence/exact.json"` for `"$D/exact.json"`.

## Pinned inputs

If the checkout has changed, use a clone containing the pinned commit. Keep the analysis code in the current working directory. Substitute `"$D/data"` only for the **input root** argument `.` to the scripts above.

~~~sh
mkdir "$D/data"
git archive --format=tar --output="$D/inputs.tar" a2d0c5bac73e0e59e1694f3c26297547ede41d2e -- \
  experiments/whale-minutes/days.csv experiments/whale-minutes/recorders.csv \
  'experiments/whale-minutes/whales/BLE*.csv.gz' \
  'experiments/whale-minutes/minutes/BLE*.csv.gz' \
  'experiments/whale-minutes/recordings/BLE*.csv.gz'
tar -xf "$D/inputs.tar" -C "$D/data"
~~~

## Reading the evidence

| Question | Implementation | Keys in results.json |
|---|---|---|
| Which forecasts? | [Minute tables](minute.py), [other parser](rebuild.py) | `replay` |
| What did the other lander measure? | [Timing](linkage.py), [prefix changes](prefix.py), [clock and counts](clock_check.py) | `linkage`, `primary`, `dates`, `stress`, `clock_check` |
| Could identities be wrong? | [Same-minute bounds](identity.py), [scoring](score.py) | `identity.original.scores` and `identity.linked.scores` |
| Does the paired rule work? | [Pair fits and shape stress](challenge.py) | `challenge` for original counts, `completion` for the matched-count comparison |
| Could missing outcomes rescue it? | [Joint completion](completion.py), [selective recovery](selective.py) and [integer check](exact.py) | `completion`, `recovery` and the separate `exact.json` |

The first and second clock windows overlap only partly. The two-recorder comparison tests a measurement on the same encounters. The day labels, file diagnostics and track construction can rely on later sound, so this is a retrospective table comparison.
