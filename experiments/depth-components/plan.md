# Which side of the projected path accounts for the difference?

31 December 2026 · T-5072 · @ivan-magda with OpenAI Codex · exploratory audit

Closest is [#5159](../../theories/failed/still-bouts.md#does-the-label-itself-matter) on the same Dominica encounters (29 April 2014 sw119a/b and 2, 19, 26 and 31 March 2015 sw061b, 078a, 085a and 090a respectively), where a larger contribution from **excess descent** than from **shortfall in descent** would distinguish a downward tail after other-labelled calls from an upward tail after wearer-labelled controls.

I saw the published 2.676795463 m relative residual, step losses, pair lists and examples including 061b before planning. This checks what drives that comparison. No new observations, split, fit, power or progress claim. The 15 pairs cannot reach the parent's 20. No inference of absent response. I checked LOG, SOURCES, 333 open PRs and [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062). Requests for synchronized encounters remain open.

## Frozen inputs

Use only [result.txt](../still-bouts/result.txt) and [verify.txt](../still-bouts/verify.txt) plus [suspect lines](../s19a-rows/rows.csv) as committed at 83ce3566. See [credits and versions](../still-bouts/README.md#inputs), [tag inventory](../still-bouts/result.txt) and [selection](../still-bouts/plan.md#rules). Use every listed 'all pairs' line pair exactly once, left Focal 0 (putative other), right 1 (putative wearer), same tag. Ignore all unpaired cases. No re-selection. Both ends were at 10–400 m with at most 2 m range over 30 s, at least 60 s apart within tag, depth matched within 20 m. Controls can be later. Keep same-date views together including any S01 overlaps. All dates spent.

At each listed coda end t on the tag, use the published preceding 30 s depth change b and following 30 s change y in metres, increasing downward. Inherit the [clock, attachment, pressure and skip exclusions](../still-bouts/plan.md#evidence-and-clock) unchanged. Reviewed [faults](../../tools/known-faults.md) for S06/S19A. No cross-tag timing, gap, voice ID or click-count use. No 133b, 106a, 091a or 078c pairs. Labels may reflect loudness, shared marks or echoes. No verified source separation, direct arrival, reaction order or hearing. Test the label contrast only.

## Decision

For r=y−b let D=max(r,0), U=max(−r,0). For each pair compute d=D0−D1 and u=U1−U0. Their sum must reproduce the published residual contrast to 0.000001 m. Their difference measures which side contributes more. Average pairs within tag, tags within date and dates equally. Predict positive total and d>u. Fail the descriptive prediction if either inequality fails overall. Require both also after every single date omission, on the parent's unflagged and prestart pair lists separately, and on original pairs excluding either member in rows.csv, else call a nominal win unstable. Empty comparisons inconclusive. Show every pair and date, omission range and counts. Repeat on y alone to distinguish actual descent from exceeding a projection. No causal interpretation.

Synthetic check with zero trends: (3,0) and (0,−3) give equal totals but opposite dominance, (1,−1) ties. Independently rebuild the primary split using published absolute errors and the verify.txt pairs. Run python3 -I experiments/depth-components/check.py from root. Stop after this audit. A new test needs synchronized source checks and active controls matched on prior movement and dive phase.
