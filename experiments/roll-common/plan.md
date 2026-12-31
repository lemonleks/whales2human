# T-2251 · Can a generic movement look rhythm-specific?

31 December 2026 · @ivan-magda with OpenAI Codex

Closest is [#3973](../../theories/current/roll-separation.md) on all six Dominica encounters below, where arbitrary signed movements can cancel, whereas a positive gap between the worst target-only score and best generic score would separate two **repeatable**, one-direction responses even with these neighbours.

Exploratory audit following the [movement guide](../../theories/current/listener-summary.md). I read the +.024 lead, [failed transfer](../../theories/failed/same-call.md), #2997's similar pre/post contrasts, #3625's 115 neighbours in 118 spans, #3721, #3767 and #4592's annotation sensitivity. Only verified the CSV hash so far. Test the original schedule to diagnose the original statistic. No angle replay, biological absence inference, held-out sample or progress check. Issue #1062 already seeks synchronized encounters.

## Schedule

Use Assayag, Gero, Paradise and Diamant's [S19A](../../SOURCES.md#s19a-retagged-deployment) aab40e2 (DSWP, link only), SHA-256 from [#1079](../same-call/inputs.sha256), and reported [S06](../../SOURCES.md#s06-depth-and-posture) Jacobs et al. v2 tag bounds. Assume #2997's coverage. Rules copied from [#3973](../roll-separation/plan.md) and [#2997](../recheck-belly-projection/plan.md).


| Date | S19A | S06 prh10 | On inclusive to off exclusive |
| --- | --- | --- | --- |
| 2014-04-16 | sw106a | sw14_106a | 9925–30598 |
| 2015-03-02 | sw061b | sw15_061b | 0–26738 |
| 2015-03-19 | sw078a | sw15_078a | 0–35538 |
| 2015-03-26 | sw085a | sw15_085a | 0–34153 |
| 2015-03-31 | sw090b | sw15_090b | 0–32423 |
| 2015-04-10 | sw100b | sw15_100b | 0–33917 |

All six dates spent, one tag per date. Keep simultaneous views,
overlapping S01 annotations and other reuses with each date. No training
or reserved data. [FORK](../../theories/current/lead-placebo.md) accounts
for 078a, 085a and 090b. Group those in one deletion as well.

Read every finite nonnegative TsTo as start s. For integer nClicks from
2 to 41 with all first nClicks−1 intervals positive finite, end e is
s plus their sum in seconds. Otherwise use positive finite Duration or
zero length, only as a neighbour. Trim guy_coda_type. Anchors need valid
five clicks, type neither empty nor unknown, na, nan or unclassified
(case insensitive), Focal 0, integer Whale ≥2, integer Bout ≥0. Exclude
any other span touching [s−.01,e+.01] on the same tag by dropping the
anchor. At 10 Hz from zero let q=ceil(10(s−.2)), r=ceil(10(e+.2)),
b=q−50, a=2b−r. Require samples a to r+49 inside attachment. Compare
1+1+3 with every other remaining type within Tag, Bout, Whale only.
Keep cells with both arms. Stop if not 2,452 timed rows, 84 targets
and 34 controls in 20 cells over six dates. Within a date weight cells
by the smaller arm count normalized to sum to one, within each arm divide
equally and give controls negative sign. Denote these signed weights c.
Other rows have c=0 but can contribute movement. Average dates equally.

## Two synthetic forecasts

Freeze the annotated type at the final marked click e on the tag clock. No online classifier assumed. Earlier activity and shared conditions constant, fixed horizontal pitch, simulate changes in the wearer's cosine of roll around zero. Each triggering mark adds the same vector h to samples r through r+49, zero elsewhere. Generic triggers are **all** valid named nonfocal five-click rows passing the role and bout rules above with r/10 in attachment, even overlapping or unsupported. Specific triggers are just the 1+1+3 subset. Thus other calls can affect earlier and later windows. No other movement. Later marks affect the synthetic outcome only. Check the maximum simultaneous contributions times .024 stays ≤1.

Primary score is the date-balanced signed contrast of mean C minus twice mean B plus mean A, windows of 50 samples starting at r,b,a respectively. This subtracts an equally spaced prior change. Also show C minus B alone. Allow any common shape across triggers and dates with samples in [0,.024] of gravity (#3973 cap), mean .012 (#2997 resolution). For each scenario score each unit lag to obtain 50 coefficients. Sharp extremes use .024 at the 25 smallest or largest coefficients and zero elsewhere. Report both ranges and flat .012. Compare entire ranges, allowing different shapes between scenarios.

Predict strictly positive separation (specific minimum minus generic maximum) pooled and after each date and FORK deletion. Any overlap defeats that guarantee, a reversed ordering also fails. Show dates separately. Uncertainty is deterministic over shapes and sensitivity to dates, no sampling inference. Stress by letting each date choose its own shape (average date extrema). Break the neighbour link by retaining only each anchor's own contribution to its windows, expecting 0 generic and .012 specific. Verify extrema with direct synthetic traces. Stop on panel mismatch or disagreement >1e-10. Run python3 -I experiments/roll-common/score.py PATH_TO_CSV.

Role labels alone cannot establish separate animals, direct paths, audibility or response latency. Overlapping marks can include shared clicks and echoes. No silence inferred in gaps. Next test requires independent arrivals, calibrated tags and isolated movements to constrain shapes.

Synthetic checks before reading the table: put an isolated target and control far apart. A shape confined to the first 25 samples should distinguish the models. Add an unsupported other-type call ending two seconds after the target. Its entire pulse now fits inside target C, making the models tie. Test through grouping and scoring.

## Exploratory follow-up, 31 December, after the first score

The adjusted ranges overlapped by .0021213, with no overlap after dropping sw090b or FORK. Can both explanations give **the same score with the same shape**? Keep everything fixed, subtract generic coefficients from specific before optimizing. Report the paired min, flat and max. Zero in the closed interval means a tie is possible by linear interpolation. Positive minimum means an independently known common shape would order the models in every case on that panel. Check the extrema with direct traces. This cannot rescue the original unknown-shape test.

## Source check after scoring, 31 December

The fork's audit instructions predated the [known faults list](../../tools/known-faults.md). Checked that list against upstream 83ce3566 after scoring. No change to the frozen schedule. Use one tag per deployment, the listed dates and relative TsTo, never wall clocks, row order or extra views. Enforce attachment including sw106a. The affected skipped-time and 12.5 Hz tags are outside this panel. No depth, phase, angles, IPI, notebook or angle-derived scores enter. Focal may reflect loudness, multiple tags can claim the same caller and roles restart, so treat labels only as within-bout groupings. Preserve even lost, repeated, shared or joined clicks in the original export subject to the frozen screens, including possible defects in sw061b. Missing surface calls, split or corrected rows and other allocations could change the tie. It applies only to these listed schedules.
