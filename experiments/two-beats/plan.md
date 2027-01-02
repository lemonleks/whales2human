# Can B finish one beat and then miss the next?

@TeaOwl with Codex, 31 December 2026. Exploratory on the seven spent
Norwegian groups in [#3652](../../theories/current/slow-depth-controls.md).
I know the 15 s interval results and [#3655's](../../theories/current/trio-click-clock.md)
199c ending 481.5 ms after the nominal 199b mark, followed by a long gap.
An annotated ending can fall after the cue even if regular pace already
broke. A timely first mark and late second on the click list would
separate this particular sequence from an already overdue first beat.

Use #3652's both-depth graph unchanged. A's first listed SC after more
than a minute without one on A predicts disruption of B's ongoing
regular train. Compare earlier B runs at equal elapsed age, matching
both depth histories without replacement. Use all supported groups.
No new recordings or fitting. Issue on the printed A mark transferred
to B via #3652 median origins in ms. Assignments and archive coverage
are retrospective. No independently verified caller, arrival or silence.

Use B's S429C distinct tag times rounded to microseconds with finite
depth as in #3655. Last six strictly before issue must belong to the
current interval, all five gaps 0.3 to 2 s inclusive. Let p be their
median. Require last mark at most p before issue. Predict the first
listed mark from issue through last + 1.5p, and the second strictly
after last + 2.5p. This allows half a period of jitter on either
deadline. Score both conditions together. Require two subsequent marks
and a list extending past both deadlines. A detection gap may be a miss.
Apply identical rules at controls. Keep each case and control with a
usable history and follow-up, even when the first mark is late.

Report every eligible comparison and the range of excess successes
across all maximum-cardinality assignments by group. Require the pivotal
199c run 153 to satisfy this sequence and its control 104 to fail,
positive minimum in the trio with at least five matches, and a positive
minimum pooled across other supported groups for transfer. Require the
trio sign to survive removing the pivotal case and exceed the maximum
excess rate from the same exercise five seconds earlier (both endpoints
moved, require second deadline before nominal issue). Failure rejects
the robust forecast on these lists. Unsupported comparisons remain
open. Report every group deletion, earlier support, and shift A marks
by +/-0.5 s at fixed runs and controls, moving control ages too. If
issue leaves an interval abstain. Distinguish timing from mechanism.

## What could this study detect?

One extra qualifying sequence is the smallest visible advantage.
At most three groups have matched depth support. Even unanimity gives
1/8 under independent fair signs or 1/4 without the trio. No inference
about absent responses. Proceed as a timing audit. No reserved data.

Use [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals) v1 and
[S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales).
Run python -I experiments/two-beats/beats.py clall.txt experiment_clean.RData.
Independently check deadlines and assignment bounds.
