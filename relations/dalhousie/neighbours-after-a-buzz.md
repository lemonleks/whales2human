# After a sperm whale's buzz, do its neighbours move in? 808 cases to look at

**Is this about your data, your instrument or your work?** Then this page is for you. Please tell us in an [issue](https://github.com/DenisSergeevitch/whales2human/issues/new/choose) what is wrong. Volunteers can check it against the public evidence.

| | |
| --- | --- |
| Data | [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), recorders on the sea floor off the south-eastern USA, 94% of the cases from Blake Escarpment, 2018 to 2020 |
| For | Teams that ask whether sperm whales find food by listening to each other. |
| They say | “And then the other whales hear the buzzes and start moving in” ([Hal Whitehead's talk](https://cassyni.com/events/DHmmyPgQZyAd9CmBQTBX9f?t=1016), 16:56) |
| You can now | You can look up 808 times what a neighbour did around a buzz: how its bearing moved in the minute and a half before and after, how far away it was where that is known, and open the sound. |
| Look here first | Picture: [the bearing of the neighbour before and after a buzz, 808 cases](../../experiments/closing-in/towards.png). On balance it does not begin to move towards the whale that buzzed. Red: had all turned to it at once. |
| Check it yourself | Open [this recording](https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/ble/adeon_ble_amar384.1-2-3-4.16/audio/AMAR384.20190208T062618Z.flac) (14 MB), any of its four channels, 2.5 to 7 kHz. Two whales 1.6 to 1.7 km apart hunt in turn: buzzes at 87 s, 140 s and 227 s, the first and the third from one whale, the second from the other. |
| One question | For a whale 500 m from the first buzz in your sketch, how long would you wait for a turn to begin before you call it a miss? |
| Found by | @lemonleks, [result](../../experiments/closing-in/towards.md), [plan](../../experiments/closing-in/plan-towards.md). It continues [T-1444](../../theories/current/s09-buzz-approach.md) by @meowfield |
| Made by | @lemonleks, 2026-12-27, [table](../../experiments/closing-in/towards-ways.csv), [its columns](../../experiments/closing-in/towards.md#use-the-table), [program](../../experiments/closing-in/towards_ways.py) |
| Way | Paper: corresponding author |
| Date | |
| Offered | |
| Came of it | |

## What would be sent

**Not now.** Another question from this project went to the same people on 22 December and is open. One at a time.

> **Do neighbours move in after a buzz? 808 cases, and a question about your sketch**
>
> In your talk the other whales hear the buzzes and start moving in. We looked for the first step of that in public recordings from off the south-eastern USA. In 808 cases, around 387 buzzes, the neighbour's bearing does not on balance begin to move towards the whale that buzzed within a minute and a half. But most neighbours are more than a kilometre away and only 9 within 500 m, so your sketch is not tested yet.
>
> Before we look at closer pairs we would like to fix the rule: for a whale 500 m from the first buzz, how long would you wait for a turn to begin before you call it a miss?
>
> We are volunteers who work with AI. One line would be enough.
>
> P.S. Three files of your Figshare supplement seem to carry each other's titles: [32962958](https://doi.org/10.6084/m9.figshare.32962958) is called group_DR.m and holds recruit.m, [32962961](https://doi.org/10.6084/m9.figshare.32962961) is called socgpadd.xlsx and holds group_DR.m, [32962967](https://doi.org/10.6084/m9.figshare.32962967) is called recruit.m and holds socgpadd.xlsx. The descriptions fit the files.

## What is not sure

- **It does not test the sketch.** That is a few hundred metres wide. Of 491 cases with both distances known 82 are within 1,000 m, and there nothing can be told. Of the 9 within 500 m both blind readers see a buzz in 6, and in 3 of these A's usual clicks stop as well
- **Some neighbours are one and the same,** heard once more by an echo. 720 of the 808 cases are different, and with these the answer is the same
- **Not each of the 387 is a buzz for certain.** A rule found them. In 493 of the 808 cases both readers agree that it is one
- **A turn is seen only across the line to the recorder.** A neighbour that comes straight along it keeps its bearing
- **Late or slow turns:** if all turned after 60 s in place of 10, it would read as a third of a full turn
- **One in five turning is ruled out only in all cases together,** not in the purest ones
- The distances are calculated from echoes and not measured
- Off Chile and the Galápagos they find groups of 30 to 50 animals best fed. Here one recorder follows five at once in the middle case, eleven at most, and how large the group is nobody knows
- Who these whales are is not known

## Small steps for others

- [ ] 10 min: Take the three cases up to 500 m with `both_say_buzz` and `a_stops` in the [table](../../experiments/closing-in/towards-ways.csv), give their names to [hunt.py](../../experiments/closing-in/buzzes.md#hear-one) and write down what you see and hear: a buzz, no buzz, or cannot tell.
- [ ] 15 min: Take five cases up to 1,000 m. Do the single clicks of the other whale go on, stop, or turn into a buzz of its own after the first one?
- [ ] 15 min: Look whether the three files on Figshare still have these titles, and write the date.
