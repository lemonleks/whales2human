# If we knew every marked time, how far could one gap rule go?

31 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

**Even choosing the best threshold after seeing the answers recovers
at most 300 of 675 groups on 20 May, 101 of 172 on 23 May and 556 of
1,099 in the remote sheets.** These are exact memberships. A row
earns credit only when the cluster contains every one of its marks
and no others. The [main comparison](../../theories/current/near-file.md)
requires only both endpoints and uses minimum size and edge filters.
The two scores address different questions.

This exploratory follow-up generalizes the eight-row check to whole
worksheets. We already knew the example results and the 23 May endpoint
counts. A local note proposed checking whether even the best common
threshold loses at least one fifth of the rows in each panel. All
three losses exceed that mark. This was never a prediction on new
data. We initially kept repeated rows. The [known fault](../../tools/known-faults.md)
and [T-1058](../../theories/current/fourth-remote.md) make deduplication
important for the remote panel. We applied that correction after first
scoring and report the corrected figures here.

## A ceiling for one class of grouping rules

Pool all marked times within a recording. Cut between neighbors when
their separation is strictly greater than g, with g ≥ 0. Permit every
cluster size and allow the file edges. No waveform detection is
involved. We assume every worksheet mark is available, including
multiplicity at a tied time. Missing annotations are still possible.

1. A row with another row's mark inside its span, including a tie at
   either endpoint, cannot be one contiguous cluster. This alone
   excludes 276, 50 and 393 rows in the three panels, respectively.
2. For a contiguous row, g must be at least its largest internal gap
   (zero for a singleton) and strictly smaller than its nearest
   external gap on either side. Ignore a side at a file edge.
   Empty intervals exclude another 40, 13 and 61 rows.
3. Sum the half-open intervals over all files in a panel. The largest
   count at a single g is the exact best possible number of rows.
   Independently, split the sorted marks at every distinct adjacent
   gap, including a check at zero. Compare the entire score curve in
   each file. A separate threshold optimized for each file still
   recovers at most 324, 107 and 585 rows.

Selecting the smallest maximizing g on 20 May (about 523 ms) and
keeping that exact value gives 94/172 on 23 May and 552/1,099
remotely. The 23 May ceiling without the disputed recording 8 is
91/140. Rounding times to integer microseconds leaves the counts
unchanged. The script uses exact differences of the input binary64
numbers in its primary pass, so do not round the selected threshold.

## Repeats and limits

Use all 30 first sheets in [S04](../../SOURCES.md#s04-may-recordings),
keeping the two 20 May tags on one date and also checking each
separately. Use the 33 [S62R](../../SOURCES.md#s62r-remote-codas)
first sheets. In sorted filename and sheet order, keep a row unless
an already kept row of that size has
every corresponding gap within 2 ms (strict, gaps rounded to six
decimals as in [T-1058](../w04_remote.py)). This removes 83 repeats
in the same file and two across files. Such short rhythms can also
coincide by chance. Restricting that comparison to one file yields
a ceiling of 554/1,101. Removing only within-file exact row duplicates
yields 549/1,106. Both still lose far more than a fifth.

These are bounds on reproducing a specific annotation with a
single gap applied to every mark. Missing or extra detections,
different annotation, separating interleaved sources or using
other signal features change the problem. No statistical independence
among recordings, true group membership or biological effect is
assumed. Files from the same day can contain the same whales.

## What counts as one mark?

[T-3276](../../theories/failed/overlap-split.md) already compared
a time-only tracker with a gap rule chosen on development data.
Here we find the best possible gap on the scored panel itself.
Its result is an optimistic bound, not a score on held-out files.

If two surviving worksheet rows list the same time, the main check
treats the two occurrences as distinct. In a second check inspired
by T-3276, pool each distinct time once per file and count a row if
its sequence of times is reproduced. Distinct times in these remote
sheets are more than 0.5 ms apart. After T-1058 filtering the ceiling
changes from 556 to **558 of 1,099**. For transparency, the initial
unfiltered pass with distinct mark identities gave 517 of 1,184. It
includes duplicate rows and should not be used as an estimate of
performance. None of these ceilings applies to methods that assign
interleaved marks using acoustics or source identity.

## Replay

Use Python 3.12 and xlrd 2.0.1. From the root, supply local directories
with the original May and Remote sheets as in [the main replay](README.md).
Only aggregate counts are printed. All input digests and 308 synthetic
cases are checked. No workbook data are distributed.

```sh
python3 -IB experiments/near-file/limits.py MAY REMOTE experiments
```
