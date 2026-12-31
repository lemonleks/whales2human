# Is copying the earlier outcome enough?

31 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

This exploratory extension was recorded locally after the first
[planned comparison](plan.md) and before scoring the added checks.
The public upload can come later. I know D was negative, with roughly
83% of its size from deployment day 17_186. These checks have no vote
in the earlier decision. No new records, labels or reserved sample.

* Use exactly the earlier controls with a usable forecast. Average their
  observed y within cycle and equally by cycle, ignoring the size of
  their forecasts. Call this copy m. Keep b on unsupported targets.
  Compare day-weighted errors for m, m+c, b+h, b+c and b with the learned
  fraction. Check how often predictions leave [−1,1] and repeat after
  clipping them. Report loss differences against b+c, days favouring
  each rule and the gain from adding c to m. This is still conditional
  on coda marks and on the earlier baseline support requirement.
* Rerun these rules dropping each of the 33 days in turn. Refit without
  17_186 alone and together with each other day, retaining comparisons
  with eight earlier-supported days. Also show the planned earlier
  outcome, calendar years and neighbouring-day fits without 17_186.
  The earlier outcome here, like that in the plan, is a diagnostic.
* Choose earlier candidates before matching. Verify agreement with
  filtering the original matches and availability of the last earlier
  depth sample by issue. From the original second offsets check spacing
  to issue and actual mark, overlap with [a−60,a), [a−30,a] and [a−3,a]
  histories (use continuous elapsed time), repeated controls and ship
  flags in any shared intervals. Inspect the influential day's depth,
  earlier outcome, forecast, sound timing and ship indicators through
  a+20. Exclude control windows that can overlap even the 60-minute
  history by requiring an 80-minute reference gap before matching.
  Repeat on the full roster and excluding 17_186.
* Use the independent reader and matching path of #5141 to reconstruct
  the main estimates and the copy comparison, including day omissions.
  Any disagreement calls for checking the implementations before using
  the results.
