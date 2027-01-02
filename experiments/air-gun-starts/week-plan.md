# T-5446 · Does the day a week starts on matter?

2027-01-01 · @ignatnikitenko with OpenAI Codex. Exploratory audit.
I have seen [#5446](https://github.com/DenisSergeevitch/whales2human/pull/5446),
including its Sunday result, omitted weeks and station checks, and inspected
headers and first rows. Removing one week keeps every other boundary fixed.
A survey spanning Sunday could contribute to two groups where another
calendar would give one. I expect the corrected lower bound to stay positive
for **every** origin, including when the shallow control is regrouped.

Use exactly [these tables](week-inputs.sha256) at 62625bbfd from
[S2184E](../../SOURCES.md#s2184e-esrf-recordings-off-eastern-canada),
all the same starts at 13/15/17/19 and control 7, including overlap with
[#2565](../../discoveries/air-guns.md). One spent sample, no holdout,
learning, new detector, individual caller, listener, forecast or progress check.
No presence list or partial dates. Seasons inclusive UTC from
[the original grid](../air-gun-beat/air_gun_beat.py) are Aug 14–Nov 7 2015,
May 19–Nov 14 2016 and May 17–Jul 20 2017.

Copy [starts.py](starts.py) as follows. Take every starts-each row,
assign both sides to first_with date, even across midnight. Check loud counts
against minutes by station, date and 20-minute slot (floor minutes since midnight
divided by 20). Count nonempty whale >= sea + 14 dB for each place −6…5
and minute 0…10, divide each side by 66. For laid.csv count before and after
separately over places 0…5 by the same threshold. Stop on unmatched or
incomplete keys or failure to recover 355 starts and 23 controls.

For stn7 group by recorder and season on that same grid. Missing slots break
runs. Recode shots 0 with loud >13 to 2, bridge one or two consecutive 2s
between matching 0s or 1s to that value. Take six consecutive 0s followed by
0–3 twos then six 1s. Use date of first 1, mean whale/pieces on each
six-recording side, skip intervening twos.

Assign dates jointly across stations by floor((Gregorian ordinal + k)/7),
k=0…6, Jan 1 year 1 = 1. For each sample separately delete each occupied
week in turn. SE = sqrt((W−1)/W times sum of squared deviations of deletion
estimates from their mean). Require ≥10 control starts in ≥5 weeks else
inconclusive. Define D = mean after − 0.8 mean before, equal starts.
For corrected deep D multiply after by total laid before hits / after hits,
recomputed on each deletion. Report uncorrected D−2.24 SE and corrected
D−2.24 SE minus max(0, control D+2.24 SE) minus time correction.
Bound the latter from [published rounding](told.txt) by [0.025,0.035]
percentage points times exact deep loud before share divided by
[0.3515,0.3525]. Use extreme combinations. Hold Sunday control fixed as
a diagnostic. Failure if even the upper corrected margin is ≤0 for any
origin, inconclusive if rounding straddles zero. No rerun of the simulation
gate or claim about longer dependence. Verify by direct deletions versus
group totals. Run python3 -I experiments/air-gun-starts/weeks.py.
