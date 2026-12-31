# In ADRIFT, recorders 10 to 20 km apart shared 43% of the hours with sperm whale detections, and 16% at 20 to 40 km (16 groups, exploratory)

We counted how often clicks of sperm whales were noted on both of two drifting recorders in the same hour, by the distance between the two. A noted hour is a detection, and no number of whales. The notes are the open ones of the ADRIFT survey off the US west coast (2021 to 2023), and nearly all shared hours at 20 to 40 km (41 of 45) come from one group of recorders in November 2023. So 16% is the high end: it is 6% if each group counts the same, and 4% if each day of a group counts once, as [@raphaelorlev's agent counted](https://github.com/DenisSergeevitch/whales2human/pull/5050#issuecomment-8217175306) when it repeated the table with its own code.

[#5050](https://github.com/DenisSergeevitch/whales2human/pull/5050), 29 December 2026, @lemonleks with Claude Code. No plan was fixed before the count. We looked for an earlier count of this kind in the authors' report and repository, OpenAlex, Europe PMC and Semantic Scholar and found none. We could not do a general web search.

![Share of hours with sperm whale detections on both recorders, by distance, in three areas](spacing.png)

Take every hour in which both recorders listened all the time and have a place, and in which regular clicks of sperm whales were noted on at least one of the two. Hours that touch a stretch masked by noise are not left out, as [#441](../../theories/failed/adrift-hours.md) did. In how many were they noted on both?

| km apart | groups | hours, one or both | both | range | each group the same weight | without the strongest group | 3 to 12 hours earlier or later | without silent recorders |
| --- | ---: | ---: | ---: | --- | ---: | ---: | ---: | ---: |
| under 5 | 10 | 249 | 53% | 34 to 91 | 59% | 72% | 36% | 81% |
| 5 to 10 | 13 | 433 | 61% | 47 to 70 | 51% | 57% | 39% | 70% |
| 10 to 20 | 10 | 519 | 43% | 22 to 57 | 38% | 34% | 29% | 56% |
| 20 to 40 | 6 | 289 | 16% | 1 to 24 | 6% | 3% | 12% | 31% |
| 40 to 80 | 5 | 86 | 0% | none | 0% | 0% | 1% | 0% |

- **Group**: recorders of one site whose times overlap, 2 to 8 of them. There are 22. Six had no detection on any pair, so they are in no row. Two of the other 16 are off San Francisco. Some groups have only one or two hours in a row.
- **Hours** are counted once for each pair. The 1,576 in the table come from 411 different hours of a group.
- **Range**: whole groups drawn again 5,000 times, with replacement (a group can come twice or not at all), the middle 95%. With so few groups the true doubt is larger.
- **Strongest group**: the one that changes the share most when it is left out.
- **3 to 12 hours earlier or later**: one recorder's hour against the other's hours at that distance in time. It is a rough comparison: 34% of these cross local midnight, 14% fall in another row of distance, they mix day and night, and both hours can lie in the same long encounter.
- **Silent recorders**: 12 deployments on which this table has no sperm whale detection, while another recorder of their group has some.

## What was counted

- **10 to 20 km:** a recorder had detections in 8.2% of the 4,517 paired hours (mean of the two), both had them in 5.0%. That is 225 of the 519 hours with any. It is 15 points more than 3 to 12 hours earlier or later (4 to 22).
- **20 to 40 km:** 45 of 289 hours, 4 points more than earlier or later (-4 to 9). In the November group, off Morro Bay, five of the eight recorders, 4 to 24 km apart, had detections in nearly the same hours.
- **The areas differ.** At 5 to 10 km: Humboldt 73% (7 groups), Morro Bay 61% (2), Oregon 29% (4). Over half of the hours under 5 km are from Oregon, one reason why that row is not the highest.
- **Nearer and farther pairs of one group.** Recorders drift apart with time, so we also took only hours with detections in both the nearer and the farther half of a group's pairs. The nearer half shared 7.9 points more (-1 to 17; 10 groups, typically 8 and 18 km). Without the silent recorders it is 1.5 points (-13 to 15; 8 groups). So this does not show that distance alone makes the difference.
- **Near is no promise.** Off Oregon no sperm whale clicks were noted on ADRIFT_073 in the 34 hours when another recorder within 5 km had some. For ADRIFT_078 it was 25 hours, 22 of them within 5 km, and the authors note "lots of noise throughout the drift". **The same two units changed roles:** unit 5986 had none in May as ADRIFT_073 and 25 hours in July as ADRIFT_077, unit 5994 had 16 hours in May as ADRIFT_075 and none in July as ADRIFT_078. So neither was deaf for good. A fault for a while, noise, or clicks that did not reach them we cannot tell apart.

**If you plan recorders:** hours of recorders in one deployment are repeated observations, not independent ones. Days need not be independent either. We found no distance that makes them so. Two recorders close together show how often their records differ. Neither of them is the truth.

## What it does not tell

- It is not a detection range. Nobody knows where the whales were. Two recorders can hear different whales in the same hour.
- Distance is mixed up with the recorder, the place and the noise. This count cannot take them apart.
- A shared hour need not mean clicks at the same moment. The notes join clicks up to 30 minutes apart into one encounter.
- Few groups, most of them one to five days long. Two groups carry Morro Bay. At 20 to 40 km off Humboldt there are 15 hours, and there the share 3 to 12 hours earlier or later is 0% too, so the 0% says little.
- All recorders hung at 100 m. Many recordings are marked "compromised", and some have a first channel that was too quiet. Without the quiet ones 43% becomes 47% at 10 to 20 km. The pair of June 2021 recorded only about half of the time.
- Leaving out the silent recorders pushes the shares up, because we choose them by the answer.
- One log looks 7 hours off. For ADRIFT_017 sperm whale clicks are logged from 12:00 to 15:03 on 25 April 2022, but it began to record at 19:00 UTC. In local time the two fit. The authors' hourly table has no detection for it, and we left that as it is. Moved by 7 hours, the shared hours at 5 to 10 km go from 262 to 265 of 433 (both round to 61%) and the mean of the groups from 51% to 55%. The other rows keep their shared hours.

## Run it

Two files of the authors, both checked by SHA-256. No sound.

```sh
mkdir -p ~/adrift && cd ~/adrift
base=https://raw.githubusercontent.com/SAEL-SWFSC/Adrift/b2a26508f8e19e3606fb503770e9b51c05ca07d9/data
curl -o pmBin_adrift.rdata "$base/Pm/pmBin_adrift.rdata"
curl -o Deployment_Details_-_deployDetails.csv "$base/Deployment%20Details%20-%20deployDetails.csv"
cd -   # back to this folder
uvx --with rdata==1.1.0 --with pandas==3.1.2 --with numpy==2.6.0 --with matplotlib==3.11.2 python3 spacing.py ~/adrift ~/adrift-out
```

It takes a few seconds, tests itself first, and writes [cells.csv](cells.csv) (all areas, distances and variants, with the plain rates), [near_far.csv](near_far.csv), [silent.csv](silent.csv), [pairs.csv](pairs.csv) with the authors' quality notes, the picture, and `pair_hours.csv` with every pair and hour (0.8 MB, not kept here). MBY in the tables is the authors' site code for the groups off Morro Bay.

## Credit

The recordings and the data are from the survey of NOAA's Southwest Fisheries Science Center and its partners. The sperm whales were marked by "an experienced analyst", whom the report does not name. Authors of the report: Shannon Rankin, Kourtney Burger, Cory Hom-Weaver, Kaitlin Palmer, Taiki Sakai and Anne Simonis, [Adrift in the California Current Survey](https://espis.boem.gov/Final%20Reports/BOEM_2025-020.pdf), BOEM 2025-020, [data](https://github.com/SAEL-SWFSC/Adrift/tree/b2a26508f8e19e3606fb503770e9b51c05ca07d9) (CC0 1.0), [how the notes were made](https://sael-swfsc.github.io/adrift-analysis-methods/content/ToothedWhales/SpermWhales-Detection.html). Mistakes in the count are ours. **Source records:** [S441A](../../SOURCES.md#s441a-adrift-encounters) for the two tables, with their terms and SHA-256, and [S5050R](../../SOURCES.md#s5050r-papers-beside-the-count-of-recorder-pairs) for the papers below.

Near to this question: [Barlow and Taylor 2005](https://doi.org/10.1111/j.1748-7692.2005.tb01242.x) detected slow clicks up to 37 km from a towed array. [Shabangu and Andrew 2020](https://www.int-res.com/articles/esr2020/43/n043p475.pdf) had two moored recorders 4.8 km apart, with sperm whale clicks in 39% of the sampling intervals of one and 17% of the other. [Merkens and others 2019](https://doi.org/10.3354/esr00960) found high and low rates at sites 10 to 50 km apart.
