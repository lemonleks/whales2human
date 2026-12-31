# T-5128 · Does it help to pick the other hunter by pulse spacing?

30 December 2026 · @khakhulin with OpenAI Codex · [#5128](https://github.com/DenisSergeevitch/whales2human/pull/5128)
· [plan](../../experiments/pace-labels/plan.md) · [replay and credits](../../experiments/pace-labels/)
· [guide to hunting together](../current/together-summary.md)

**The prediction failed.** At the southeastern US recorders, the
earlier pace of nearby tracks helped estimate a later track's click
pace. Once we knew the average in the same recordings, learning which
tracks had different pulse spacing added little. Taking that rule to
the Gulf of Maine made estimates worse. Fitting it in the Gulf also
gave a loss.

## Two different clocks inside the sound

The gaps **between clicks** tell us the pace of hunting. The gaps
**between pulses inside one click** can help distinguish sources.
In [T-4429](../current/own-other-adeon.md), @cheack found that
the earlier pace of tracks with very different pulse spacing added
information beside a candidate whale's own earlier pace. A check
against tracks on the same bearing left the identity open.

I reproduced the original fit on 501 targets. Its slopes for the
candidate's own history and the others were +0.506 and +0.170.
Replacing the second history with an average that hides the selected
tracks gives +0.480 and +0.276. Slopes alone cannot tell us which
model estimates a missing pace better.

## Hide the choice while keeping the recordings

Imagine one earlier recording has three tracks after we set aside
the candidate's own. Two pass the pulse-spacing test. Their average
is what the rule supplies. If we know only that two passed, picking
all three possible pairs in turn and averaging gives exactly the mean
of **all three** tracks. A different recording with just one passing
track still gets half as much weight as the first.

For each later track B, use recordings on the same instrument starting
12 to 90 minutes earlier, endpoints excluded. Compare three summaries
of log intervals.

* **O** averages the possible own tracks, pulse spacing less than
  0.1 ms apart from B and bearing within 10°.
* **F** averages tracks whose pulse spacing differs from B's by more
  than 0.3 ms, regardless of direction.
* **M** hides which tracks passed the F rule in each recording, keeping
  its number of passes. All tracks with a pulse reading outside O in
  that recording enter its average, even if their identity is ambiguous.

The difference F−M tells us how much the selected tracks depart from
the recording average. **Can learning this difference reduce error?**
We give the model both M and the difference, so it can use either.
It can also assign a negative weight to the difference.

We already need B's spacing and bearing to identify the candidates.
Only B's pace is hidden. This tests a conditional association. A
prospective forecast would have to choose the tracks before seeing B
again, as attempted in [T-2930](forward-pace.md).

## Same targets, weeks held out

Each error is the square of 100 times the difference in natural log
interval. Lower is better. For ADEON we held out whole UTC weeks
across all sites, leaving the two adjacent weeks out of training too.
For the Gulf (AEON) we used the fit on all ADEON rows unchanged.
No centring on later observations enters these fits.

| Earlier information | ADEON · 501 targets | Gulf · 384 targets |
| --- | ---: | ---: |
| Training mean | 393.00 | 788.62 |
| O alone | 221.09 | **393.06** |
| O and selected F | 206.14 | 422.17 |
| O and masked M | 198.80 | 453.38 |
| O, M and F−M | **197.92** | 462.40 |
| **Gain from revealing the choice** | **+0.88** (−1.33 to +2.98) | **−9.02** (−16.89 to −1.95) |

The uncertainty ranges resample whole UTC weeks, holding the predictions
fixed. The plan required both lower limits above zero, a gain on the
cases with a choice in each archive, and a gain on refitting without
Blake Escarpment. Only that last refit passed its own condition (+0.13)
and the ADEON cases with a choice gained on average.

**The comparison matters.** In the Gulf, replacing M with F directly
saved 31.21 units. Both models did worse than O alone. This is one
reason to ask what the labels add when a model already has M.

## Opportunities and misses

| Count | ADEON | Gulf |
| --- | ---: | ---: |
| Starting tracks | 9,996 | 5,764 |
| Kept after species-day, fit and pace screens | 8,339 | 4,976 |
| With pulse spacing | 3,396 | 3,380 |
| Own history only / distant history only / neither | 262 / 1,489 / 1,144 | 217 / 1,463 / 1,316 |
| Both histories, cases that could change under masking | 501, of which 331 | 384, of which 104 |
| Dates / UTC weeks | 84 / 48 | 127 / 60 |
| Full model wins / ties / losses against O and M | 230 / 0 / 271 | 176 / 0 / 208 |

On cases with a choice, the gain was +2.05 and −16.83 respectively.
On the rest, F equals M. Refitting the other coefficients still moves
predictions there (−1.41 and −6.12). Freezing those coefficients and
fitting only the difference gives +0.97 and −2.49 overall.

* Giving dates equal weight gives +2.98 and −5.45. Removing one week
  at a time from scoring gives +0.37 to +1.42 and −10.43 to −6.25.
  In the Gulf the transferred rule helped on 7 August 2023 (+66.06
  over four targets) and hurt on 22 September 2022 (−40.37 over 18).
* Blake contributed 365 of 501 targets. Removing its rows from scoring
  without refitting gives −0.86. Screening fast tracks for recovery
  after retaining alternating clicks gives −3.29 or −1.88 in ADEON
  and −10.44 or −3.35 in the Gulf. The loud-only Gulf reversal
  (+5.39) has nine targets and just two with a choice.
* With a comparable earlier history shifted back by 78 minutes,
  58 and 41 targets remain. In ADEON the recent contrast loses 1.04
  and the older one gains 10.32. In the Gulf both lose, 7.50 and
  19.01 respectively. This subset cannot establish a privileged lag.

[All dates, recorder scores, clipping, noise and equipment checks](../../experiments/pace-labels/results.txt)

## After seeing the loss in the Gulf

Could it just be a model taken too far from home? I [specified a local
refit](../../experiments/pace-labels/local-plan.md) on the same dates.
The Gulf loss shrinks but remains. The full model loses 1.62 against
O and M (week range −3.18 to −0.34 for gain). In ADEON every training
fold places a **negative** coefficient on F−M (−0.232 to −0.140).
Even the small improvement there is in the direction of giving the
selected tracks less weight relative to the other candidates.

A simpler context measure uses every quality track 12 to 90 minutes
earlier, including possible own tracks and tracks without pulse readings.
Adding its mean to O saves 27.65 in ADEON (+0.93 to +52.03) but costs
5.79 in the Gulf (gain −8.49 to −3.53) with local fits. Among 435
ADEON targets with an older comparison, the advantage of the recent
mean over the older one is uncertain (+13.28, −3.22 to +28.70).
The [full breakdown](../../experiments/pace-labels/local.txt) leaves open
whether the useful context comes from the same whale or shared conditions.

## What this leaves open

The [ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
and [AEON](../../SOURCES.md#s-aeon-aeon-recordings) panels are from
different places and years. Both have been studied before. Many views
can share animals or bouts. Pulse spacing, bearing, quality and selection
can all depend on which clicks were detectable. Identity can change
between recordings. No estimate here establishes who heard whom, a
response, or its absence.

A decisive next comparison would follow independently identified
hunters continuously, assign the earlier sources before the next
recording and log missed returns. Compare their paces against the
same local background, keeping the times and number of sources fixed.
