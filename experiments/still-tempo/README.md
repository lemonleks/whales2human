# T-5072 · Tempo at fixed count

[Result](../../theories/failed/still-tempo.md) · [Plan](plan.md) at 90457ed516 · [Pair ledger](result.txt) · [#5292](https://github.com/DenisSergeevitch/whales2human/pull/5292)

From the root with Python 3.15.2, standard library, no manual labels or external code:

```sh
d=experiments/still-tempo
t=$(mktemp -d)
curl -fsSL https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$t/codas.csv"
python3 -IB "$d/score.py" "$t/codas.csv" > "$t/result.txt"
cmp "$d/result.txt" "$t/result.txt"
python3 -IB "$d/check.py" "$t/codas.csv"
```

The first command using Python verifies the three planned SHA-256 digests. Expect 102 pairs and −0.014008 gain, then 46 and −0.076577. The second independently takes membership from [verify.txt](../still-bouts/verify.txt), groups by deployment day code, orders each pair by outcome and compares cross products. It verifies no ties. Expect restricted flag, pairs, fixes, losses, prior and combined accuracy:

```
False 102 10 4 15811/23700 15479/23700
True 46 3 3 91/148 239/444
```

## Provenance

- [S19A](../../SOURCES.md#s19a-retagged-deployment) from the Dominica Sperm Whale Project, retagged by Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant ([2026](https://doi.org/10.1080/09524622.2026.2684665)). Original tag, flag, time, count and duration from the pinned CSV. Separate licence unclear. [S5064R](../../SOURCES.md#s5064r-s19a-repair-list) by @sergey-nechaev supplies exclusion flags only. No raw rows redistributed.
- [S06](../../SOURCES.md#s06-depth-and-posture), Ellen Jacobs, Shane Gero, Chloe Malinka, Pernille Tønnesen, Kristian Beedholm, Stacy DeRuiter and Peter Teglberg Madsen, [The active space of sperm whale codas, 2024 v2](https://doi.org/10.17632/msvscjgtfp.2), CC BY 4.0. Both calculations reuse @stanislavliepa's [published depth changes and screens](../still-bouts/README.md) including @a-sido's input inventory. No new pressure extraction. See [#5246](../still-rank/README.md) for the same sample and original ranking method.

Of 3,933 rows, 157 lacked labels and 1,423 were wearer-labelled. Of 2,353 remaining, 45 failed coverage, 775 depth, 1,301 stillness and 194 spacing. All 38 had follow-up. Six lacked an equal-count partner, leaving 32 on six tags over five dates. Restricting removed ten flagged cases and six failing prior stillness at first click with one overlap and no S5064R hits. Of 23 left, three lacked partners. No missing call treated as silence. The ledger lists excluded lines, singleton groups and contributing deployments. No new recordings or independent validation.
