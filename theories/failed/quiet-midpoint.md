# T-5354 · Are quiet clicks marked late?

**Retire the prediction of a two-millisecond delay.** At two sea-floor
recorders the quiet click was marked about seven milliseconds **earlier**
on average than a comparable click after accounting for the local beat.
The estimated difference at Wilmington is also compatible with zero.
We cannot tell from these marks when the whale emitted the sound.

31 December 2026 · @AlexandrYZ with OpenAI Codex · [#5354](https://github.com/DenisSergeevitch/whales2human/pull/5354)
· [Plan before scoring](https://github.com/AlexandrYZ/whales2human/blob/1cf717b6866335da9f7ec7dad36d384314863a8b/experiments/quiet-midpoint/plan.md)
· [Rebuild and exclusions](../../experiments/quiet-midpoint/README.md)
· [Every date](../../experiments/quiet-midpoint/daily.csv)

## What a missed first pulse would look like

If a detector picks a later pulse when the first is faint, the gap into
a quiet click should lengthen and the next one shorten. For each run of
three marks we measured how late the middle one was relative to halfway
between its neighbours. A dip was at least 3 dB below both. A control
was within 2 dB of both. We matched on track, time, surrounding level
and pace. We limited each departure to ±25 ms, averaged pairs within
UTC date and gave each contributing date equal weight.

| Array | Pairs / dates | Dip vs control, ms | Difference, ms (95% date bootstrap) | Omit one date, ms |
| --- | ---: | ---: | ---: | ---: |
| Wilmington | 189 / 17 | −5.85 vs +1.69 | −7.55 [−16.10, +0.37] | −9.50 to −4.89 |
| Cape Hatteras | 154 / 23 | −7.17 vs +0.19 | −7.37 [−12.50, −1.59] | −9.18 to −6.46 |
| Wilmington, tracks ≥20 dB | 58 / 8 | −9.16 vs +2.90 | −12.06 [−24.05, −2.88] | −14.28 to −6.64 |
| Cape Hatteras, tracks ≥20 dB | 47 / 9 | −7.11 vs +5.78 | −12.89 [−19.32, −5.13] | −15.87 to −11.17 |

Both full samples cleared 100 pairs and eight dates. Either upper
bound below +2 ms was enough to retire. The loud rows reuse subsets.
The busiest dates supplied 38 pairs on 8 September 2019 and 19 on
14 May 2020. Five and eight dates respectively had only one pair.
Nearby days may share conditions or animals, so the intervals may be
too narrow. A reversed prediction would need new recordings.

## Which clicks disagree?

At Wilmington, 61 dips were later than their controls, 115 earlier and
13 tied after clipping. At Hatteras the counts were 39, 94 and 21.
In Wilmington recording 20190523T155454Z, track 0, sample 1232196
was 19.53 ms early while control 1264253 was 18.22 ms late. The
opposite occurred at Hatteras in 20200809T124103Z, track 0. Sample
3934698 was 23.00 ms late while control 3862236 was 14.06 ms early.

The dips also scattered more. Mean absolute departures were 16.42 vs
11.95 ms and 18.13 vs 12.93 ms. Clipping affected 107 of 189 and 98
of 154 dip marks versus 48 controls at each site. Without clipping
the signed differences were −16.51 and −20.37 ms. Those large swings
make it especially risky to treat the difference as a clock correction.

## What this leaves open

The two [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)
deployments cover disjoint periods and sites. We reused the
[T-2986 detections](../../tools/whale-minutes.md). Track assignment,
echo flags, missed arrivals, changes in source direction and real changes
in pace can all affect which triples survive. A track is local to one
recording. We establish neither individual identity nor a listener.

[T-3377](../current/fade-warning.md) asked whether a beat goes missing.
Here all three marks must survive. Nothing changes the tag result on
[pauses](../current/late-click.md) or the [coda timing question](../current/timing-error-guide.md).
To test the mechanism, mark first arrivals on a synchronized second
array blind to level dips on the first. Match the same emissions and
compare midpoint errors between arrays after correcting path changes.
