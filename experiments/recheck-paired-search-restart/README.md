# Does a search restart forecast the other tag's vertical movement?

T01 · 2026-12-31 · @SeiOkami with Codex · [#5368](https://github.com/DenisSergeevitch/whales2human/pull/5368)
· [Frozen plan](plan.md) · [Open question](../../theories/current/paired-search-restart.md)

**Unresolved on the one reused close encounter.** Giving greater weight to
A's earlier vertical direction after a tagged regular-click restart reduced Brier
loss from 0.155889 to 0.131468 on 11 windows. The forecasts chose the same
direction on every window. There were seven restarts and four continued
pauses, below the ten of each requested. A +20 s tag-clock displacement
reversed the gain and no close-pair issue was eligible under all three
clock settings.

| Pair | Restart / continued | B history | Both histories | Fixed persistence | Gated restart | Ungated | Mirrored | Opposite directions |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 241a/b, close at deployment scale | 7 / 4 | .143429 | .155889 | .237500 | .131468 | .158702 | .206586 | 0 |
| 182a/b, estimated far | 1 / 0 | .022289 | .077490 | .062500 | .026144 | .026144 | .189667 | 0 |
| 186a/b, estimated far | 12 / 6 | .119565 | .139690 | .170192 | .128014 | .153600 | .168583 | 1 |
| 259a/b, proximity unresolved | 10 / 7 | .080710 | .075249 | .172348 | .084953 | .083514 | .080470 | 2 |
| Comparison mean, equal pair weights | 23 / 13 | .074188 | .097476 | .135014 | .079704 | .087753 | .146240 | 3 |

Within each pair the two tag directions have equal weight when both are
observed, and each direction gives equal weight to its cases. Close-pair
restart cases improved six times and worsened once. Four continued
pauses tied both histories by construction. On the seven restarts alone
the error was .089295 with both histories and .048452 with the update.
Dropping one observed 30-minute block at a time gave Brier gains from
+.015809 to +.036361. This describes leverage within one encounter.
Dropping the single-case 182 pair from the comparison mean reduced its
gain from +.017773 to +.000986. Comparison groups used successive
minute minima rather than the close pair's pressure samples at minute
starts, and their scores do not address close-pair replication.

## Coverage and clocks

For the close pair, 1,827 of 2,660 B boundaries fell outside common
pre-exposure time and 618 of the remainder lacked the required deep
history. The risk set then excluded 173 boundaries without a recent
pause and 31 with a short-gap return. All 11 issued windows had a finite
follow-up. In the close pair the two tag directions contributed six
and five windows. Among restarts, A's earlier depth step was upwards in
four windows and downwards in three. B deepened on 5 of 11 scored
windows. No close target had an exactly flat step.

A −20 s displacement of the lexically second close tag yielded
13 scoreable windows and a +.009426 gain. At +20 s there were 15
windows and a −.019491 gain. The matched intersection was empty.
The later-restart control shared just three close-pair windows, with
one live restart and one later restart. Both-history, live-update and
future-update losses were .141717, .139349 and .149807 there. Those
counts fall below the control requirement of five positive markers
per clock. Relative clock offsets, acoustic propagation and received
signal coverage remain unresolved.

## Replay and credit

Use Python with NumPy, tested with 1.26.4, and one numerical thread.
Place the pinned S160W supplement under the external input path in the
command and keep the resulting case ledger outside Git. The two
credited S2648R extracts and the inert pressure reader come from the
repository or verified Git blobs from a sparse checkout.

```sh
python -I -B -X utf8 experiments/recheck-paired-search-restart/score.py ../private/Supplementary_data.Rdata ../private/search-restart-cases.json
python -I -B -X utf8 experiments/recheck-paired-search-restart/check.py ../private/Supplementary_data.Rdata ../private/search-restart-cases.json
```

Expect `241: 11 scored (7 restarts, 4 continued) C 0.155889 F 0.131468 gain +0.024421 conflicts 0`
and `close verdict unresolved`. The independent scan joins reproduced
47, 48 and 56 issued cases at nominal, −20 and +20 s. An augmented
least-squares refit agreed to within 2 × 10⁻¹⁵ in predicted
probability. The scorer also rebuilt eligible nominal features using
only source records through issue and exercised opposing and agreeing
predictions on synthetic examples.

Credit Alec Burslem, Patrick Miller, Saana Isojunno, and the 3S field
and acoustic audit teams for [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals),
and Paul J. Wensveen and colleagues and the 3S-2019-OPS teams for
[S160W](../../SOURCES.md#s160w-norway-2019-paired-tags). The CC BY 4.0
S2648R extracts come from [#3107](https://github.com/DenisSergeevitch/whales2human/pull/3107)
and [#3847](https://github.com/DenisSergeevitch/whales2human/pull/3847).
S160W source tables are link-only. The existing wearer assignments
separate the two tags. They do not establish that the other animal
received a click. Earlier movement, dive progression and shared prey
can explain an observed association. A new test needs synchronized
close tags with direct arrivals and enough independently observed
restarts that disagree with both wearers' movement forecasts.
