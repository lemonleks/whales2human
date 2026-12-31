# Can any one pairing fit both first winners and enough repeat decisions?

29 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

Exploratory follow-up. [T-3462](https://github.com/DenisSergeevitch/whales2human/pull/3462)
matches two winner fractions. [T-3476](https://github.com/DenisSergeevitch/whales2human/pull/3476)
and [T-3493](https://github.com/DenisSergeevitch/whales2human/pull/3493)
examined occupied time intervals. [#4977](https://github.com/DenisSergeevitch/whales2human/pull/4977)
and [@vivogf's #4985](https://github.com/DenisSergeevitch/whales2human/pull/4985)
check early wins. [#5041](https://github.com/DenisSergeevitch/whales2human/pull/5041)
limits a particular pairing after a new W, and arbitrary pairings at
hypothetical regular refreshes. Here the pairing is arbitrary, shared
across first decisions. The only second forecasts required follow a
real type of eligible new start. No scheduled refreshes.

All these counts and the failure of the sparse pairing in #5041 are
known, including 161 supported repeat decisions on the original table.
We have yet to bound the frequency under arbitrary common rank laws.
The 13 dates are spent. This is a test of exact calibration on fixed
histories. It has no unused test set.

## Inputs and target

Use [the full selection, clocks and status model of T-3462](../race-ranks/plan.md),
including @venglov's correction for censoring in [T-1806](../after-overlap/score.py).
Use both readers, pins, original S19A and both repairs in
[#5041](https://github.com/DenisSergeevitch/whales2human/pull/5041).
Use @sergey-nechaev's [#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)
with accumulated times and with [S01](../../SOURCES.md#s01-dominica-dialogues)
times. Reconstruct from [S19A](../../SOURCES.md#s19a-retagged-deployment)
again, holding out each whole target date in training. Fit separately by
table. Do not pool overlapping windows, views or annotations as new data.

At decision s, one second after wearer label W, let X and Y be the
actual delays to the next retained W and the next retained non-W (C)
in the same tag and REC. C includes every newcomer. Each side can fail
to return by 15 s. Use the [exact same repeat rule](https://github.com/weals-theater/whales2human/blob/c7ce689759a9621cef94a6f734dc6705bf8d2225/experiments/race-update/repeat-plan.md).
A trigger E requires X=r in (0,9], no C through t=s+r+1 and an eligible
second W decision at t from that W. Allow extra W. The first W is first
after s. A supported trigger also has a later listed onset after t.

* Keep the old expected C fractions within 10⁻⁶ in each resolved arm.
  Targets are 98/262 and 323/544, then 100/266 and 326/553 on either
  repair. Score the conditional fractions under the fitted model
  separately in each fixed list of resolved first histories.
* For repeated decisions use **every** eligible first decision, even
  an unresolved one. Ask if the sum of predicted trigger probabilities
  can reach **161 among 846**, or **166 among 859** on either repair.
  This necessary condition allows every trigger to have later support.
  Compare separately to all 177 or 182 triggers. An onset after t is a
  proxy for support. It never conditions the forecast at t.
* These are fixed lists of forecast requests. Matching a sum in
  expectation does not imply a particular realization or independent
  requests. A small upper bound cannot exclude observing a larger total
  by chance. A large one does not construct a coherent stream.

## A necessary inequality

Keep raw CDFs F,G with w=F(15), c=G(15), d=w+c−wc, independent
starter statuses and the same conditional delay law for each starter
alone or jointly. In the both-start stratum use any one common joint
rank law K with uniform margins, including singular laws. For any ties
let either side win. On each eligible repeat use #5041's extra condition
that the second C forecast is conditional on the full annotated history
of the same stream. Its rate is the unchanged aged C rate including
newcomers. W may change. This says more than matching winners or
discarding a latent losing clock at the winner.

For a first history h use W rank u=F(X)/w whenever W starts and write
r=F⁻¹(wu). For E, the age ℓ of the last retained C at s must satisfy
0.010≤ℓ+r≤15. Relax eligibility to this condition and r in (0,9].
Allow any further selection by metadata. Define

    gₕ(u)=G(r+1)/c
    pₕ(u)=P(E | W starts, u, h)/(1−G(r+1))

on the eligible range and set pₕ to zero elsewhere. On E the forecast
at t assigns probability (1−c)/(1−G(r+1)) to Y>15. Since the first
forecast assigns 1−c conditional on W starting and u, pₕ≤1. For every
rank interval J lying above gₕ(u), the second forecast assigns C return
in J probability c|J|/(1−G(r+1)). Thus

    Kᵤ(J) ≥ pₕ(u)|J|,    P(E | h)=w ∫ (1−G(r+1)) pₕ(u) du.

Here Kᵤ is the conditional second rank law given the first in K.
Use the identities almost everywhere by integrating over W rank
intervals and eligible histories. They assert no forecast at a
specified continuous time of probability zero.

## Outer bounds and decision

Use n equal bins on each axis, n=64, 128, 256, 512 in order. Stop
after strict separation for a table or report the largest completed
grid and any computational limit. For bins Iᵢ,Jⱼ let

    Mᵢⱼ=n K(Iᵢ×Jⱼ),    Dᵢⱼ=min(1,n min over k≥j of Mᵢₖ).

M is doubly stochastic. For each eligible h and Iᵢ take the leftmost
j whose lower edge is at least an upper bound on gₕ over the eligible
part of Iᵢ. Then n times the integral of pₕ on Iᵢ is at most Dᵢⱼ.
If no such j exists use one. Multiply by the largest possible
w(1−G(r+1))/n on that part and sum, allowing full cells at eligibility
edges. D can be represented by nondecreasing row variables in [0,1]
bounded by nM. No uniform density inside a cell is assumed.

Constrain C wins using the C-only mass (1−w)c/d plus wc/d times
the mass of joint cells with Y<X. Lower counts include only sure wins,
upper counts include every possible win. Use monotonicity and enclose
G(F⁻¹(wu))/c at W bin edges. Cells touching a boundary may go either way.

For both readers treat fitted binary64 rates and edges as inputs.
Enclose cumulative hazards by integer arithmetic, exponentials and
inverse thresholds by outward bounds. Use a numerical linear program
only to suggest dual multipliers. Verify the final upper bound by
integer inequalities over every cell. A loose or failed optimizer may
leave the result open. Check on small synthetic grids against a direct
linear program and independent ranks.

**Prediction.** With both winner constraints, the verified upper bound
is below 161 on the original in both readers. Apply the same test to
each repair and omit 061 at evaluation only as an influence check
using its own remaining arm and repeat targets. If a winner constraint
is itself impossible, distinguish that from any additional restriction
at the repeat. Report a weaker result if only the all-trigger target
is missed.

**Controls.** Without requiring a second forecast, count every X within
the relaxed eligibility range with Y>X+1 as available. Bound this
static opportunity with the same winner constraints. On the original
also evaluate the published T-3462 pairing for static opportunities.
With independent ranks and no winner constraints check the available
mass w∫(1−G(r+1))du over the eligible range. An upper bound above the
target supplies no positive witness. Attribute an exclusion specifically
to reissuing forecasts only if a static law can meet both winner targets
with enough opportunities.

An outcome concerns these fitted marginal laws on this annotation
stream. Detection gaps, unknown coverage, disputed labels, omitted
context, a changed C rate or origin-specific pairing laws remain
possible. There is no test of hearing, addressing or response.
