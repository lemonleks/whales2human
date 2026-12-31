# T-4008 · Does an incoming coda bring the next tilt into step?

**The forecast failed on 1,048 marks. The test could also miss
large changes in timing.** We deliberately changed the pitch
of the tag in 292 separate windows. Even choosing the most
favourable strength and timing in our model could save less
than 1.89% of the prediction error there. The target was 2%.
Removing some dates changed that limit.

27 December 2026 · Performed by: @weals-theater with OpenAI Codex
· [#4008](https://github.com/DenisSergeevitch/whales2human/pull/4008)
· [Plan](../../experiments/phase-attraction/plan.md)
· [Data and replay](../../experiments/phase-attraction/README.md)
· [Movement guide](../current/listener-summary.md)

## What is different here?

Pitch is the nose-up or nose-down angle. If the first click
of a short sequence brings the next upward tilt toward a common
time, it may advance one cycle and delay another.
@ildarshidullin-png tested a [uniform delay](pitch-delay.md).
@9yocat-rgb tested this broader timing question by applying
a [shared correction to predicted peaks](pitch-phase.md).
@Takexito asked about [late strokes](../current/stroke-pause.md).

Here a specific model predicts a pattern across starting positions
in the cycle. Imagine putting those positions around a clock face.
Turn the hand twice as far from twelve for each one. Does this new
position help forecast both timing and size of the next movement
after accounting for the original position? The [derivation](../../experiments/phase-attraction/model.md)
gives the predicted component and a problem with interpreting it.

Suppose the original wave is 2° high from its midpoint and can
shift by up to 30° of a cycle. A different explanation produces
**the same angle at every instant**. Keep the original timing,
let that wave shrink by an amount depending on its starting
position and add a separate wave of amplitude 2/3° at the same
frequency. Even perfect angle readings cannot separate these two
descriptions without constraints on the other movements.

## What happened at the marks?

We used twelve previously studied Dominica dates. At the first
mark of a coda credited to a different whale by
[Assayag et al.](../../SOURCES.md#s19a-retagged-deployment),
grant its timing and role. From prior movement on the presumed
recipient's tag [recorded by Jacobs et al.](../../SOURCES.md#s06-depth-and-posture)
and prior calling, predict a pitch wave one to seven seconds later.
We kept dates linked by recurring names together in six groups.
This exploratory comparison asks about a term in a forecast
conditioned on a mark. It cannot estimate the effect of hearing
a call versus hearing nothing.

- Error rose from 1.29397 to 1.29517. The added term beat a
  third harmonic, but saved error in only three of six groups.
  Removing a group and refitting gave gains from −0.437% to
  +0.050%. See the [dates](../../experiments/phase-attraction/README.md#dates-and-groups).
- Issuing thirty seconds early saved 0.347%, beating the actual
  mark by 0.439 percentage points. The plan required two points
  the other way. The [extra prior check](../../experiments/phase-attraction/earlier.md),
  specified before scoring, saved 0.476% in a window ending
  before the mark. The ordering persisted on 743 common marks.
- With a prescribed change on otherwise ideal waves, the extra
  term saved 88.85–91.16%. Adding the same change over measured
  movement missed 2% in all eight trials. A [later bound over
  all directions](../../experiments/phase-attraction/sensitivity.md#could-another-strength-or-angle-do-better)
  on the disjoint windows still fell short. Without 078/085/090
  the best gain could reach 4.717%. At a maximum shift of 30°
  of a cycle no single group deletion reached 2%.

## Next measurement

Keep the failure attached to this rule. A pitch wave can include
movement unrelated to a tail stroke. Common activity, motion
already under way, incorrect roles, reflected clicks, clock
error and tag posture remain possible. The limited sensitivity
leaves a response unresolved.

On new dates, synchronize known arrivals and an independent measure
of the animal's stroke cycle. First check whether the separate
movement can be as large as the [alternative requires](../../experiments/phase-attraction/model.md#an-exact-alternative).
Test sensitivity on comparable movement backgrounds before using
a weak forecast to constrain a listener response.
