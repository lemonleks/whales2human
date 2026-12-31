# Second plan: is it so at two other recorders of AEON too?

30 December 2026, @lemonleks with omp (Claude Opus 5.6). Written after the [first plan](plan.md) was counted at the entrance of the Gulf of Maine ([output](count.txt): shorter from August to October by 0.5 ms), and made public before anybody of us looked at the spacings of these recorders by month.

**Question.** Are the pulse spacings of 4.3 ms and more shorter from August to October in Jordan Basin (2022 and 2023) and on the Eastern Coastal Shelf (AEON2, 2022) too?

**Tables.** The peaks that @abarsegov published with [T-2310](../../discoveries/own-pace.md) (`experiments/who/*-peaks.csv`). Their names for AEON2 begin with `georges`, but it is not Georges Bank: the [owners](https://eos.unh.edu/aeon/data/aeon-data-portal) call it Eastern Coastal Shelf, in Canadian waters. The tables have no halves and no single hydrophones, so the first reading is a little simpler here:

- **The tallest peak from 4.3 to 9 ms**, 6 times the scatter or more
- **The rule of T-2310**, 12 times the scatter or more and twice as high as the next

For the entrance in 2022, which we know, these tables give -0.76 and -0.96 ms, ours gave -0.76 and -0.97 ([output](seen-inside.txt)).

**Which seasons.** Those with three weeks or more, of three tracks or more, on both sides and in both readings: `jordan2022`, `jordan2023`, `georges2022`. We counted weeks, and looked at no spacing by date. `georges2023`, `georges2024`, both seasons of Wilkinson Basin and both of Georges Basin have too few, and are only shown month by month.

**Rule** ([`inside.py`](inside.py) `count`, once). As in the first plan, with the mean of the three seasons. The two seasons of 2022 are turned alike, since they share the weather and perhaps whales. **"Shorter"** if in both readings the mean is as low in 5% of the turns or fewer, and it is below zero in Jordan Basin (the mean of its two seasons) and on the Eastern Coastal Shelf. **"Longer"** the other way round. **"Not shown"** otherwise. We give the difference of each season in any case.

**This is a weak test, and we know it before.** There are 1,419 tracks at the three, against 3,057 in the two seasons of the entrance, and few in autumn. In made-up seasons ([output](power-inside.txt)) "shorter" comes out in 2 to 5% if nothing is there, in 10 to 14% if the true change is -0.4 ms, and in 24 to 39% if it is -0.8 ms. So "not shown" will say little, and whether the season is one of the region or of the channel this cannot settle. We ask all the same, because the numbers with their scatter are worth more than none.

**Added on 30 December, after the count.** Both readings take spacings between 4.3 and 9 ms, the two ends not included. A track without one is left out of that reading, and a week needs three tracks in the reading at hand.
