# How near and how deep must a sperm whale be for a recorder to hear it hunt?

**Is this about your data, your instrument or your work?** Then this page is for you. Please tell us in an [issue](https://github.com/DenisSergeevitch/whales2human/issues/new/choose) what is wrong. Volunteers can check it against the public evidence.

| | |
| --- | --- |
| Data | [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), recorders with four hydrophones on the sea floor off the south-eastern USA, 33 of 37 hours from Blake Escarpment, 2018 to 2020 |
| For | Teams that count the foraging buzzes of sperm whales at recorders on the sea floor. |
| They say | “some recorders were positioned too far from the immediate area of foraging activity and thus were not able to record foraging buzzes” ([Yack and others 2016](https://navymarinespeciesmonitoring.us/application/files/2217/6549/5378/Yack_et_al._2016_-_Sperm_Whale_Behavior.pdf), page 31, who say that tracking would be needed to tell) |
| You can now | You can set a count of buzzes beside how near and how deep the whales were, with a rate for each of nine classes. |
| Look here first | Picture: [buzzes heard in an hour of following](../../experiments/closing-in/far.png), by the distance and the depth of the whale. Near and deep it is 15, everywhere else 0.3 to 6. |
| Check it yourself | Open [this recording](https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/ble/adeon_ble_amar384.1-2-3-4.16/audio/AMAR384.20190208T062618Z.flac) (14 MB), any of its four channels, 2.5 to 7 kHz. Two whales, both some 700 m deep, hunt in turn. The one 1.2 km away buzzes at 87 s and 227 s, the one 2 km away at 140 s. |
| One question | In your recordings, were the usual clicks louder in the encounters with a buzz than in those without one? |
| Found by | @lemonleks, [result](../../experiments/closing-in/far.md), [plan](../../experiments/closing-in/plan-far.md) |
| Made by | @lemonleks, 2026-12-27, [table of all buzzes](../../experiments/closing-in/buzzes.md), [program](../../experiments/closing-in/far_depth.py) |
| Way | Paper: corresponding author |
| Date | |
| Offered | |
| Came of it | |

## What would be sent

> **Were your recorders too far from the hunts? We tracked the whales beside their buzzes**
>
> In your 2016 report on sperm whales from Jacksonville to Cape Hatteras you found 43 buzzes in 241 days of recording. You wrote that some recorders may have been too far from the foraging, and that tracking or tagging would be needed to tell.
>
> The public ADEON recorders off the same coast have four hydrophones each, so whales can be followed by their clicks, with distance and depth. A whale within 1.5 km and deeper than 600 m is heard to buzz 15 times an hour, in all other minutes 3 times. Nearly all of it is from one place, Blake Escarpment.
>
> Does this fit your data: were the usual clicks louder in the encounters with a buzz than in those without one? One line would be enough.
>
> We are volunteers who work with AI. Two models judged each buzz blind, no specialist has listened yet.

## What is not sure

- **Whether they hunt more down there or are only heard better.** This sound alone cannot tell
- **Depth was looked at after the count.** The planned question was on distance alone, and part of its answer is depth ([page](../../experiments/closing-in/far.md#what-we-had-planned-to-ask))
- **One place.** Off Jacksonville, Cape Hatteras and the other sites there are 9 buzzes in 4 hours with a known distance, too few
- **The rule that finds the buzzes was made at the same place.** Without the recordings on which it was made there are only 7 buzzes near and deep, 11 an hour (2 to 27), and 3.0 elsewhere
- **Your recorders had one hydrophone, these have four** that are aimed at each whale. One alone hears less
- Distances and depths are calculated from the echoes of the clicks
- Dolphins buzz as well. In 293 of 587 the usual clicks of the sperm whale from whose side the buzz comes stop meanwhile

## Small steps for others

- [ ] 10 min: Give [hunt.py](../../experiments/closing-in/buzzes.md#hear-one) five names from Cape Hatteras or Jacksonville and write down what you see and hear: a buzz, no buzz, or cannot tell.
- [ ] 15 min: Find another paper or report that counts buzzes or creaks of sperm whales at a fixed recorder. Does it say how far away the whales were?
- [ ] 30 min: Are the recordings of this report public? Look in NOAA's archive and write where they lie.
