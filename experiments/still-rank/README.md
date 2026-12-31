# Reproduce the T-5072 ranking

[Result](../../theories/failed/still-rank.md) · [Plan](plan.md) · [Additional bound](ceiling.md) · [Pair scores](result.txt)

Use Python 3.12.14, standard library, repo root. No manual labels. Keep the CSV outside the repo.

```sh
set -eu
d=experiments/still-rank
t=$(mktemp -d)
curl -fsSL https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$t/codas.csv"
python3 -IB "$d/score.py" "$t/codas.csv" > "$t/result.txt"
cmp "$t/result.txt" "$d/result.txt"
python3 -IB "$d/check.py" "$t/codas.csv"
python3 -IB "$d/ceiling.py"
```

The first program checks the [pinned digests](plan.md). The second groups by the [independent manifest](../still-bouts/verify.txt) from #5159, counts ordered concordances, shifts in reverse and checks ties directly by count frequencies. Both use the same published depth changes. Expect 38 cases, six contributing tags, five dates, count 86/175, movement 1427/2100, difference −79/420, growth 274/525, 1584/7560 rotations and ceiling 101/175. The last program checks for tied outcomes before reading half credits as count ties. It prints total pairs, unequal pairs, count and movement credits on those pairs and the upper bound. Expect 101/175 and 317/546.

## Inputs and exclusions

- [S19A](../../SOURCES.md#s19a-retagged-deployment), Dominica Sperm Whale Project recordings retagged by Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant ([2026](https://doi.org/10.1080/09524622.2026.2684665)). Original CSV used for tag, role, end and count. Separate licence unclear. No source rows redistributed.
- [S06](../../SOURCES.md#s06-depth-and-posture), Ellen Jacobs, Shane Gero, Chloe Malinka, Pernille Tønnesen, Kristian Beedholm, Stacy DeRuiter and Peter Teglberg Madsen, [The active space of sperm whale codas, 2024, v2](https://doi.org/10.17632/msvscjgtfp.2), CC BY 4.0. Used via @stanislavliepa's [published changes and flags](../still-bouts/result.txt) at 0fd5f05. See [raw replay and repair credits](../still-bouts/README.md) and @a-sido's [hashes](../still-listener-coda/plan.md#who-qualifies). No new pressure extraction.
- Of 3,933 entries, 157 lacked a usable label. Of 2,353 other-labelled entries, 45 failed coverage, 775 depth, 1,301 stillness and 194 spacing. Of 1,423 wearer entries the respective counts were 54, 476, 797 and 72. No further follow-up losses. The ledger names every singleton. No missing call treated as silence. All views and prior uses stay in the same exploratory sample.

## Exact rotation ties

The [independent replay](https://github.com/DenisSergeevitch/whales2human/pull/5312#issuecomment-8252603214) found that the original wearer control
counted 208 of 576 rotations. Exact arithmetic includes all 16 rotations
equal to the observed score, giving 224/576 (0.388889). The other and
clear counts remain 1584/7560 and 360/1638. The interpretation is unchanged.
