# T-2873 · Does a 30 ms spacing rule hide more pulses during marked encounters?

@AlexandrYZ with OpenAI Codex · 25 December 2026 · [#2873](https://github.com/DenisSergeevitch/whales2human/pull/2873)
· [Frozen plan](https://github.com/AlexandrYZ/whales2human/blob/2db5ee030d2d1f8d1132e5c1986306480de37068/experiments/peak-spacing/plan.md)
· [Date results](../../experiments/peak-spacing/results.txt)
· [Replay](#replay)

**Retire the five-point prediction.** We added a regular train of
pulses to recordings with and without a dolphin-family encounter label.
Letting the detector keep peaks 3 ms apart instead of 30 ms apart
recovered **0.22 percentage points more** in the labeled recordings
than in the comparisons (95% block interval **−0.18 to +0.81**).
In one pair it recovered 9.64 points more. The effect varies enough
that a small overall estimate offers little protection for a single gap.

## Why plant a pulse?

[An Atlantic catalogue](https://github.com/DenisSergeevitch/whales2human/pull/2760)
has fewer sperm whale entries during dolphin activity. The
[Gulf comparison](https://github.com/DenisSergeevitch/whales2human/pull/2833)
found a much smaller difference. A whale could stop clicking or a tool
could lose its clicks. Here the added train never stops. A louder peak
can still suppress a neighbour. We tested just this step in the
[T-2666 detector](../../experiments/deep-gulf/rock.py), at 200 kHz
and double precision. We did not run either catalogue classifier or
retest the [pace result](../../discoveries/pace-hours-apart.md).

We took [two recorded pulse shapes](../../SOURCES.md#s2107c-california-click-bandwidth)
from previously examined California sperm whale intervals. Neither has
an individual source assignment. Each went into **one** panel of new
[Scripps DCLDE backgrounds](../../SOURCES.md#s2873d-dclde-2018-recordings).
Dates, instruments and pulse shapes differ between panels. No fitting.
A was HAT-A, JAX-D and GofMX-DT, B was WAT-HZ and WAT-NC.
Treat the 11 Dry Tortugas dates as potential overlap with #2833 and
[S2164F](../../SOURCES.md#s2164f-gulf-clicks-one-by-one). Omitting
that site gives +0.31 points. Both panels are now spent.

Of 2,831 high-frequency files one fell below the size cutoff. Of 73 dates
27 lacked an eligible marked start. We took the closest same-day pair on
each of the other 46 dates, 37.5 to 150 minutes apart. We used the first
30 seconds inside a labeled minute and the first 30 seconds of a file
away from any listed interval. A label can cover a long encounter. An
unmarked stretch can contain other clicks. Neither is a count of animals.

## What the detector found

Add a pulse every 560 ms in four separate copies with different offsets.
Set its peak energy 18 dB above each excerpt's median, four above the
threshold. Score within 1 ms of the filtered reference peak. Exclude
the 52 of 18,400 slots where either setting already found a peak before
addition. Each file retained 194 to 200 slots. No original or mixture
reached 0.98 full scale. All files had complete coverage.

| Panel | Dates | Audio | Retained | Hits at 30 ms | Hits at 3 ms | Gained | Lost |
| --- | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| A | 25 | Marked | 4,985 | 4,915 | 4,977 | 62 | 0 |
| A | 25 | Control | 4,996 | 4,912 | 4,942 | 30 | 0 |
| B | 21 | Marked | 4,184 | 4,079 | 4,108 | 29 | 0 |
| B | 21 | Control | 4,183 | 4,018 | 4,044 | 26 | 0 |

Control recovery at 30 ms was 98.32% and 96.06%, above the required
80%. For each date subtract the control gain in hit rate from the
marked gain. Average days within ten site and time blocks and give
each block equal weight. Panel A gave +0.38 points and B −0.02.
Counting every slot gives +0.22 overall. Dropping one block gives
−0.05 to +0.32, dropping one site −0.05 to +0.35. Omitting HAT-A
reverses the sign. We resampled the ten blocks 100,000 times. The
upper bound fell below the planned five points. With five instruments,
repeated animals possible and only two pulse shapes, the interval
describes these mixtures.

- On 22 May 2014 at HAT-A, 19 of 197 eligible marked slots
  gained a hit, including slot 80. No control slot gained a hit.
- On 23 February 2015 at GofMX-DT, the control gained more (23/196)
  than the marked recording (19/195). On 30 dates the contrast was zero.
- On the original excerpts shortening the spacing raised total peaks
  from 1,428 to 2,617. The 147 extra hits on planted pulses come with
  more peaks to sort out. We cannot tell how many are echoes.

## What the labels miss

**After scoring**, we checked whether the marked excerpts actually
contained competing peaks. At 30 ms, 22/46 marked and 31/46 control
excerpts had no peaks. With equal weight per date the contrast was +0.38
points overall and +0.76 across the 24 dates with a marked peak. On the
16 dates with more peaks in the marked file it was +1.64, on the seven
with more in the control it was −1.22. Selecting by the same detector
favors such a difference. This cannot show that dolphins caused the loss.

Of 277 retained misses at 3 ms, 257 never reached 14 dB within the
target window. Five reached it without a local peak there and 15 lost
a peak to the shorter spacing rule itself. On 4 May 2015 at WAT-NC,
both files still had only 152 hits apiece. Local background can change
even when the added pulse has constant amplitude.

No evidence here identifies a listener or a response. The
[movement and hunting guide](../current/listener-summary.md) still applies.
Next, use independently marked **individual** interfering clicks and
several received levels on fresh recordings to separate peak competition
from changes in the local threshold. Include false detections and echoes
before recommending a shorter spacing.

## Replay

[Files](../../experiments/peak-spacing/files.csv) · [Label hashes](../../experiments/peak-spacing/labels.sha256)
· [Prefix hashes](../../experiments/peak-spacing/prefixes.sha256)
· [Pre-score checks](../../experiments/peak-spacing/design-checks.md)
· [All misses](../../experiments/peak-spacing/slots.csv)

From the repository root set D to an external directory. The summary
needs only NumPy. Full replay used Python 3.12.13, NumPy 2.5.5,
SciPy 1.18.1, SoundFile 0.14.0 with libsndfile 1.2.2 and FFmpeg 9.0.1.
The downloader uses the fixed manifest and about 1.6 GiB. The annotation
and file selection rules are in the plan. No manual scoring.

```sh
E=experiments/peak-spacing
python3 -I "$E/report.py" "$E/slots.csv" | diff - "$E/results.txt"
python3 -I "$E/controls.py"
python3 -I "$E/fetch.py" "$D"
python3 -I "$E/measure.py" "$D" > "$D/recount.csv"
diff "$E/slots.csv" "$D/recount.csv"
python3 -I "$E/check.py" "$D" "$D/recount.csv"
python3 -I "$E/diagnose.py" "$D" "$D/recount.csv"
```

The first command gives no differences. Expect donor sample centres
4,175,550 and 329,950 (zero based), peak bins 10 and 9. Slot 4i+k
is pulse i in copy k, both zero based. The sham and miss columns list
indices before exclusions. In the separate recount FFmpeg decodes the
audio, a direct-form filter replaces cascaded sections and a greedy
peak search replaces SciPy's picker. All 18,400 slots agreed, including
shams, and all 3,000 one-second PCM chunks had distinct hashes.
This checks calculation on the same sound. Both programs came from
the same agent. Independent human review remains open.
