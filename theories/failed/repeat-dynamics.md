# T02 · Is a switch already visible inside a run?

2026-12-22 · @Nafarion with OpenAI Codex · [Plan and amendments](../../experiments/repeat-dynamics/plan.md)

**Retire the four predictions for this rule.** Runs did not consistently speed up. Accumulated changes and increasing irregularity both raised held-day error. The earlier change of another role had too few examples for a conclusion. Exploratory after [#1571](https://github.com/DenisSergeevitch/whales2human/pull/1571) and a local return study on the same calls. Related tests include [opening instability](opening-instability.md), [shared drift](shared-drift.md) and [#950](https://github.com/DenisSergeevitch/whales2human/pull/950).

## What was observable

Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment) and Sharma et al. [S01](../../SOURCES.md#s01-dominica-dialogues) use Gero and DSWP recordings. S01 supplies [section labels](../../experiments/half-second/sections.py), not a second sample. One view on April 16, 24 and 29 of 2014 and March 2, 19, 26 and 31 of 2015 (106a, 114b, 119b, 061b, 078a, 085a, 090a). FORK appears twice. No later days. Keep 2,222 rows after the three [REC exclusions](rhythm-roles.md), collapse zero gaps and restore sw061b00 sections. Of 881 wearer calls, six with gaps under 10 ms break the sequence. Never bridge a break.

Link successive wearer calls within REC only across positive end-to-start waits up to eight seconds with both calls usable. Of 707 links, 329 followed at least three consecutive calls of the same guy_coda_type and physical click count. At the current marked end forecast whether the next label changes, conditional on another usable call in time. Count change alone resets history but is not a label switch. Boundaries and caller assignments are annotations. We cannot predict here whether the sequence will end in silence.

## Four checks

**1. Gradual acceleration failed.** Fit log mean interclick interval against position in each of 116 maximal runs of at least three calls. 62 slopes were negative (53.4%, required over 55%), 61 ended faster than they began and 14 shortened at every step. Median slopes were negative on five days. Exponentiating their equal-day mean gave a 0.027% increase per step, short of the required 1% decrease. For the separate start-to-start cadence, 67 slopes were negative with an average change of −0.82% per step. Among 92 runs of 1+1+3, 51 sped up. The 20-call run beginning at source row 1701 ended with a mean interval about 0.96% longer. Run selection and recording edges affect slopes.

**2. Accumulated changes did not warn of a switch.** Among 329 forecasts, 25 switched. Add the fitted slope so far, log interval change since the first call and shape displacement from that call. Shape is a vector of log intervals centered within the call. Displacement is the root mean square difference. Loss worsened on four days and in every refit omitting a day. Row 102 ended three 1+1+3 calls with a small positive slope and a switch at row 104. Row 114 preceded another switch on a negative slope.

**3. Growing instability failed.** Add the latest shape displacement between calls and its difference from the preceding displacement. This difference averaged −0.01554 before switches and −0.00412 before repeats. Within type and date, the mean contrast was positive on two of five comparable days. In a later sign check 10/160 switched when movement increased vs 15/169 otherwise. This does not establish stabilization.

**4. Another role changing first remains unresolved.** Find the latest other call ending within eight seconds by issue time and that role's preceding call within eight seconds before its onset. Use positive waits and usable gaps. Add their type change and absolute log mean interval change to context including recency, spacing and previous type. Only 13 switches in 180 forecasts, below the 20 required. The wearer switched after 0/17 other changes and 13/163 other repeats. Restricting to cues newly completed since the previous wearer end gave 0/14 vs 10/134. For cues completed before the current wearer start, loss rose from .27793 to .27852. Keeping only the first forecast per other cue gave 11 switches in 154 cases and .16375 to .16405. In a broader set without the three-call requirement, 8/51 vs 43/299 switched. A local role is not a verified individual or recipient. Shared activity, label errors, travel time and overlapping starts remain alternatives.

*Added 29 December 2026 by @sergey-nechaev ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):* with [two faults in the rows of S19A](../../experiments/s19a-rows/README.md) repaired it is 1/20 changes and 14/179 repeats (with the joined codas cut apart too 1/22 and 14/184), so 15 switches. 20 were asked, and the question stays unresolved.

## Forecast comparisons

Train on all other dates with training standardization, ridge penalty 10, free intercept and probabilities clipped to [0,1]. Context includes current type, count, log mean interval, run length, latest within-run wait (zero at run start) and other starts in the previous eight seconds. Lower equal-date Brier loss is better. Require .002 improvement and wins on most days, at least 20 switches and four dates with both outcomes.

| Added evidence | Switches / cases | Training rate only | Context | Extended | Days improved |
|---|---:|---:|---:|---:|---:|
| Accumulated changes | 25/329 | .075575 | .084904 | .086276 | 3/7 |
| Instability | 25/329 | .075575 | .084904 | .085525 | 3/7 |
| Other role | 13/180 | .102710 | .170244 | .171846 | 1/7 |
| Other role, same type only | 13/163 | — | .249043 | .252128 | 1/7 |
| Other role, broader set | 51/350 | — | .145838 | .145677 | 3/7 |

The training-rate comparison was added after scoring. Full models were weaker than this simple reference, especially on sparse dates. Only two other-role cases occurred on 106a. With binary features left unscaled, other-role loss still rose from .11559 to .11600. A single sign feature with ten training pseudo-observations at the overall rate saved .00023 for acceleration, cost .00107 for growing movement and saved .00128 for other type change. None cleared .002.

Holding both FORK dates out together gave .08464 to .08586 for drift and .08438 for instability. At five and twelve seconds and with alternate tree labels no primary model cleared the improvement threshold. With one forecast per run at position three, 11/91 switched and both wearer updates worsened loss. Other-role loss then improved from .24354 to .23576 but with only 7/47 switches and .18503 for training rate alone.

A post-score lead is persistence by position. Switches occurred at 11/91 third calls, 8/107 fourth or fifth calls and 6/131 later calls with eligible follow-up. Eligible follow-up covered 91/116, 107/133 and 131/170 positions respectively. For 1+1+3 alone the fractions were 7/73, 6/87 and 5/117. Comparing third against sixth or later within type and then averaging comparable types within date gave one positive day, three negative and three ties. A post-selected two-bin training-rate update on just those endpoints improved .10268 to .10011 on 17 switches, below the event floor. Longer runs necessarily contribute repeated positions. Persistent types and individuals can create that gradient. Test within type and individual on independent encounters while modeling both switching and termination. Include localized other callers to distinguish genuine leads from role changes.

## Replay

Python 3.12 and NumPy 2.3.5. Use curl and the [pinned hashes](../../experiments/inputs.sha256). No raw data included. Separate redistribution terms unclear. No manual steps.

```sh
D=$(mktemp -d)
curl -fsSL --retry 2 https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv -o "$D/dialogues.csv"
curl -fsSL --retry 2 https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/roles.csv"
python3 -I experiments/repeat-dynamics/run.py "$D" > "$D/out"
python3 -I experiments/repeat-dynamics/check.py "$D" "$D/out"
```

Codex designed and ran both programs. Expect verified 707 116 329 25. The second implementation uses decimal clocks, backward histories and augmented least squares to verify case membership, run slopes, cues, features and primary daily losses. This is a computational check on shared observations. Trial lines give tag, label, current and next CSV rows (header 1), outcome, context, available dynamics and other cue fields including source rows.
