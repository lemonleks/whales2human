# T01 · Does the example rely on the two disputed calls?

28 December 2026 · @Billibonk with OpenAI Codex. Exploratory extension
planned after the [4, 4 and 6 timing maxima](links.md) were known.
One [witness](witnesses.txt) uses line 2100. A specific witness can
break even if a different set of comparisons reaches the same maximum.

## Question and data

[The voice audit](../../theories/current/voice-marker.md) by @siriusfreak
([#71](https://github.com/DenisSergeevitch/whales2human/pull/71))
flagged S01 lines 2100 and 2152 as possible wearer mismatches.
Its pulse evidence derives from [S19A](../../SOURCES.md#s19a-retagged-deployment)
by Assayag et al. (2026), reusing the same recordings. Use only the two
published S01 locators, not the underlying pulse measurements. The
[annotation crosswalk](../../theories/current/paired-descent-sources.md)
found matching labels on six forecasts. That cannot verify a voice.
The [original contrast](../../theories/current/paired-descent.md)
has zero pairs after movement selection. Check whether the prior timing
ceiling survives *without* relying on the two disputed assignments.

Use the [original inputs, digests, clocks, directions and split](link-plan.md)
unchanged. All seven development dates overlap earlier work (16, 24 and
29 April 2014, 2, 19, 26 and 31 March 2015). No new sample or split.
Only 119a/b, 078a/c and 090a/b contributed links. Freeze the accepted
lists at 97, 122 and 147 before deletion. Retain the six published
forecast indicators only as a cross-check. Do not recover rejected
links, refit clocks, change roles or use movements, audio or later dates.
The competing explanation is that other nearby calls substitute for
both suspect calls. No test of a listener or translation check is made.

## Rules fixed before this calculation

1. Count the header as row one. For each of 2100 and 2152 take that row
   plus every directly paired S01 view in the original directed list
   or merged S3092L dialogues table, in either column. Remove every
   accepted link touching either set, first separately, then jointly.
   Keep the same timing edges, intervals and spacing as in the
   [joint check](link-plan.md#28-december--tight-bound-and-second-solver).
   Recompute the maximum from scratch within each direction, then sum by
   date. Stop if a row occurs in opposite directions of a panel, the
   unmodified result differs or either solver disagrees. A drop in the
   original 4 on 31 March falsifies robustness to this exclusion. Compare
   also to 4 with the extended list and 6 in the permissive union.
2. On each jointly reduced list check whether any *single further link*
   is necessary to reach the new maximum. Remove each link in one
   maximum in turn and recompute. An unselected link already has a
   witness without it. Report every necessary link by both S01 lines.
   This diagnoses dependence on individual labels. It does not declare
   any additional label wrong. Do not infer joint robustness from it.
3. For each list compute the minimum exact time remaining at either
   boundary. Use first marks minus 15.4 s at the left, and the published
   end minus caller first mark or recipient fifth mark plus 35 s of
   follow-up at the right. Use 16346 s for 078c if earlier than its end.
   A fixed per-tag translation cancels within-tag gaps. Stress the
   boundaries with both signs of a 5 s shift, independently per tag,
   holding links fixed. Report losses if any, including the 078c margin
   separately. Five seconds comes from the alternatives discussed in
   [open #4327](https://github.com/DenisSergeevitch/whales2human/pull/4327),
   not a confidence bound. This tests neither drift nor relinking.
4. Use exact decimal times and a combinatorial search. Independently
   check all queried maxima by the existing binary optimization on the
   same accepted links. Report a replacement example or the smaller
   maximum. Keep the 10-pair, three-date and three-start rule and the
   30 s outcome horizon of #14 unchanged. A match here is timing only.

[Known faults](../../tools/known-faults.md) at
[9248f39](https://github.com/DenisSergeevitch/whales2human/tree/9248f3912f0519ace2515fc6117eed7472ad3fcc)
include the [078c skip](../../theories/failed/next-click.md#078c-skips-too-and-that-touched-this-test),
[ends](../tag-off/README.md), pressure artefacts, the 119b axis and
090a/b [posture drift](../../tools/s06.md). The last three cannot enter
a calculation using no depth or angles. No S06 reader is run. The
[106a concern](https://github.com/DenisSergeevitch/whales2human/pull/4389)
cannot supply a link to these panels. REC fixes date aliases. Role
numbers other than wearer do not establish who called. A missing mark
does not establish silence. The one-hour metadata discrepancy in #71
is not an offset applied to the within-tag timestamps.
