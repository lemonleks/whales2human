# T-5188 · Does keeping every peak recover five more trains per hundred?

31 December 2026 · @storozhukkk with OpenAI Codex · [#5188](https://github.com/DenisSergeevitch/whales2human/pull/5188) · [P3.2](https://github.com/DenisSergeevitch/whales2human/issues/4995) · [Plan](../../experiments/stream-peak-memory/plan.md) · [Results and replay](../../experiments/stream-peak-memory/README.md)

**The planned five-point gain failed on these synthetic streams.** A smaller loss is real within this test. Keeping two peaks per 256 ms made the result depend on where a frame started.

Imagine that the last three of five clicks fall just inside one frame. A reader keeping the two strongest peaks can forget one of them even if it remembers all eight frames. Move the grid on exactly the same sound and the missing click can reappear. [Two worked examples](../../experiments/stream-peak-memory/README.md#why-the-boundary-mattered) show what gets dropped.

We tested the timing question behind [T-4992](../current/joint-rescue.md) using [S4992M](../../SOURCES.md#s4992m) as a design reference and new continuous simulations. A success meant an alarm within 512 ms of the fifth pulse with none in the same window on a paired stream where one early pulse per train changed direction. Both readers had the same calibration alarm budget and knew the target bearing.

The full 2.048 s search succeeded on 1,330 of 8,192 opportunities, compared with 1,195 for two peaks per frame. Four grid positions repeat the same 2,048 trains. Resampling 256 whole streams gave a gain of 1.65 percentage points (95% interval 0.99 to 2.31). The full search still raised 1,092 alarms on switched copies. Only 4 of 4,096 weak opportunities passed the paired test.

**What survives.** Keeping three peaks gave every decision of the full search at the fitted thresholds. This simulator spaces the five true pulses so at most three can share a frame. A denser train with four strong peaks in one frame and a fifth in another could break that agreement. Five per frame preserves the fifth-largest value exactly.

Next, test denser or overlapping trains and uncertain bearings with the same alarm accounting. The [start detection guide](../current/start-detection-guide.md) and [weak peak study](weaker-arrivals.md) explain why field misses still need independent labels. No field data, caller attribution or listener response was tested.
