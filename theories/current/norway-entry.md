# Does a coda on a Norwegian tag improve a deep-dive forecast?

T-4475 · @Billibonk with OpenAI Codex · 30 December 2026 · exploratory reanalysis

**Inconclusive.** In 12 of 18 scored minutes with a coda, the tagged male
went from a depth of at most 22.5 m to a sampled depth of at least 200 m
within 15 minutes. A forecast that raised the probability after every mark
made 5.87% more squared error than the matched history forecast. Limiting the
change to six minutes with a comparable earlier cycle reduced error by 7.56%
across the same 18. Those six came from only four groups of dates. We
required eight such groups before accepting a result.

The [dive question](dive-intention.md) asks what sound adds to motion.
Here the acoustic input is a CODA annotation on the recorder. We cannot
identify the caller, distinguish direct paths from copies, establish a
recipient or test the fast five-click opening. The forecast concerns the
depth reported by this tag. It does not show a message or even that another
animal heard anything. Unmarked minutes may contain unannotated sounds.

## Which prediction improved?

The [first plan](../../experiments/norway-dive-forecast/plan.md) specified
the direct test and a separate movement check. At minute t, use a mark starting
in the minute just ended. For entry, match history through t, including
surface phase, time since return, trend and recent ship activity. A crossing
may follow a turn already under way. The movement test follows earlier work
and matches two minutes earlier. It measures the balance of downward and
upward steps over minutes 6 to 18 after t, even on a dive in progress.

The baseline averages comparable unmarked cycles in other training groups.
On supported training marks, fit one offset to the remaining errors. Exclude
both the target group and the training mark's own group from its baseline.
The conditional rule uses that offset only if an earlier unmarked moment on
the same recorder in another cycle, at least 54 minutes back, matches and
has a baseline. No earlier outcome determines the adjustment. Scores weight
groups equally, then marks equally within each group. Smaller is better.

| Test | Scored minutes / groups | Conditional changes / groups | Baseline | Adjust every mark | Conditional |
| --- | ---: | ---: | ---: | ---: | ---: |
| Deep entry, Brier loss | 18 / 8 | 6 / 4 | .198838 | .210503 | .183805 |
| Movement, deployment grouping of [#5141](https://github.com/DenisSergeevitch/whales2human/pull/5141) | 28 / 14 | 15 / 11 | .206137 | .207247 | .187999 |
| Movement, shared UTC dates held together | 28 / 13 | 15 / 10 | .208570 | .215910 | .198085 |
| Movement, earlier controls also need a past match | 28 / 13 | 9 / 8 | .208570 | .215910 | .205642 |

The last three rows measure mean squared error for movement. Their gains
cannot be read as changes in the probability of a dive. The count 12/18
is descriptive. It is neither accuracy nor an estimate across all surface
minutes. See [scores by group](../../experiments/norway-dive-forecast/initial.txt).

## Which forecasts actually changed?

[Review follow-up](https://github.com/DenisSergeevitch/whales2human/pull/5279#pullrequestreview-6573087399) · 31 December 2026.
The conditional rule changed all six probabilities with a past match, even
after clipping to [0,1]. It left twelve alone. Each row below is one
held-out UTC block. The training column counts other blocks supplying at
least one supported marked residual after excluding both the evaluation
block and each residual's own block from its baseline. The earlier cycles
come from the held-out recorder and only determine eligibility.

| Held out | Scored | With past control | Changed | Training blocks | Baseline Brier | Conditional Brier |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| sw08_152 | 3 | 0 | 0 | 7 | .134141 | .134141 |
| sw09_141 | 3 | 0 | 0 | 7 | .291229 | .291229 |
| sw16_130 | 1 | 1 | 1 | 7 | .080160 | .017383 |
| sw16_134 | 3 | 2 | 2 | 7 | .312286 | .246145 |
| sw17_179 | 1 | 0 | 0 | 7 | .212582 | .212582 |
| sw17_182 | 4 | 2 | 2 | 6 | .125347 | .175816 |
| sw19_241 | 1 | 0 | 0 | 7 | .250000 | .250000 |
| sw19_259 | 2 | 1 | 1 | 6 | .184956 | .143142 |

Losses include all scored minutes in the block. The ninth eligible block,
sw16_131, had no supported target. Eight scored blocks satisfy the first
floor. Only four supply past controls, below the separate floor of eight.
None of the eight fits has the required eight training blocks. When holding
out sw17_182 or sw19_259, sw19_241 also loses support for its residual.
The [full recount](../../experiments/norway-dive-forecast/folds.txt)
lists training IDs, control counts and each baseline and clipped
conditional probability. Within-block ordinals follow recorder then time
among changed forecasts. The two identical forecasts in sw16_134 are
distinct target minutes and contribute to one block.

The [earlier-error comparison](../failed/cycle-residual.md) in #5221
concerns movement. Here no earlier residual enters the conditional
probability. Testing whether the mark adds anything after using that
residual for deep entry would be a different comparison.

## Does the coda add more than selecting a well-observed cycle?

- **Direct decision.** The smallest full fit had six contributing training
  groups. Both this and four paired groups miss the floor of eight. Removing
  each of the 27 blocks in turn and refitting gave positive all-mark gain in
  9/27 fits, ranging from −.032030 to +.112251. The conditional gain stayed
  positive in 27/27, from +.004446 to +.039555. These are sensitivity ranges.
  The fits reuse the same observations.
- **Counterexamples.** In sw17_182, the largest entry group, only one of
  four reached 200 m. Conditional loss rose from .125347 to .175816 and
  adjusting all four gave .364555. Omitting that group left 13 supported
  marks and reversed the all-mark gain to +.112251. In sw19_241 the only
  trial missed and the all-mark loss rose from .250000 to .612517.
  In sw16_130 the one trial reached depth and loss fell from .080160 to .017383.
- **Placebo.** For the six supported comparisons, the gain at marks was
  +.036170. The same offset at their earlier unmarked matches gave −.123110.
  Much of the contrast comes from hurting controls. The 39 control minutes
  came from 24 cycles, with no control minute reused. Giving each side half
  the weight, loss was .192160 with neither adjusted, .174075 adjusting the
  mark and .253715 adjusting the control. This balanced display and the next
  challenge were [planned after seeing entry scores](../../experiments/norway-dive-forecast/support-plan.md).
- **Equal history requirement.** Requiring the earlier control to have a
  previous match of its own left four entry changes on three blocks and 16
  controls in 16 cycles. Conditional loss on all 18 was .181536. The three
  balanced losses on the smaller set were .170039, .119259 and .192779.
  This narrows support further. For movement, where this check was in the
  first plan, the gain over placebo went from +.015928 to −.001890.
  Before that extra restriction, movement's conditional gain changed sign
  without sw17_186 or sw19_248, and the placebo contrast changed sign without
  sw08_152. See [all deletions](../../experiments/norway-dive-forecast/support.txt).

## What was observed, and when?

Alec Burslem, Patrick Miller and Saana Isojunno deposited the
[2025 OSF supplement](https://doi.org/10.17605/osf.io/g698z). Credit
the Norwegian 3S field and acoustic audit teams, including 3S-2019-OPS,
and the earlier field teams credited under [S148M](../../SOURCES.md#s148m-norwegian-minute-records).
We reused [S2648R v1](../../SOURCES.md#s2648r-norwegian-sound-intervals),
CC BY 4.0, with @codeproger's primitive reader and @sergekzhr's sound
locator. See [T-4430](norway-coda-dives.md), @weals-theater's
[failed prediction](../failed/before-dive.md) and @stanislavliepa's
[conditional rule](https://github.com/stanislavliepa/whales2human/blob/0fc5cc5bb6491459a563ac36530351fb0332fdee/theories/current/past-cycle.md).
No new encounters were added.

**Coverage.** Of 42 deployments, exclude sw19_255d for failed depth.
Its timestamps appear only in the date inventory. No compass, buzz flag,
position or audio enters the calculation. Across 41 tags, 299 retained
annotations included 210 rows starting in 68 indexed candidate minutes.
66 minutes had the required history, 29 survived the prior-call screen and
19 were at the surface at issue. No remaining marked minutes lacked follow-up.
Incomplete follow-up cost 810 unmarked minutes for movement and 134 for entry,
leaving 32,853 and 9,064 respectively. One mark in sw16_131 lacked baseline
support for each endpoint.

**Overnight records.** The original 33 deployment-date groups became 27
blocks after joining those sharing a UTC date, including linked chains.
The plan lists all IDs. Recorder spans for sw19_244a and sw19_245a overlapped
by 448.1 minutes. sw19_254a overlapped sw19_255b and sw19_255c too.
Shared dates do not establish shared animals. Regrouping changes training
sets and weights together. It reduced the reproduced conditional movement
gain from 8.80% to 5.03%. The stricter history comparison left 1.40%.

**Forward and ship checks.** Main fits can train on later years. Training
through 2017 for 2019 left two of three eligible entry marks in one block
and zero gain over placebo. For movement, seven of eight on four blocks gave
−.025311 against placebo. The recent ship flag includes UPAS and SON even
during nominal Baseline. Restricting whole windows to before the first
indicator left three entry forecasts in two blocks, minimum one training
block. Loss was .210772, .810885 and .352816 in table order. No movement
forecast met training support there. Neither check establishes transfer.

**Would a whole coda be available?** The [post-score timing plan](../../experiments/norway-dive-forecast/availability-plan.md)
and [two counts](../../experiments/norway-dive-forecast/availability.txt)
show that at least one annotated coda ended by t in 17/18 entry and 26/28
movement cases. One entry minute had a completion exactly at t. In all six
conditional entry cases a coda had ended at least 10.1 seconds earlier
(median 34.55 s). We retained all forecasts. Annotation latency, attachment
throughout each interval and live recognition remain unverified.

## Could missing depth records rescue this test?

**At most six paired blocks, even giving the missing recorders every
benefit.** The source has 324 CODA rows. Removing three original clang
or trumpet labels leaves 321. Of these, 17 on sw19_241b and five on
sw19_250a have no same-ID minute stream in this table. The other 299 are
the starting set above. We never substituted a different recorder.

In the [post-score coverage plan](../../experiments/norway-dive-forecast/coverage-plan.md)
we allowed every mark and control perfect training support. Two counts
[agree on all 19 eligible surface minutes](../../experiments/norway-dive-forecast/coverage.txt).
Only six have an earlier matching cycle, still on four blocks. Restoring
each missing stream can contribute at most one more block. Neither can
supply an earlier cycle on another recorder. Joining overlapping dates
can only reduce that ceiling. Even six would fall two short of eight.
This bound assumes unchanged existing labels, histories and matching.
No missing depth, pairing or dive has been observed here.

## Reproduction and stopping rule

The first reproduction stopped over [one unmarked minute](../../experiments/norway-dive-forecast/boundary.md).
Matching the earlier arithmetic restored the count. Both orders give the
same displayed endpoint losses. A second implementation using exact fractions
and the earlier feature code agreed within 1e-12 on 2,508 forecast records
**including repeated fits**. It shares the input reader and analyst.
[Commands and scope](../../experiments/norway-dive-forecast/README.md).

Keep T-4475 open. The next decisive test needs independent, fully covered
surface cycles, recorded before and after the cue, with a timed detector and
a comparable earlier cycle for both marks and controls. Freeze the same
entry target, date grouping, training floor and failure conditions before
scoring. Loss must fall and beat the placebo across group deletions. Do not
change the thresholds on these recordings. A claim about a listener would
also require separate caller and receiver assignments and arrival times.
