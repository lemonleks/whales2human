# T03 · Head or tail: is a non-wearer's short call a longer call that lost its last click?

Plan written 2026-12-26, before any 4-click shape was computed.
Owner @aklto. Agent: Claude Code (Claude Opus 5.5). Exploratory
with respect to the data, which earlier studies have reused heavily.
No parameter is fitted to the outcome.

## Question and the rival

Stage 1 **Hear**, check **settled** (now 3 of 4). The README calls
[where a call ends](../../theories/current/endings.md) disputed. One
rival to "the last marked click is where the caller stopped" is the
**faint tail**: on a recorder far from the caller, the weaker last
click of a call is missed, so the annotation ends one click early.
Earlier tests of this rival looked at click levels near the end on
S62R remote audio (#3258, open) and at one call logged on two tags
(#3275, open, no verdict: too few paired calls on the dates). This
test uses the **shape** of the short calls themselves, on every call
of the tag tables.

On the S19A tag tables, before writing this plan, we counted click
numbers by role (only this was seen, no shapes): 4-click rows are 271
non-wearer (`Focal` = 0) against 1,690 5-click rows, and 41 wearer
(`Focal` = 1) against 1,152. Non-wearer calls are heard from farther
away and so are fainter on the tag. So non-wearers have about four
times as many 4-click rows per 5-click row. Two explanations:

* **Faint tail (rival).** Many of the extra non-wearer 4-click rows
  are 1+1+3 calls whose **last** click was missed. They should have
  the shape of the first four clicks of the same day's 1+1+3:
  long, long, short (a *head* match).
* **Real endings (rule).** The extra 4-click rows are calls that
  really have four clicks, or else the losses are not specific to the
  end. A missed **first** click gives long, short, short (a *tail*
  match, which is also the shape of the real `1+3` type). A missed
  interior click merges two gaps.

The two explanations predict different outcomes for one number:
the excess of head matches among non-wearer calls over wearer calls,
beyond the same excess for tail matches.

## Data

* [S19A](../../SOURCES.md#s19a-retagged-deployment) retagged table,
  SHA-256 `17b37605…9856` (as in `experiments/inputs.sha256`).
  Rows with `Focal` 0 or 1; the 157 sw133b rows with empty `Focal`
  are left out. Dates from `Date` (Hebrew month names מרץ = 03,
  מאי = 05). ICIs from `ICI1`–`ICI4` in seconds; types from
  `guy_coda_type` (authors' labels, used only to build templates).
* Split by date. **Development** (used to choose W01 and most
  Dominica rules, and here to set the tolerance): 2014-04-16,
  2014-04-24, 2014-04-29, 2015-03-02, 2015-03-19, 2015-03-26,
  2015-03-31. **Later**: all other S19A dates (2015-04-01 onward).
  The later dates have been used by other studies
  ([which recordings count](../README.md#which-recordings-count)),
  not by this question.
* **Secondary, independent encounter and annotation team:**
  [S04](../../SOURCES.md#s04-may-recordings) May 2018 worksheets,
  the 27 launch files with hashes in `experiments/inputs.sha256`,
  first sheet. Columns `Coda size`, `Focal`, `Intensity [V]`,
  `ToA [sec]`. Rows with `Focal` blank are left out (this removes the
  eight blank-role sheets). Date from the tag name: sw140 = 20 May,
  sw143 = 23 May. Worksheets have no type labels (see below).

No clock join between tables is made; S19A and S04 are analysed
separately.

## Method (every rule)

1. **Template.** For each date, T = per-position median of
   (ICI1, ICI2, ICI3, ICI4) over all 5-click rows labelled `1+1+3`
   on that date, both roles together. A date needs at least 5 such
   rows, otherwise its rows are not classified (reported).
   May has no labels: a 5-click row counts as 1+1+3 when
   min(ICI1, ICI2) > 1.5 × max(ICI3, ICI4). The agreement of this
   definition with `guy_coda_type` on S19A is reported.
2. **Tolerance τ.** On development dates only, for each 5-click
   `1+1+3` row, m = max over i = 1..4 of |ln(ICI_i / T_i)| against
   its own date's template. τ = the 95th percentile of m. The same τ
   is used everywhere, May included.
3. **Classify each 4-click row** with gaps x = (x1, x2, x3) against
   its date's template by five candidates:
   H (last click missing) = (T1, T2, T3);
   L (first click missing) = (T2, T3, T4);
   I2 = (T1+T2, T3, T4); I3 = (T1, T2+T3, T4); I4 = (T1, T2, T3+T4).
   Distance d = max over i of |ln(x_i / c_i)|. A row is assigned to a
   candidate when its distance is ≤ τ and every other candidate's
   distance is > τ. Interior candidates are pooled as I. Rows within τ
   of two or more candidates are *ambiguous*; rows within τ of none are
   *unmatched*. Both are reported, neither is scored.
4. **Opportunities.** N5(role) = number of 5-click 1+1+3 rows of that
   role. Rates r_H = H / N5, r_L = L / N5, r_I = I / N5, and
   r_4 = all 4-click rows / N5, pooled over the dates of a split.
5. **Statistic.** Δ = (r_H,nonwearer − r_H,wearer) −
   (r_L,nonwearer − r_L,wearer). Scale: E = r_4,nonwearer −
   r_4,wearer, the overall non-wearer excess of 4-click rows.
   The faint-tail rival predicts Δ > 0.
6. **Uncertainty.** Resample dates with replacement, 2,000 draws,
   seed 20261226, recompute pooled Δ and E; 95% percentile interval.
   Codas of one date share whales, bouts and duplicate views, so the
   date is the unit. Also report each date's counts and the range of
   Δ leaving out one date.
7. **Planted check (power).** 200 plants, seed 20261227. In each,
   choose at random K = round(E/3 × N5,nonwearer) non-wearer 5-click
   1+1+3 rows (all dates), delete their last click (they become
   4-click rows with ICI1–ICI3 and leave N5) and rerun steps 3–6 with
   200 bootstrap draws. Report the share of planted rows assigned to H
   and the share of plants in which the *ruled out* criterion below
   would still be met. Repeat with the first click deleted and report
   the share assigned to L.

## Verdict (primary: S19A, all dates pooled)

* **Rival supported:** the lower 95% bound of Δ > 0. Then the end of
  non-wearer calls is not reliable on these tags, and we report the
  share of non-wearer 4-click rows that are excess head matches.
* **Rival ruled out here:** the upper 95% bound of Δ < E/3 (a missed
  last click explains less than a third of the non-wearer excess),
  **and** the point Δ on the later dates alone < E_later/3, **and**
  the planted check meets the criterion in at most 20% of plants
  (otherwise the test could not have seen the rival, and the verdict
  is inconclusive).
* Otherwise **inconclusive**.

May 2018 is reported with the same numbers. With fewer than 10
non-wearer 4-click rows assigned to H or L it gives no information.
If it has 10 or more and its Δ ≥ E_May/3, it contradicts a
*ruled out* verdict, and we say so.

**What passes the check.** Stage 1, *settled*, would need the
strongest rival ruled out. This study can at most rule out the faint
tail as an explanation of short non-wearer calls on these tags:
*ruled out here* on S19A, May not contradicting, and the sensitivity
with size-matched non-wearers (below) also below E/3. Even then the
annotation-convention and caller-identity rivals remain, so we do not
expect to move the bar, and will not edit `assets/progress.json`
unless all of that holds and the convention rival has a separate test.

## Sensitivities (reported, not verdict)

1. Templates per tag instead of per date.
2. Size-matched non-wearers: keep a non-wearer row only if its mean
   IPI (mean of its finite positive `IPI` columns) lies within the
   range of the wearer rows' mean IPIs on the same tag. This addresses
   a calf or juvenile repertoire as the reason for the shapes.
3. One tag per date (first tag in sorted order).
4. Rows that two tags of one date both list: count 4-click rows whose
   three gaps all agree within 2 ms with a 4-click row on another tag
   of the same date (rule from [closing.md](../../discoveries/closing.md#could-a-listener-just-count-clicks)).
5. May only: median `Intensity [V]` of H-assigned 4-click rows
   against 5-click 1+1+3 rows of the same role (descriptive).

## Strongest competing explanation

**Caller identity.** Non-wearer rows are made by other whales, which
may use a different repertoire (e.g. more real `1+3` or a real
long-long-short call). The difference-in-differences removes a role
difference that is common to H and L, but not a repertoire that
favours one shape. Sensitivity 2 narrows this; it cannot remove it.
Also **annotation convention**: the same annotators mark both roles,
so a convention common to both roles cancels, but one that applies
only to faint calls does not.

## Closest work

Merged: [seven-ceiling](../../theories/current/seven-ceiling.md)
(S62R audio, same-IPI click after sevens; inconclusive);
[W01 missed click](../w01-missed-click-results.md) (gaps of marked
calls on S02; a missed interior click, not the tail);
[W01 tail omission](../../theories/current/w01-tail-omission.md)
(#1700, sensitivity bound on S02); [closing voice](../../theories/current/closing-voice.md).
Open: #3275 (same owner; one call on two S19A tags, faint-tail rival,
no verdict: here every call is used, by shape, without pairing);
#3258 (same owner; S62R levels at the end); #1944 (rare Dominica
labels as truncations of common forms, older 2005–2012 table, no
role contrast); #1960 (S01 vs S19A segmentation); #1592 (S62R seven
ceiling); #3250 (W01 on Gulf of Mexico raw sound). None compares
head and tail truncation shapes between wearer and non-wearer calls.

## Coding notes (dated, before any result was printed)

* 2026-12-26: the first run stopped on a 5-click row with a missing or
  non-positive gap. A 4- or 5-click row with any gap missing or ≤ 0
  is left out everywhere (S19A and May) and counted in the output.

## Files

`experiments/head_tail.py --s19a PATH --may-dir DIR --out FILE`
writes all numbers to its own output file.

## Notes after the result (2026-12-26, the plan above is unchanged)

* **Step 7 cannot pass at this K.** It adds K = 61 short rows to the 239
  that are there, so E/3 rises from 0.049 to 0.070, while the K rows can
  add at most 0.051 to Δ. A rule that recognises every one of them still
  meets "ruled out" in 181 of 200 plants ([post hoc](second.txt)). A new
  plan should replace short rows by cut calls, which leaves E unchanged.
* The program made 50 plants with the first click deleted, not 200.
* Step 1 asks to report rows of dates without a template. The output names
  the dates and prints zeros. They hold 37 four-click rows (32 of other
  whales, 5 of wearers).
* Sensitivity 4 looks for a four-click row on the other tag. A call that
  lost a click has a five-click row there. The
  [result page](../../theories/current/head-tail.md#what-the-second-tag-shows)
  counts those.
