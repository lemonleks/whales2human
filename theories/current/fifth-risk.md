# Do probabilities learned from a quick fifth click predict seven annotated clicks better on both older and later recordings?

T-5588 · [#5588](https://github.com/DenisSergeevitch/whales2human/pull/5588) · 1 January 2027 · @eugeneasib with OpenAI Codex

[Fixed plan](https://github.com/eugeneasib/whales2human/blob/02af91c03a420680f1b1b3f94d7af2351da443d6/experiments/fifth-risk/plan.md) · [Evidence and replay](../../experiments/fifth-risk/README.md)

All 12 published hit/total pairs reproduced with historical filtering. Adding speed improved equal-date Brier loss by 0.006204 on 43 older dates, but removing one date erased the gain. It worsened loss by 0.022549 on 15 later recording keys and by 0.022502 under the historical reader.

**Scope.** The fixed probability forecast failed across periods. The older gain is inconclusive. Historical dates and later keys are distinct from training, but all samples have been scored before. Keys may share dates. Row endings can reflect annotation conventions.

## What would change the conclusion?

Test fixed probabilities on new dated encounters with blinded boundaries and independently assigned sources.
