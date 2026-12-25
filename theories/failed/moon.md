# T-1365 · Do sperm whale calls change with the moon?

**Not supported.** On 206 dates in the Pacific, neither the length of calls nor the number of clicks followed the brightness of the moon. The Mediterranean and Dominica, with 177 dates, gave nothing clearer. An average change smaller than about 15% could be missed.

Many squid move up and down with moonlight, and sperm whales hunt squid. If a bright night changed how a group feeds, it might change how it calls. Two whales could then sound alike because they share a night, and tests of matching would mistake that for attention to each other.

2026-12-22 · exploratory · @boris-timofeenko · [#1365](https://github.com/DenisSergeevitch/whales2human/pull/1365) · [Plan](../../experiments/moon/plan.md) frozen in [495a150](https://github.com/boris-timofeenko/whales2human/commit/495a1507aeb5fbbd761853052231831c54ae71c1), [notes on dates and sensitivity](https://github.com/boris-timofeenko/whales2human/commit/4aac406dd31e8a7e72b693951e49f52784361945) added before the real score · [Output](../../experiments/moon/results/)

## What we did

We compared each expedition only with itself: one location in one year, on dates with a darker and a brighter moon. **Tempo** is the length of a call against others of the same clan and click count. **Count** is the number of clicks against the clan's mean. Each date counts once. For comparison every expedition got its own moon with a random wrong phase, 20,000 times.

| Collection | Dates, expeditions | Tempo, new to full moon | Count, new to full moon |
| --- | --- | --- | --- |
| Pacific, first test | 206, 24 | −2.5% (−10.3 to +6.1), p = .58 | −3.4% (−11.4 to +5.4), p = .46 |
| Mediterranean | 87, 16 | −9.7% (−21.2 to +3.6), p = .13 | −3.8% (−10.2 to +3.1), p = .30 |
| Dominica | 90, 7 | −3.9% (−28.7 to +29.5), p = .82 | −1.8% (−6.6 to +3.3), p = .55 |
| All three | 383, 47 | −4.4% (−13.7 to +6.0), p = .43 | −3.0% (−7.6 to +1.9), p = .23 |

P1 required two-sided p < .025 in the Pacific. It failed for both measures, so P2, the repeat in the other seas, does not apply. Leaving out the Galápagos in 1987, the largest expedition, changes nothing (p = .73 and .30).

A second program uses a more exact lunar phase, a regression and shifted dates. Its correlations differ by at most .010 and it reaches the same verdicts.

## What the failure excludes

We gave each expedition a wrong moon and added a known change. The Pacific test finds a change of 20% from new to full moon in about 94% of sets, 15% in 75%, 10% in 39% and 5% in 8%. With no change it passes 3%.

- An average change of 20% or more in length or click count over the Pacific expeditions would very likely have shown. A single group, place or season may still differ. The moon stays open as a small shared influence in tests of matching.
- Pooled over the three seas, the average change lies between −14% and +6% for length and between −8% and +2% for click count, with 95% confidence.
- All six separate estimates are slightly negative. The two measures use the same calls, no estimate is reliable alone, and we noticed this afterwards. It is a lead at most.

## Limits

- The catalogues give a date and no clock time in the columns we used, so calls by day and by night are mixed. An effect limited to the dark hours would be diluted. (Added 25 December 2026: at fixed recorders with a clock, the share of time with clicks does not change by a fifth in the two hours after moonrise, [T-2854](moonrise.md). That is about clicks, not calls.)
- Cloud, and whether the moon was up, are unknown. The phase also sets the tide.
- Different groups were met on different dates. Clan is accounted for, the individual group is not, and this adds noise.
- We tested length and click count only. How often whales call, or which types they choose, was not tested.
- 36 Pacific rows with a year and no day were left out. All three catalogues have served other questions here.

**Added 2026-12-25.** A separate study asked whether whalers met more sperm whales at some phases of the moon. Averaged over the American grounds they did not, up to a smooth swing of about 17% ([T-2770](whalers-moon.md)). It is about sightings by day, not about calls.

**Next decisive test.** Use a fixed recorder that runs through several lunar months. Compare calls per hour on bright and dark nights with the moon above and below the horizon.
