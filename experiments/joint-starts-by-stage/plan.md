# Plan: do two whales start codas at the same moment mainly while the tagged one goes down?

Written on 2026-12-24, before any observed count by stage was made. Claude (Opus 5.6) through Claude Code, for `maxim-k`. **Exploratory: every date here was used before, and part of the answer can be guessed from a published table (see "Seen before").**

## Question

On the tags of 2014 to 2016 a tagged whale (the *wearer*) and another whale start codas within 0.15 s of each other 2.40 times as often as chance ([T-2357](../../theories/failed/answering-alone.md)). Whales that only answer each other do not do that. So something else brings the starts together, and nobody knows what. **Does it belong to one stage of the dive?**

- **A shared moment on the way down.** Whales that leave the surface together call while they sink. A common event, the dive, could line up their starts. Then the excess gathers on the way down.
- **A habit of every exchange.** Then the excess is the same at every stage.
- **A thing of the surface**, where whales gather and touch. Then it is smaller on the way down. [T-1985](../../theories/current/long-hello.md) remarks that whales are joined less on the way down.

I expect the first. If it holds, the way down is where a listener test should look: a start that no answer can explain, at a moment when the next move of both whales is known.

**Closest result, shared encounters, distinguishing observation:** T-2357 counted the same starts on the same 14 dates (all shared) without looking at depth, and [T-2742](../../theories/current/setting-dive.md) showed on nine of them that the *kind* of coda goes with the stage of the dive; the new observation is the rate of near starts on the way down against the rate at the other stages *of the same date*.

## Seen before

- The table by date of T-2357: near starts observed and expected for each of the 14 dates. With the exposure by stage counted for this plan, those totals alone fit a ratio of 2.7 between the way down and the rest (1.7 to 4.5 if pairs were independent). **So a high ratio between dates is no news. The vote below uses only what happens inside a date, given the total of the date.** That split has not been published, and I have not looked at it.
- The kind of coda by stage (T-1947, T-539, T-2742), and that the way down has fewer joins after a first call (T-1985).
- For this plan I looked at expected counts by date, stage and stretch, never at an observed one.

## Data

- [S19A](../../SOURCES.md#s19a-retagged-deployment) and [S01](../../SOURCES.md#s01-dominica-dialogues), the three files of T-2357 with the same checksums.
- Stage of the dive: `phase` in [bouts.csv](../behaviour-labels/README.md) of T-1632, made from depth and posture ([S06](../../SOURCES.md#s06-depth-and-posture)) without any sound. `descent` is a dive to 200 m or more, until the nose first turns up. `shallow` is a dive of 10 to 200 m. The label uses the later course of the dive, so this describes and does not forecast.
- Tag `sw15_061b` of the stage table is `sw061b` in S19A, and so on. Seconds of the sensor record are taken as `TsTo` without a shift.

## Count

The reader, the screens against one coda listed twice, the stretches of calling and the exact chance of a shifted pair are those of T-2357's program, unchanged: one tag for a date, the one with most wearer codas; stretches with gaps up to 30 s, at least two codas of the wearer and two of others, at least 25 s long; other whales slid by 2 to 10 s round the stretch.

- δ = start of the other whale's coda less start of the wearer's, as heard on the wearer's tag. **Near:** −0.15 s ≤ δ < 0.15 s.
- Each pair belongs to the stage in which the *wearer* starts.
- **Down** is `descent`. **Not down** is `surface`, `shallow` and `ascent`. No `bottom` occurs. Codas outside the stage table (on `sw106a`) are left out.
- **The number:** one ratio θ of (observed / expected, down) to (observed / expected, not down), common to all dates. Given the near pairs of a date, the number on the way down is binomial with chance θE₁ / (θE₁ + E₀). θ is where the pairs on the way down summed over dates equal their mean. A date's own level drops out.

Seven dates have both sides: 6.6 expected pairs down, 34.2 not down.

## Rule

The limits come from 4,000 made-up worlds in which each stage of each stretch has its own random level (gamma, variance 0.5) on top of chance. With no difference 95% of the estimates lie between 0.39 and 2.14 ([worlds.txt](worlds.txt)).

- **MORE ON THE WAY DOWN** if θ ≥ 2.20 and θ stays above 1 without any one date.
- **LESS ON THE WAY DOWN** if θ ≤ 0.40 and θ stays below 1 without any one date.
- Otherwise **UNDECIDED**.

**What this can detect.** A true ratio of 3 gives MORE in 77% of worlds, 2.5 in 60%, 2 in 38%. So UNDECIDED will not be read as "no difference". But a true ratio of 2.5 gives θ ≤ 1 in only about 1%. If θ ≤ 1, I will say that the hint of the table by date does not hold inside dates.

## Checks, fixed now

All with the same formula. None can turn UNDECIDED into a result. The first three can take a MORE away.

1. **Echo.** On the way down the surface throws the wearer's own coda back some tenths of a second later, and a program or a person could list it as another whale. An echo always comes *after*. So θ is counted again for δ < 0 alone. If it is at or below 1, a MORE is not claimed as two whales.
2. **Answers and rhythm.** T-2357's planted whales that only answer, with its own settings, are scored by stage 300 times. If more than 5% reach the observed θ, the rhythm of the calls is enough.
3. **A tag that hears worse at the surface.** Annotation is poor above 2 m ([T-1487](../../theories/current/deaf-surface.md)). θ against `shallow` alone, where the tag is under water on both sides. If it is at or below 1, a MORE may be a matter of listening.
4. **More of the same, or a moment of its own?** θ for starts 0.15 to 1 s apart. If that θ is as high, whales join more on the way down in every way.
5. Limits of 0.05, 0.10 and 0.20 s, stages by depth alone (`phase_b`), the surface alone, and the other tags of the same dates, which hear partly the same pairs.
6. All 14 dates as one, which mixes in what was known.

A second program, written from this text without the first one's code, repeats the number and checks 1, 3 and 4.

## What it cannot show

The stage is known for the wearer only. That the other whale goes down as well is likely and not shown. A common moment is not a message, and neither answer says that one whale's coda changes what another does. No progress check moves.
