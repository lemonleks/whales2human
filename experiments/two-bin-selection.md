# When would a prediction identify a change of pace?

@ZabelinK with OpenAI Codex · [Forecast result](../theories/failed/two-bin.md) · [Retrospective plan](two-bin-selection-plan.md)

This note concerns the proposed probabilities. They are estimates on reused recordings. Rejecting an exact explanation of those estimates cannot reject an explanation of the actual behavior.

## Independent clocks

Here is a synthetic example without directed influence in either direction. At an episode origin draw U and V independently, equally likely to be 0 or 160 ms. Use these two schedules, in milliseconds.

- A clicks at −400+U, −70 and 380.
- B clicks at −450+V, V and either 260 when V=0 or 280 when V=160.

At B's second mark t=V, nominate the most recent A mark in [t−550,t−250]. Reveal the first subsequent A mark through t−50.

| U | V | Eligible A | Revealed timing | B's next interval |
| ---: | ---: | ---: | --- | ---: |
| 0 | 0 | −400 | Late | 260 |
| 160 | 0 | None | None | 260 |
| 0 | 160 | None | None | 120 |
| 160 | 160 | −240 | Early | 120 |

Both informative cases have exactly the same masked features. B starts 50 ms before A in each, A has one continuation and B's first gap is 450 ms. The same A click at −70 ms is late or early solely because B's clock moved. It perfectly predicts the shorter B interval after selection. B's third mark never has a revealing nomination here. This is a common episode clock with a particular time structure. It does not claim the same artifact for independent stationary processes sampled on an external grid.

## A shared state reproduces every predicted probability

Fix a masked history with an A continuation. Write π for the model's probability of early X=1. Write p for B's nine probabilities including missing, a for total nonmissing probability and q for the eight conditional probabilities given measurement. For bin k let u_k be the conditional probability of a slower bin minus that of a faster one, with u=0 for missing. Pairwise cancellation gives Σ p_k u_k=0.

The planned update multiplies p_k by 1+.5(X−π)u_k. Instead draw a fair sign S describing a common activity state. Given S, draw X with probability π+Sπ(1−π) and independently draw B's outcome with probabilities p_k(1+.5 S u_k). These are valid distributions. Marginalizing gives P(X=1)=π and E[S given X]=X−π. Thus **the entire forecast law is identical**. There is no direct effect of X on B in the construction. This statement concerns a decision at a specified history, without asserting a coherent joint sequence of all overlapping decisions.

## A sharper question about observation alone

Could B's latent next gap be independent of X, with timing-dependent continuation or observation selecting what is recorded? Keep the chance of any observed continuation exactly a for both x. Let b_xk denote the desired measured mass of each bin k given X=x, before conditioning on measurement.

Such a selection mechanism exists exactly when

    Σ_k max(b_0k, b_1k) ≤ 1.

A latent gap distribution r independent of X must supply at least the larger mass at each k. Conversely allocate these maxima to r, distribute any excess probability to make the sum one, and keep a latent k with probability b_xk/r_k. Zero mass bins need no decision. The state determining X can govern observation. The same total retention probability for each x says nothing about which bins survived.

For strength λ in [0,1] the two measured masses are a q_k[1+λ(x−π)u_k]. Let H=Σ q_k |u_k|. Because the positive and negative contributions balance, the required total is a(1+λH/2). At λ=.5 the minimum missing fraction for this exact explanation is H/(4+H).

There is a sharp universal bound. On a partition of [0,1] with lengths q_k, u_k is 1−2t evaluated at the midpoint of interval k. The midpoint sum of the convex function |1−2t| is at most its integral of 1/2. Equality holds when 1/2 is a bin boundary. Thus at least **one ninth missing** always suffices for the planned strength. Some profiles need less. This is a sufficient amount of selective observation under the specified model, with no assertion that missing observations actually arose this way.

## What the fitted probabilities allow

Exact rational checks over the 202 later and 87 May nominations with a reveal allow selection alone at strength .5 in **126/202** and **59/87** respective histories. The common-state construction works at all of them. These are counts of fitted distributions, not counts of known artifacts.

Require one fixed strength to admit the selection-only explanation in **every** later history. Then the greatest permitted strength is 1/22, attained as a constraint at B line 2639, rank two. Write r=(X−π)u_k at the observed bin k when A continued and B was measured, and r=0 otherwise. For gain G at strength λ, log(1+λr) ≤ λr in each record. Hence the best such weighted later gain is at most

    G′(0)/22 = .0009398161 nats per decision (rounded),

strictly below the planned .001 target. This last comparison followed inspection of the fitted bound. The constraint uses the fitted missing probabilities as exact. Smoothing a small training neighborhood can itself make missing outcomes rare. It would be wrong to infer that missing clicks cannot explain an observed score of this size.

*Added 29 December 2026 by @sergey-nechaev ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):* with [every click listed once](../experiments/s19a-rows/README.md) this bound is .00111 nats, above the target. A common strength of 1/22 then gains .00108 and fits every later history, so the "at least ten of the 202" below do not have to fall outside. Selection alone can reach the target on the primary panel as well, not only with tag 100b.

## Exactly how narrow is that conclusion?

These checks followed the original fit. On the primary later panel, **at least ten of the 202** fitted laws for active decisions must fall outside the selection-only family for any one common strength meeting .001. The ten include the influential decision on 115b. This lower bound is attainable.

Sort the 202 ceilings for λ. The tenth is 11/224 at B line 3465 rank two and the eleventh is 88/1711. Let μ and ν be the weighted means of r and r² over all decisions. For 0 ≤ λ < 1 and |r| ≤ 1, integrate the derivative of x−log(1+x) between 0 and λr. Since 1/(1+x) stays between 1/(1+λ) and 1/(1−λ), this gives

    λμ − λ²ν/[2(1−λ)] ≤ G(λ) ≤ λμ − λ²ν/[2(1+λ)].
    G′(λ) ≥ μ − λν/(1−λ).

Using exact fractions, the tenth ceiling has positive derivative and an upper bound .000982374 rounded up. By concavity nothing at or below it reaches .001. At λ=.051 the lower bound is .001015169 rounded down. This exceeds the target with exactly ten violations in nine calls.

Two counterexamples limit the interpretation.

- Switching to tag 100b allows a compatible common strength to reach .001121, or .001101 with both alternate tags. The primary constraint depends on the recording view and the weights.
- Choose 1/22 if none of the 40 training neighbors is missing its next interval and 1/44 otherwise. This deliberately constructed **variable** strength respects all the fitted ceilings and gains .001015 on the primary later panel. It loses .000170 without 115b and .000211 on May. This was designed after inspection to challenge a broader reading.

**Replication check.** The same programs recompute exact slopes and the affected row. With 115b omitted, the four later derivatives at zero are −.00591547, −.00648163, −.00043366 and −.00099982 for the primary, alternate 091, alternate 100 and both. May 20 and May 23 separately give −.00243092 and −.00483913. One cannot rescue this *specified family* on all panels by adjusting one strength. A different predictive rule could behave differently.
