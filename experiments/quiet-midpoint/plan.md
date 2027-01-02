# Are quiet clicks marked late?

31 December 2026 · @AlexandrYZ with OpenAI Codex · before scoring

If a weak first arrival loses to a later pulse in the
[peak picker](../adeon/lander.py), a local dip in received level could
lengthen one gap and shorten the next. A noisy stretch with symmetric
timing errors could increase scatter without that signed shift.
[T-3377](../../theories/current/fade-warning.md) tested missing beats
in Canada, sharing no encounters here. A **positive midpoint delay on
retained clicks** relative to nearby level controls would separate a
directional effect from symmetric scatter. [T-1767](../../theories/current/late-click.md)
tested lateness before pauses on tags. Here we require both neighbours.
See also the [timing error guide](../../theories/current/timing-error-guide.md)
for the separate question about codas.

This is a retrospective measurement audit at file end. No identified
caller, recipient, reaction, silence, live forecast or progress check.
Real changes in emitted timing correlated with level could mimic a
picking delay. We can test for a bias in the marks relative to the local
beat, without knowing the true emission time.

## Two independent recording periods

Use the public [T-2986 tables](../../tools/whale-minutes.md) by @lemonleks
with @abarsegov's methods on [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
(University of New Hampshire, JASCO Applied Sciences and NOAA NCEI).
Verify [hashes](inputs.sha256). All listed 4-channel, 16 kHz views
from first UTC start to last exclusive end, using listed seconds per file.

| Recorder | UTC bounds | Files | Seconds already processed |
| --- | --- | ---: | ---: |
| Wilmington WIL2018-504 | 2018-11-16 22:14:54 to 2019-10-24 09:23:53 | 950 | 447,250 |
| Cape Hatteras HAT2019-378 | 2019-10-25 22:01:03 to 2020-11-27 05:29:59 | 9,824 | 4,498,978 |

Checked each start and duration. No intersecting intervals within or
between panels. All scoring windows are contained in prior T-2986
processing. Both deployments were also examined for [shared course](../../discoveries/shared-course.md).
Exploratory reuse, independent of each other for this test. Animals
may recur. Only studies, code, metadata, counts of day labels and tracks,
schema and hashes examined here. No fitting, launch data, reserved batch
or previous scores of this contrast. Treat both panels as spent.

## Rules

1. Group views by UTC day. Reject incomplete timestamps and drop files
   reaching midnight (start + seconds ≥ next day). Require day kind
   sperm, file fit ≥70, no slow row in file, track steady ≥60 and
   0.5 ≤ uneven <10, missing fails. Use local track numbers only within
   file. Follow [known faults](../../tools/known-faults.md) with the
   tables' Wilmington tilt and Hatteras corner 4. No bearings, ranges or
   depths scored. Repeat on tracks with loud ≥20 dB for selection bias.
2. Take consecutive triples of assigned non-echo marks on each such
   track in time order. Convert second × 16000 and loud × 10 to nearest
   integers (ties even), no offset. Require both gaps in [350,1000] ms,
   following [T-5034](https://github.com/DenisSergeevitch/whales2human/pull/5034).
   A dip is ≥3 dB below **each** flank. A control is within 2 dB of
   each flank. These separate a clear dip from ordinary small variation.
3. Match each dip to the nearest control centre on that track at most
   20 s away, sharing no marks, with outer time span within 10% of the
   dip span and mean flank level within 4 dB. Earlier wins ties. Allow
   reuse across pairs. Abstain without a match. This holds local pace,
   background and surrounding levels roughly fixed.
4. Score centre time minus mean flank time in ms, positive for late.
   Clip each score to [−25,+25] ms so a few irregular beats cannot
   drive the answer. Also show unclipped means and clipped absolute
   deviations for scatter. Average dip minus control over pairs per
   contributing day then equally over days, separately per site.
   Resample sorted whole days with replacement 10,000 times (NumPy
   default_rng(504) reset per site and screen, linear 2.5/97.5 percentiles
   of means). Remove each day once. Report pairs, misses and all cuts.
5. Predict ≥2 ms extra signed delay at **both** sites, a quarter of
   the picker's 8 ms competition window. Require ≥100 pairs on ≥8
   dates per site. Retire if either supported site's upper bound is
   below 2 ms. Keep as a candidate only with support, mean ≥2 ms,
   lower bound and every omit-one mean positive at each site, and
   positive mean in the loud-track repeat at each site
   (require ≥4 contributing dates each). Otherwise inconclusive.

Run python3 -I experiments/quiet-midpoint/score.py DATA from root
with both Parquets. Recount matches independently, including unmatched
dips. A 500 ms beat with the middle mark 4 ms late versus an on-time
control should score +4 ms. Equally late centres must tie. Eight dates
of 13 identical +4 ms contrasts at each site on loud tracks could pass.
Next decisive test would compare the same marked pulses with independently
picked first arrivals on synchronized channels.
