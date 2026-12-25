# Loudness mirror replay

[Result and limits](../../theories/current/loudness-mirror.md) · [Frozen plan](plan.md) · PR [#2651](https://github.com/DenisSergeevitch/whales2human/pull/2651)

Requires Python 3.11+, NumPy, SciPy, SoundFile and xlrd. Keep the 30 public worksheets and 18 primary FLACs under `DATA/S04`; their SHA-256 values are checked against `experiments/inputs.sha256`, `sensor-shape.sha256` and `may-audio.sha256`.

```sh
python3 -I experiments/loudness-mirror/score.py --test
python3 -I experiments/loudness-mirror/score.py DATA --split development > experiments/loudness-mirror/results/development.json
python3 -I experiments/loudness-mirror/score.py DATA --split later > experiments/loudness-mirror/results/later.json
python3 -I experiments/loudness-mirror/score.py DATA --split all > experiments/loudness-mirror/results/all.json
python3 -I experiments/loudness-mirror/check.py DATA --split development
python3 -I experiments/loudness-mirror/check.py DATA --split later
```

Expected primary results:

- development: 16 sequences on six clips, raw I `+2.9049300765` dB, Delta `+4.6139658889` dB; one positive and 15 exact Delta ties;
- later: 14 sequences on four clips, raw I `+0.0365794138` dB, Delta `−0.0159180092` dB; one negative and 13 exact ties;
- overall: raw I `+1.4707547452`, Delta `+2.2990239399`, `INCONCLUSIVE`; deleting `sw140b_Coda_11` leaves equal-date Delta `−0.0079590050`;
- first-peak sensitivity: development 13 sequences and Delta `+1.6624453891`; later three and Delta zero.

The earlier alternative-detection estimate is **withdrawn**: it added 1 dB directly to Delta rather than moving B2 toward A. The 28 Delta ties are algebraic saturation when actual and decoy voices are on the same side of B1 and B2, not evidence about whale behavior. The correction plan and future responsive control are recorded in [plan.md](plan.md#post-review-correction-frozen-before-any-further-calculation--25-december-2026).

`development-initial.json` preserves the first development output. Its score is unchanged; a later correction fixes only the intervening-annotation audit from worksheet row differences to chronological counts.

The independent checker reconstructs the frozen measurement and scores without importing `score.py`; matching arithmetic is not biological replication. It agrees on all primary sequences and scores within rounding. The equal-date deletion correction is `−0.007959005`, not the earlier clip-weighted value; see [checks and corrections](checks.md). Outputs contain aggregates and source locators, not raw audio, worksheets or coda levels.
