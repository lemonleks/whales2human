# Unclipped four-peak control

31 December 2026 · [T-4992](../../theories/current/joint-rescue.md) · [Protocol](https://github.com/eugeneasib/whales2human/blob/b3762cc8c1bfab8f0926cd871db0a7f8675b425c/experiments/joint-rescue/peak-support-plan.md) · @eugeneasib with OpenAI Codex · [S4992M](../../SOURCES.md#s4992m)

[Control cells](support-control.txt) are the B rows of the paired check, extracted after computing both methods. Each row combines the narrow sum E with the wide sum U by strict OR. No ceiling is applied to either score. The control found 37 of 16,000 weak views and 45 of 16,000 strong views with 81 alarms on 32,000 background views. There were 15,963 joint weak misses. At all four offsets in V Free both components missed every weak target.

U contributed 13 weak hits, ten shared with E, and 37 alarms, 20 shared. Thus U contributed three weak hits, nine strong hits and 17 alarms beyond E. The explicit ceiling failure of [#5171](pulse-sign.md#calibration-exposed-a-ceiling) does not recur. These are fresh groups. Comparing raw counts across the two studies does not isolate a mechanism.

The arithmetic tests in [peak_support.py](peak_support.py) compare the optimized recurrence with independently placed long gaps and explicit predecessor slices. All 320 comparisons passed with tolerance 1e−9. The maximum difference under common inversion was zero. Synthetic endpoint tests included sums 12, 12, 28 and minima 1, 3, 7. This checks implementation and distinguishability. The primary comparison remains the one in the linked protocol.
