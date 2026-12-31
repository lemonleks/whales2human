# Wet recorder · T-4928

[Result](../../theories/failed/wet-recorder.md) · [#4928](https://github.com/DenisSergeevitch/whales2human/pull/4928)
· 29 December 2026 · @khakhulin with OpenAI Codex

Where a second tag is submerged, do its coda listings and the other
whale's departures ever occur under comparable conditions? This audit
reuses the 60 s check in [T-1577](../../theories/current/next-move.md)
and adds the second recorder to the forward schedule in
[T-2863](../../theories/current/dive-risk.md). The counts concern listed
windows. Hearing, a specific caller and individual responses remain unverified.

## Replay

Use Python 3.12.14, NumPy 2.3.5, pandas 2.2.3 and SciPy 1.17.0 as tested.
Keep assertions enabled. From the repository root, set `D` to an external
directory containing `S06/` (the 23 named MAT files) and `retag.csv`
(the unchanged S19A file, renamed). See [input hashes](inputs.sha256).
No raw Gulf files, audio, timestamps supplied by hand or network access
are needed to run the checks. The eight synthetic tests need no archive.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
cd experiments/wet-recorder
python3 -IB test.py
python3 -IB ../next-move/gap.py hearing "$D/S06" "$D/retag.csv"
python3 -IB study.py "$D" | diff -u results.txt -
python3 -IB transfer.py "$D" | diff -u transfer.txt -
python3 -IB allocation.py "$D" | diff -u allocation.txt -
python3 -IB audit.py "$D" | diff -u audit.txt -
python3 -IB review.py "$D" | diff -u review.txt -
```

Use an absolute `D`. Each comparison should be empty. Source and
[repository hashes](repo.sha256) are checked before the new calculations.
If a dependency changes, use this PR's revision to replay it.

1. [Plan](plan.md), committed as `7b093bfc` and supplemented at
   `804d7d73` before scoring. [study.py](study.py) runs the historical
   test and the forward comparison. Expect [2,708 and 2,454 pair
   windows](results.txt). The parent's first printed 60 s row gives
   0/31, 4.0 expected, p = .019. The add-one simulation gives 39/2,000
   (.0195). The parent formats to three decimals. An initial assertion
   using NumPy rounding gave .020, so the check now compares the parent's
   actual formatted string. The simulation and counts are unchanged.
   Multiplying the independent miss probabilities gives .017239.
   Neither tail accounts for repeated views of a dive.
2. [Follow-up plans](check-plan.md) came **after** the primary results at
   `ddb2c2b9`. The date test was fixed in `1724d586`. [transfer.py](transfer.py)
   fits on all other dates, separately for the historical and forward
   schedules. It checks held-out probabilities from Newton steps against
   a separate least-squares solver on deviance residuals to within 0.000001.
   See [per-date losses and counts](transfer.txt). New logistic fits on the
   forward subset do not rescore T-2863's published models.
3. After seeing the forward gain on a date without a mark (`a1f90abc`),
   `9a4efb68` specified [allocation.py](allocation.py). It splits the gain
   by tag and actual mark, then fits only the mark coefficient with movement
   held fixed. See [losses and calibration](allocation.txt). The final
   calibration and cut checks (`fba3aa50`) followed the allocation results.
4. [audit.py](audit.py) uses a separate CSV reader, native indexing,
   run grouping, clock construction, likelihood inputs and bisection. It
   reconstructs from source **before** importing the study routines, then
   compares every historical key, event, focal and any mark, depth class
   and logit, all forward counts, wet keys, targets, flags and 14 forward
   feature columns. See [agreement](audit.txt). This is an independent
   implementation by the same agent on the same material.

5. [Review plan](review-plan.md) at `3ed711ef` follows
   [@YevgeniyMovsesov's independent recount](https://github.com/DenisSergeevitch/whales2human/pull/4928#pullrequestreview-6544590738).
   [review.py](review.py) rebuilds the rows with the independent reader,
   then clips held-out inputs to training ranges without refitting.
   The [recount](review.txt) should give 266.014 bits lost for B alone,
   1.855 bits gained by adding the cue to two-tag movement and 0.051
   on marked windows. `day` is day of year within this paired panel.
   A separate check with the original reader and BFGS agreed to within
   0.000002 on the totals and date scores. All comparisons are exploratory.

## Boundaries worth checking

* Historical T-1577 conditions on another completed deep dive. It uses
  coda starts and includes the forecast second. A single tag can contribute
  through two pairs. T-2863 issues at the surface from observations through
  the preceding second and uses coda ends. It needs 610 future samples to
  label a tick. These windows cannot be interchanged.
* B-only reproduction uses both panels in the plan, omitting 061c
  (no local list). A must also have a list and an established relative
  clock in the original paired panel. Thus 2 March 2015 drops out of
  the forward comparison. The paired subset has no independent new dates.
  A recording can include B, a third source or reflected clicks.
  Focal labels can depend on received level. 133b lacks focal marks.
* T-1577 cuts 078c at 16346 seconds **before** subsampling, ending before
  native second 16345. T-2863 retains second 16345. Swapping the two cuts
  leaves all audited keys, designs and counts unchanged. Historical 091a
  holds the last pressure across the gap, forward 091a restarts. The
  reported pressure check covers both the mapped minute and sampled
  endpoints. A spike outside the minute can still change the prior dive
  history. Neither that screen nor the ±3 s stress validates propagation.
* The only manual steps are obtaining and naming files. No extra coda,
  identity, listening interval, attachment or clock was annotated here.

## Sources and dependencies

* Dominica Sperm Whale Project fieldwork. [S06](../../SOURCES.md#s06-depth-and-posture),
  Ellen Jacobs, Shane Gero, Chloe Malinka, Pernille Tønnesen, Kristian Beedholm,
  Stacy DeRuiter and Peter Teglberg Madsen, *The active space of sperm whale
  codas* (2024), [Mendeley Data v2](https://doi.org/10.17632/msvscjgtfp.2),
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
  We subsampled `p` using `fs` to derive pressure runs and prior movement.
* [S19A](../../SOURCES.md#s19a-retagged-deployment), Maor Assayag,
  Shane Gero, Orr Paradise and Roee Diamant (2026),
  [retagged table at aab40e2](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv).
  Use Tag, TsTo, Duration and Focal. Dataset terms unclear, link only.
* [S-GOC](../../SOURCES.md#s-goc-gulf-of-california-depth-tags),
  Ladd M. Irvine, Bruce R. Mate, Daniel M. Palacios and Tomas M. Follett
  (2019), [Movebank](https://doi.org/10.5441/001/1.rj857167), CC0.
  The historical comparison reuses @Danikanik's [frozen coefficients](../next-move/model.json)
  only. No training or new score on the Gulf archive.
* The [T-1577 plan](../next-move/plan.md) credits [T-1229](https://github.com/DenisSergeevitch/whales2human/pull/1229)
  and [T-1452](https://github.com/DenisSergeevitch/whales2human/pull/1452)
  for clocks. We use @yesetsissenov's gap finding, the
  [T-1632 attachment bounds](../behaviour-labels/), @sergey-nechaev's
  [T-1927 pressure flags](../pressure-faults/) and @weals-theater's
  [forward clock](../dive-risk/risk.py). See also @boris-timofeenko's
  [surface coverage check](../../theories/current/deaf-surface.md)
  and @ormeilu's [second pressure trace](../crossing-pressure/).
