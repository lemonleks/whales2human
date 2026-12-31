# Did the three climbs lead back to shallow water?

26 December 2026 · T-362 exploratory audit · @ormeilu with OpenAI Codex

[Closest result, T-362](../../theories/current/deep-rise.md) reports all 12
positive forecasts in three runs on sw061b003 on 2 March 2015, the same
encounter used here. If these were separate departures for the surface,
B should reach shallow water before visiting its starting depth again
after each climb. A return to depth first would instead fit vertical
excursions inside a dive. The parent measures a 10 m climb, so either
answer can preserve its count. [#3010](../recheck-ascent-onset/README.md)
checks a different endpoint, a final deep-band exit. [#1174](../../theories/failed/heard-coda-surfacing.md)
starts at 3–40 m. See the [movement guide](../../theories/current/listener-summary.md).

I read the published outcomes including 229 eligible ticks, 40 level ticks
all cued, 11 level positives and one descending positive, the three runs,
and the example at 15950 s. I have not examined the traces, returns or
count contrasts. LOG, open drafts (including caller study
[#3270](https://github.com/DenisSergeevitch/whales2human/pull/3270)) and
[the data exchange](https://github.com/DenisSergeevitch/whales2human/issues/1062)
showed no matching audit or fresh synchronized sample for this lead.

## Inputs and split

Use only development group [dm061](../../tools/encounters.csv), no fit,
reservation or holdout. Keep all other tags, excerpts and reannotations
(including S19A and WhAM) of that encounter together and unused.
Verify both SHA-256 values in [the manifest](../inputs.sha256).

| View | Whole record used | Role |
| --- | --- | --- |
| [S01](../../SOURCES.md#s01-dominica-dialogues) Sharma et al., revision 7228c8e | sperm-whale-dialogues.csv, REC[2:6] = 061b | local roles and click timestamps |
| [S06](../../SOURCES.md#s06-depth-and-posture) Jacobs et al. v2 | sw15_061bprh10.mat | depth p, 10 Hz |

Use the [parent plan](../deep-rise-plan.md) on this tag. No second S01
tag on this date, hence no cross-tag duplicate block. A is any role
other than 1. B is the putative wearer of this recorder, role 1 for
own calls. These roles and coda boundaries are retrospective. This is
a forecast conditional on annotations, never an identified dyad test.
Use TsTo + first nClicks−1 listed ICIs (decimal seconds, zeros included)
as the last mark. Impose no travel correction at the same recorder.
Offset and drift assumed zero, unverified. No independent direct path,
echo, masking or source validation, so abstain on hearing or causal order.

## Exact replay and falsifier

1. Set sample 0 to sample 1. Use trailing five-sample median D at index
   10t, time zero at index 0. For every multiple of 10 s from zero through
   the last sample, exclude in order if index <304 or 60 s ahead reaches
   the earlier of 26800 s and the final uninterrupted ≤10 m tail, if D is
   nonfinite or <50 m, if v30 <−0.1 m/s, or if no listed end of either role
   lies in (t−120,t]. vN = (D(t)−D(t−N))/N. No interpolation. Abort on
   nonfinite raw depth. Count own presence and other ends in (t−30,t].
   A blank means no listed end. Report all exclusions, cues and hits.
   Require exact reproduction of the published counts and run starts
   (15760, 15930, 17780 s), four hits 10 s apart in each. Otherwise stop
   and report the discrepancy.
2. A hit first reaches D ≤ D(t)−10 in samples 1…600 after t. For each
   hit follow from that crossing through the earlier attachment limit
   (exclusive 26738 s by [posture](../behaviour-labels/deployments.csv),
   versus 26800 by [T-2428](../../tools/s06.py)). Report which comes first,
   D ≤10 m or D ≥D(t), and the time. Censor if neither. The known pressure
   fault ends at 1.1 s. Use the first tick of each consecutive hit run
   as primary, show every tick and count distinct first shallow crossings.
   One return first defeats the three-departure reading. As sensitivity
   require a full further 10 m below the starting depth for a return.
   A shallow crossing need not mean a breath.
3. For each hit report whether v10 <0 and whether the same 10 s trend
   was upward at the **first** other end in the cue window (floor to
   the previous or equal sample). These warn of prior movement, without
   dating the physical turn. Check cue presence again moving all end
   times ±1 s separately as stress tests, not clock bounds. Also require
   at least one other row free of any click within 2 ms inclusive of a
   different row's click on this tag, using only marks through issue.
   This sensitivity cannot eliminate echoes. Do not select on any of
   these diagnostics.

## Does a higher recent count rank the upcoming climbs?

Among all retained level ticks (v30 ≤0.3) compare the parent 60 s hit
at similar moments. No outcome enters matching. Consider all pairs
60–300 s apart on this tag, same own presence, depth difference ≤30 m,
and differences ≤0.3 m/s each for v10 and v30. This keeps local context,
disjoint forecast windows and roughly level speeds. Sort by increasing
sum of absolute depth, v10, v30 and time differences divided by 30,
0.3, 0.3 and 300 respectively, then earlier and later time. Greedily
keep pairs without reusing a tick. Use the same pairs for all scores.
History and context alone tie within each match (half credit). Add
one prediction, more listed other ends in (t−30,t] ranks higher.
Score 1 for correct order, 0 wrong, half for tied counts, only where
exactly one rises. Print both times, counts and outcomes even for
outcome ties, plus unmatched times. Repeat ranking with (t−60,t−30]
as a lag control for a continuing exchange. A local lead must beat
both half and lag. Zero discordant outcomes leaves no comparison.
Residual motion differences and conversation phase remain possible.

## What could this study detect?

This audit can falsify three separate returns to shallow water and
measure ranking on this record only. One independent date cannot meet
the parent's minimum of three scorable dates even with perfect prediction.
An exact one-sided date sign test has minimum p = 1/2 here and dropping
the dominant date leaves zero cases. No population effect, absence of
response or Listener check can be inferred. No new batch is spent.

Run `python -I experiments/deep-rise-return/audit.py ROOT` with Python
3.12, NumPy and SciPy, ROOT holding S01 and S06 as above. Independently
walk raw pressure at published hit locators and check pair scores from
source rows. Truncating at issue must preserve cue features.
