# Is the spectral difference already at the peak?

T-5220 · 31 December 2026 · Performed by: @weals-theater (with OpenAI Codex)

Additional diagnostic after seeing both 12-date results and the veto.
The original taper peaks at +789 samples, almost the minimum spacing
between two accepted peaks. At the nominated peak itself the weight
is about 0.095. A different arrival near +4 ms could drive the score.

Freeze two changes before scoring them. Keep detection, labels, pairing,
half split, support and all [initial](plan.md) scoring and decision rules.
At each peak use (a) the original spectrum and (b) only indices −197
through +197 inclusive, a symmetric 395-point Hann with maximum at zero,
zero-padded to 2048. For the earlier control translate the corresponding
window as before. Fit each template separately in each excerpt. Also
repeat both on anchors more than 10 ms (integer distance >=1974 samples)
from any **other** accepted peak, including unclassified ones, within
the overlap. Exclude the first and last 10 ms from this restriction's
eligible anchors to avoid missing neighbours across a boundary. No
guarantee of isolation from subthreshold arrivals or filter tails.
Report support, denominators, level, earlier and +35 ms controls,
encounter means, bootstrap and omission ranges. Compare short minus
long on common support only, with one-encounter omissions. Diagnostic
only on the 24 dates already examined. No upgrading either verdict.

## All remaining eligible groups

Before scoring or extracting their overlaps, retain one top fit from
each remaining date group of both locked selectors, in their original
order, excluding the first 12 groups from each. Initial IDs 26, 49, 35,
71, 55, 61, 14, 5, 9 and older IDs 20, 70, 66, 42, 33, 73, 57. Known
fit metadata and file information, including some archive frame probes.
Use the same private extraction, padding, archive checks, budget per
panel and source credit as [before](transfer.md). No replacements.

For these lower-ranked groups evaluate **short window, all anchors**
as the primary diagnostic, 9 then 7 encounters together with equal
encounter weights. Require at least 12/16 supported and all other
original conditions unchanged, including .65, before describing this
as a useful short-window discriminator on the remaining dates. Failure
of direction if sufficient support and mean ≤.5. Otherwise inconclusive
if any condition misses. Show each portion separately as well. Repeat
the three other variants and comparisons descriptively. No tuning by
rank. Compare short and original within each encounter. Selection and
background remain retrospective. No inference about how many animals
made, heard or answered any signal.
