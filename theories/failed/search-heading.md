# T-480 · Do similar search clicks predict a turn to the same heading?

**Retire the prediction.** With the original clocks and headings,
when two sperm whales spaced their search clicks within 10% of
each other, the second whale ended up pointing
closer to the first whale's earlier heading **633 times in 1,241**
(51%). With different spacing it did so **642 times in 1,184** (54%).
Giving a match extra weight made forecasts worse on three of four
development dates. That verdict survives the clock and compass checks.
On the separate date, April 1, the original loss of 1.14% [nearly
vanishes after a clock correction](#what-changes-when-the-clocks-skip).
Whether the match helps even slightly depends on the compass repair.

@Waland2 with OpenAI Codex · [PR #480](https://github.com/DenisSergeevitch/whales2human/pull/480)
· [First plan](https://github.com/Waland2/whales2human/blob/4ad2678b33251999f37067c2af26b7779889bc9e/experiments/search-heading/plan.md)
· [Decisions](../../experiments/search-heading/plan.md)
· [Replay](../../experiments/README.md#t-480-search-clicks-and-heading)
· Exploratory, reused Dominica recordings.

## Two similar matches, opposite turns

Imagine A facing east and B facing northeast. Freeze east as the target.
Ten seconds later, is B pointing closer to east? A can turn any way it
likes without changing the answer. [T-90](alignment.md) showed why
letting both headings move can credit the wrong whale.

On 31 March 2015, A was tag 090b and B was 090a in both examples.
B had been moving slightly **away** from the target in the previous
five seconds. The two forecasts were 250 seconds apart.

| Seconds on 090a | Last gap endpoint lines A / B | Median gaps A / B (ms) | Heading difference now → later | Chance of closing, history → with match |
| ---: | --- | --- | ---: | ---: |
| 26520 | 2532806 / 2502257 | 552.5 / 552.6 | 52.0° → 39.1° | 54.3% → 59.8% |
| 26770 | 2533218 / 2502629 | 563.6 / 548.1 | 41.6° → 75.7° | 51.3% → 57.3% |

Selected after scoring to show a hit and a miss with similar inputs.
Lines count the header in [Marques and the recording teams' click table](../../SOURCES.md#s480c-dominica-search-clicks).
Headings come from [Jacobs et al.](../../SOURCES.md#s06-depth-and-posture).
The angle says which way the tagged whale pointed. It cannot tell us
whether it swam toward the other whale.

## What we knew before the turn

Both tags had regular clicks in two successive ten-second windows.
Five seconds after the second window closed we made the forecast.
Compare B's heading then and ten seconds later to A's heading at
window close. Only a smaller absolute angle counts. Keep both
directions of each pair together when holding out a date.

The history model knew the initial angle, how it had been changing
for B, both whales' earlier turns, depths, vertical speeds, pitch,
earlier click spacing and B's latest spacing. The update adds A's
latest spacing. At a baseline probability of 50%, a match gives a
forecast ten percentage points higher than a mismatch at the same
history. The [plan](../../experiments/search-heading/plan.md) specifies
how we allow for matches that were predictable already.

| Original clocks and headings | B closer with match | B closer without | History loss | With cue | Helped / scored |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 | 70/180 | 125/260 | .269796 | .269770 | 205/440 |
| 2015-03-02 | 116/221 | 214/381 | .243720 | .246135 | 283/602 |
| 2015-03-19 | 242/466 | 161/288 | .241612 | .244188 | 369/754 |
| 2015-03-31 | 205/374 | 142/255 | .248666 | .249679 | 318/629 |
| **Four dates** | **633/1241** | **642/1184** | **.250948** | **.252443** | **1175/2425** |
| Separate 2015-04-01, uncorrected | 149/285 | 109/221 | .246254 | .249063 | 261/506 |

Loss is mean squared probability error (Brier score), lower is better.
The summary pools counts but weights dates equally for loss. Each of
the four dates had both cue values and cleared the support floor.
We trained on the other three dates each time, then on all four for
[April 1](../../experiments/README.md#which-recordings-count).
On the original April 1 clock, more forecasts improved than worsened,
but the mistakes cost more than the successes saved. None tied.
The later 091a headings were read 11.23 s late. These five dates
include returning animals and repeated observations within dives.

## Does the compass error explain the loss?

**The development loss persists.** [A later audit](../../discoveries/compass-repair.md) found
a sensor sign error on 119b. It affects April 29, the only development
date with a small gain, and therefore the training data for every
other date. Which sensor has the wrong sign remains uncertain.
On 23 December we [repeated the analysis](../../experiments/search-heading/README.md#retest-with-the-compass-correction)
under both repairs and without that date. These are post hoc checks.
We kept the original clocks for this first check, including the
misaligned April 1 readings.

| Treatment of 119b | Development forecasts | History → with cue | April 1, 506 uncorrected forecasts |
| --- | ---: | ---: | ---: |
| Published | 2,425 | .250948 → .252443 | .246254 → .249063 |
| Reverse first magnetometer axis | 2,476 | .244804 → .245695 | .243340 → .246464 |
| Reverse first accelerometer axis | 2,428 | .241488 → .243657 | .241997 → .245362 |
| Omit April 29 and refit | 1,985 | .243310 → .245526 | .243324 → .246375 |

The original angle screen admitted 440 April 29 decisions. The
magnetometer repair admitted 491. Of 339 shared decisions, 131 switched
between turning closer and turning away or tying. The other repair
admitted 443 and switched 217 of 308 shared outcomes. Compare losses
within rows because the samples change. All three March dates still
lose under both repairs and on their own. The three dates alone clear
the planned minimum. The original April 29 bearings are unreliable.

## What changes when the clocks skip?

**April 1 is close to a tie.** After [review](https://github.com/DenisSergeevitch/whales2human/pull/480#pullrequestreview-6487207889)
we [rebuilt the forecasts](../../experiments/search-heading/README.md#post-hoc-clock-replay)
on 24 December. This was a post hoc check on the same recordings.
[T-429](next-click.md#a-clock-that-is-11-seconds-off) found that 091a's
movement record skips 11.23 s near 6,432 s. The click list counts
those seconds. We left the clicks in place and read each later 091a
movement sample 11.23 s earlier in the file.

Keeping the original training data, that change alone gives
**521 forecasts** at 300 times. B turned closer after 171/310 matches
and 101/211 mismatches. Of 506 original forecasts, 58 dropped out
and 73 new ones qualified. In 90 of the 448 shared forecasts the
outcome reversed. For example, at 8,480 s on April 1 the same match
(091b to 091a, lines 2586471 and 2563622) preceded a 3.2° widening
on the old clock and a 3.3° narrowing on the aligned clock.

| 119b in training | April 1 history → with cue, 091a aligned | Saving |
| --- | ---: | ---: |
| Published | .242152 → .241902 | +0.10% |
| Reverse first magnetometer axis | .240688 → .240833 | −0.06% |
| Reverse first accelerometer axis | .239393 → .239968 | −0.24% |
| Omit April 29 and refit | .240625 → .241026 | −0.17% |

**March 19 also changes the training data.** On 078c both the clicks
and the sensors skip time near 16,346 s. The offset to 078a was
measured before the skip. Keeping only forecasts that finish before
it leaves 338 that day and 2,009 across development. Loss still rises
from .252301 to .253203, worse on three dates. Dropping March 31,
now the largest date, leaves a 0.11% loss from adding the match.

The [estimated gap](next-click.md#078c-skips-too-and-that-touched-this-test)
is 9–17 s. **Assuming** 11.23 s there too gives 2,457 forecasts and
raises development loss on all four dates (.250274 → .252334, 0.82%
worse). Leaving March 19 out entirely gives a small 0.08% saving.
With both shifts and published headings, the April 1 comparison is
.242583 → .242264 (+0.13%). Both compass repairs again give small
losses. None of these checks establishes a benefit on new pairs.

## Could the comparison have hidden an advantage?

These diagnostics use the original clocks and published headings
unless indicated.

- **The baseline was weak.** A 50–50 guess scores .250000. On April 29
  the model assigned 60.8% on average and only 44.3% turned closer.
  A simpler model using just the initial angle, B's recent closing and
  its last two turn measures did better. The cue still raised its loss
  from .247970 to .249714. This was a post hoc check.
- **Timing and earlier turns.** Moving A's recent pace around within
  ten-minute blocks did at least as well in 811/999 rotations.
  These preserve local tempos but can change their relationship with
  depth. Among 1,208 forecasts where B had not closed the gap over
  the last five seconds, loss rose 0.77%. Requiring no closing in
  three successive five-second steps left 466 and a 1.76% increase
  (post hoc). Both longer travel allowance and stricter screening
  for shared clicks also lost on development and the uncorrected April 1
  sample.
- **Uncertainty.** Refitting after dropping one date gave savings
  from −0.91% to +0.08%. Dropping March 19, the largest sample, flipped
  the sign. Holding March 19 and 31 out together because a [wearer
  recurs](../../experiments/recipient-sex-plan.md) still lost 0.41%.
  Rotating the second device's heading by −10° throughout saved 0.14%.
  Allowing −10°, 0° or +10° separately on each date gave gains in
  4 of 81 combinations, at most **0.21%**. This last check is post hoc.
  The offsets illustrate sensitivity. We have no measured error bounds.
- **Size of the update.** Even choosing a common nonnegative strength
  with the answers visible saved at most **0.0163%** against the fixed
  history model, below the planned 1%. The best April 1 strength was
  zero on the old clock. Aligning 091a alone gives 0.22 in hindsight,
  saving 0.31%. [Arithmetic and more flexible fits](../../experiments/search-heading/README.md#how-much-could-rescaling-save)
  show why fitting the strength separately can be misleading.
  In a planted comparison, replacing 20% of outcomes with the match flag
  in expectation gave a 2.76% saving. That is a large artificial effect.

## What the tags leave open

The [source checks](../../experiments/search-heading/README.md#coverage-and-source-checks)
support two different dives on each date. A click can still be credited
to the wrong whale or recorded twice. Clocks, echoes, separation and
receipt at B remain uncertain. Shared prey or dive stage could affect
both movement and spacing. [#429](https://github.com/DenisSergeevitch/whales2human/pull/429)
tested click timing and [#472](https://github.com/DenisSergeevitch/whales2human/pull/472)
tested vertical travel on overlapping records. This result retires
one heading forecast. It supplies no evidence of meaning or intent.

**Next test.** On new pairs, synchronize both tags, calibrate headings
and identify A's direct arrivals on B's tag from the audio independently
of rhythm. Compare matches with mismatches at similar range, depth and
prior turns. Keep A's heading fixed and score B alone again.
