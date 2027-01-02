# How much travel does a sign reversal require?

1 January 2027 · T-1774 · @ignatnikitenko with OpenAI Codex.
Exploratory measurement audit. I know [#5443's scores](extrema.md)
and [@abarsegov's depth check](https://github.com/DenisSergeevitch/whales2human/pull/5443#issuecomment-8267220899).
On those same Norwegian deployments, unrestricted orders can reverse
both signs. That could require implausibly long routes. Can either sign
still reverse under the tightest common minute travel cap consistent
with the corresponding panel? No new grades seen.

Incorporate the [matching plan](plan.md), [order rules](extrema-plan.md)
and [verified inputs](README.md#inputs-and-replay) unchanged. Rebuild
all 30 fixed matches and the 27 before the first group flag. Stop on
any input, endpoint or count failure. Same six candidate groups across
S429C and S2648R, all reused together, no fit or test split. Keep short
lists and sonar tags to reproduce the comparison. Uneven rapid marks,
retrospective flags and shared dive phase still preclude attribution.
No heading, buzz labels, click depths for grading or new caller claims.

Use only B minutes in current and next periods, indices j-3 through j+2
at both issues j. Keep even zero-weight minutes in the cap. Per tag-row
let S = twice depth range minus absolute first-last difference plus
absolute last-to-next-first bridge. L = S plus twice that first-last
difference in magnitude. No additional excursions. Allow revisits as
in the unrestricted parent. A cap limits total metres including the
bridge per 60 s interval, with no constraint on instantaneous speed.
The smallest feasible common cap C is max S in that panel.

Score half of travel less absolute net change per three minutes,
next minus current, high minus low A count, mean within group then
mean over groups. Combine signed weights per physical minute before
choosing a route. At C and successive distinct L above C, use L where
allowed and weight negative for the minimum, positive for the maximum,
S elsewhere. Expect the all-positive and pre-flag-negative short-route
scores to retain their respective signs at C. Fail each separately if
zero is reached or crossed (1e-9 m numerical tolerance). Report first
adverse cap or none, a witness and direct period recount. Repeat for
199c alone, without it and omitting each group in turn, recomputing C.
Also restrict switches to both endpoints strictly inside the extrema
as in the parent sensitivity. No population interval or progress check.
