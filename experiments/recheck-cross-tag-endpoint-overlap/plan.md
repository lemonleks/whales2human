# Does a shared boundary mark change whether two codas overlap?

2026-12-30 · T-5019 · @SeiOkami with Codex · exploratory

Two local coda rows can list the same impulse. If the uncertain mark is
near the only boundary where their clocks can cross, can a resolved
second tag establish what the published overlap decision would have
been on the first tag? Compare the other tag's printed times with its
times projected back using separate shifts for the two codas. A common
shift preserves the second tag's overlap decision. Separate shifts
allow the same acoustic paths to change relative timing between tags,
even when the annotations agree about the underlying clicks.

[T-5019](../shared-click/README.md) reports examples with both clicks on
the other tag and tests alternate credits across many programs. It
does not check the interval overlap decision under independent
per-coda shifts estimated without endpoints. [#3044](../recheck-exclusive-double-mark-order/README.md)
bounds which coda starts first under exclusive credit on one tag.
[#3479](../../theories/current/overlap-two-tags.md) measures segmentation
agreements on these same tag pairs. [#5068](https://github.com/DenisSergeevitch/whales2human/pull/5068)
discusses overlap excess in the earlier 2008 study. The present test
concerns a pair's interval classification, not the abundance of
overlaps or a behavioral response.

## Inputs and scope

- [S19A](../../SOURCES.md#s19a-retagged-deployment) is the retagged table by
  Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant, from Dominica
  Sperm Whale Project recordings, aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93,
  SHA-256 17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856.
  Separate table terms are unclear. Link only.
- Use [shared marks](../../tools/shared-clicks.csv) by @egbred
  ([#5019](../shared-click/README.md)) and [cross-tag pairs](../../tools/coda-pairs.csv)
  by @lemonleks ([#3074](../../tools/coda-pairs.md)) from
  39df4cc25ff3271bc66df2bb73a8aa34e459c36d. Their LF SHA-256 values are
  6a8acf9fd0b114f3bc40c42ffb71ed519d95942727c7453dd05b74b033cffcc2 and
  61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b.
- Exclude any case with any of its four source lines among @sergey-nechaev's
  76 [#4592 flags](https://github.com/sergey-nechaev/whales2human/blob/63d1ada93015fb58ac7662abbdc28ba1c56016ff/experiments/s19a-rows/rows.csv).
  The inventory SHA-256 is cc8a588baa38900467b28ee3a0ca0a633abcd31f4bc0b908f520e7aeaf8e0494.
  Leave source rows in place and report flags hit by the unmasked replay.
- [Encounter register](../../tools/encounters.csv) at the same base, LF
  SHA-256 16a38e8f5d8e0ef949f0e34f414115845ad055e6be3b91fde8ac12c2fe9fea21.
  Use pairs within 119a/b (2014-04-29), 078a/b/c (2015-03-19),
  090a/b (2015-03-31), 091a/b (2015-04-01) and 133a/b (2016-05-12).
  All are already spent for this question. Keep each date together
  and also report 090/091 jointly omitted. No reservations.
- Use only local TsTo and the stated ICIs. The one-hour absolute clock
  faults for some tags do not change these fields. We do not use Focal
  (missing on 133b), compare local role labels through time, infer wear
  or silence from gaps, or assume the second view has a direct arrival.
  Known aggregate results in #5019, #3044 and #3479 are exploratory
  background. No new overlap outcomes were inspected for this plan.

## Opportunity and scores

1. Number source lines from header 1. Reconstruct Decimal click times
   by cumulative addition of the declared ICIs from TsTo. Require 4–41
   clicks and every declared interval at least 15 ms, with finite
   inputs. On each tag both rows must have the same nonblank REC and
   the same nonblank Bout, with distinct positive integral Whale
   labels. The labels index rows on each tag.
2. Use S19A public links only. A route between two tags must map each
   row to exactly one row on the other tag, in both directions.
   Count partial and double-click links when checking uniqueness but
   reject them as routes. Require the two links to lead to distinct
   rows and preserve each row's click count. Keep the connected
   components of all unique, nonpartial links without a double-click
   flag as coda IDs. Reject pairs with the same component twice or a
   component containing more than one line on a tag. For a pair with
   multiple available routes, select the first by source tag, witness
   tag, then sorted source line pair before anchor or witness outcome
   checks. Use only one route per unordered pair of coda IDs.
3. The source pair must share a mark according to the pinned list. At
   least one of the two listed indices in a shared mark must be a
   first or last click, and the magnitude of the source signed overlap
   margin must be at most 25 ms. The margin of two intervals is the
   earlier last time minus the later first time. It is positive for
   overlap, zero for touch, negative for gap. The 25 ms window covers
   the separation scale already reported by #5019. The primary
   three-way decision calls greater than +1 ms overlap, less than
   -1 ms gap, and the inclusive interval between them unresolved
   contact. Also report exact strict overlap counts (margin > 0).
4. At the same ordinal positions, require every implicated shared
   boundary pair to be more than 1 ms apart on the witness tag.
   Require all witness endpoints to be absent from the shared-mark
   list, including sharing with third rows. If the witness fails,
   retain the case as unresolved. This means the tested witness has
   two distinct listed marks, without verifying two physical emitters.
5. Align each row by ordinal index. Use only interior click indices that
   are absent from the shared-mark list on both tags, with at least
   two anchors per row. For each row compute source-minus-witness
   shifts. Take their median and require every anchor to be within
   1.5 ms of it, the local alignment scale from #5019. Give each row
   an offset interval from the minimum shift minus 1.5 ms to the
   maximum plus 1.5 ms. These are sensitivity limits, not confidence
   intervals. Endpoints are never used to estimate offsets. A
   one-clock baseline leaves relative witness times as listed.
   The point projection to the source tag uses the two median
   shifts. For the envelope, fix the first row's witness interval
   and translate the second by the difference of the two shifts.
   The minimum margin is the smaller margin at the two extremes of
   this difference. The maximum occurs at center alignment clipped
   to those extremes. Compare the resulting envelope with the same
   three categories. A projection spanning multiple categories
   remains unresolved.
6. For each eligible source route before witness checks, try a
   matched control from the same ordered tag pair and source REC and
   Bout. Neither control row may share a mark with any row on either
   tag. Apply the same row, link, anchor and source-margin bounds.
   Pick without replacement in order of source date, tags and lines,
   minimizing absolute difference in signed source margin (then
   sorted source lines), with maximum difference 5 ms. Print coverage
   and all outcomes for controls. This is a calibration against
   ordinary endpoint transfer and is not used to tune the envelope.

Report counts at the roster, unique-route, fault, anchor, and witness
gates. Give the same-case cross-tab from source to witness and
source to projected point and envelope. The main comparison counts
witness overlaps/gaps among near-contact source cases and counts
which retain a definite overlap/gap after projection. Specifically,
if the witness is definite and the source category is different,
count a geometry-compatible disagreement when the source category
is admitted by the projected envelope. Count a discrepancy robust
to the modeled relative shifts when the envelope is entirely in a
different category from the source. Mixed envelopes that exclude the
source remain unclassified. A single robust discrepancy is a
counterexample to transporting endpoint classifications under this
model, and source compatibility leaves that case unresolved. No
robust discrepancy with adequate support would leave the projection
consistent with the source categories in the tested cases. Fewer
than five witness-resolved cases on two dates cannot establish such
stability. Show date counts, omit the largest date by scored cases,
and omit 090/091 together. This is an audit of selected linked
annotations and does not change the progress bar. Independently
recount input gates and direct margins from source locators and
verify the envelope with the crossing points of the interval edges.

There is no forecast or living recipient in this audit. The
candidate emitters are the local role labels and the receivers are
recorders. Relative propagation, echo, label contamination,
annotator choice and timing quantization can still affect all
cases. A next biological test requires independently localized
arrivals on synchronized tags, with both boundaries and coverage
checked from audio.

Run from the repository root with privately obtained pinned files.

```sh
python3 -I experiments/recheck-cross-tag-endpoint-overlap/check.py --retag RETAG.csv --flags ROWS.csv
```
