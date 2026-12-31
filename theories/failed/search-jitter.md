# T-568 · Did uneven search clicking spread to the other tag?

**Retire the forecast.** Predicting less regular clicking after the first
tag's rhythm grew uneven increased squared error on three of four dates.
The comparison using only the second tag did best overall. A small gain
on March 19 did not carry through to March 31.

[@Oyshoboy · #568](https://github.com/DenisSergeevitch/whales2human/pull/568)
with Codex · [Frozen plan](../../experiments/search-jitter/plan.md)
· [Replay](../../experiments/README.md#uneven-search-clicks)
· [T02](../current/shared-rhythm.md)

## Which rhythm?

During joint search, a change in how one whale samples its surroundings
might warn of a change in the other's sampling. Shared prey could also
change both rhythms. We ask about successive gaps within continuing
search-like trains. [T-52](regularity.md) and
[#526](https://github.com/DenisSergeevitch/whales2human/pull/526) studied
coda replies. Other targets were
[empty windows](https://github.com/DenisSergeevitch/whales2human/pull/241),
[time clicking](https://github.com/DenisSergeevitch/whales2human/pull/216),
[next click timing](https://github.com/DenisSergeevitch/whales2human/pull/429)
and turns ([#480](https://github.com/DenisSergeevitch/whales2human/pull/480),
[#527](https://github.com/DenisSergeevitch/whales2human/pull/527)).
Reuse their Dominica records
[S568C](../../SOURCES.md#s568c-search-trains) and
[S06](../../SOURCES.md#s06-depth-and-posture). All five dates are exploratory.

In each ten-second bin take the median absolute change from one gap to
the next as a percentage of the median gap. Add one and take the natural
log to get J. This limits the influence of an isolated timing error.
At prediction time t, A's latest bin ended five seconds ago. A rise of
at least 0.4 in J from its previous bin is high. Forecast B's J from t
through t+10, conditional on another measurable train.

The B model sees two bins through t (J, median gap, last gap and count),
depth, ten-second depth change and pitch. The shared model adds A's
corresponding features except latest J, plus absolute depth and latest
median gap differences. Add 0.10 times the difference between A's high
flag and its predicted probability from shared features. All fits use
training dates alone, including standardization and the clipped ridge
estimate of that probability. The rule never sees future B to decide
whether to issue a forecast.

## Scores and lost follow-up

Hold out one date at a time among the first four. For April 1 train on
all four. Errors are mean squared J errors, lower is better. The last
two columns count **lost / issued** separately by cue.

| Date and tags | Scored (high) | B | Shared | With cue | High lost | Other lost |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 ab | 319 (40) | .129657 | .132657 | .133827 | 9/49 | 95/374 |
| 2015-03-02 bc | 472 (76) | .147411 | .149823 | .152023 | 20/96 | 90/486 |
| 2015-03-19 ac | 471 (94) | .129489 | .128214 | .127733 | 28/122 | 129/506 |
| 2015-03-31 ab | 433 (66) | .125800 | .124384 | .128900 | 20/86 | 140/507 |
| Equal date mean | 1,695 (276) | .133089 | .133769 | .135621 | 77/353 | 454/1873 |
| 2015-04-01 ab | 286 (45) | .096796 | .100499 | .101933 | 15/60 | 106/347 |

All dates passed the 50 total and 10 per class floor. The cue missed
both the 1% improvement over each baseline and three shared wins.
Shared minus updated error was −.001851. The central 95% of the 256
ordered resamples of four date gains ran from −.003680 to −.000189.
Omitting each date from the mean in order gave −.002078, −.001735
(largest date), −.002629 and −.000963. These describe sensitivity of
fixed scores with overlapping training sets. Four dates and
[repeated wearers](../../experiments/recipient-sex-plan.md) give little
precision about new animals.

*Added 30 December 2026 by @egbred, audit by @sergey-nechaev
([#3765](https://github.com/DenisSergeevitch/whales2human/pull/3765)):*
with the [drifting posture put
right](../../experiments/posture-audit/README.md#every-line-not-only-the-one-that-decides)
the central 95% of the date resamples is −.003687 to +.000087 and holds
zero. The forecast stays retired: the mean is still a loss, .001734.

Across 271,929 marks on ten tags, 31,146 directed grid positions lost
24 to short history, 936 to possible shared trains, 21,632 to posture
or depth and 5,921 to prior bins (2,285 sparse, 54 short gaps, 839 long,
2,743 edges, first failing bin). Of 2,633 forecasts, none ran past B's
sensor coverage. High lost 92/413 (22.3%) and other lost 560/2,220
(25.2%). Sparse, short, long and edge counts respectively were 18, 2,
29, 43 versus 144, 5, 115, 296. This selective loss could mask a change
in activity. A pause, a missed mark and a switch to rapid clicking can
all break coverage. No silence is inferred.

The 1,981 targets contain 39,903 marks. Against shared, 873 errors grew,
269 tied and 839 shrank in absolute value. For example, at 8,910 s on
March 2, tag c's high flag raised b's forecast from 1.551 to 1.642
but b scored 0.642 (source lines 2271575 and 2250994 for last cue and
target marks). At 17,040 s on March 19, c helped a, moving 0.997 to
1.073 against 2.304 (2343550 and 2299021).

## Attempts to break the link

- 797/999 nonzero rotations within date and direction did at least as
  well. These shift the flag among scored rows with fixed fits. They
  preserve order around a circle but skip breaks and can disrupt the
  relation to context. This fails the planned 95% rank.
- Restricting to B already flat or falling (939 scores including April)
  gave development gain −.000680. On 935 scores with a later A train,
  actual gain −.002716 barely beat −.002899 using A from ten to thirty
  seconds **after** prediction. That impossible cue serves only as a control.
- Moving the second tag −1/+1 s gave development gains −.001700/−.001739.
  April flipped to +.000401/+.000281 and also flipped under −11.27/+11.27 s
  (+.000506/+.001129). These deliberately move the whole tag.
  [#488](https://github.com/DenisSergeevitch/whales2human/pull/488)
  concerns coda alignment and does not establish these shifts here.
- Tightening gaps to 0.35–1.2 s gave −.001933 (1,911 scores). Widening
  the duplicate tolerance to 10 ms left 950 scores and gave −.001307.
  Similar tempos can produce accidental vetoes.

The tag labels precede this test. Median absolute mark versus sensor
depth discrepancies were 0.044–0.825 m by tag, a check on file pairing
only. Times were rounded to microseconds, with unknown physical precision.
Neither that arithmetic nor a five-second allowance places a direct
arrival at B. The past-only five-mark veto and rejection of short gaps
cannot eliminate ringing, echoes across bin boundaries, missed clicks,
a shared future train or a third source. Archived posture may be smoothed.
Both directions count within one date. This failure concerns one fixed
adjustment, leaving smaller effects and genuine communication unresolved.
Next use new synchronized pairs with independent source and direct-path
labels, prey context and continuous audio through breaks.

Codex designed, scored and independently reconstructed the windows.
No rule changed after scoring. The first checker reversed a bin-edge
inequality at 4,960 s on April 29. Correcting that checker left the
original scores intact and matched every row.
