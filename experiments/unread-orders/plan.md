# Which totals preserve a listener comparison when rhythm labels are missing?

29 December 2026 · @eugeneasib with OpenAI Codex · synthetic methods plan

[Listener question](../../theories/current/dive-intention.md) · [Selective loss](../../theories/failed/content-loss.md) · [Reading two orders](https://github.com/DenisSergeevitch/whales2human/pull/4955) · [Causal ambiguity](https://github.com/DenisSergeevitch/whales2human/pull/4801)

The last two studies share no encounters with this one. Our earlier local work tried two fully observed causal worlds with the same passive distribution, and a separate change to the acoustic screen. We know those results. Neither tells us which *unlinked totals* would settle even the sign of a movement contrast after the screen abstains. Here we construct a finite counterexample. These numbers were chosen to expose the mechanism. This is exploratory, not a held-out test.

## Question and competing explanation

A recorded caller A emits five pulses with gaps 35,45,55,65 ms (+) or the reverse (−). At the end of the received train the acoustic reader assigns one label or abstains. The putative response is whether B, a different known recipient at the surface before the first pulse, starts a new dive in the next 10 s after the last received pulse. In this example there is complete observation, no early starts, no clock or attribution errors, and a fixed census independent of the reader. Each artificial opportunity is a separate encounter. There are no animal records or playback. All context and prior movement are held fixed within each of two equally weighted strata L and H fixed before the cue. No case is removed.

Both orders have the same proportion of readable trains. Even so, a hidden association between readability and movement might reverse the apparent advantage of +. Would keeping separate response counts for the unread cases in each stratum settle the sign when pooling those counts cannot?

## Public margins of the constructed population

In **each** stratum the census guarantees 50 of each order. The reader calls 40 of each without error. Among the 40 read as +, 14 dive. Among the 40 read as −, 8 dive. Independent coverage supplies the number diving among the 20 unread, without linking the dive back to either order. The fine report gives 2 in L and 18 in H. The coarse report gives only 20 across both. Even the coarse report knows all order totals and readable counts by stratum. A count of orders among unread requires independent information. Do not infer it from balanced readable counts.

Compute the fraction diving after + minus that after − with equal stratum weights. Compare readable-only and full-census contrasts. For each permissible integer count of unread dives in each stratum, enumerate all feasible assignments to + and − within capacity. Keep all feasible contrasts. Check extrema and attainable values independently by a dynamic program assigning one binary outcome per slot. Show endpoint witnesses as aggregate counts.

Prediction: the coarse interval includes both signs. The fine lower endpoint exceeds +5 percentage points, an illustrative decision threshold of one additional dive per 20 opportunities. Failure of either condition defeats that joint example. Keep the contrast distinct from a causal effect. There is no sampling distribution or biological inference.

## Sensitivity fixed for this calculation

1. Allow up to k=0…18 of the 20 reported unread dives to move between strata, keeping all other margins and their sum. Report the first k at which a contrast of at most +5 points, zero, and a negative contrast are feasible.
2. With the original fine counts, allow up to b=0…8 pairwise label exchanges among readable trains across both strata in total. Each exchange swaps one + and one − from the same stratum. Preserve all true order totals. Check the same three thresholds. Also report the least total k+b to cross each. No independence of these errors is assumed.
3. Separately, with exact labels and fine counts, bound the causal contrast under consistency. For each fixed order and stratum, allow the mean potential movement risks of the two actual order groups under that order to differ by at most e=0,.01,…,1. Use real-valued conditional risks (the table fixes probabilities here). Clip unknown risks to [0,1]. Average the two equal groups then the two strata. Report the first e permitting each threshold and the unrestricted range. Check the risk bounds by an independent enumeration on a 0.01 grid. The assumed limit on confounding is not observed.

Before scoring, save this plan and open a draft. Use Python standard library. If results vary with an interpretation, preserve both. Next test: challenge the proposed summary when the numbers of true orders among abstentions are themselves unknown. No external material, observations, source reservations, progress or discovery claim.
