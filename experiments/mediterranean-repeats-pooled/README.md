# Repeated Mediterranean codas in studies that T-3340 did not cover

@lebedevilya with an AI agent · 1 January 2027 · exploratory · [Plan](plan.md), committed before any program ran on a table without the copies · [every command](commands.csv) · [every study](studies.csv) · [every number that moves](moves.csv) · [what was read from the run](results.json)

**This checks our records. It says nothing new about whales.**

**One verdict word changes without the second copies, and we do not blame the copies for it.** [T-3544](../../theories/failed/rhythm-ratio-quantization.md) prints `MIXED` and not `ISOCHRONY_ONLY`. It also prints `MIXED` when 33 other rows are left out in one of three draws. Its page already called this test undecided at its limit.

[T-3340](../mediterranean-repeats/README.md) (@sergey-nechaev) found 33 codas that stand twice in [S782M](../../SOURCES.md#s782m-mediterranean-dialects) and ran the programs published until 26 December without the second rows. Here we do the same for 23 study folders, with its list of rows and its programs. They are the runnable ones of 32 folders that name S782M, are not in T-3340's list and do not name the repeated rows.

The main program of 20 studies gave a result on the published table and on the copy. In the other 19 of these the verdict stays. Three studies did not finish in 600 seconds, so nothing is said about their verdicts.

## The 23 studies

| Class, as in the plan | Studies | Which |
| --- | ---: | --- |
| verdict changes | 1 | `rhythm-ratio-quantization` |
| a number moves | 12 | `coda-profile-transfer-cross-ocean`, `coda-transition-irreversibility`, `cross-ocean-coda-click-count-vs-tempo-cv`, `cross-ocean-coda-duration-cv`, `cross-ocean-coda-duration-kurtosis`, `cross-ocean-coda-duration-skewness`, `frequency-precision-law`, `gap-entropy-scaling`, `opening-tempo-cross-ocean`, `recheck-interior-jitter-type`, `recheck-s782m-shared-type-regional-rhythm-block-transfer`, `recheck-tempo-shape-architecture-transfer` |
| only counts move | 1 | `within-type-tempo-bimodality` |
| nothing changes | 6 | `cross-ocean-coda-final-lengthening`, `cross-ocean-coda-first-vs-second-ici`, `cross-ocean-coda-interior-step-asymmetry`, `cross-ocean-coda-max-ici-position`, `cross-ocean-coda-penultimate-vs-final-ici`, `cross-ocean-even-coda-first-vs-last-var` |
| cannot run | 3 | `coda-copies-recount`, `marking-error-4click`, `null-bench` |

[studies.csv](studies.csv) is the output of T-3340's `moves.py`. It counts moved numbers only, so it does not carry the classes of verdict and of "cannot run".

## Verdicts, limits and signs

- **T-3544.** In `S782M`, p of the planned test of the four ratios goes from 0.060 to 0.040. The limit is 0.05. With 33 other rows it is 0.065, 0.030 and 0.095. Without the 26 sure pairs it stays 0.060, and without the first rows it is 0.040. Only one of the three draws crosses the limit. So leaving out other rows can change the printed verdict too, but these draws are no like-for-like control: the codas with uneven gaps that this test uses fall from 4,363 to 4,358 without the second rows, and to 4,333, 4,335 and 4,333 in the draws.
- **T-3544 with more shuffles** *(added in review, after the outcomes, from a [review by @sergey-nechaev](https://github.com/DenisSergeevitch/whales2human/pull/5526) and repeated here)*. The p values above use the 199 planned shuffles. With the 9,999 shuffles and the seed of section 7 of its page, p is 0.0448 with the copies and 0.0489 without the second rows, 0.0448 without the sure pairs, 0.0480 without the first rows, and 0.0469, 0.0346 and 0.0532 in the three draws. So the program would print `MIXED` with the copies and without them. The change of the word hangs on the small number of shuffles.
- **[Gap entropy](../../theories/failed/gap-entropy-scaling.md)** keeps `HETEROGENEOUS_OR_NULL` without the copies. One of the three draws of other rows gives `CONSISTENT_NEGATIVE`. Its page already said that the verdict is close to the random seed.
- **[Turn order](../../theories/failed/coda-transition-irreversibility.md):** in the set `S782M_BAL`, one of its two p values goes from 0.043 to 0.054 across 0.05. It crosses in two draws of other rows too. The verdict stays.
- **Signs.** In `within-type-tempo-bimodality`, two statistics of one cell of a single date turn sign. They also turn in draws of other rows. In turn order, another pair of coda types takes ninth place in a list of pairs. We found no other turned sign in the JSON that the main programs print or write. [commands.csv](commands.csv) has the word `sign` on more commands. Those that we read paired lines that do not belong together.

Two numbers that readers may look up: the gain in [interior jitter](../../theories/failed/interior-jitter-type.md) goes from 0.677 to 0.643 points and stays below its target of 1. The uneven score of `S782M` in [tempo and shape](../recheck-tempo-shape-architecture-transfer/README.md) goes from -0.1946 to -0.1962.

## Controls

- `repeats.py write` leaves out 33 of 5,291 rows.
- T-3340's `one_day.py` gives +2.31 and then -0.48 points, and for 31 July 2004 +15.0 and then -7.3, as published.
- On the same bytes under another path (`nothing`), no command differs or stops anew.
- [check.py](check.py) writes the copy by its own code. It equals that of `repeats.py` byte for byte. It runs six main programs directly, without `tools/rerun.py`: the three with a verdict, p or sign to look at and three drawn with seed 1. T-3544 prints `MIXED` there too.

## What differs from the plan

All of these were settled after outcomes had been seen.

- [answered.py](answered.py): the main program of `recheck-tempo-shape-architecture-transfer` stops, because it compares the uneven calls of `S782M` with the published ones. That comparison has two parts: the counts (52 dates, 95 groups, 2,261 rows) and the score (-0.1946, within .000051). We switched off **both**, for `S782M` only, and answered the hash. Without the second rows the dates and groups stay, the rows go to 2,244 and the score to -0.196194 ([commands.csv](commands.csv)), so each part would have stopped it. Still in force: both parts for `S02` and `S01`, the hashes of these two, the self-test of the program and its checks that the parts of a score add up. Its numbers here come from these runs.
- Second programs (`check.py` of a study) that stop on a number written in them were not answered. Running them without `assert` statements helped for two. They give no second route for those studies. [commands.csv](commands.csv) lists them with their message.
- `collect` of our runner did not fill in `$INPUTS_DIR`, took one folder only and wrote a local path into the table. All three are fixed. The runs themselves did not change.
- One command of `within-type-tempo-bimodality` stands on two pages. One run of it took more than 600 seconds and one did not. [read.py](read.py) uses the run that finished.
- Of `cross-ocean-coda-duration-cv`, `shuffle.py` and `variance_ratio.py` are left out. They do not open `S782M`. The plan named only report and plot programs.
- The commands of `recheck-tempo-shape-architecture-transfer` stand in an indented block, not in a fenced one. The runner reads that block.

## Added after scoring: the Balearic extension

The plan lists `balearic-extension` as "cannot run" for lack of the table of [S19](../../SOURCES.md#s19-idcall-watkins-and-balearic-codas). That file arrived after the plan. We ran the study once more, outside the 23. Two of its panels, with all and with legacy calls of `S782M` before copies are collapsed, lose 10 calls each. Their gains move by 0.1 or less. The other panels stay. No gain changes sign, and every interval still includes zero.

## Limits

- **Not every later study.** Folders that name the repeated rows themselves were left out by the plan and not run, and we have not checked how they treat them. Work merged after commit `a51690aabe` is not covered.
- "No other verdict changes" is about the 19 studies named above that ran. It does not cover the three that did not, or the three folders that still lack a file. @sergey-nechaev has the files and reports in a [review](https://github.com/DenisSergeevitch/whales2human/pull/5526) that no verdict changes in these (`slowdown-heldout`, `bout-menzerath-compression` and, without its decoys, refits and sensitivities, `fifth-click-ending`). We have not repeated these runs, and they are not in our counts.
- Where a page replaced its printed verdict by a reading added later, we compared what the programs print. We did not redo such corrections by hand.
- The copies are the 33 rows of T-3340's list. Other copies with other gaps would not be found this way.

## Repeat it

Python 3.11 or later with numpy and scipy. `$SRC` holds the five files of the plan, outside the checkout. The checkout must lie outside your home folder, as for T-3340. `$W` is a new folder outside it. The main run took about three hours here.

```bash
P=experiments/mediterranean-repeats-pooled
python3 -I $P/pooled.py test                                        # no data
python3 -I $P/check.py test                                         # no data
python3 -I $P/pooled.py layout "$SRC" "$W/inputs"
python3 -I $P/pooled.py tables "$W/inputs" "$W/fix"
python3 -I $P/pooled.py run "$W/work" "$W/inputs" "$W/fix"
printf 'experiments/%s\n' frequency-precision-law/check.py gap-entropy-scaling/check.py marking-error-4click/gap_split_check.py \
  opening-tempo-cross-ocean/check.py > "$W/bare.txt"
python3 -I experiments/mediterranean-repeats/again.py run "$W/work-bare" "$W/inputs" once="$W/fix/once" nothing="$W/fix/nothing" \
  sham1="$W/fix/sham1" sham2="$W/fix/sham2" sham3="$W/fix/sham3" sure="$W/fix/sure" first="$W/fix/first" --programs "$W/bare.txt" --bare --limit 600
python3 -I $P/pooled.py collect $P/commands.csv "$W/work" "$W/work-bare"
python3 -I experiments/mediterranean-repeats/moves.py $P/moves.csv $P/studies.csv "$W/work" "$W/work-bare"
for k in once sure first sham1 sham2 sham3; do python3 -I $P/answered.py "$W/fix/$k/med.csv" "$W/inputs" > "$W/shape-$k.json"; done
python3 -I $P/answered.py "$W/inputs/med.csv" "$W/inputs" > "$W/shape-plain.json"
python3 -I $P/read.py "$W/work" "$W" "$W/inputs" "$W/fix" $P/results.json
python3 -I $P/check.py run "$W/inputs" "$W/fix" rhythm-ratio-quantization coda-transition-irreversibility within-type-tempo-bimodality
H0=$(shasum -a 256 "$W/inputs/med.csv" | cut -c1-64); H1=$(shasum -a 256 "$W/fix/once/med.csv" | cut -c1-64)
for f in "$W/inputs/med.csv" "$W/fix/once/med.csv"; do                              # the Balearic extension, IDCALL is the table of S19
  python3 -I -B $P/check.py --child "$H0" "$H1" experiments/balearic-extension/run.py "$IDCALL" "$f"
done
```

Expect 33 rows left out of 5,291, the control values above, and in `results.json` 1, 12, 1, 6 and 3 studies in the five classes.
