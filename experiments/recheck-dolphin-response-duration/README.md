# Does longer dolphin playback response survive responder selection?

T-2555 · @SeiOkami with OpenAI Codex · [#5301](https://github.com/DenisSergeevitch/whales2human/pull/5301) · 31 December 2026

On the [S2555K playbacks](../../SOURCES.md#s2555k-dolphin-alliance-playbacks) collected by King, Connor, Krützen and Allen (2021) and the Shark Bay field team, the reported reaction to a teammate's whistle stayed longer after giving the two playback types equal responder mass within each receiver roster. **The teammate-minus-ally difference remained +16.29 to +24.29 seconds at the maximum common mass.** The capped mean comparison of observed responders with reported durations was +20.11 s. Giving documented nonresponses zero visible duration and including every supported opportunity gave +15.24 to +21.91 s, allowing for missing durations.

The [frozen plan](plan.md) covers 14 teammate and 16 other-ally trials across nine exact receiver rosters. Ten trials lacked a counter-condition at the exact roster. The primary opportunities involve all 13 source males, 10 focal males and all three receiver alliances (four KS, two PD, three RR rosters). These are repeated individuals and playback exemplars are untracked. Receiver rosters have equal opportunity weight. Within each of them, each playback type has unit weight, shared among trials of that type. The weighted visible fractions were 94.44% for teammates and 83.33% for other allies. The mean of the smaller fractions across rosters was 83.33%, the maximum common mass. All 40 trials had visible flags. Three durations were missing, two on primary opportunities, and bounded over 0–60 s. A visible flag gives the authors' trial score, including the selected response in a multi-male trial.

| Share of maximum common responder mass | Teammate-minus-ally duration bounds |
| --- | ---: |
| 100% | +16.29 to +24.29 s |
| 90% | +14.21 to +26.02 s |
| 75% | +10.05 to +29.47 s |
| 50% | −1.76 to +38.07 s |

Equal mean duration first became feasible at **52.66% retention** (exactly 782/1485), equivalent to losing 47.34% of the maximum common mass at the same proportional rate in each roster. The 52.66% is conditional on the proportional retention rule. The workbook does not estimate the realized overlap. Deleting any single roster or entire alliance kept the full-mass bounds above zero. The lower endpoint ranged from +11.49 to +20.95 s for roster deletions and from +10.93 to +22.10 s for alliance deletions. The first-playback roster screen gave +22.00 to +34.00 s (15 trials), the genuine singleton screen +8.73 to +25.09 s (22 trials), the female-annotation screen +7.86 to +17.86 s (25 trials), and treating two coverage-ambiguous scores as unresolved gave +13.96 to +28.88 s (30 trials). Pooled bounds across all 40 trials were +9.07 to +32.87 s, using weaker balance.

The intervals describe weighted outcomes compatible with the reported measurements under each overlap assumption. Randomizing playback order does not establish within-roster exchangeability of alliance status, and the actual overlap of potential responses is unknown. These reused observations do not identify the causal effect among dolphins who would respond to both playbacks. [The separate individual-identity audit](../../theories/current/who-calls.md#does-the-visible-response-contrast-survive-unknown-responder-identity) shows that the direction of individual visible response is still unresolved. A new comparison needs matched exposures and continuous observation of each identified focal male before and after playback.

## Replay

From the checkout root, provide the SHA-256-pinned workbook as `FILE.xlsx`. Python 3.11+ with the standard library suffices. The scorer was frozen before the workbook outcomes were read. The checker parses the workbook independently and verifies support, bound endpoints, total common mass and the equality breakpoint in all 21 views by integrating weighted duration survival curves. Both implementations agree on synthetic composition-only and robust-duration examples as well. Use the optional `--witness PRIVATE_FILE.json` to retain case-level endpoints outside the repository.

```sh
python -I -B experiments/recheck-dolphin-response-duration/score.py FILE.xlsx
python -I -B experiments/recheck-dolphin-response-duration/check.py FILE.xlsx
```
