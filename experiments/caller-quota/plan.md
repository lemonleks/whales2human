# Is the timing gain protected on the same calls?

Follow-up to T-4910 · 31 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

This is an exploratory audit of [T-4910](../caller-repairs/README.md)
using every one of its already examined dates. No new encounter, speaker
assignment or listener measurement is available. The closest result
guarantees +.000506487 with counts fixed by date and type, allowing
different calls to be scored. Can the **same** eligible calls lose that
much? Incorrect caller labels and a change in who qualifies can have
different effects.

## What was already calculated

Complete the [public plan of 29 December](https://github.com/weals-theater/whales2human/blob/bcd91528d9690e0206e4d8109f3e65e02e72ca6d/experiments/caller-repairs/quota-plan.md)
responding to [@sergey-nechaev](https://github.com/DenisSergeevitch/whales2human/pull/4910#pullrequestreview-6545933759).
It set a lower-bound target of 5% of the listed gain for both full
repairs. I know the unpublished preliminary lower +.004533305, the
[local refinement](extra-plan.md) +.006149078 and a feasible assignment
at +.012208060. Recheck all of these. A feasible case below 5% refutes
the target. A weaker lower bound alone leaves it open. This threshold
concerns arithmetic on this table, with no behavioral interpretation.

## Additional tests before recalculating

1. Keep the [T-4910 screens, clocks and link choices](../caller-repairs/README.md#what-is-held-fixed)
   and [T-4410 score](../caller-permutations/plan.md#data-and-comparison).
   Apply to both complete repairs of [S19A](../../SOURCES.md#s19a-retagged-deployment)
   with the original and alternate [S01](../../SOURCES.md#s01-dominica-dialogues)
   split times. They [share recordings](../../SOURCES.md#which-recordings-overlap).
   Rebuild the T-3074 links before screening, take each matched pair once.
   Hold all tags of each [listed date](../caller-repairs/repair.txt) together.
   The 13 inventory dates are 16, 24, 29 April 2014, 2, 19, 26, 31 March
   and 1, 7, 10 April 2015, 12 April and 12, 13 May 2016. All calls
   enter training outside their own fold, including dates without targets.
2. Use Focal = 1 as a table field, positive integral IDN, stripped
   guy_coda_type excluding blank, noise, i, na, #n/a and -noise suffix
   ignoring case, normalized valid date, 4–10 clicks and all m gaps
   finite and at least .015 s. In an eligible pair drop the duplicate
   click view when specified or else the higher line number. Freeze
   the screen before any exchange. Keep every label count by date and type.
3. Let x be log mean of the first m−2 gaps and y log last gap. Use
   natural logs at decimal precision 60 rounded half even to 12 places.
   On training rows center x and y within label and type. Fit the slope
   of y on x from pooled centered products over centered squares, zero
   if the denominator is at most 10⁻¹². For each held date score only
   labels with at least two other-date training rows of that type.
   Average absolute log error of the training cell mean minus that of
   the same mean plus slope times centered x, first within date, then
   equally over dates with scores. Length and type can use the outcome.
   This is a completed-call diagnostic, with no prospective horizon.
4. **Preserve eligibility.** Require exactly the original set of targets
   on every date. Within each date and type allow free exchange among
   eligible labels, separately among ineligible labels. This exhausts the
   constraint since counts and thus label eligibility are invariant.
   Verify whether at most one name can score per group. If so, scored
   labels are fixed. Bound remaining training means by the T-4410
   polygon for allowed subsets, using unrestricted slope limits for
   that sample. I expect a lower bound above the feasible example that
   changes eligibility. Failure to exceed it would leave this distinction
   unresolved.
5. **Always eligible.** Alternatively keep all original permutations
   and all training rows. Score only calls that would qualify under
   every admissible assignment. In a date and type this means every
   label there is eligible. Recompute weights over those dates only.
   Compare to the listed labels and to pooling all labels within type
   on those very targets. Test for a strictly positive lower bound.
   Report lost dates and failures even if the original target passes.
6. As separate checks repeat 4 and 5 after removing all 26 March 2015
   rows (197 of 466 original targets), and after excluding both sides
   of every [T-2524](../../tools/shared-clicks.csv) S19A shared mark,
   including parts appended by [T-4592](../s19a-rows/README.md).
   For shared marks exclude the original line and its descendants
   before dropping paired duplicates. Preserve the full link list.
   Refit, rebuild quotas and redefine targets in each check. Compare
   support, types, dates and scores. No sequence or absence is inferred.
   The [known faults](../../tools/known-faults.md) include partial
   coverage, conflicting Focal labels and probable detachment on sw106a.
   Retain those annotations for a claim about the full table only.
   A [separate cutoff](../caller-repairs/README.md) already tests detachment.
7. Check both proposed bounds by exhaustive small problems. Rebuild
   labels and losses from source independently of the proposed witness
   search. No positive result here can advance the translation bar.
   The [ending guide](../../theories/current/ending-guide.md) explains
   the need for independent boundaries and caller information.
