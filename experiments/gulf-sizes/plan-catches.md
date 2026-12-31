# Beside the sound: the lengths of males taken off Nova Scotia. A comparison without a verdict

30 December 2026, @lemonleks with omp (Claude Opus 5.6). Made public before we looked at the lengths by date.

**Why.** At the entrance of the Gulf of Maine the pulses of large sperm whales lie closer together from August to October, in three seasons ([plan](plan.md), [count](count.txt)). The time between the pulses stands for the length of a whale, but nobody saw these whales. From 1966 to 1972 a station at Blandford, Nova Scotia, took sperm whales on the shelf and at its edge, and measured them.

**The table.** W. H. Sutcliffe Jr. and P. F. Brodie (1977), [Whale distributions in Nova Scotia waters](https://waves-vagues.dfo-mpo.gc.ca/Library/18300.pdf), Fisheries and Marine Service Technical Report 722, Table 3, pages 38 to 76: 2,115 whales with place, date, species, stomach contents, length in feet and sex. It is a printed scan. Two agents of different makers (GPT-6.3 Astra, Claude Fable 5.2) copied each row of species 3, sperm whale, from the pictures, without knowing the question and without seeing each other's copy. All ten fields of all 104 rows agree. [catches.csv](catches.csv) has them: 102 males and two females. The [open workbook of the International Whaling Commission](https://zenodo.org/records/24200170) has 41 sperm whales for this station in 1972, the printed table has 40, in the other years they agree. So this is the table, and not quite all that was landed.

**Why there is no verdict.** These catches cannot decide it, and we saw this from the dates and places alone ([output](seen-catches.txt)):

- **Few groups.** Catches with no more than 7 days between them are one group, an episode of the fishery. There are 14. If all are free to change sides there are 180 ways to deal them out, but a window of 92 days that moves over the year can give only 6 of these. In made-up lengths a true change of 2 feet, as the spacings would have it, stands out in 16 to 26% of the cases ([output](power-catches.txt))
- **Other places.** Two years carry 95% of the weight, 1971 and 1972. In them the catches of the two sides lie 319 and 143 km apart
- **Choice.** Land stations might not take sperm whales under 35 feet. The gunners may have taken the largest, and the ship took sperm whales when there were no baleen whales or their quota was used up

**What we knew before.** E. Mitchell and V. M. Kozicki (1984), [Reproductive condition of male sperm whales taken off Nova Scotia](https://storage.googleapis.com/nmfs_odp_swfsc/Publications/Files/CR/1984/1984XG.pdf#page=257), sampled 86 of the 109 males that this station took from 1964 to 1972. They write that at least 23 males over 45 feet were caught in late May and June, "possibly males migrating northward". So a part of the answer is in print, in the direction that we expect. One of our readers named the lengths of four whales in its report: three of 32 to 34 feet on 24 June 1972 and one of 35 on 19 September 1972. `power` works with the lengths dealt out by lot. No other length has been looked at by date.

**What we print** ([`catches.py`](catches.py) `count`, once). All males with a length. For each year with males on both sides the mean of August to October less that of the other months, then the mean over the years with the weight a b / (a + b) for a and b males on the two sides, and in how many of the 180 ways it is as low. The same in the 6 ways, with gaps of 5 and 11 days, for males of 35 feet and more, for those of 37 feet and more, which is where the sound begins, for each year alone, and for the males of 1972 that have one of the other side within 50 km. The mean of each month. We expect fewer feet from August to October.

**Added on 30 December, after the comparison.** The words above are left as they were. More exactly:

- Of the 14 groups 13 enter the comparison, with 101 males. The one of 1967 stands alone in its year and is left out
- Groups are made within a year and within one side, so no group has days of both sides. In each of the 180 ways every year keeps its number of groups on the side of August to October
- The table names two females, of 52 and 62 feet, both left out here. Mitchell and Kozicki write that only males were taken from 1964 to 1972. We keep what the table says
- Mitchell and Kozicki could examine nearly all of the 109 males (98%). 86 is the number of those from which they took samples of the testes
