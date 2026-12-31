# Three climbs led to two shallow crossings

26 December 2026 · [T-362](../../theories/current/deep-rise.md) ·
[@ormeilu, #3396](https://github.com/DenisSergeevitch/whales2human/pull/3396)
with OpenAI Codex · [Frozen audit plan](plan.md) in
[55585c013](https://github.com/ormeilu/whales2human/commit/55585c013d140829a29276bae5e7ac7da899ce6c)

The first climb reversed. After rising 10 m the tag was back at its
starting depth by 15895.3 s. It rose again and reached the top 10 m at
16272.8 s. The second cluster of forecasts points to **that same crossing**.
The third points to a different crossing. All 12 forecast times
still count as hits under [@Takexito's rule](../deep-rise-plan.md). The three runs
cannot stand for three separate returns to shallow water.

## Follow each climb

All times are seconds on sw061b, 2 March 2015. The first forecast of each
run is primary. A return means reaching the forecast depth again after
gaining 10 m, before reaching the top 10 m. These are depth landmarks.
Pressure does not date a breath or establish the instant a turn began.

| Run, four forecasts 10 s apart | First forecast gains 10 m at | Back to starting depth before shallow | First shallow time for all four |
| --- | ---: | --- | ---: |
| 15760–15790 | 15807.6 | 4/4, first forecast at 15895.3 | 16272.8 |
| 15930–15960 | 15988.8 | 0/4 | 16272.8 |
| 17780–17810 | 17833.1 | 0/4 | 18002.7 |

No follow-up was censored. Under the planned stricter rule (10 m deeper
than at forecast), none returned before shallow water. Measured after
scoring to explain that sensitivity, the maximum overshoot in run one
was 3.48–7.15 m across the four starting depths. The number of distinct
shallow crossings stays two under either definition.

Of 3,507 grid times, 837 failed coverage, 786 were shallow, 783 already
rising by 30 s speed and 872 lacked a recent annotation. No second S01
tag on this date supplied a duplicate. The remaining 229 reproduce the
parent extension, 12/145 climbs with a listed other voice in the last
30 s and 0/84 without. Eleven climbs came from the 40 level times,
**all 40 cued**. One climb came from descent. At six of the twelve
forecasts B had already moved upward over the prior
10 s (15780, 15790, 15940, 15960, 17800, 17810). At the first listed
other end in each 30 s window that shorter trend was upward in 0/12.
Neither test can exclude an earlier change of posture.

## More recent codas did not rank the climbs better than a tie

Within the same record we matched B's level moments on depth, two
vertical speeds, recent own calling and time proximity, before using
their outcomes. This retrospective pairing controls part of the shared
situation. It leaves local prey, other whales' movement and smaller
speed differences unresolved. The forecast at either moment uses only
ends through that moment. More other-voice ends in the previous 30 s
predict a climb in the next 60 s. The lag control moves that count back
one window while keeping each outcome and pair fixed.

Of 16 pairs, 11 had no climb, one had two climbs and four distinguished
the predictions. Eight ticks lacked a partner. Counts below are ordered
by outcome. See [the full replay](audit.py) for all pairs and unmatched times.

| Climb vs miss (s) | Recent counts | Earlier counts | Recent credit |
| --- | --- | --- | ---: |
| 15770 vs 15910 | 6 vs 2 | 6 vs 12 | 1 |
| 15930 vs 15870 | 4 vs 12 | 6 vs 16 | 0 |
| 15950 vs 15860 | 8 vs 14 | 2 vs 19 | 0 |
| 17780 vs 17600 | 10 vs 10 | 5 vs 8 | 0.5 |

The count scored **1.5/4**, below the matched tie's **2/4**, above the
lag's **0/4**. Its only win was in the reversing run. Two misses share
a single climb. This fails the local ranking rule. It cannot exclude a
listener effect. One reused development date (dm061) allows a minimum
one-sided sign probability of 1/2, and dropping it leaves nothing.
The parent evidence gap stands. No reserved data were used.

## Replay and limits

From the repository root with Python 3.12 (tested with NumPy 2.5.5 and
SciPy 1.18.1), replace ROOT with the external input directory. Both
programs verify the [hashes](../inputs.sha256). No manual scoring.

```sh
python -I experiments/deep-rise-return/audit.py ROOT
python -I experiments/deep-rise-return/check.py ROOT
```

Codex wrote both programs. The [second](check.py) starts at the published
hit times, walks raw five-sample medians to the first shallow crossing,
and rematches the grid by repeatedly minimizing distance in raw depth
changes. It counts calls with rational arithmetic. It recovered the
same twelve crossing times, four initial returns, two shallow crossings,
four informative pairs and scores. The excess depth column was added
after scoring. No decision rule changed.

- [S01](../../SOURCES.md#s01-dominica-dialogues), Sharma et al. (2024),
  Project CETI, Shane Gero and the Dominica Sperm Whale Project (field
  collection and annotation), revision 7228c8e, `S01/sperm-whale-dialogues.csv`.
  Roles and call ends are retrospective, link only. A counts all non-1
  labels. B is the putative wearer. A label can combine voices. Each
  hit retained a cue when all ends shifted by −1 s or +1 s and,
  separately, after discarding rows sharing a click within 2 ms through
  issue. These tests concern presence, not stability of the count.
  Nominal same-tag time cannot resolve drift, missed direct arrivals,
  echoes, competing peaks or masking. No hearing or individual assignment
  is established. Missing marks do not imply silence.
- [S06](../../SOURCES.md#s06-depth-and-posture), Jacobs et al. (2024),
  Mendeley v2, CC BY 4.0, `S06/sw15_061bprh10.mat`. The 10 Hz pressure
  track measures the same encounter. All crossings precede both attachment
  limits (26738 s by posture and 26800 s by the repaired-record screen)
  and follow the startup fault. Attachment is inferred. Other tags,
  clips and retaggings of this date supply no replication here.

The [movement question](../../theories/current/listener-summary.md) needs
fresh paired dates with source-verified arrivals during level movement,
matched level controls, and continuous pressure through shallow return.
Keep temporary climbs separate from final departures.
