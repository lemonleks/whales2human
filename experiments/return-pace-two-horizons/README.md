# T02 · Timing at the first and second returns

2026-12-29 · @SeiOkami with Codex · [#4943](https://github.com/DenisSergeevitch/whales2human/pull/4943) · [Shared rhythm](../../theories/current/shared-rhythm.md) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/6576746e46bada9f47d9eaf2763f20aee20eb3a9/experiments/return-pace-two-horizons/plan.md)

**Too few paired returns to distinguish temporary from persistent timing changes.** Of 988 marked wearer starts considered, 20 qualified for a forecast and 14 had two eligible returns. Only one date provided at least five pairs. The plan required at least 50 pairs and five such dates.

[#3491](https://github.com/DenisSergeevitch/whales2human/pull/3491) and [#3961](https://github.com/DenisSergeevitch/whales2human/pull/3961) scored timing at the first return. Here each forecast started on the same wearer-relative clock and compared both absolute return times. A faster partner opening can predict a temporary advance, an advance that persists at the same size, or one that grows with each turn. The baseline used the wearer's preceding interval, starting coda length, onset spacing, and recent activity and opening speeds of other roles. [#3825](https://github.com/DenisSergeevitch/whales2human/pull/3825) tested subsequent complete intervals after an entry near the beat. The cue here is opening speed, with both times measured from a fixed cutoff.

## Results

Equal-date leave-one-date-out mean squared error in seconds squared. The counts are opportunities with two complete target marks. The estimates come from reused dates.

| Date or check | Pairs | History | Temporary | Phase shift | Rate change |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-29 | 1 | 4.4986 | 5.3160 | 7.0257 | 7.0794 |
| 2015-03-02 | 1 | 48.7034 | 48.7034 | 48.7034 | 48.7034 |
| 2015-04-01 | 7 | 27.6707 | 27.6806 | 27.7201 | 27.7254 |
| 2015-04-07 | 2 | 0.1504 | 0.3503 | 0.6749 | 0.6615 |
| 2015-04-10 | 3 | 13.2189 | 13.2189 | 13.2186 | 13.2185 |
| **Full** | **14** | **18.8484** | **19.0538** | **19.4685** | **19.4776** |
| Without 2015-04-01, refitted | 7 | 4.2026 | 4.1963 | 4.1827 | 4.1823 |
| 100 ms guards | 13 | 17.7487 | 18.0223 | 18.5825 | 18.5969 |

The first qualifying example on 29 April had higher loss under every added profile. Omitting the seven pairs from 1 April reversed the ranking but left only seven pairs. The wider guard retained 13. Thirteen of the 14 primary cases had another role start between the two wearer returns, leaving one case for the isolated check and no date split. Subsequent cues could account for part of the second-start timing.

Of the 968 starts that did not qualify, 582 lacked a single intervening cue, 135 lacked suitable wearer history, 28 had blocked or tied prefix marks, 14 had a mark active across the initial start, and 209 failed cue timing or prefix requirements. After issuance, five lacked two targets in time and one had blocked target marks. The arithmetic test recovered all three noiseless planted profiles. It used the fixed roster and does not estimate recovery in real noise.

The marks identify local roles on a recorder. The comparison is conditional on two recorded returns and allows common activity and unknown motion or sound paths. Get a blinded coverage count of continuous, independently localized conversations before testing two returns again. Record intervening cues and movement on both animals to separate a persistent change from later adjustments.

## Replay

Reuse the pinned [S01 dialogue release](../../SOURCES.md#s01-dominica-dialogues) of Sharma et al., Project CETI and the Dominica Sperm Whale Project, with the [S19A retagged release](../../SOURCES.md#s19a-retagged-deployment) of Assayag, Gero, Paradise and Diamant read only for four merged conversation files. S01's identical Zenodo deposit is CC BY 4.0. Copy the files outside the checkout. The scripts verify both hashes and the pinned dialogue-duplicate table. The preregistered cut veto covers 21 timestamp matches in three of the mixed recordings. The second implementation reconstructs cases and independently solves the centered ridge equations by Cholesky factorization.

```sh
python -I experiments/return-pace-two-horizons/score.py DIALOGUES RETAGGED
python -I experiments/return-pace-two-horizons/check.py DIALOGUES RETAGGED
```

Expect `N = 14 dates = 5`, `Decision: insufficient coverage` and `Independent agreement 0.04, isolated=False: 14 cases on 5 dates`. Python 3.11 or later. Use the scorer's optional `--private-cases` only for a local case ledger.
