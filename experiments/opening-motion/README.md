# T-3818 | Opening interval and subsequent movement

Exploratory reanalysis by @TeaOwl with Codex. See the [plan](plan.md),
[decision](../../theories/failed/opening-motion.md) and [output](result.txt).

## Replay

Use [S299R](../../SOURCES.md#s299r-regular-search-trains), Saana Isojunno
and colleagues (2021), [study](https://doi.org/10.1111/mms.12890).
Credit the 3S teams for fieldwork and authors for train annotations and
summaries. Obtain [Supplement_data.csv](https://github.com/Saana-I/MaskingIndicators/blob/e45445912aa1e1ed5793fa9ff62fbbcaf1c6232a/Supplement_data.csv)
outside the checkout. Redistribution terms unclear. The [parent reader](../paired-foraging-four/score.py)
checks SHA256 6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d.

From repo root with Python 3.14 run

~~~
python -m pip install numpy==2.5.5 pandas==3.1.2 scipy==1.18.1 scikit-learn==1.10.0
python -IB experiments/opening-motion/forecast.py ../Supplement_data.csv
~~~

Expect 114 and 177 main cases. Compare to result.txt to six decimals.
No manual labels. A second Codex instance rebuilt primary eligibility
from CSV and used augmented least squares to verify counts, errors and slopes.

## Selection and models

Use [#3818 clocks and decisions](../paired-foraging-four/decisions.md)
and its H1 selector. This gives H3 predictors plus A median and opening
without conditioning on a valid future median. Keep both directions.
Date 0 is 1 July 2017, date 1 is 5 July including continuation past midnight.
Use seconds since deployment plus UTC offsets, rounded to microseconds
for matching. That precision is computational only.

Use BP rows fully within the intersection of tag spans before either first
CAS/HPS/MPS. Reject tied starts or invalid durations. At the end of B's
regular train require a valid nonoverlapping immediate predecessor.
Take the latest A regular end 30 to 600 seconds old before quality checks.
Require first and median intervals from 0.20 to 2.50 seconds on both tags.
Only after constructing predictors inspect B's next mark. Require it
to start within 0 to 600 seconds and pass the same span and BP checks.
Of 2,236 B anchors, 474 reached parent scored status. Remove 181 buzzes
and two nonpositive or missing activity outcomes. See per-tag flow for
earlier exclusions including 11 invalid successors. Never skip to a later mark.

Predict natural log of positive finite odba_rms across that entire next
regular train. Own uses B end depth, mean vertical speed and pitch,
log(1 + activity), log duration, log(1 + preceding gap), log median and
log(first / median). Both adds A movement as for B, log duration,
log(1 + age) and log median. Cue adds A log(first / median).
Fit ridge penalty 10 with unpenalized intercept and population scaling
on the other date. Report mean absolute error, gain (both minus cue)
and cue coefficient per training SD. Persistence copies B log activity.

Refit on common panels for the second most recent A opening in the same
age range (keep latest histories) and for B's last regular activity
completed by A onset. Select each before validity checks. The latter
excludes the B anchor and uses later predictors retrospectively.
Quality requires at least five clicks and at most five per second in
regular marks passing the parent validity check. Shift A and its span
together for clock checks. Equal A and omission change test weights only.
Example indices start at zero within each full tag sorted stably by start.
