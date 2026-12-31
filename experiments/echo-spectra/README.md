# Can the start of a peak distinguish two echo delays?

T-5220 · [#5220](https://github.com/DenisSergeevitch/whales2human/pull/5220) · 31 December 2026

Performed by: @weals-theater (with OpenAI Codex)

**The spectrum picked the correct order in 61.92% of pairs on one
panel of dates and 57.44% on a second. Neither met the planned 65%.**
Both estimates average twelve encounter scores. The answer concerns
which of two *delay bands* had a later local maximum. No label identifies
a whale. [Counts for the first panel](first.txt) · [older panel](older.txt)
· [all scores as fractions](second.txt) · [repeat-arrival checks](veto.txt).

## Follow the same lines back to the sound

[T-5195](../dual-echo-dive/results.md) found incompatible rising echo
fits more often after a selected Gulf coda. More detected lines after
a call give more ways to find a pair, as
[@cheack observed](https://github.com/DenisSergeevitch/whales2human/pull/5195#issuecomment-8237308879)
and [T-5218](https://github.com/DenisSergeevitch/whales2human/pull/5218)
tests with fixed moments. Those tables do not say whether individual
peaks feeding the two lines already sound different. We returned to
the original 197,368 Hz waveforms for **1,170 seconds of overlap**.

Take two delay fits that stay over 28 ms apart in the same minute.
Call the smaller delay A and the larger B. A peak is a candidate for
either line. At each predicted delay compare the strongest level
within 3 ms to four neighboring probes. A line lights up if the maximum
is at least 10 dB over background and 4 dB over the local comparison.
Peaks that light up both or neither are counted but unclassified.

Form pairs with one A-only and one B-only peak 0.05 to 5 seconds apart,
within 6 dB of initial level. Learn the **mean difference of their
spectra** in the first half of the overlap. On each second-half pair,
try to order the two by projection onto that difference. One second
on each side of the midpoint is excluded. The initial feature uses
only about 10 ms around the peak. The later probes label it. Full-window
line selection, background estimates and pair eligibility use future
sound. This cannot be used as an online forecast.

| Count or score | First panel | Older panel |
| --- | ---: | ---: |
| Encounters supported | 12/12 | 12/12 |
| Seconds in the fitted overlaps | 625 | 545 |
| Initial peaks | 9,278 | 8,207 |
| A only / B only | 2,108 / 2,116 | 1,770 / 1,809 |
| Both / neither | 676 / 4,378 | 664 / 3,964 |
| Distinct A and B peaks entering training | 1,011 / 969 | 830 / 830 |
| Distinct A and B peaks entering testing | 943 / 982 | 858 / 868 |
| Training / test pairs, reusing peaks | 17,158 / 15,194 | 14,351 / 15,483 |
| **Spectrum, equal encounters** | **61.92%** | **57.44%** |
| 95% encounter bootstrap interval | 55.27–69.25% | 50.59–64.20% |
| Range leaving out one encounter | 59.50–63.67% | 55.50–59.77% |
| Encounters above 50% / at least 65% | 11 / 3 | 9 / 3 |
| Initial level alone | 47.13% | 50.44% |
| Spectrum 30 ms earlier | 50.40% | 52.23% |
| Train later and test earlier | 62.96% | 55.75% |
| Match within 3 dB instead of 6 | 59.93% | 57.24% |
| Shift both probe delays by +35 ms | 48.02% | 50.46% |

Each pair contributes one ordering, with half for a tie. Pairs share
peaks and have no vote on uncertainty. Older encounter 51 alone gave
5,968 of 15,483 test pairs. Each encounter contributed one twelfth,
including it. The highest first-panel score was 474/535 on encounter 58.
Encounter 67 gave only 61/143. On older dates encounter 5 gave 1,361/1,726
but 45 gave 50/157. These are IDs **within panel**.

The initial [frozen plan](https://github.com/weals-theater/whales2human/blob/5b8158caa708c1b7eca4da600f1446253740236a/experiments/echo-spectra/plan.md)
required support in eight or more encounters, a mean of at least .65,
a lower bootstrap limit and every omission above .5, and a higher mean
than both the level and earlier-spectrum comparisons. Only the .65
condition missed in each panel. That was a usefulness criterion. The
intervals describe selected dates and cannot calibrate a classifier of
individuals. No comparison between panels was tested.

## Selection, timing and the second test

The first selector ranks by the weaker score of the two fitted lines,
then overlap duration and the [remaining tie rules](plan.md). Of
260 qualifying pairs in 25 encounters, 259 fit a
single archived hour with context. There were 21 connected UTC groups.
We took one per group and the first twelve groups by rank. The panels
emphasize strong lines. The second was planned **after** these results
and [fixed before accessing its excerpts](https://github.com/weals-theater/whales2human/blob/317daebace231925942264d541a294033571a319/experiments/echo-spectra/transfer.md).

For this second panel start with 87 known encounters of T-2886.
After joining full spans transitively across all 73 first-panel
candidates and the older records by any shared UTC date, remove
18 from the older set. Of 69 left, 21 contained 318 qualifying pairs,
from 19 date groups. Use the same ranking and thresholds on twelve
groups, without replacements. Check usable archived files, coverage
and the [S9 duplication](../repeated-recordings.md). We knew the derived
fit counts in both panels. The second uses different dates with the
same geography, detection procedure and potential population. No
independently identified source or new population was held out.

### Could an echo itself be counted as an initial peak?

Yes. Even reversing the delay signs lit **both** probes for 588 and
553 candidate peaks. At these peak densities accidental illumination
and cascades of arrivals are plausible. A mirror can also point back
from an echo to an earlier sound. A shifted probe can meet a different
real path. Neither is a known false-positive rate.

In the [added check](transfer.md), allow any earlier peak in the
overlap to veto a candidate lying in either of its predicted return
bands. Leave the first 0.7 s for finding potential predecessors.
Retrain in each case. Every encounter still had support.

| Candidate screen | First, count and score | Older, count and score |
| --- | ---: | ---: |
| Trim only | 9,138 · 62.06% | 8,082 · 57.18% |
| Remove possible returns | 6,885 · 62.94% | 5,944 · 58.41% |
| Remove at +35 ms instead | 7,543 · 61.29% | 6,522 · 55.47% |
| Actual minus shifted removal | +1.64 points | +2.94 points |
| Range after single omissions | +0.06 to +2.33 | +1.41 to +3.89 |

There was no drop relative to shifted removal on these cases.
The screens remove different numbers and kinds of peaks. Either can
remove independent arrivals or retain echoes. We cannot infer a
direct path from passing this screen.

## How far can one go?

The [earlier T-3117 discussion](https://github.com/DenisSergeevitch/whales2human/pull/3117#issuecomment-8077337670)
tested whether two tracks light up together. [T-3412](../../discoveries/dual-viewpoint-ipi.md)
compared pulse spacing on direct and reflected paths in other oceans.
[T-2110](../../theories/current/s09-wideband-hear.md) showed how attribution
can decay over seconds on Arctic recordings. Here the question is narrower.
A sound feature can be associated with *which delay is observed* even
when one source changes its orientation or the channel colors its spectrum.
A different received level, sea state or a neighboring pulse can alter
the classification. An independently measured bearing on each peak
would test [which source contributes which return](../../theories/current/echo-spectra.md).
There is no evidence here that a second animal heard the earlier coda.

## Reproduce

Use a checkout with LF line endings. From the repository root with
Python 3.12, NumPy 2.3.5, SciPy 1.16.2, SoundFile 0.13.1 and libsndfile
1.2.2, select **two different private directories outside this repository**.
The commands with `--fetch` require network access to the public archive.
Omit that flag for a preview. All scoring is offline.

```sh
p=experiments/echo-spectra
FIRST=$(mktemp -d)
OLDER=$(mktemp -d)
python3 -I -B "$p/score.py" --test
python3 -I -B "$p/fetch.py" "$FIRST" --fetch
python3 -I -B "$p/fetch.py" "$OLDER" --older --fetch
python3 -I -B "$p/check_ranges.py" "$FIRST" "$OLDER"
python3 -I -B "$p/score.py" "$FIRST" | diff - "$p/first.txt"
python3 -I -B "$p/score.py" "$OLDER" --older | diff - "$p/older.txt"
python3 -I -B "$p/veto.py" "$FIRST" "$OLDER" | diff - "$p/veto.txt"
python3 -I -B "$p/check.py" "$FIRST" "$OLDER" --rows | diff - "$p/second.txt"
```

Expect the synthetic checks to pass and the four diffs to be empty on
the tested stack. Final verdict INCONCLUSIVE twice. [Independent
implementation](check.py) uses a separate peak search, exact
fractional timing at the probe boundaries and explicit enumeration
of each pair. Both agree on every primary label count and score.
Columns early and late always follow clock order, including the
reversed analysis. The shifted-label control is **decoy** in that file,
**shift** in first.txt and older.txt. In veto.txt and the independent
removal analysis, **shift** denotes a shifted exclusion instead.

[Source manifest](ranges.csv) records zero-based half-open byte
and sample ranges, object generations and SHA-256 before and after
adding the short FLAC header. Use [candidates.py](candidates.py)
and [older.py](older.py) to resolve the file paths from the input
inventories. For each interval [fetch.py](fetch.py) checks the object
size and ETag, locates whole frames by byte probes and replaces the
container header only. It does not compute a whole-hour hash from
an excerpt. The [separate verifier](check_ranges.py) checks every
frame number and header CRC-8, range body, clip and selection metadata.
It also accepts `--raw` with the exact original byte bodies as
two-digit encounter names ending in .bin in two separate directories.
The first set used 119,426 frames and 250,441,436 archive bytes,
the second 105,720 frames and 222,464,461 bytes. With search probes
the transfers were 252,281,436 and 224,464,461 bytes.

[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) · BOEM,
Cornell University and Woods Hole Oceanographic Institution. Holger
Klinck, Dimitri Ponirakis, Peter Dugan and Aaron Rice. *Audio data from
the assessment of ocean ambient sound levels in the northern Gulf of
Mexico*, [NOAA NCEI, 2023](https://doi.org/10.25921/5zsb-7z22), accessed
31 December 2026 under the linked NCEI citation and distribution terms.
Original selection and derived fits by @Tenischev in
[T-4386](../group-turns/details.md) and [T-2886](../gulf-fast-start/plan-after.md).
No audio or individual waveforms distributed.
