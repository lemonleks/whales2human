# Plan: what does the rule say when a ship passes?

**What became of it, 30 December, 02:41 UTC: it cannot be done with 2018, and no mark was looked at.** In 320 days 164 ships with a radio came within 3 km of the hydrophone. Of 127 of them the reports do not show how they came and went, because 70 km from the coast the receivers on land hear a ship only now and then. 18 were slow, stayed or turned, and 4 had company. Fifteen passed alone. Eleven of these have all seven recordings, six of them in the months of the plan. Forty were asked ([`passages.csv`](passages.csv)). With gaps of an hour allowed and passages up to 5 km it would be 27. **So the question stays open.** It would take some five more years of ship reports, or ships that somebody has heard and not only seen by radio. The days that we read, with their checksums: [`archives.csv`](archives.csv).

*The plan as it was written:*

30 December 2026, @lemonleks. Written before any ship position near this station was opened. We have seen that the archive lists every day of 2018, and the size of two of them.

**Why.** [The table of all days off Oregon](https://github.com/DenisSergeevitch/whales2human/pull/5079) has 742 recordings that a program marks, because it found a regular train of clicks in them. Nobody knows how many are sperm whales. Ships are the nearest suspect. The program marked 9 of 20 recordings that a person had labelled with a ship, and a propeller can knock in a row. **Whoever sets this table beside ship tracks has to know this first.** If a passing ship adds marks by itself, "whales click more when ships pass" comes out of the table with no whale at all. If it takes marks away, the opposite does.

**The idea: the same hours, with and without the ship.** We take ships that pass the hydrophone and no other ship near them, and compare the five minutes of the passage with recordings an hour or more before and after it. So the season, the instrument and the time of day are nearly the same. The whales, the weather and the noise can change within three hours.

## The ships

Larger ships tell their place by radio (AIS). [MarineCadastre](https://hub.marinecadastre.gov/pages/vesseltraffic) (NOAA and BOEM, from the receivers of the U.S. Coast Guard) has it once a minute, a file for each day. [`ships.py`](ships.py) reads 15 February to 31 December 2018 and keeps what lies within 30 km of the station. Two reports of one ship are joined by a straight line if they are ten minutes apart or less and a ship can do it, 40 knots at most.

**A passage counts if**

- the ship comes within 3 km of the hydrophone, measured along the surface. The hydrophone lies 581 m deep
- its reports show how it comes from further than 10 km and how it goes out again on the other side, at 8 knots or more in the mean and nowhere under 6. If its reports end after that, we take it as gone
- no other ship with a radio is seen within 10 km from 95 minutes before to 95 minutes after, and this one does not come back in that time. The archive has all days that this touches
- OOI has the recording of the passage and the six that begin 90, 75 and 60 minutes before and after it. None of them lies on 25 June, when the hydrophone was changed

Of all these we draw 60 of March to July and 60 of September to December at random, one a day at most. If there are fewer, we take what there is.

## The count

Each of the seven recordings is read by the rule exactly as in the table. For a passage we take its mark, 1 or 0, less the mean of the two sides, the share of marks before and the share after, each with two answers or more. Then the mean over the passages, with a range of 95% from 10,000 drawings of passages within each half of the year.

- **"More marks while a ship passes"** if the mean is 10 points or more and the range lies above 0
- **"A rise of ten points or more is excluded"** if the range ends below 10 points. If all of it lies below 0, we say that the marks go down
- **Open** in every other case, and with fewer than 40 passages

**The verdict is also open if the noise did not rise.** The noise of the first minute from 3 to 8 kHz must be higher at the passage than in the middle of those beside it, in clearly more than half of the passages (two standard errors). Else the ships were perhaps not heard, or were not there.

Ten points are what we call a large change for whoever uses the table. It is no limit from nature: where 8% are marked, even 5 points more are a lot.

Tried on made-up passages (`python3 ships.py try`), 300 worlds of each kind:

| What the ship does | 120 passages | 50 passages |
| --- | --- | --- |
| Nothing | a rise is excluded in 87 to 100% | in 56 to 97% |
| Marks 5% of the recordings without a mark | mostly excluded or open, "more marks" in 3% | "more marks" in 9 to 11% |
| Marks 15% | "more marks" in 56 to 85%, a rise falsely excluded in 3% or less | in 44 to 76%, falsely excluded in 2% or less |
| Marks 30% | "more marks" in 100% | in 89 to 99% |
| Marks 15%, and hides 30% of those that were there | "more marks" in 3 to 67%, a rise excluded in up to 53% | in 6 to 56%, excluded in up to 22% |

The last line shows the weak side: a ship that adds marks and hides others can look as if it did nothing. **So we also tell, without a rule:**

- the marks at the passage in hours in which no recording beside it is marked, against a recording beside it whose five neighbours are not marked
- the marks and the knocking in each of the seven recordings, by the distance (up to 1, 2 and 3 km), by what the ship says that it is, by how much louder it got, in both halves of the year, and with one passage of each ship only
- the same for `with_spacing`, the repeated spacing inside the clicks

## What comes of it for the table

The answer stands on the page of the table, whichever it is. If the marks rise, the page says so before anything on seasons, and gives the numbers by distance. We have no passages beyond 3 km, so no safe distance comes out of this.

## What it cannot tell

- **Whether the other marks are sperm whales**
- **What makes the difference.** More marks can be the ship's own knocking, or whales that come with it. Fewer can be whales that fall silent or leave, or a ship that is louder than they are
- **Boats that fish.** They go slowly and stay for hours, so they have no passage here. Many small ones have no radio, and sperm whales [come to some for the catch](https://www.fisheries.noaa.gov/s3/2024-12/2023-sar-sperm-whale-CAORWA.pdf#page=3). They need a test of their own
- Other years and other instruments
- Ships are heard from further than 10 km. One that slows down there after the passage is still in the recordings beside it. That makes the difference smaller
