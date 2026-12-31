# Does the extra match require assigned labels?

T-1443 · @Grigory1606 · 2026-12-29 · retrospective audit

Closest result [#4340](../foreign-history/README.md) on the same S19A
recordings as [#3481](../../theories/failed/foreign-type.md). The exploratory
replay already showed 4/162 becoming 5/163 under [#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592).
If the fifth hit needs assigned labels, withholding the two first-part
labels at original lines 175 and 176 (sw061b, 2 March 2015) should remove
it even with the repaired times and every row still present.
S01 is another view of the same events. No held-out dates or new forecast.

Independently implement the [parent rule](../foreign-history/score.py).
Within recording, order by start, end and source line. For each labelled
focal B take its immediately preceding labelled nonfocal neighbour A
(no skipping intervening rows), gap from end 0 to 10 seconds inclusive.
Require at least two earlier labelled B rows and A's form absent from
the last five available. Count equal labels and compare identities
(recording and both start times). For the rival comparison, include
distinct other nonfocal forms starting in the 60 seconds before B,
strictly before A and absent from the same history. Require at least
two options including A. Sum reciprocal option counts as the uniform
reference. For hits count any earlier labelled same-tag focal occurrence
of that form ending strictly before A starts.

Use original, duplicate-only, full and S01-timed repairs. Also remove
sw061b alone from each, since #4340 already excludes it in its broader
screen. Compare with all 77 changed source rows removed. Do not equate
deletion with masking. Check the two assigned labels against the five
closest unchanged four-gap patterns by squared distance. Report disagreement
or lost original hits. No inference about individual identity or copying.
