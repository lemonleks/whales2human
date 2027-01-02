# T-1774 | Pressure across gaps in listed clicks

[Plan](plan.md), [results](results.txt) and [decision](../../theories/current/partner-retrace.md).
@TeaOwl with Codex, 1 January 2027.

## Inputs and replay

Use [the eleven SHA-256 pins](../clicks-and-rise/inputs.sha256) from
[#3849](../clicks-and-rise/plan.md). Keep the files outside the checkout.

* DATA/clall.txt from [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales).
  Tiago A. Marques, [cue rate supplement](https://github.com/TiagoAMarques/SpermWhaleCueRates/blob/f35af43d1978877a95bf832dc5c2b2725512b377/SpermWhaleCueRatesSuppPub1.Rmd)
  (2024, f35af43, Related Files). Credit the Dominica Sperm Whale
  Project and field and annotation teams. Reuse times only. No separate
  license identified. No source rows included.
* DATA/S06 holds the ten prh10.mat files in the manifest. Ellen Jacobs,
  Shane Gero, Chloe Malinka, Pernille Tonnesen, Kristian Beedholm,
  Stacy DeRuiter and Peter Teglberg Madsen, [The active space of sperm
  whale codas](https://doi.org/10.1242/jeb.246442) (2024),
  [S06](../../SOURCES.md#s06-depth-and-posture), [Mendeley Data v2](https://doi.org/10.17632/msvscjgtfp.2),
  CC BY 4.0. Use p and fs for masked pressure. Both products represent
  the same deployments and can share sensors.

From the repository root with Python 3.14, replacing DATA with that path

~~~
python -m pip install numpy==2.5.5 scipy==1.18.1
python -IB experiments/partner-retrace/transfer.py DATA
~~~

Expect 7, 13, 7, 16 and 11 complete main matches, +0.313690 m.
No manual grades. A second Codex instance rebuilt the nominal selection
from the sources using a separate queue and summed upward and downward
travel independently. Complete counts and all five date scores agreed.

## Implementation notes

[Parent time reader](../paired-hunt-pace/score.py) prints its full import
roster. Only the ten tags in the plan enter comparisons. Use the full
tag ID, round list seconds to nearest microsecond (ties to even), apply
the inclusive attachment limits and deduplicate times. Use the
[#3849 offset and wear table](../clicks-and-rise/plan.md#sources-and-split)
including 078b. No change to click time on 091a.

Sensor samples start at zero every 0.1 s. Before correcting 091a,
exclude outside [on+30,off-30), nonfinite values, and
[known faults](../pressure-faults/faults.csv) plus one second on either
side inclusive. Add 11.23 s from sensor second 6432 onward on 091a.
Require consecutive 10 Hz samples from the first selected tick through
the last. The reported shifts add seconds to both A streams, then
repeat the full selection. Negative shifts are retrospective controls.

The raw marks in the count minute supply the copy check. Five marks
in each list with corresponding gaps within 2 ms and starts within
2.5 s veto the issue. No particular gap length is required. Wide uses
10 s. For the main count remove members of fast runs including runs
crossing the left boundary, looking back up to five extra gaps.
The right boundary is strict about information available by issue.
Raw keeps fast runs. Fresh counts include depth and pressure screens
before the copy veto. Unused issues lacked an unused compatible
counterpart under the greedy rule.

Each miss lists B and the high and low issue seconds on the shared
clock, concurrent contrast, next contrast and their difference, in m.
The other tag in that pair is A. Recent requires marks at all future
ticks for both members, keeping matches fixed. After the first run we
added the retained and excluded averages by date and an explicit sample
count check in the continuity screen. All original counts and
scores stayed identical.
