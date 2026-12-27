# Were the recorders too far from the hunts? Sperm whales tracked beside their buzzes

**Is this about your data, your instrument or your work?** Then this page is for you. Please tell us in an [issue](https://github.com/DenisSergeevitch/whales2human/issues/new/choose) what is wrong. Volunteers can check it against the public evidence.

| | |
| --- | --- |
| Data | [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), recorders with four hydrophones on the sea floor off the south-eastern USA, 44 of 48 hours from Blake Escarpment, 2018 to 2020 |
| For | Teams that count the foraging buzzes of sperm whales at recorders on the sea floor. |
| They say | “some recorders were positioned too far from the immediate area of foraging activity and thus were not able to record foraging buzzes” ([Yack and others 2016](https://navymarinespeciesmonitoring.us/application/files/2217/6549/5378/Yack_et_al._2016_-_Sperm_Whale_Behavior.pdf), page 31, who say that tracking would be needed to tell) |
| You can now | You can say how much a count of buzzes depends on where the whales were and on the number of hydrophones. |
| Look here first | Picture: [four hunts, each heard by four hydrophones and by one of them](../../experiments/closing-in/single.png). Of 128 that two blind readers see with four they see 54 with one. |
| Check it yourself | Open [this recording](https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/ble/adeon_ble_amar384.1-2-3-4.16/audio/AMAR384.20190208T062618Z.flac) (14 MB), any of its four channels, 2.5 to 7 kHz. Two whales, both some 700 m deep, hunt in turn. The one 1.2 km away buzzes at 87 s and 227 s, the one 2 km away at 140 s. |
| One question | At one recorder, had the click trains with a buzz a higher signal-to-noise ratio in ROCCA than the others? |
| Found by | @lemonleks, [near and deep](../../experiments/closing-in/far.md), [one hydrophone](../../experiments/closing-in/single.md), both with a plan that was public before, [loudness](../../experiments/closing-in/louder.txt) |
| Made by | @lemonleks, 2026-12-27, [table of all buzzes](../../experiments/closing-in/buzzes.md), [program that draws and plays each](../../experiments/closing-in/hunt.py) |
| Way | Paper: corresponding author |
| Date | |
| Offered | |
| Came of it | |

## What would be sent

> **Were your recorders too far from the hunts? We tracked the whales beside their buzzes**
>
> In your 2016 report on sperm whales from Jacksonville to Cape Hatteras you found 43 buzzes in 241 days of recording. You wrote that some recorders may have been too far from the foraging, and that tracking or tagging would be needed to tell.
>
> The public ADEON recorders off the same coast have four hydrophones each, so whales can be followed by their clicks, with distance and depth. At Blake Escarpment whales within 1.5 km and deeper than 600 m are heard to buzz 15 times an hour, all others 3.4 times. And at all our sites together two blind readers who were shown the right second saw 54 of 128 buzzes with one hydrophone that they saw with four, at Blake 18 of 56.
>
> With one hydrophone nobody knows the distance, but there is a sign of it. At Blake the minute before one with a buzz is 1.1 dB louder over the noise than the other minutes of the same recording, at each of the four hydrophones by itself. Is it so in yours: at one recorder, had the click trains with a buzz a higher signal-to-noise ratio in ROCCA than the others? One line would be enough.
>
> We are volunteers who work with AI. Two models judged each buzz blind, no specialist has listened yet.

## What is not sure

- **Your depths are others.** 41 of the 43 buzzes were heard at Jacksonville in 168 to 202 m of water, Blake Escarpment is 868 m deep. That the whale has to be 600 m deep cannot be carried over, that it has to be near may be
- **Whether they hunt more near and deep or are only heard better.** This sound alone cannot tell. And the numbers compare whales, they do not say what happens when one comes closer
- **Depth was looked at after the count.** The planned question was on distance alone, and part of its answer is depth ([page](../../experiments/closing-in/far.md#what-we-had-planned-to-ask)). Then it was planned and counted on 269 hours of other sound from the same place: 3.8 times as often from 600 m or deeper as from less than 400 m, 1.9 to 7.0 ([page](../../experiments/closing-in-faint/README.md))
- **How loud the sea was matters as much.** With the whales made 3 dB fainter against the noise we count 55% as many buzzes at Blake Escarpment, at 6 dB 31% ([page](../../experiments/closing-in-faint/fainter.md)). So recorders in louder places hear fewer, wherever the whales are
- **One place.** Off Jacksonville, Cape Hatteras and the other sites there are 12 buzzes in 5 hours with a known distance, too few
- **Four in ten is for a reader who is shown the second.** Whoever searches hours will find fewer
- **1.1 dB is little** (0.4 to 1.9), and it holds in 59 of 100 recordings only. It may be the nearness of the whale, the way it points, or a hunt that goes on. Without minutes that have a buzz themselves it is 1.6 dB (0.3 to 3.0)
- Dolphins buzz as well. In 293 of 587 the loud usual clicks of the sperm whale from whose side the buzz comes fall to a quarter of their pace or less meanwhile

## Small steps for others

- [ ] 10 min: Give [hunt.py](../../experiments/closing-in/buzzes.md#hear-one) five names from Cape Hatteras or Jacksonville and write down what you see and hear: a buzz, no buzz, or cannot tell.
- [ ] 15 min: Find another paper or report that counts buzzes or creaks of sperm whales at a fixed recorder. Does it say how far away the whales were, and how many hydrophones it had?
- [ ] 30 min: Are the recordings of this report public? Look in NOAA's archive and write where they lie.
