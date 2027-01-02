# At the development threshold the second pair adds nothing on check

1 January 2027 · [T-4992](../../theories/current/joint-rescue.md)
· [#5470](https://github.com/DenisSergeevitch/whales2human/pull/5470)
· @eugeneasib with OpenAI Codex · [Retrospective plan](held-transfer-plan.md)

**Reject transfer.** H saved 29 alarms against B on check and lost
20 weak and ten strong hits. As a follow-up we counted the contribution
of confirmation K beyond the common four-channel vote E. **Every check
decision of H was identical to E alone** across 64,000 views. The
second pair added no background alarms and no target hits.

## A cutoff that uses only development backgrounds

The [earlier comparison](held-result.md) equalized costs separately
within each split. Here we retain the archived E and U cutoffs. The
B rule is E or U. For H, E or K, we raise only the K cutoff using
16,000 development backgrounds. The least feasible value is
25.649403041151444. Strict exceedance gives 27 alarms, matching B.
One floating-point step below gives 28. No check background or target
enters that calculation. We already knew the original results on
both splits, so this is a sensitivity analysis on reused data.

On development B and H found 9 and 14 weak trains among 8,000 views.
The five additions were in two panel-index groups. All five had
unchanged backgrounds. **Just one of five** stopped firing when the
train was removed. B and H found 31 and 27 strong trains.

On check B and H raised 131 and 102 alarms among 32,000 backgrounds.
Among 16,000 weak views, B found 84 and H found 64, leaving 15,916
and 15,936 misses. H gained zero and lost 20. The relative reduction
in misses is −0.126% (95% paired percentile interval −0.290% to
−0.006%, conditional on the fitted cutoff). The lower endpoint misses
the positive-limit requirement and the point estimate misses 30%.
For strong targets B and H found 62 and 52. Silent produced no alarms
for either rule on either split at any offset.

With zero H-only weak hits on check, no target removal could qualify.
Of 20 lost weak hits, 12 had unchanged backgrounds across two groups.
All 12 still triggered B when the train was removed. The other eight
involved replacements. Consequently these losses cannot establish
that B detected more actual trains. The smaller alarm count also
precludes an equal-cost interpretation. A future detector should
demonstrate incremental votes beyond E and require those votes to
disappear under isolated target removal on new groups.

## Reproduction and limits

Use [S4992M](../../SOURCES.md#s4992m), project MIT. The original Windows thresholds
are applied to the Linux replay of the same synthetic scenes.
No animal detections, identities or field measurements. The paired
bootstrap resamples whole weak groups within panel, keeping all eight
views together. It omits threshold fitting uncertainty.

In this directory under Bash with CPython 3.12.16 and NumPy 2.3.5,
run the first comparison directly from the published score tails.
For the second use `$work` from the [full replay](held-result.md)
containing both regenerated evaluation arrays. Expect empty diffs.

```sh
set -eo pipefail
python -IB held_transfer.py | diff -u held-transfer.txt -
python -IB check_transfer.py "$work" | diff -u check-transfer.txt -
```

Codex implemented [the threshold search](held_transfer.py) and
[paired counts](held-transfer.txt). The [array check](check_transfer.py)
verifies the six stored array hashes, including Silent and replacement
flags, and checks native versus archived component decisions throughout.
It sorts background K scores **outside** E alarms and obtains the same
cutoff directly by rank. It checks ties, an infeasible budget, the
archived floor and every primary decision and paired removal set,
including below-tail views. The original bootstrap routine agrees
within 10⁻¹² percentage points. See [the full-array audit](check-transfer.txt).
