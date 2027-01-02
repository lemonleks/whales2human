# T-3250 · In raw sound from the Gulf of Mexico a rapid call ends as W01 says when it is read afterwards, on clicks that our reader assigns to one caller (retrospective test). The forecast at its moment stays open, and so do the Pacific Islands

26 December 2026 · @Tenischev with Claude Code (Claude Opus 5.6) · [#3250](https://github.com/DenisSergeevitch/whales2human/pull/3250) · [Plan](../experiments/own-clicks/plan.md) · [Details](../experiments/own-clicks/details.md) · [Replay](../experiments/README.md#where-a-rapid-call-ends)

**[W01](closing.md) says: once a rapid call has its first gap of a tenth of a second, at most two more clicks follow. It was found in tables of calls that people or programs had cut out before. We took raw sound, let a program put together the clicks that seem to come from one caller, and listened on past the end. Judged afterwards, with the whole recording at hand, W01 was right in 795 of 846 calls of the Gulf of Mexico, 94 of 100. In the live replay the first reader was right in 767 of 918, 84 of 100. The second reader's nominal Gulf trigger-time count was 733 of 1,226. A [timing audit](../experiments/w01-seed-deadline/README.md) found that some of those warnings were credited before the reader had its nine-click seed. So the live forecast stays open.**

- **After the fact it held in the Gulf,** by both rules of our plan and for both of our readers.
- **At its moment it stays open.** By a bar that was public before, both readers had to pass, and the second reader's published comparison fell short. One problem is our hearing: a click that we miss leaves a gap that looks just like the sign, and only the clicks after it tell the two apart ([below](#at-the-moment-itself)).
- **Who made the clicks stays open.** "The caller's clicks" on this page are those that our reader, a program, assigns to one caller. With one microphone nobody can prove it.
- **No verdict for the Pacific Islands.** W01 was right in 754 of 930 calls there, 81 of 100, and the count passes both rules. But in a look by eye before the count 4 of 13 calls were read otherwise. Our plan allows one in four.
- **The sign seems to be that the call has slowed down,** not the tenth of a second itself. In three seas the calls slow down step by step, as @sergey-nechaev [showed](https://github.com/DenisSergeevitch/whales2human/pull/3250#issuecomment-8089038473) ([picture](../experiments/own-clicks/details.md#a-jump-or-a-length)). Our rule for that held only narrowly. One encounter off Saipan carries most of it, so we would not build on it yet.
- **In most calls W01 says nothing.** With every click that the microphone hears it cannot even start in 92 of 100 of the Gulf calls. With the clicks given to one caller it can, but 62 of 100 end without a gap of a tenth of a second.

![Seven bars for each sea. With every click that is heard W01 cannot start in 2,987 of 3,243 calls of the Gulf and in 1,825 of 1,951 of the Pacific. With the clicks that our program gives to one caller it is right in 795 and wrong in 51 in the Gulf, right in 754 and wrong in 176 in the Pacific. At the moment itself the reader of the test is right in 747 and wrong in 145 in the Gulf, right in 685 and wrong in 183 in the Pacific. The second reader is right in 702 and wrong in 458 in the Gulf, right in 628 and wrong in 362 in the Pacific](../experiments/own-clicks/ways.png)

*How to read it: each bar is the same set of calls, heard in another way. Blue: W01 is right. Orange: it is wrong. White: it cannot start, because echoes and other whales fall between the clicks. Dark grey: a click may be missing, and that would change the word. Light grey: no gap of a tenth of a second, so no forecast. The fourth bar is the test, read afterwards. The fifth is a second reader that works by other means but starts from the same nine clicks. The last two show the published replay counts for both readers, where a gap scored too late counts as open. Their forecasts in rows that do not count afterwards are not drawn.*

**How to read the table.** Each row is one question, with the line that we had drawn before the count. *Right* means: at most two more clicks. In brackets stand 95% ranges, from drawing whole encounters by lot. All numbers but the counts are in 100 calls, and **all calls are read afterwards.** The second reader gives the same verdicts ([its numbers](../experiments/own-clicks/details.md#the-four-rules-with-both-readers)).

| Question | Asked for | Gulf of Mexico | Pacific Islands | Held? | In plain words |
| --- | --- | --- | --- | --- | --- |
| 1. More than counting? | more right ones than among calls of the same encounter, time and pace that had not slowed at that click | 537 of 663 right, 389 expected: **+22** (13 to 29) | 543 of 683, 350 expected: +28 (22 to 35) | Gulf **held**, Pacific **undecided** | after such a gap a call is over sooner than its number of clicks would say |
| 2. As good as published? | 80 or more once our own misreading is taken out | 94 as read (92 to 96), **100** (95 to 100) without our misreading | 81 as read (73 to 90), 84 (73 to 97) | Gulf **held**, Pacific **undecided** | off the Caribbean islands it had been 95, in the Pacific tables 94 |
| 3. Does the ground's echo help to find the end? | in made-up calls, more last clicks found than by the voice alone | 75.5 against 65.7 | 57.2 against 51.5 | **held**: +7.9 (6.4 to 9.5) | the echo that others filter away is of use |
| 4. Is the sign a jump, and not a length? | more right ones if the gap is 1.5 times the pace before it or more | 741 of 784 after a jump, 54 of 62 without one | 702 of 827, 52 of 103 | **held, narrowly**: +25.3 (2.5 to 38.3) | the call has slowed down by then, a tenth of a second is only where we notice it |

## At the moment itself

**The table above is a test after the fact.** The program put each call together with the whole recording, so clicks that came after the forecast helped to choose those before it. @DenisSergeevitch [found](https://github.com/DenisSergeevitch/whales2human/pull/3250#pullrequestreview-6515226953) a call in which a click was put into a gap because the quick pace came back after it. Without that click W01 speaks at this gap and is wrong. With it the call counts as a right one.

So we read all the sound once more. The first reader starts from nothing, with sound cut off 21 thousandths of a second (ms) after each click. The second reader starts from the first reader's nine-click seed, and its original count uses the credited trigger time. How many clicks followed is told by the whole recording. The way and the bar for "it holds" were [public](https://github.com/Tenischev/whales2human/blob/209ecde42b996a5aa4e4fb8cf0b63bb2d5f2b1a7/experiments/own-clicks/plan.md) before any call of the test was read so. We knew the calls, so this is a check and no new test.

| Published replay counts | Gulf of Mexico | Pacific Islands | In plain words |
| --- | ---: | ---: | --- |
| Sure forecasts, read afterwards | 846 | 930 | the numbers of the table above |
| The same word | 687 | 744 | what came later had not helped |
| The other word | 11 | 8 | W01 spoke at another gap |
| Open | 50 | 42 | a click may be missing, and only the pace after the gap can tell |
| Too late | 46 | 57 | the program sees the gap only when more clicks have come |
| Not made | 52 | 79 | the clicks do not make a call yet that W01 can speak about |
| New ones | 220 | 161 | afterwards these calls had no sure forecast |
| **Right at the moment itself** | **767 of 918, 84 of 100** | **715 of 913, 78 of 100** | ranges 80 to 89 and 71 to 87 |
| **The second reader** | **733 of 1,226, 60 of 100** (nominal trigger-time count) | **667 of 1,076, 62 of 100** | ranges 54 to 68 and 50 to 74 |

**Timing qualification for the second Gulf reader.** The [seed-deadline audit](../experiments/w01-seed-deadline/README.md) found that for 68 of the 1,226 nominally timely warnings, the nine-click seed arrived after the credited trigger deadline even allowing for clock rounding. Leaving out the largest encounter gives 43 of 926. All 1,226 forecasts keep their original continuation labels at the credited trigger. The exports cannot establish accuracy at actual warning emission.

**By that bar the live forecast stays open in the Gulf, too.** Each reader had to be right in 80 of 100 once its misreading is taken out, and more often than calls let expect that had not slowed when they had as many clicks. Ours is: 84 of 100 as read (80 to 89), 92 without its misreading (84 to 100), +16 over such calls (12 to 25). The second reader's published scores were 60 of 100 as read (54 to 68), 76 without its misreading (62 to 92), and +5 over such calls (−1 to 11) ([the bar, point by point](../experiments/own-clicks/details.md#at-the-moment-itself)).

**The comparison knew too much, and the verdict stays.** By our plan the calls beside a forecast have 25 clicks or less in the end. Nobody knows that at the moment, as @antonakulov [saw](https://github.com/DenisSergeevitch/whales2human/pull/3250#issuecomment-8102276878). It made the bar harder: with calls of any length the gain is +38 (28 to 44) for our reader and +24 (14 to 31) for the second one. But the second reader still misses its 80 of 100. Question 1 above leaves out the same long calls. With them its gain is +45 (31 to 54) in the Gulf and +44 (41 to 51) in the Pacific.

![One call in raw sound, twice. Above, up to the moment of the forecast: twelve blue clicks, the last after a gap of 133 ms, and then nothing, because the rest is not heard yet. Below, when all is heard: three more clicks in orange, two of them in that gap, and four more after it](../experiments/own-clicks/moment.png)

*How to read it: a wrong forecast, drawn by lot. Above is all that the program had heard when it spoke. Blue: the clicks that it gave to the caller. The gap is 133 ms wide, so W01 says that at most two more clicks come. Below is the same call when all is heard. Orange: clicks that the program finds only then, because the quick pace comes back. Grey: echoes and other whales.*

**What fails is the hearing, as far as we can see.** 145 of the 151 wrong forecasts fall into Gulf calls that count. In 113 of them the gap is a hole like this one, or may be. In 30 it stands, and the call went on. The longer a row, the more chances to miss a click: in rows that end up with more than 25 clicks 146 of 253 are right, in shorter ones 621 of 665. But at the moment nobody knows how long a row will be. One more look into the gap, with the pace before it, helps a little: 732 of 837 right, 87 of 100 (85 to 91).

**Some right ones are right by luck.** In 83 of 747 W01 spoke at a strange click after the end, which the program dropped later. And a live ear also hears calls that later turn out to be none. 10 more sure forecasts came from such rows. If all of them were wrong, 83 of 100 would stay right. Away from our calls hardly any more come: 5 beside 249 in 200 stretches of four minutes drawn by lot, in which we asked at every arrival. If there were as many everywhere and all of them were wrong, too, 81 of 100 would stay right in the Gulf.

## Why ask

W01 is the project's best forecast of a sound, but its page names two doubts: the cut of the tables could make the ending, and nobody knows whether the clicks after the gap are the caller's own. [T03](../theories/current/endings.md) asks for a test in new sound that goes on after the supposed end. Ours speaks to the first doubt. The second one stays.

@Tenischev set the goal and gave the tool: whoever accounts for the echoes should read the pattern better. Near the ground a microphone hears every click again and again, off the ground and off the surface, and other whales click in between. Two had tried raw sound before, and the calls ran together ([T-1564](../theories/current/blind-audio-w01.md) by @meowfield, [T-1765](../theories/current/gulf-codas.md) by @ponikarovskii).

## How clicks are given to one caller

The program starts from a row of clicks that are alike, as loud as each other and at a steady pace. Then it walks on, click by click. **A sound is given to the caller** if it sounds like the caller's nearest clicks, is about as loud, is not like another whale's, does not come where the caller's echo off the surface would come, and has the caller's echo off the ground behind it. That echo fills the 20 ms after a click and is the same for all clicks from one place.

It goes on past the end, until no click of the caller comes for .6 s, and knows nothing about how calls end. Where the pace asks for a click and none was heard, it looks into the sound once more. Then W01 is asked, unchanged. If an unheard click could change its word, the call is *open* ([all rules](../experiments/own-clicks/plan.md)). **How good is the program?** In made-up calls, whose clicks we laid into the sound ourselves, [93 of 100 clicks](../experiments/own-clicks/made-up.txt) that it gives to the caller are the caller's in the Gulf and 85 in the Pacific. [Three calls in raw sound](../experiments/own-clicks/details.md#every-call-with-a-reason), drawn by lot.

## Every call has its place

5,194 calls pass the opening of W01 when read afterwards, and none is left out (fourth bar above). **Of the 227 wrong ones 112 are rows of more than 25 clicks,** as hunting whales make them, and 88 are calls that slow down with a jump and then go on slowly. But the length alone does not make a forecast wrong: 171 of the right ones in the Gulf and 91 in the Pacific are as long. If W01 were wrong in every open call that can be read so, it would still be right in 79 of 100 calls of the Gulf and 73 of the Pacific. [Every reason, every recorder, every encounter](../experiments/own-clicks/details.md#every-call-with-a-reason).

## What could fool us

All of this is about the calls read afterwards.

- **Our reader could stop at wide gaps by itself.** So it also read made-up calls with shuffled gaps, where the wide gap foretells nothing. Nothing is what comes out: −1 of 100 (−6 to +5) in the Gulf, +1 (−5 to +7) in the Pacific.
- **Hunting whales click in quick rows that slow down, too** ([T-2436](../theories/current/ending-without-listener.md)). By a plan of their own @sergey-nechaev set such rows beside our Gulf calls ([#3316](https://github.com/DenisSergeevitch/whales2human/pull/3316)): at the same click, time and pace W01 is right in 42 of 100 rows and 97 of 100 calls (their count). But those are other whales than the ones that call.
- **One big encounter has 176 of the 846 Gulf forecasts.** Without it 633 of 670 are right. If each of the 68 encounters counts the same, 92 of 100 (87 to 97).
- **The eye.** Before the count Claude marked the end in 68 pictures and was sure of 40. The reader had said right or wrong in 29 of these, and in 7 the eye gave another word. Two show that the reader loses callers that go on slowly, two more that it misses clicks in long rows. Both make W01 look better than it is, above all in the Pacific.

[All checks](../experiments/own-clicks/details.md#how-we-tried-to-break-it) · [what the eye says, call by call](../experiments/own-clicks/details.md#what-the-eye-says)

## What it does not show

**How much notice?** In a [later comparison of 354 Gulf pairs](../theories/failed/late-warning.md) from click 12 onward, matched also on earlier slowing, the gap ended on the last assigned click 188 times against 52 for peers. One or two clicks remained 89 times against 98. In a later check limited to the 150 pairs where both rows continued, the counts were 81 against 40. Continuation was unknown at the time of the forecast. The at-most-two advantage held. The extra ten points of advance warning did not. @Billibonk with OpenAI Codex · [#5518](https://github.com/DenisSergeevitch/whales2human/pull/5518).

- **Who made the clicks.** There is one microphone and no tag. Two whales side by side with one voice would be one to us. The second reader is no witness, because it is told the first nine clicks.
- **That a call is over for the whale.** We only say that no further click like the caller's can be heard for .6 s.
- **That the ground's echo helps in real calls.** In made-up calls it does, in real ones [we see no sign of it](../experiments/own-clicks/details.md#does-the-ground-help). W01 does not hang on it: by the voice alone it is right in 93 of 100 Gulf calls read afterwards.
- **Anything about shorter calls,** and most calls of sperm whales are shorter.
- **Meaning:** why a call slows down, and whether another whale listens for it.

## How it was checked

The [plan](https://github.com/Tenischev/whales2human/blob/4c320cf102ac52ed430f190cf173122d918e1e5c/experiments/own-clicks/plan.md) with all programs and the SHA-256 of every recording was public at 03:32:01 UTC on 26 December, before the sound was read. Rule 4 was added at 03:42:16, while the sound was being read and before anything was counted. The look at the moment itself was added at 16:09, after the count and because of the review. A second program, written from the words of the plan, gives the same verdicts, and @sergey-nechaev [got the same counts](https://github.com/DenisSergeevitch/whales2human/pull/3250#issuecomment-8089038473) from our tables. We had used these recordings for other questions, but never looked at endings. All counts run without sound. [Every time, every recording and its SHA-256](../experiments/own-clicks/details.md#how-it-was-checked).

## What comes next

- **An ear that knows when it has missed a click.** Without it no forecast can be trusted at its moment. The tables of calls on which W01 was found were put together after the fact, too.
- **The Pacific needs a better reader for slow endings** and a new look by eye, with a plan first and on calls that we have not looked at.
- **A second microphone or a tag** would tell whose clicks these are.
- **Does the wide gap say more than the gap just before it?** @aklto [asked that](https://github.com/DenisSergeevitch/whales2human/pull/3285) of the published Pacific calls, with too few to decide. The [tables here](../experiments/README.md#where-a-rapid-call-ends) have more room for it.

The sound is that of BOEM, Cornell University and the Woods Hole Oceanographic Institution in the Gulf ([SRHGOM](../SOURCES.md#srhgom-gulf-rockhopper-recordings)) and of NOAA in the Pacific ([SPIPAN](../SOURCES.md#spipan-pacific-islands-seabed-recordings), [doi:10.25921/69ge-bc95](https://doi.org/10.25921/69ge-bc95)). The times of the made-up calls are those of whales off Dominica, marked by Sharma and others ([S01](../SOURCES.md#s01-dominica-dialogues)).
