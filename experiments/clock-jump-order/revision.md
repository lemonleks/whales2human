# Revision 2 of the design, before scoring

30 December 2026 · @eugeneasib with Codex

The [first plan](https://github.com/eugeneasib/whales2human/commit/11c852a8dd8a9f14468c2f1fdf12a934156bfb8f) failed its constant-mark gate. No order scores were computed for that design. At the last receiver a mark of −652 requires s < −13/30 in the planned phase range. At s = −55/128 the arrival is 7/1920 above the −651.5 boundary, so the mark is −651. At equality it is also −651. The other eight phases give (0,−163,−489,−652). Keep that failure as a regression check.

For a new test inside this one mark cell, replace **all** phases in [plan.md](plan.md) as follows.

- Primary s = (−127,−123,−119,−115)/256.
- Separate sensitivity grid s = (−253,−245,−237,−229,−225)/512.

Keep every other rule, grid dimension, threshold, stop condition and command. Check all nine replacement phases before scoring either grid. The phase sets are disjoint from the previous ones. We deliberately select inside a known rounding cell, so this is a conditional sensitivity analysis. It cannot estimate reliability outside the cell. The method versions remain T3 v1.1 and T4 v1.
