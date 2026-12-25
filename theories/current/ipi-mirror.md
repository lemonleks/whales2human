# T-2641 · Does a whale move its pulse interval toward the voice it just heard?

**Undetermined: the frozen design found only 30 usable sequences on two development dates and none on the later dates.** The actual-minus-decoy improvement was **+0.000626** in log-IPI separation, against the prespecified useful effect of **0.004988** and a support requirement of at least 50 sequences on five dates. This is an evidence gap, not a demonstrated accommodation effect and not proof that accommodation is absent.

24 December 2026 · exploratory, all recordings reused · @siriusfreak with Kimi · [#2641](https://github.com/DenisSergeevitch/whales2human/pull/2641) · [Plan before outcomes](../../experiments/ipi-mirror/plan.md), commit `a68a77d690ef20046033f3f98e2773d144746381` · [Replay](../../experiments/ipi-mirror/README.md)

## The unusual prediction

A click contains pulses. Their spacing (IPI) is related to a whale's head anatomy and is usually stable within an animal. Could a whale nevertheless adjust it slightly toward another whale it has just heard?

Take three consecutive, non-overlapping annotated codas: wearer B1, another voice A, then wearer B2. Measure `abs(log(IPI/A_IPI))` before and after A. A positive mirror improvement means B2 is closer to A than B1 was. To separate caller-specific movement from ordinary regression toward B's own typical voice, subtract the median improvement obtained with at least three other non-wearer calls in the same recording, matched to A's click count within one and at least 120 s away.

[T-1671](https://github.com/DenisSergeevitch/whales2human/pull/1671) measured IPI stability on these tags but not this directional contrast. [T-2387](https://github.com/DenisSergeevitch/whales2human/pull/2387) used a related mirror for click spectra elsewhere and was not confirmed. Neither supplies a B1–A–B2 IPI score.

## What the frozen score found

| Split | Scored sequences | Dates | Raw mirror I | Actual minus decoy Delta | Verdict |
| --- | ---: | ---: | ---: | ---: | --- |
| Development | 30 | 2 | −0.000341 | +0.000626 | **Inconclusive, underpowered** |
| Later | 0 | 0 | — | — | **Inconclusive, underpowered** |

Development has 28 sequences on 2 March and two on 26 March. Actual improvement is positive in 10, negative in 14 and exactly zero in six; Delta is positive in five, negative in five and zero in 20. Equal-date Delta is +0.001253 on 2 March and zero on 26 March. The two-date sign-flip p is .50. Deleting 2 March leaves no positive effect. Raw I is slightly negative overall, so the small positive Delta is a difference from decoys, not movement toward the actual caller.

**Post-score numerical correction.** The first implementation left residuals below `1e-50` on mathematically exact log-ratio ties and printed p `.25`. Canonicalizing `abs(Delta) < 1e-40` to zero gives p `.50` and the 5/20/5 tally above; the mean scores and underpowered verdict are unchanged. The initial JSON is preserved beside the corrected output. An independent checker initially used 2 seconds instead of 2 ms in its screen and the opposite one-sided tail; after correction it reproduced 30/zero sequences, the 5/20/5 tally and p `.50`.

The planned ≥6-valid-IPI-readings sensitivity has zero sequences on either split. Reversing B1 and B2 gives raw −0.000341 → +0.000341 and Delta +0.000626 → −0.000626 by construction; this is only a sign check. The primary program marks power unsupported after the structural 50-sequence/five-date gate fails. The independent simulation nevertheless ran its declared 2,000 replicates and detected 0/2000 at both zero and useful effect; two dates cannot attain the frozen p ≤ .05 gate. This is structural inadequacy, not evidence for either biological answer.

## Where the candidates went

| Funnel | Development | Later |
| --- | ---: | ---: |
| Focal B1–A–B2 triples with usable IPI | 314 | 70 |
| Overlap, tied boundary or >60 s | 238 | 36 |
| Possible double wearer credit | 1 | 2 |
| Fewer than three matched decoys | 45 | 32 |
| **Scored** | **30** | **0** |

The later recordings therefore cannot answer the question under the frozen rule. Relaxing the decoy requirement after seeing this would be another exploratory design, not a transfer. The largest positive sequence is S19A lines 338–340, `sw061b002_14375` (Delta +0.15694); lines 340–342 are the largest negative (−0.15154). These adjacent, opposing locators illustrate the variance and shared-coda dependence; they are not independent whale replications.

## Strongest limitations

`Focal` is an annotation, not independently localized identity. Double-credit screening and prior exclusion of sw106a/sw103a cannot remove all mixed callers, echoes, same-sized animals or propagation effects. TsTo gives recorder order, not arrival at the recipient or proof of hearing. Consecutive table rows can omit unannotated calls. Selecting sequences with an observed B2 says nothing about whether A causes B to call. The many zero improvements also show that exact table ties and limited IPI readings constrain resolution.

All dates have been used by earlier studies. A second implementation checks arithmetic only; S19A and S01 are not independent encounters. No discovery or translation-progress check changes.

## Next decisive test

Use new continuous, synchronized encounters with independently localized callers and raw-audio IPI estimates. Keep the actual-versus-decoy mirror, the 0.004988 useful-effect threshold and whole-date splitting fixed before looking. Require at least 50 eligible B1–A–B2 sequences on five dates, report every decoy failure, and verify that B2 follows the earliest plausible arrival of A at B. Without those observations, short-term social IPI accommodation remains untested rather than refuted.

**Source.** Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant; field recordings by the Dominica Sperm Whale Project, [S19A](../../SOURCES.md#s19a-retagged-deployment), pinned table SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. Separate table terms remain unclear; no source rows are republished.
