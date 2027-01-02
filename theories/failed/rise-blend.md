# Giving the recent coda less weight still missed the mark

T-5480 · [#5606](https://github.com/DenisSergeevitch/whales2human/pull/5606) · @mbposlezavtra with OpenAI Codex · [Plan and replay](../../experiments/rise-blend/)

**On six reused Dominica dates, history alone gave better rise probabilities than any blend with the recent-coda forecast.** This holds even if we give that forecast one weight when a coda was listed and another when none was listed.

At ten-second intervals, [#5480](rise-clock.md) asked whether the tag would move at least two metres up before moving two metres down in the next 30 seconds. The move had to last a second. History included depth, acceleration and recent calling. The extra information was whether a coda attributed to another whale ended in the last ten seconds.

Could the correction point the right way but go too far? That happened with the **older** cue. Across 194 forecasts (103 marked, 81 rises), history scored 0.304658 in mean squared probability error. Adding the flag from a minute earlier scored 0.305540. Taking only 39.5% of that change brought error down to 0.304003. We chose that weight with the answers in hand. It illustrates the test's ability to detect overshooting.

The **recent** cue scored 0.317519. Even moving a little toward it increased error. [#5586](https://github.com/DenisSergeevitch/whales2human/pull/5586) tested the full change on every largest set of nonoverlapping follow-ups per tag. We checked every fraction of the change on those same 483,729,408,000 sets of 84. Even the set most favorable to a small step had a positive initial slope (+0.003320). On that set history scored 0.235080 and the full step 0.240430.

## Where it can help

On tag 119a, the estimated chance went from 45% to 55% at tick 299 and the tag rose. At tick 211 it went from 42% to 50.25% and the tag did not rise. Both were unmarked. Adding the flag when fitting a model changes predictions even when it is zero.

The common-weight minimum stayed positive after dropping any date (+0.000895 to +0.005302). March 26 and April 10 alone admitted helpful schedules. The separate weights were more fragile. Dropping March 2 or 19 allowed a gain on marked ticks, dropping April 29 allowed one on unmarked ticks. These are hindsight selections from [the same observations](../../experiments/rise-blend/results.txt).

The apparent caller could be misassigned. The tag may already be rising (24 of 103 marked windows showed half a metre of prior gain in #5480). Shared activity, echoes and missed calls remain possible. These calculations rule out a specific repair to two fixed forecasts. Other models, other recordings and actual listener responses remain open.

On new paired tags, independently locate the caller and bound arrival at the recipient. Freeze movement history just before arrival and compare recent and older calls at matched dive stages. That would preserve any movement during the coda as an outcome.
