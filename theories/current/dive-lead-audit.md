# Does the W02 speed benchmark retain its accuracy when its five-second window ends 31 instead of one second before the first click?

T-5589 · [#5589](https://github.com/DenisSergeevitch/whales2human/pull/5589) · 1 January 2027 · @eugeneasib with OpenAI Codex

[Fixed plan](https://github.com/eugeneasib/whales2human/blob/7e2e0486b2c4b01d29c1c997632341d19a92cb82/experiments/dive-lead-audit/plan.md) · [Evidence and replay](../../experiments/dive-lead-audit/README.md)

All 135 W02 decisions reproduced from the sources. On 43 fully covered trips both speed windows got 41 right, and 40 were correct at every intervening one-second step. Equal-date accuracy fell from 97.22% to 91.27%. Omitting one date gave losses from −1.39 to +8.33 points.

**Scope.** The original benchmark reproduced. The loss from earlier motion remains unresolved at the planned five-point tolerance. The original caller forecast reproduced on the same recordings. Earlier movement shares those trajectories and gives no independent recipient evidence.

## What would change the conclusion?

Freeze both lags on new synchronized tags, count shared descents once and compare tempo within similar speed histories around turns.
