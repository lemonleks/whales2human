# Did the narrower band catch up on the same May marks?

2027-01-01 · @ivanbaluta · exploratory diagnosis on reused recordings · base `a51690aabe`

[The frozen comparison in #5484](https://github.com/ivanbaluta/whales2human/blob/c429aaf69677d1056eeab61cb35e4ca5d584fdb4/theories/failed/may-marks.md) failed at 2 ms. At 5 ms the wide lead fell from 89 to six on May 20 and from nine to two on May 23. These margins, the block counts, clipping checks, earlier peak lists and outcomes are known. We have not yet traced the individual assignments between tolerances. This is an explanation of that result. It cannot change the verdict.

Did widening the tolerance admit narrow peaks on marks that wide already hit, or did the lists gain on different marks missed by **both**? A third possibility for apparent changes of identity is a peak switching to an earlier label. [#5479](https://github.com/ivanbaluta/whales2human/blob/1d07cb51aac4920197175eb7bec39e59c32363bb/theories/current/hydro-turnover.md) changed the lists themselves on different recordings. Here we hold both lists fixed and vary only the scoring tolerance. An event here means an entry in a worksheet. Two nearby peaks need not come from the same physical click. There is no identified caller, recipient, prior behavior or listener outcome.

## Same recording split and selection as #5484

Reuse [Gubnitsky et al., S04](../../SOURCES.md#s04-may-recordings), [#2303](../id-rowguard.md), [#3306](../id-masterpeak-strictmay.md) and the [#5484 protocol](https://github.com/ivanbaluta/whales2human/blob/c429aaf69677d1056eeab61cb35e4ca5d584fdb4/experiments/may-marks/plan.md). The [paper](https://pmc.ncbi.nlm.nih.gov/articles/PMC11997145/) describes detector assistance in 2018. The worksheets [miss some codas](../../theories/current/missing-codas.md). A peak without a match is not a verified false alarm. These are two strata of one previously studied field period.

| Date in 2018 | Files by tag | Use |
| --- | --- | --- |
| May 20 | sw140a 2, 3, 15, 16 and sw140b 7, 8, 11-14, 25, 27, 28, 30, 31, 33, 36, 38 | Primary |
| May 23 | sw143a 1-9 | Primary |
| May 20 | sw140b 19 and 21 | Excluded, same events as a15 and a16 |
| May 20 | sw140b 26 | Separate sensitivity added to May 20 only. Omitted at launch, overlap not supported by [#749](../../theories/current/two-tag-labels.md#which-recordings-overlap) |

Check every FLAC and XLS against the [27 launch pairs](../voice-id/may.tsv) and [b26 pins](../sensor-shape.sha256). Dates follow the tag names. Use file-relative seconds, no cross-tag alignment. Do not count derived snippets as new audio. Stop for missing or changed files, invalid timing rows or unfilled lists.

1. Use mono PCM16 60 kHz FLAC as float64 in full-scale units. Resample each full file to 48 kHz with SciPy resample_poly(4,5), centered Kaiser beta 5 and zero padding. Follow the [Norway rule](https://github.com/ivanbaluta/whales2human/blob/4fdebc406fa50836c689a14900381da91229767a/experiments/norway-marks/plan.md) from 5 + 29i seconds, i = 0, 1, ... while the 29 s block plus 3 s on the right fits in the original file. Restart at each file. No partial blocks, stitching or exclusions by mark count. This leaves no complete block for b38 and sw143a 1.
2. Take each block plus 3 s at each end, subtract that 35 s mean, and apply scipy.signal.butter(4, band, btype="bandpass", fs=48000, output="sos") then sosfiltfilt with odd padding of 27. Use 3000-20000 Hz and 6000-12000 Hz separately. Crop to 29 s. Each time take the strongest remaining positive 49-sample centered mean square. Eligible centers 480 through 1,392,000 - 481 inclusive. For scores within 128 float64 epsilons relative to the maximum compare exact sums of squared represented samples, earliest on ties. Suppress circular distances strictly below 9,600 samples after each pick. Keep 29 per band per block. Use [#5483's selector and matcher](https://github.com/ivanbaluta/whales2human/blob/4fdebc406fa50836c689a14900381da91229767a/experiments/norway-marks/score.py) unchanged.
3. Read Sheet1 from row two. Strip the first five headers and require Coda size, Focal, Intensity [V], IPI [ms], ToA [sec]. Skip entirely blank rows. Take exactly the positive integer count from A in strictly increasing numeric seconds starting at E. Ignore roles (including blanks), intensity and IPI. Convert via Decimal(str(value)). Merge exact repeats within file only. Count a point at or after block start and strictly before end. Map to the nearest 48 kHz tick from block start, ties to even. Each point is a zero-width box. In increasing pick order take the earliest unclaimed point within 96 ticks inclusive (2 ms), then original order on ties. No wrap, one use per side per band.

Use the pinned [#5484 code](https://github.com/ivanbaluta/whales2human/blob/c429aaf69677d1056eeab61cb35e4ca5d584fdb4/experiments/may-marks/score.py) to regenerate the lists once. Check all four primary mark categories (both, wide only, narrow only, neither) at both tolerances against [#5484](https://github.com/ivanbaluta/whales2human/blob/c429aaf69677d1056eeab61cb35e4ca5d584fdb4/experiments/may-marks/results.txt). Stop on any discrepancy. No other tolerance or changes to the detector.

## Trace the assignments

Within each file and block identify a mark by worksheet order after deduplication, a pick by band and center. Compare the original 96 ticks with 240 ticks (5 ms inclusive), independently applying the same earliest-mark rule. Report the four-by-four mark transition counts. For each band split peaks into same mark, changed mark, newly matched and still unused. A matched peak cannot become unused because spacing is 200 ms, so the 5 ms neighborhoods of same-band peaks never overlap. Reject a violation. A switch can change the credited mark but contributes zero to the total gain.

For each newly matched peak in a band, count a **return** if its 5 ms mark was hit only by the other band at 2 ms, otherwise a **new mark** if neither hit it. Check in every block that the drop D in the wide minus narrow lead equals narrow returns minus wide returns (R) plus narrow new marks minus wide new marks. Also count when the old band retains that mark, distinguish single-candidate returns (both peaks have exactly one candidate at 5 ms), and split those single-candidate returns by whether the new peak precedes or follows the mark.

For each 2 ms one-band mark that still lacks the other band at 5 ms, distinguish no eligible pick in the missing band from a pick assigned elsewhere. Also repeat the mark table locking every existing 2 ms match and assigning previously unused peaks at 5 ms. For a sensitivity check count D and R using only newly matched peaks assigned to marks below the #5484 clipping screen (no native sample of absolute value at least 0.999 within 120 samples inclusive of the nearest-even 60 kHz mark), without reassigning any. Show b26 separately and added to May 20. Neither changes the decision.

## Prediction and safeguards

Predict **R strictly greater than D/2 on both primary dates** (at least 42 and four respectively). Count both directions. A miss on either date fails. This is a signed contribution, not the proportion of all original misses recovered. For example, the May 20 gains of 130 narrow and 47 wide and the fall of 59 in neither could arise without switches if those 59 became narrow only, with 71 narrow returns and 47 wide returns. That would give R = 24, below the threshold. The margins do not settle the test.

To support a positive result also require the following on each date.

- Hold 2 ms assignments fixed. For each newly matched peak bound the return indicator below by whether **all** its 5 ms candidates were other-band hits and above by whether **any** were. The worst R (narrow lower minus wide upper) must still exceed D/2. Report the opposite bound too. Choices are independent within each band because the neighborhoods are disjoint.
- Net single-candidate returns must exceed D/2. This requires the other band to retain the mark.
- After omitting each contributing file separately require D positive and R strictly above D/2. Report the range of 2R minus D.

Otherwise leave a positive result unresolved. Verify the decomposition and mark transitions independently. No population inference or new test of the 2 ms prediction.
