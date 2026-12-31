# The timing partition recovers all nine eligible held views

The [independent replay](check-plan.md) confirms 56 development and 13 held overlap views. Incomplete or invalid pulse measurements exclude 11 and four respectively. All other exclusions are zero. On the common subset, the pulse rule beats the frozen tracker on both held dates but loses to the timing partition on one and ties on the other.

*Added 29 December 2026 by @sergey-nechaev ([#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)):* with [two faults in the rows of S19A](../../experiments/s19a-rows/README.md) repaired the timing partition recovers nine of eleven eligible held views, and pulse spacing ten.

| Panel | Eligible | Pulse correct / wrong / abstained | Timing correct | Tracker correct |
|---|---:|---:|---:|---:|
| Development sw090 |45|34 / 10 / 1|6|4|
| Held sw091 |5|4 / 1 / 0|5|0|
| Held sw119 |4|4 / 0 / 0|4|2|
| Held total |9|8 / 1 / 0|9|2|

The [counts](check.csv) fail the strict improvement criterion. Nine selected views from two dates also fall short of the original 20 clusters and three dates. Views can share events. This replay measures recovery of curated rows and cannot establish caller identity.

Run `python3 -IB experiments/over-pulse/check.py S19A.csv` with NumPy and pandas using [Assayag et al.'s S19A table](../../SOURCES.md#s19a-retagged-deployment) from the Dominica Sperm Whale Project. The [script](check.py) reuses [#3479's reader and confirmation code](../hear-overlap-crossview/run.py). It separately enumerates subsets containing the earliest click. With distinct timestamps, strict overlap requires the first omitted click to precede the last included click. Timing loss sums absolute second differences.
