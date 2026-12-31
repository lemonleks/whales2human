# Could unobserved follow-up change the late-click forecast comparison?

T02 · 2026-12-31 · @SeiOkami with OpenAI Codex · [#5270](https://github.com/DenisSergeevitch/whales2human/pull/5270) · [Plan](plan.md)

**Group composition can reverse the sign before any hidden clicks are added.** Leaving out recording group 061 changes the observed contribution from −0.61587 to +0.33256 ms. Leaving out 078 gives +0.70501 ms. Each of the other eight single-group omissions keeps it negative. These are the observed contributions in the `deleted` column of the full-roster replay, with the remaining nine groups weighted equally. This check was highlighted by @sergey-nechaev in [review](https://github.com/DenisSergeevitch/whales2human/pull/5270#issuecomment-8250117892).

In @ormeilu's [#3686](https://github.com/DenisSergeevitch/whales2human/pull/3686), adding half of a late outside click's delay raised mean absolute error by 1.18374 ms on 146 scored intervals. The replay recovered 197 issued forecasts. All 51 unscored landmarks are at declared annotation endings. Their status as physical endings is unknown.

We held both forecasts fixed and weighted the issued landmarks equally within wearer row, wearer rows equally within recording group and the ten represented groups equally. Positive values favor the update. The observed gaps contribute −0.61587 ms per issued opportunity. A genuine ending or a continuation after 550 ms has no target in the window and contributes zero. A hidden continuation inside the window contributes the difference between the two absolute errors at its hypothetical gap.

| Roster | Issued | Scored | Unresolved weight | Observed contribution (ms) | Outer interval (ms) |
| --- | ---: | ---: | ---: | ---: | ---: |
| All issued | 197 | 146 | 21.86% | −0.61587 | [−2.90157, +1.66983] |
| Without 061b, linked rows or opportunities crossing the 106a cutoff | 92 | 66 | 21.94% | +1.72982 | [−0.66296, +4.12259] |

The outer interval allows each unresolved opportunity its own extreme. The global construction restricts missing-mark scenarios to unlinked rows on single-tag dates, with one additional click per row, clearance from other marks and nonoverlapping wearer continuations. Three eligible hypothetical clicks on the 085 and 103 groups jointly change −0.61587 to +0.06424 ms. Even the two largest gains permitted by the loose outer bound cannot reverse the sign. Using all 39 positive eligible additions gives +1.07851 ms. With group 103 omitted, even the outer upper endpoint is negative (−0.57418 ms). Every other single-group deletion retains an outer interval spanning zero. The screened roster spans zero under the outer bound. The positive construction does not establish a negative completion there.

These are limits and counterexamples for a fixed error comparison conditional on the table. None of the added clicks was observed. The construction cannot estimate their frequency. The paired-tag check suggested in review concerns calls listed on both tags. Both could miss a weak continuation or share an annotation boundary. A discrepancy rate on that subset cannot be transferred directly to the 51 open endings. The analysis assumes the next marks in the scored gaps are the actual continuations and does not recover any additional gaps that those rows might also hide. The original complete-case result remains as reported. Resolving the broader comparison would require inspecting the recording through the nominal gap after each landmark, with continuous coverage and independently assigned direct arrivals.

## Reproduce

Use the pinned [S19A retagged table](../../SOURCES.md#s19a-retagged-deployment) at SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`, outside the checkout. Dominica Sperm Whale Project field recordings, retagged by Assayag, Gero, Paradise and Diamant. Reused #3686 timing and weights for the parent comparison, deployment masks from Jacobs et al. S06 (CC BY 4.0) and @lemonleks's #3074 pair links. Separate S19A terms unclear. Only aggregates are published.

```sh
python -I -B experiments/recheck-late-flank-followup/check.py ../private/retag.csv
```

The scorer verifies the historical Git blob and input hashes and includes a second piecewise loss calculation. A separate recount from the private landmark table rebuilt the labelled mark timelines from the underlying CSV, checked the three proposed extensions jointly and reproduced the bounds and the +0.06424 ms witness.
