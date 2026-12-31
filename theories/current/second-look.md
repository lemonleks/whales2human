# A second fit for rejected click peaks

T-5233 · [#5233](https://github.com/DenisSergeevitch/whales2human/pull/5233) · 31 December 2026 · @Serouce with OpenAI Codex

**A stricter detector recovered 53 of 541 misses on weakened pulses
at Blake.** On the same backgrounds without the pulse it added one
coincidence. Three artificial interference tests showed no added
false alarms. Real echoes and other animals could still fool it.
Keep the extra times separate until they have independent labels.

[Savannah plan](https://github.com/Serouce/whales2human/blob/2ba6e373f70f57477df857b5a83d70794b331b82/experiments/second-look/plan.md) ·
[Follow-up plan](https://github.com/Serouce/whales2human/blob/c242b86fcd2f373fc1f9afd0db674f1e943557fd/experiments/second-look/veto-plan.md) ·
[Detector and replay](../../experiments/second-look/README.md) ·
[Guide to listening](listener-summary.md)

## Why give the peak a second fit?

In [#5229](https://github.com/DenisSergeevitch/whales2human/pull/5229) a second
instrument pointed to pulse-like sound in 96 unmarked searches.
In 51, the first detector already had a candidate peak. The
[lander fit](../../experiments/adeon/lander.py) puts its strongest
weight about 1.5 ms after the peak. Try again with the same length
centred on the peak. Keep the energy threshold, array geometry and
all ordinary marks. Require agreement with two prior marks in
direction and rhythm. Call this **guarded**. The second instrument
is no longer an input.

On the [old examples](../../experiments/second-look/blake.csv),
guarded marked 6/10 and 22/86 probe hits in the two panels,
including 7/12 with no nearby ordinary mark. It marked 0/25 probe
misses. It helped most where the original delay fit failed (23/37),
then calibration or signal-to-noise (5/9). It recovered none stopped
by power (28), spacing (17) or centroid (5). The stricter version
below, checked afterwards, kept 5/10 and 17/86 including the same
7/12 isolated cases. These are development examples from 79 cuts
on 11 dates. A probe hit is corroboration, not ground truth.

## Put the same weak pulse into two different tests

Use [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
University of New Hampshire and JASCO Applied Sciences (2020),
Jennifer Miksis-Olds and the ADEON team, [NOAA NCEI](https://doi.org/10.25921/0ysj-0c90).
Choose well-fitted ordinary marks with no neighbour within 20 ms
and separate sites by ≥3 s. Replace 80 ms around each with sound
from seven seconds later. Run with and without the original
four-channel pulse scaled to nominal 16 dB. Score ±4 ms and within
6° of the original bearing. The detector sees complete recordings
without the site list. The improvement on the background alone
is subtracted. That background may contain another real click.

Both tests use recordings selected earlier for activity. The sites
are easy original peaks, weakened under control. This does not
estimate how many naturally faint clicks go missing. Each file
contributes its first three minutes. No file or UTC date is shared
between these two tests or with the October–November 2019 development
set. Some instruments recur. Animals and days need not be independent.

### First test at Savannah Deep

[181 files on 49 dates](../../experiments/second-look/files.csv)
from [#5213](../failed/both-edges.md), 2018–2020, three files
without sites. Of [4,427 sites](../../experiments/second-look/trials.csv),
ordinary found 3,466 (78.3%) and guarded 3,663 (82.7%). That returns
197/961 misses. Background matches went from 59 to 62.
Net **+4.38 percentage points**, 95% by date +3.52 to +5.30,
leaving out any date +4.25 to +4.79. Gains after background
subtraction were 143/3,345 on AMAR509 and 51/1,082 on AMAR679.
[30 dates improved, 18 tied](../../experiments/second-look/by-day.csv)
and 5 July 2020 lost one net match in 19 sites.

On untouched sound guarded added 8,069 marks to 117,770.
[Checking distances after scoring](../../experiments/second-look/near.csv)
showed 1,657 within 20 ms of an ordinary mark from a similar
direction. These could double-count a pulse. Without the rhythm
and bearing requirement the extra load was 43,800 marks. That
version got 3,927 pulse matches but also 70 background matches
and one new error in each of the two interference tests.

### Freeze a stricter rule, then test other dates at Blake Escarpment

**Strict** drops a guarded addition within 20 ms of any other
mark or 150 ms of one in the same 6° cone. Check both ordinary
and guarded neighbours. In a conflict between additions drop both.
Lock this before testing [79 further dates](../../experiments/second-look/dates.csv)
from [#5142](neither-day.md), one file each. Three dates had no sites.
AMAR384 used 50 dates through September 2019 and AMAR705 used
29 in 2020. These recorders were used for development on other dates.

| [2,337 paired sites](../../experiments/second-look/veto.csv) | Ordinary | Guarded | Strict |
| --- | ---: | ---: | ---: |
| Pulse, time and direction | 1,796 | 1,879 | 1,849 |
| Background, time and direction | 48 | 49 | 49 |
| Background, time alone | 193 | 197 | 196 |
| Split channels, any mark | 0 | 0 | 0 |
| Staggered pulse, any mark | 2 | 2 | 2 |
| Common transient, any mark | 6 | 6 | 6 |
| Extra marks on untouched sound | 0 | 2,509 | 1,124 |

Strict took pulse recovery from 76.9% to 79.1%.
Net **+2.23 points**, 95% by date +1.49 to +3.04, every
single-date deletion +2.05 to +2.28. Gains of 29/1,398 and
23/939 respectively, 31 dates positive and 48 tied including
empty days. Strict removed 55% of the additional review load
(1,663 to 720 and 846 to 404 on 93,332 ordinary marks combined)
at the cost of 30 pulse matches. Example E004 sample 2089859
survived, E003 sample 2297891 was lost. F040 sample 1539507
added a match on background alone. At E006 sample 2180619 the
pulse gained a match but the ordinary detector already matched
the background, so that individual recovery is ambiguous.

## What could still be false?

Split uses different seconds per channel. Stagger adds a pulse
with impossible propagation delays. Common adds the same transient
at once on every channel. Count any detection within ±4 ms even
with a wrong direction. The first two controls at Savannah had
0 and 1 flags respectively both before and after guarding.
Both planned comparisons passed. The zero **added** errors on each
constructed control give degenerate date resampling intervals.
Even treating represented dates as independent, the one-sided 95%
upper bound on the chance of any added error on a sampled day is
6.05% for Savannah and 3.87% for Blake, per control. No such bound
applies to naturally coherent interference.

On intact recordings the truth of the additions is unknown.
Neither a new mark nor a gap identifies an animal, a direct path,
a call or an answer. The next test is blinded review with an
independent array on new dates including quiet periods. Reject use
as an automatic supplement if echoes or unrelated pulses raise
verified false alarms by more than one per 200 labelled negative
windows. The shared detector stays unchanged.
