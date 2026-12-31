# A different set of dates and a check for reused arrivals

31 December 2026 · T-5220 · Performed by: @weals-theater (with OpenAI Codex)

Exploratory addition after scoring the 12 [initial selections](plan.md).
All 12 were supported, mean .619235, below the .65 target. The shifted
return result was .480220, but 588 peaks lit both mirror probes.
In 625 seconds there were 9,278 peak candidates. Some initial peaks
might themselves be returns from earlier pulses. An early spectrum could
distinguish two propagation paths even for one underlying stream.
Neither check below can turn the first decision into a success.

## Repeat without retuning

Use [T-2886](../gulf-fast-start/plan-after.md) known recordings and the
same SRHGOM terms. I know the fit counts and the metadata, including
[T-5218](https://github.com/DenisSergeevitch/whales2human/pull/5218)
on these tables, but have not read the selected raw audio. Keep the
[initial method and decision](plan.md) in full, including the .65 rule,
bootstrap seed, omission rule, level comparator, −30 ms comparator,
support and decoys. Restart the bootstrap. No pooling. A pass here would
stand only for this deliberately high-score panel, under the same
retrospective line selection. No new source, year split or animal claim.

Use [the pinned old selector](older.py) on group-turns/known. Combine
the 73 original encounters with the 87 known. Connect transitively by
shared UTC dates in [clock−4080,clock+4320] across instruments. Drop
every known member of a component touching any original encounter.
Of 69 left, 21 have overlapping incompatible fits and 19 UTC groups
are represented. For these the hourly manifest is
[recordings.csv](../gulf-fast-start/recordings.csv), SHA-256
`4616871ae55c77f954e9f2d076b41762d03f16b6c6cc94c7ff51c901759ba775`.
Its key is deployment and file time. There is no per-call archive flag.
Require a whole-file checksum and MD5, same deployment and UTC containment
of the padded overlap. Use the same ranking and twelve-group cutoff.
Encounter IDs **within known** are 5, 3, 81, 31, 52, 21, 72, 38, 19,
51, 14, 45. Analyze separately. No replacements.

## Could a putative initial peak be a fitted return?

Repeat on each panel, without changing any return label, using only
anchors at least 0.7 seconds after the overlap begins. This leaves
potential parents within the overlap even at the longest delays.
Report the trimmed comparison first. For every original peak p in the
overlap, including trimmed and excluded peaks, predict arrivals along
both lines at p. Veto each later anchor inside either predicted
±3 ms probe (same endpoints and rounding as before). No requirement
that p was assigned a label. No iterative pruning. Compare to an identical
veto with both predicted arrivals shifted by +35 ms. Retrain, rebuild
pairs and repeat the original support test for each variant.

Report counts surviving, mean spectral score and original comparators,
date scores and difference from shifted veto on common support. Compare
the two vetoes only on the intersection of supported dates, equally
weighted, and give range omitting any one such date, if at least two.
A smaller score under the actual veto throughout omissions would be
consistent with relying on reused arrivals. A stable or higher score
still cannot certify direct paths. Many independent peaks can be vetoed
in a crowd and many returns can evade detection. This check is descriptive.

Run the same fetch and score commands for a separate private directory
with the older selector, and `python3 -I -B experiments/echo-spectra/veto.py FIRST OLDER`.
All controls are in decoded sample units. Stop on hash, coverage or clock
failure. Report any implementation change and keep the original output.
