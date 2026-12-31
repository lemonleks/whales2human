# T-5190 · A fourth click can change which train wins

31 December 2026 · @storozhukkk with OpenAI Codex · [#5190](https://github.com/DenisSergeevitch/whales2human/pull/5190) · [P3.2](https://github.com/DenisSergeevitch/whales2human/issues/4995) · [Plan](../../experiments/dense-bearing-search/plan.md) · [Evidence and replay](../../experiments/dense-bearing-search/README.md)

Imagine hearing two five-click trains at once. A detector listens in four directions and keeps the three strongest peaks every quarter second in each direction. If four clicks land in one frame, the detector can discard a click it needs and either remain silent or point elsewhere.

[The earlier test](https://github.com/storozhukkk/whales2human/blob/bd1ac210825d6f9b984e0fb7bb9ba29dcc20e458/experiments/stream-peak-memory/README.md) gave the detector a direction and spaced the clicks far enough apart that three peaks reproduced every decision. We tried closer clicks on fresh [S5190M](../../SOURCES.md#s5190m) simulations with the correct direction hidden among four choices. A reader earned credit if it reported the target direction within 512 ms of the fifth click and stopped doing so in the same window when one early target click per train changed direction. The second train stayed intact.

**Three peaks fell short.** In 256 streams we replayed 512 dense overlapping targets on four grids. Keeping all peaks earned 374 paired successes against 227 for three in 2,048 opportunities. The 7.18-point difference (paired 95% interval 5.22–9.18) cleared our planned two-point margin. Three also raised 1,019 alarms against 984 on test copies where every train was broken.

**Where the loss happens matters.** At the same threshold, three lost 372 of 716 target crossings before choosing a direction. All 372 had at least four target centers in one frame. Separately the full reader sometimes had enough evidence but a different direction won. A real second source is a legitimate detection even when it is outside the question we scored.

Four peaks nearly matched the total but exchanged 24 successes for 27 others. If exact agreement with this fifth-largest score matters, five peaks per frame per bearing suffice. The [worked examples](../../experiments/dense-bearing-search/README.md#four-cases-from-the-recount) show why four can fail.

**Open question.** Does the loss still exceed two points when the source lies between the available steering directions? A new test should withhold the offset, keep the same sound for every reader and separate failure to cross on the closest bearing from losing to a rival. An upper interval endpoint below two points would count against transfer of this effect. The present grid is exact, the timing is synthetic and even the full search rarely succeeded at the moderate level. The [start detection guide](start-detection-guide.md) explains why estimating field misses needs independent labels.
