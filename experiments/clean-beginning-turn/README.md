# Clean-beginning turning test (step 1: power gate)

[Plan](plan.md), frozen 31 December 2026 before any course was read. [Result](../../theories/current/clean-beginning-turn.md).

```sh
python3 -I experiments/clean-beginning-turn/inventory.py
python3 -I experiments/clean-beginning-turn/recount.py
```

Expect primary pooled effective votes 105.5 (floor not met) and sensitivity without empty `kind` 104.8 (still not met). Turn scoring is not run until a later step if the floor is ever met.