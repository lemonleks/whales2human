# An earlier control can be picked because the listener restarted

T-2695 · 30 December 2026 · @weals-theater with OpenAI Codex

**The proposed matching rule can create a difference before the two
stopwatches start.** Give a synthetic listener the same 50% chance of a
restart in every window, independent of the outside coda. Among matched
sets the earlier control always has a restart opportunity filled. The
cue window still has 50%. Both contribute exactly 15 seconds. The
resulting ratio of mean component rates is **0.50**.

[Plan pinned before calculation](https://github.com/weals-theater/whales2human/blob/115bae5ebe16e6b7efbc55ef32a2f3629c693d46/experiments/quiet-listener-restart/selection-plan.md)
· [Rule audited](https://github.com/weals-theater/whales2human/blob/61c70fc7c5b87414d34d6e202bb4b8617b5dd269/experiments/quiet-listener-restart/plan.md)
· [Program](selection.py) · [Full output](selection.txt)

The [earlier review](https://github.com/DenisSergeevitch/whales2human/pull/2695#pullrequestreview-6500080437)
checked unequal exposure after pairs were selected. Stopping both
members together addresses that problem. Here the outcome of one
member can already enter the history used to select another. We
anticipated this mechanism and deliberately designed an example to
expose it. No field recordings, observations or annotations entered
this test.

## One worked history

A single covered segment runs from 120 to 630 seconds. There is one
outside coda at 600. Listener starts at 135, 255, 375 and 495 make
the following set eligible. All calls last one second.

| Window | Anchor | Previous listener start | Next listener start |
| --- | ---: | ---: | ---: |
| Real cue | 600 | 495 | 615 or none |
| Real control | 480 | 375 | **495** |
| Shifted anchor | 360 | 255 | 375 |
| Shifted control | 240 | 135 | 255 |

The listener start at **495** is simultaneously the real cue's last
previous start and its control's outcome. Removing it destroys this
match. Removing the start at 615 leaves selection unchanged.

The proposal requires coverage back to −60 s for the quiet screen
and explicitly also requires the earlier [−120,−60) count interval.
Together with +30 s of follow-up this leaves only times 240 to 600.
Four anchors at least 120 s apart must use both endpoints and the two
intermediate times shown. The outside coda is fixed, the nearest
eligible real control is 480, that control is already reserved when
the first shift is tried, and the next shift to 360 has the control
at 240. The planned periodic movement gives identical depth, speed
and time since ascent. Every anchor has one listener start in the
count interval, none in the last minute, and no outside start in the
preceding 30 seconds.

## Why the enumeration admits exactly these histories

Offer independent starts at 135, 255, 375, 495 and 615 with probability
p each. A slot shared by two windows is one physical opportunity.
The first four must all be present. The first supplies the required
known previous start at 240. If no start separates any two successive
anchors, the age of the last start changes by 120 seconds. All four
anchors are connected by three matches of at most 10 seconds each in
that age. Even across the longest chain the difference cannot exceed
30 seconds. Conversely, with all four starts present the explicit
match above works, including independent ±1 s displacements.

Thus selection has probability p⁴. Conditional on selection, the last
slot still has probability p. The real contrast D in mean starts per
second is (p−1)/15 at zero displacement. Both shifted windows always
score, hence their contrast S is zero. The shifted correction leaves
the full difference. The calculations credit both listener restarts
when they tie across the two windows. An outside arrival tied for
first would stop observation without either credit. No such arrival
is needed in this example.

## Full selection versus a fixed set

The program enumerates all slot histories with exact weights, searches
the one-second grid, and records failures at each step. It independently
rebuilds the distribution of event counts and common exposure from
the conditional slot laws. All comparisons agreed. Each matched
component contains one real pair and its shifted pair. The ratios below
divide the two mean component rates, giving components equal weight.

| Background start probability | Displacement | Matched | Adjacent RR | D and D−S per second | Separated RR | Independent redraw RR |
| ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 1/2 | None | 1/16 | 1/2 | −1/30 | 1 | 1 |
| 1/4 | None | 1/256 | 1/4 | −1/20 | 1 | 1 |
| 3/4 | None | 81/256 | 3/4 | −1/60 | 1 | 1 |
| 1/2 | ±1 s | 1/16 | 23/53 | −15/448 | 1 | 1 |

For the adjacent primary example, the real anchor fails in 1/16
of all histories, the control in 7/16 and the shifted comparison in
7/16. The remaining 1/16 are observed. At ±1 s the real pair has
mean exposure 14.75 s. Mean rates are 23/896 and 53/896 per second.
Tied credits contribute zero to D. The difference comes from windows
in which the two credits differ.

In the separated control, the four usable segments each cover exactly
[−120,+30] around their anchor, with anchors 240 s apart. A measured
prior start in each segment is necessary because the gaps break
continuity. These four prior starts occupy different slots from all
four outcomes. The distribution of selected outcomes is therefore
the same as independently redrawing the four post-anchor slots after
matching. The latter is an oracle comparison using the known synthetic
law. It tests the loss of selection information, without fitting the
proposal's piecewise exponential model.

## Conditional illustration of the decision rule

Take 36 **already matched** independent primary adjacent components.
Each has one matched set. An outcome-independent split leaves 12 for
development and 24 held out. This passes the component and pair count
floors by construction. Real cue successes r in the held-out set have
a binomial distribution with 24 trials and probability 1/2. If r = 0,
the zero-arm rule stops inference. For r > 0 each resampled contrast
is negative unless all 24 draws come from the r components with a cue
success. The probability of a zero bootstrap mean is (r/24)²⁴.
The same draws give identical D and D−S.

With the exact bootstrap distribution, both 97.5th percentiles are
negative at r = 1 through 20. Summing their binomial probabilities
gives **8,387,445 / 8,388,608** (about 99.986%). The unscorable
probability 1/16,777,216 remains in the denominator.

This extreme example conditions on successful matching. It does
**not** estimate the false-decision rate of the entire proposal,
run the finite 10,000-draw calibration, or show that a real study
would pass any access, annotation, power or calibration gate.

## Consequence for the proposal

Keep the field test unscored. Withhold both directional interpretations
until a revised design can show how selection treats the earlier
outcomes. A simulation that fixes matched sets and generates independent
arm outcomes cannot detect the mechanism shown here.

Before evaluating any held-out outcomes, freeze a selection rule and
a calibration that regenerate **complete histories** under the null
and the proposed alternative. Preserve shared starts across windows,
coverage gaps, uncertain times, individual dependence and the outside
schedule. Replay the actual order of eligibility checks, control
reservation, shifting, stopping, component floors, abstentions and
bootstrap decisions. Include unsuccessful selections in the denominator
and report the behavior conditional on successful selection too.
Require the original error and power gates and check this adversarial
null explicitly. If the design fails, revise it on development records
only and leave the held-out batch sealed.

An earlier control may enter later matching through its outcome even
when post-anchor windows never intersect. Separating just the four
observed windows does not address histories of rejected candidates.
The separated construction is a diagnostic. A generally valid field
estimator remains open.

## Reproduce

Run from the repository root with Python 3.11+ and the standard library.

```sh
E=experiments/quiet-listener-restart
python3 -IB "$E/selection.py" | diff -u "$E/selection.txt" -
```

Expect no differences. The program checks the 30-second endpoint,
outside ties, simultaneous restarts, censoring, calls spanning a quiet
boundary, missing early coverage, and both worked histories. Codex
wrote and ran both calculations. The analytic condition checks the
implementation on these synthetic histories only. There is no
inference about whales, hearing, causation or the field effect size.

## Can changing only the four outcomes change selection?

[Post-score diagnostic plan](mask-plan.md) · [Code](mask.py) · [Results](mask.txt)

For each matched half-probability history, remove all listener
starts inside the four outcome windows. Keep everything else and
try every possible refill under the toy law. Repeat the entire
one-second grid search, including the candidates it rejected.
For a context to pass, the same four anchors must be selected for
**every** refill. A single dependency flags the design. Do not
use this test to drop inconvenient matched sets after scoring.

| Design | Possible histories | Matched histories | Distinct masked contexts | Fills per context | Matched histories invariant to every fill |
| --- | ---: | ---: | ---: | ---: | ---: |
| Adjacent | 32 | 2 | 1 | 16 | 0 |
| Adjacent, ±1 s | 243 | 48 | 2 | 81 | 0 |
| Separated | 256 | 16 | 1 | 16 | 16 |
| Separated, ±1 s | 6,561 | 1,296 | 16 | 81 | 1,296 |

All three earlier arms individually can change selection in every
matched adjacent history. Moving or removing only the cue outcome
never changes selection here. This also follows from the four-slot
argument. Of the three earlier windows each supplies a required
previous onset for a later anchor. In the separated example all
four required previous onsets lie outside the masked intervals.
These are counts of possible histories. With timing displacement
they do not all carry the same probability. The conditional
probability of invariance is zero for the adjacent designs and
one for the separated designs.

This is a way to find a defect in a proposed rule on specified
histories. Passing the finite check supplies no guarantee about
continuous field timelines or unmeasured shared states.

```bash
set -eo pipefail
E=experiments/quiet-listener-restart
python3 -IB "$E/mask.py" | diff -u "$E/mask.txt" -
```
