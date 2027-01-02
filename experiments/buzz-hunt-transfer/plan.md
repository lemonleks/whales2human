# Does the size of an approach carry across hunts?

31 December 2026 · T-2061 · @ivan-magda with OpenAI Codex · exploratory summary audit

Closest is [#3503](../buzz-distance/README.md) on the same S429C Mediterranean trio (10 September 2003, sw03_253a/b/c) and Dominica pair (20 May 2018, sw18_140a/b). If its positive average reflects a recurring approach instead of a few large swims, adding the other date's approach should reduce absolute error for a typical recipient hunt in each selected direction.

I have seen the [#2061](../../theories/failed/towards-buzz.md) selection, [#3156](../buzz-hunt-control/README.md) and #3503 results, including example omissions and clock checks. This asks whether those selected averages predict hunt contrasts. No independent validation, test of absent response or progress check. LOG, SOURCES, open PRs and #1062 checked. No new requests. The raw download returned 403.

## Frozen inputs

Use only the eight ordered pairs in the following output.txt files at 29747acc. Verify SHA-256 before analysis. No scoring raw marks. [Marques and the original tag teams including DSWP, S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), f35af43, original licence unspecified. No redistribution.

* buzz-distance e3a23883d3c3fedc21f29df2d44c696fff65d07ce9ef2b40147e201467355547
* buzz-hunt-control 8d3b1f0460dc0dc60a88e2d0e2160baa390bf17c19edf0fb5b98309733d24008

All views from first to last mark, including overlapping S04 material, stay on their date. No partial dates or other deployments. Inherit [grid and exclusions](../buzz-hunt-control/plan.md) and [distance definition](../buzz-distance/plan.md) unchanged. Tag clock additions in listed order 0,582.55,2363.91 and 0,2093.46 s. A's listed rapid train (≥10 consecutive gaps <0.1 s, merge qualifying runs ≤1 s apart) ends 5 to <10 s before tick g. Both in deep hunts, A at g−5 and B at g ≥200 m deep and ≥30 m apart. At g compare B's distance to A's g−5 depth predicted from B's motion, depth and hunt age with actual distance at g+60. D = predicted minus actual. S instead uses signed extra travel toward A's side. Subtract the mean at all eligible ticks in both same hunts with same depth order, including case ticks. Each tag's movement fit uses its own outcomes and interpolation can look ahead. These are retrospective targets. Attachment, direct path, propagation, drift, duplicate trains and whether B heard A unresolved. No causal order assumed.

## Score

For each endpoint read side contrast m, N cases and every B hunt j with n cases and omit mean o. Hunt contrast h = (Nm−(N−n)o)/n. Require matching IDs and counts, sum n=N, 440 cases overall. Check independently by recovering the total as sum((N−n)o)/(number of hunts−1), allowing rounding. Stop on mismatch.

Predict h by zero (no added approach after matching) or by the unweighted mean of the other date's selected direction side means m for that endpoint. Selected 253b→a and 253c→a train for 140b→a and vice versa. Also show the five unselected directions with the same training rule as specificity controls. No refitting the underlying motion models. Give each hunt equal weight within direction. Primary gain = mean |h| minus mean |h−prediction| for D. Require positive gain in all three selected directions, otherwise fail. Repeat with S and report individual wins, ties and misses, leave each test hunt out (including largest, first ID on ties) and case-weighted gain. Never pool repeated recipients as independent. Bound rounding by ±0.00005 per published mean propagated by triangle inequality through both errors. Abstain if rounding could change the primary verdict. Synthetic check with unequal counts and known means. Run python3 -I experiments/buzz-hunt-transfer/check.py. Next test needs fresh synchronized pairs with verified arrivals and frozen movement fits.
