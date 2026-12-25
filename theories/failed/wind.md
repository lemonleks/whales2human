# T-1609 · Do whales call differently when the sea is loud?

**Not shown.** Wind makes most of the noise in the open sea. If a call is a message, a loud sea should make it longer, slower or more often repeated. On 206 Pacific dates none of the three changed with wind: +2% clicks, +3% length and −2 points of repeats from a light breeze to a fresh one. The Mediterranean and Dominica show no common change either. The wind used in the plan was often from the wrong place, and the crews worked mostly in calm weather. So a change of a tenth or more in the number of clicks stays possible.

2026-12-22 · exploratory · @boris-timofeenko · [#1609](https://github.com/DenisSergeevitch/whales2human/pull/1609) · [Plan](../../experiments/wind/plan.md) frozen in [9842584](https://github.com/boris-timofeenko/whales2human/commit/98425840427cfa858dd034f253890807d22c3611), amended before scoring in [f8f47b0](https://github.com/boris-timofeenko/whales2human/commit/f8f47b04f6db1049f0c94e0b20a7e7bf5d55d082) · [Output](../../experiments/wind/results/)

## Why the weather

People speak up and repeat themselves in noise, and so do many animals. The weather also makes a clean experiment: whales cannot change the wind, so a link could run only one way. And it closes a gap in our other tests. Two whales of one group share the same weather. If calls followed it, they would sound alike without listening to each other.

## Result

Daily wind from the ERA5 reanalysis at the place of each expedition, centered inside the expedition. The change is given from 3 to 10 m/s, which is about 10 decibels more noise. The comparison gives every expedition the wind of the same calendar days in another year.

| | Pacific, planned test, 206 dates | Mediterranean, 83 dates | Dominica, 90 dates |
| --- | --- | --- | --- |
| Clicks in a call | +2.2% (−6.3 to +11.5), p = .67 | −7.1% (−13.0 to −0.9), p = .063 | +3.8% (−5.1 to +13.4), p = .22 |
| Length, same clan and number of clicks | +3.1% (−4.1 to +10.9), p = .49 | −2.2% (−16.3 to +14.2), p = .82 | −17.1% (−46.7 to +29.0), p = .20 |
| Repeats of a type beyond chance | −2.1 points (−6.0 to +1.8), p = .41, 178 dates | −2.5 points (−10.0 to +5.0), p = .59, 56 dates | order of calls unknown |

The limit was p < .0167 in the Pacific. No measure came near it, so the second step of the plan did not apply. A second program turns the wind among the working days of each expedition, which keeps the crew's choice of days. It finds nothing (p from .30 to .80).

The only figure that leans is fewer clicks in the Mediterranean wind. That is the direction of **loss**: faint clicks at the end of a call drown and the call is noted as shorter. It does not pass and we make no claim.

## With the wind of each day's place

Added after [review](https://github.com/DenisSergeevitch/whales2human/pull/1609), post hoc. The plan gave a whole expedition the wind at its middle position. 122 of 206 Pacific dates lie more than 28 km from there and 42 more than 100 km. So we took the wind again at the place of every date. The two series go together with r = .71 in the Pacific. The comparison here turns the wind among the working days, since other years were fetched for the middle only.

| From 3 to 10 m/s | Pacific | Mediterranean | Dominica (one place) |
| --- | --- | --- | --- |
| Clicks in a call | **+5.6% (−3.9 to +16.0), p = .28** | −1.8% (−8.2 to +5.1), p = .62 | +3.8% (−1.7 to +9.6), p = .19 |
| Length, same clan and clicks | +1.9% (−6.1 to +10.5), p = .67 | −13.5% (−31.1 to +8.6), p = .23 | −17.0% (−37.1 to +9.7), p = .19 |
| Length, same type as well | −0.7% (−4.5 to +3.3), p = .75 | −7.0% (−13.4 to −0.2), p = .046 | −2.2% (−10.6 to +7.0), p = .67 |
| Repeats | −2.5 points (−7.2 to +2.2), p = .32 | −4.8 points (−15.0 to +5.4), p = .37 | |

Nothing is shown here either. The estimate for clicks in the Pacific grew from +2% to +6%, as it would if the first wind was blurred. The large figures for length off Dominica come from days with other types of calls and are gone once the type is held. One of eleven figures is below .05, in the direction of *shorter*.

## What this excludes

Before looking we planted changes at the wind of other years. In the Pacific a change of 20% from 3 to 10 m/s was found in 93% of tries for clicks and 98% for length, one of 10% in 40% and 47%. Ten points more repeats were found in 97%, five in 37%. **Those tries took the assigned wind for the true one, and it often was not.** So they overstate what the planned test could see, and we withdraw the first version's sentence that a change of a fifth is unlikely. With the wind of each day's place the interval for clicks in the Pacific reaches +16%, and for length of one type +3%.

## What to preserve

- No link with wind is shown. That is about wind alone and not about weather, and a small influence stays open.
- Added 25 December 2026: [T-2774](gale-leave.md) asked whether sperm whales are heard *less often* after a gale, at seven Atlantic recorders. In the three days after they are not (−1%, −11 to +9%). While it blows at 12.5 to 17.5 m/s about one 5-minute piece in seven is missing, from noise or silence. It did not look at calls.
- `wind.csv.gz` holds the wind for all 47 expeditions and eleven other years. It can serve other tests on these dates.

**Next decisive test.** Loudness against noise on the same recording. Calling louder is the first thing animals do in noise, and no catalogue holds it. A calibrated recorder on the bottom hears the wind and the whales together.

## Limits

- Nine of ten Pacific dates had less than 6.3 m/s. The step to 10 m/s is mostly an extension from weaker winds.
- One figure for the wind of a day and a quarter of a degree, in the planned test from the middle of the expedition. The lee of Dominica is calmer than the cell.
- Whales can call below part of the noise.
- Boats near the whales are another source of noise, not measured here.
- S02 names calls of 3 to 10 clicks only. The others have their number of clicks as type. The first output counted them all as one type and gave −2.7 points (p = .28).
- The table of the Pacific has 3,077 calls on 55 days whose numbers start with letters. They are used here.
- All three catalogues have served other questions here.
