# Sheet scope and timing

1 January 2027 · Before the new Brier fits. The [plan](plan.md)
specifies duplicate checks within a recording key. Inspecting the
[earlier remote implementation](../w04_remote.py) showed a different
rule from what we had inferred. It searches **all** earlier kept sheets
using a strict 2 ms limit in binary floating point. We keep the planned
local inclusive check in decimal seconds and add this historical check
for the remote table. In both, skip non-increasing time rows as in the
original. Round each difference of XLS times to six decimal places, using
Python round on the binary difference. Sheet locators start at zero.
Other gaps are the supplied ICIs without further rounding. The first
retained tag rule uses the full gap vector as in the plan. Removing this
filter is important because that selection step sees the outcome.
