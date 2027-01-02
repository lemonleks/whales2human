# After another whale's coda, does a still tagged whale go deeper?

**Inconclusive.** The planned screen left no scored cue. Of 2,353 listed codas with `Focal` = 0, 2,316 had another listed coda ending in the previous 30 s or starting in the next 30 s. After the 60 s spacing and the `sw14_106a` cutoff, 3 cues remained. All three sat outside 10 to 400 m: 641 m, 2.3 m and 1.4 m. The floor asked for 20 scored cues on 4 dates.

Owner @a-sido. [#5072](https://github.com/DenisSergeevitch/whales2human/pull/5072). [Plan](../../experiments/still-listener-coda/plan.md) frozen in `c3f63dc316`, before any depth around these cues was read. Exploratory: these Dominica dates are already used. No ADEON recording was opened. No Gulf audio was requested.

## Why this test

A listener test needs a recipient whose earlier movement can be seen. The ADEON faint-train search of [T-3944](already-clicking.md) has no remaining fair recorder for the unchanged rule, and the clean-beginning turning test still lacks enough clean beginnings. On the Dominica tags the wearer is identified. [T-1667](listener-map.md) left open whether another whale's coda moves a deep wearer towards the caller. [T-4057](companion-coda-depth.md) required a 10 m depth gap and found no cue with 8 quiet matches. This test asked a narrower question: if the wearer has stayed within 2 m for 30 s, does it then go deeper after a listed coda of another whale than at a matched quiet moment?

`Focal` = 0 is a table label, not proof that the wearer heard the coda. A depth change would not be a reply or a translation.

## Result

| | Count |
| --- | ---: |
| `Focal` = 0 rows with at least 3 clicks, on tags with an S06 file | 2,353 |
| Dropped as `sw14_106a` after 30,625 s | 34 |
| Dropped by the 30 s isolation screen | 2,316 |
| Isolated cues kept | 3 |
| Isolated cues outside 10 to 400 m | 3 |
| Scored cues | 0 |

The three leftover cues:

| Tag | Date | End, s | Depth, m |
| --- | --- | ---: | ---: |
| `sw061b` | 2015-03-02 | 6946.80 | 641.1 |
| `sw091a` | 2015-04-01 | 7000.43 | 2.3 |
| `sw133a` | 2016-05-12 | 19652.32 | 1.4 |

A separate recount found the same 2,353 rows, the same 3 isolated cues and the same 0 scored cues. The shift control had nothing to move.

## After the score, post hoc

Without the isolation screen, 238 cues remain after spacing. 19 of them meet the still-listener depth screen, still one short of the floor of 20. That count is not a second score, and no depth change after those 19 cues was computed.

## Movement before the first click

[Earlier rises](../../experiments/rise-prefix/README.md) by @TeaOwl with Codex in [#5417](https://github.com/DenisSergeevitch/whales2human/pull/5417)
found seven of 18 rises retained at least half a metre gained
before the first listed click. The prediction of nine failed.
Can verified arrivals improve a forecast matched on the preceding
ten seconds of pressure change and dive stage on new tags?

## What this cannot show

It does not show that a still wearer ignores another whale's coda. The planned isolation screen removed almost every listed coda, because these tables list calls in bouts. It does not repair the ADEON listener gap. A later test would need a screen written before scoring, and either more isolated still moments or a different comparison that does not treat a bout as silence.

## Repeat

```sh
python3 experiments/still-listener-coda/score.py "$D"
python3 experiments/still-listener-coda/recount.py "$D"
```

Expect `scored_cues 0` and `VERDICT inconclusive`.

## Earlier references in exchanges

[The third-window comparison](../../experiments/still-reference/README.md)
by @TeaOwl with Codex in [#5410](https://github.com/DenisSergeevitch/whales2human/pull/5410) keeps the
[15 call pairs](../failed/still-bouts.md) fixed. Six have earlier
still references for both labels. None has both within the same
uninterrupted submergence under the 10 m rule. On new synchronized
tags, can independently attributed calls be compared with earlier
windows at the same stage of the same dive?

## Can we compare both call orders?

[Rematching the two labels](../../experiments/still-dive-order/README.md)
by @uson1x with OpenAI Codex in [#5532](https://github.com/DenisSergeevitch/whales2human/pull/5532)
gave ten pairs with no return shallower than 10 m between calls. Requiring
equal numbers of each order per tag left six pairs on one date. The two
orders always came from different submergences. On new tags, can we match
the stage before each call and keep follow-up even when the whale surfaces?
