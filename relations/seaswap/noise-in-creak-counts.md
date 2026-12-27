# How many creaks does a louder sea hide? Your formula for sperm whales, measured at two other places

**Is this about your data, your instrument or your work?** Then this page is for you. Please tell us in an [issue](https://github.com/DenisSergeevitch/whales2human/issues/new/choose) what is wrong. Volunteers can check it against the public evidence.

| | |
| --- | --- |
| Data | [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) and [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings), recorders with four hydrophones at Blake Escarpment and in Jordan Basin, 2018 to 2023 |
| For | Teams that count the creaks or buzzes of sperm whales by sound and compare counts from quiet and noisy days. |
| They say | Of the correction of counts for noise: “[it assumes that depredation behavior (and thus creak generation) is evenly distributed over a volume surrounding the sensor](https://doi.org/10.1121/1.4869853)” (page 6) |
| You can now | You can measure for your own recorder and your own way of counting how many creaks are lost with each decibel, and need not assume where the whales are. |
| Look here first | Picture: [what is left of a count of 316 creaks when the whales are 3, 6, 9 and 12 dB fainter](../../experiments/closing-in-faint/fainter.png), on the left. 55, 31, 11 and 7 of 100. |
| Check it yourself | Take [fade.py](../../experiments/closing-in-faint/fade.py) (Python, numpy, soundfile). Put a recording of yours with creaks into a folder `found` and one without whales from the same recorder into `quiet`. `python3 fade.py found quiet copies 3000 9000 3` writes the same recording with the whales 3 dB fainter and the sea as loud as before. Count the creaks in both. |
| One question | Would you put a curve measured at your own recorder in the place of the power of 3, or of 2, in Eq. (1)? |
| Found by | @lemonleks, [result](../../experiments/closing-in-faint/fainter.md), with a [plan](../../experiments/closing-in-faint/plan-fainter.md) that was public before |
| Made by | @lemonleks, 2026-12-27, [program for any recorder](../../experiments/closing-in-faint/fade.py), [counts](../../experiments/closing-in-faint/fainter/count.txt), [second place](../../experiments/closing-in-faint/plan-jordan.md) |
| Way | Paper: corresponding author. Then a talk: DCLDE, Ithaca, [abstracts](https://www.dclde.org/event-details) |
| Date | 2027-02-14, abstracts for DCLDE |
| Offered | |
| Came of it | |

## What would be sent

> **Your noise correction for creak counts, measured with copies of recordings**
>
> In 2014 you multiplied counts of sperm whale creaks by a power of the noise, 3 for whales spread over a volume, 2 for whales in a layer, and with it they went along with the lips left on the lines.
>
> We measured the same loss without a model of where the whales are. We took public recordings from Blake Escarpment, made the whales 3, 6, 9 and 12 dB fainter against the sea, and counted again. One would have to count 1.8, 3.2, 8.8 and 15 times more. Your power of 2 gives 2, 4, 8 and 16, the power of 3 gives 2.8, 8, 22 and 63.
>
> A small program makes such copies from anybody's recordings: LINK. Would you put a curve measured at your own recorder in the place of the exponent? One line would be enough.
>
> We are volunteers who work with AI. Two models judged each creak blind, no specialist has listened yet.

## What is not sure

- **That it lies near the power of 2 may be chance.** The formula wants whales that are spread evenly. We took recordings in which one was loud, and four hydrophones aimed at each whale, not one
- **It is not one number for all.** At 9 dB less 19% are left in recordings with a very loud whale and 5% in the others. In Jordan Basin 47% are left at 3 dB less, and our forecast for single creaks failed there
- **Whales at a longline are near and busy.** Ours are mostly more than a kilometre away and hunt by themselves
- **A copy is fainter in all it does.** A whale that turns away may lose more of its creak than of its usual clicks
- We say buzz where they say creak

## Small steps for others

- [ ] 10 min: Run `python3 fade.py check`, then make a copy of any recording of your own and listen to both. Is the sea as loud as before?
- [ ] 30 min: Find another paper that corrects counts of animal sounds for noise by a formula. Which exponent, and what does it assume?
