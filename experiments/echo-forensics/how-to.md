# How to use the echo program

Documentation of [the program](tool/README.md) of T-3791, for a person who wants to use it. Nothing here has to be run.

An echo is a second look at the same whale. One echo gives one equation, and depth and distance are two unknowns. So the work is to find out what else is known. Never give a depth from an echo line alone.

## 1. Name the recorder

| Recorder | What the surface echo gives |
| --- | --- |
| On the calling whale (tag) | The depth of the tag, and so of the caller: `tag` |
| On another whale | Only a least depth, for the tag and for the caller: at most the shallower of the two. The delay does not say whose depth it is. Of 16 such clips it was within 3% of the depth of the tag in 10 and too shallow in 6, down to less than half |
| On the seabed, depth known | A curve of places: `track`, then add a fact |
| Near the seabed, 1,300 m or deeper, 48 kHz, height over the seabed known to 1 m, minutes of clicking | Distance and depth from two echoes: `ear`, the way of @Tenischev (T-3251). Not on landers 400 to 870 m deep: as a group the late copies there do not shift between two heights as a seabed copy must, and where they come from is open ([T-4254](https://github.com/DenisSergeevitch/whales2human/pull/4254)) |
| Any, 96 kHz or more, groups of 6 or more hunting clicks | Something at one delay of 2.5 to 9.5 ms, as the head of a large whale would give: `head`. A slow bounce or the frame of the recorder can do that, too. No pass says nothing |
| Deep, a loud ship passing, bearing known | The distance of the SHIP, not proven: `ship`. [Two of four fresh ships were heard and none passed](../../theories/current/echo-toolbox.md) |
| Three microphones, one clock, places known, seabed map good | The place of each clicking whale: `place` |
| Near the surface (boat, towed) | An angle at best, no depth |
| Place or depth unknown | Only whether there is an echo |

## 2. Is there an echo?

    echo-forensics check < calls.txt

In: `sound-file id t1 t2 ...`, one call per row, one collection at a time. Put tabs around a file name with spaces. Out: one word per call, then the control of the collection.

| Word | Meaning |
| --- | --- |
| `echo` | something follows the clicks at one delay, and none of the traps below explains it |
| `undecided` | no echo found, which is **not** "no echo". The normal answer: of 3,341 calls in collections with good controls 19 had one |
| `tail` | the delay is 45 ms or less: the click's own end |
| `next-click` | the delay is a gap of the call, and nothing follows where no click of the call does |
| `not-in-sound` | the listed clicks are not in this sound: wrong file, wrong clock or a trimmed copy |
| `no-verdict` | the control of the collection failed: use none of its calls |

What it does for you, and why:

- **Looks 4 s before and after each call.** If more than 2% of those looks find an "echo", or there are under 50, the collection gets no verdict.
- **Corrects for many calls** (5% false discovery) inside the collection. So do not feed it calls one by one, and do not mix collections.
- **Checks the clicks are there.** We nearly reported 20 echoes at exactly 1.000 s that were the calls themselves: our working copy had a second of silence in front.

What it cannot do for you:

- The same round delay in every call is a fault of the file or a machine, not water.
- `upto=` should be a little over 2 x recorder depth / 1.5, in ms (1,500 if not given).
- A smooth change of delay from call to call is stronger evidence than one strong echo.
- An "echo" at 46 to 60 ms may still be a long tail. Look at it.

`call` does the search alone, with every setting open and no trap checked.

## 2b. Is a click of a call only an echo?

    echo-forensics mark SOUND < groups.txt

A steady clicker and its echo look like a call with uneven gaps. Look here before naming a rhythm. In: `id t1 t2 ...`. Out: which clicks copy an earlier one, and how often chance does the same.

- Where the origin of a peak was known, 71 of 87 marked clicks were echoes. Another 118 marked clicks have no known origin, so this is a reason to look and no proof ([T-4250](https://github.com/DenisSergeevitch/whales2human/pull/4250), with a check by @abarsegov).
- **Unmarked is not proven to be a click:** the rule finds one echo in four.

For steady clicking use `verdict` on a table of clicks. "Undecided" is the normal answer with many whales.

## 3. Where was the whale?

    echo-forensics track depth=880 water=water.txt [seabed=seabed.txt] far=8000 < track.txt

Add facts in this order. The numbers are from real whales.

1. **Water of the place and month**, always (`tool/water.py LAT LON MONTH`). One speed of sound misses distant echoes by 20 to 60 ms.
2. **Angle of the click** (two microphones a known way apart): `angle=12:2`. Depth range from 770 m to 110 m on 45 tracks.
3. **Distance** (second recorder, ship, sighting): `range=2000:200`.
4. **Usual depth of such whales**: `depth=700:250`. It narrows a lot, but it is a habit and not a measurement. Say so every time.
5. **Seabed bounce**, only if its delay moves as the seabed map says. If moving it by 10 minutes fits as well, leave it out.
6. **Seabed map** (`tool/seabed_map.py LAT LON`): matters for bounces. It does not give a direction. Compare its depth at the recorder with yours first. The program looks only along the straight line between whale and recorder; next to a canyon a bounce from the side can come up to 30 ms earlier (Monterey, 24 directions, worst case).

Read `limits`. The 5/50/95% columns assume that all places are equally likely, and missed real whales.
`surface` below .9 means that the echo may have come by the seabed. Then give both answers.
"Nothing fits" means a wrong depth, a `far` too small, or a wrong fact. Do not widen errors until it fits.

## 3b. Three microphones over a known seabed

    echo-forensics place MICS seabed=FILE speed=1472

The strongest way we have, if three microphones share one clock, their places are known to a few metres and the seabed map is good. The program finds the clicks, sorts them into whales by itself, and gives each whale's place three times: from the arrival times alone, with the echoes, and with the sound just **before** the clicks, where no echo can be (the control).

- **Read the note of each row.** If the control moves the place just as far as the echoes do, the echoes tell nothing there. `EDGE`: the whale may be outside, raise `half=`.
- A place is not a whale's name: several rows can be one whale. It gives no depth.
- Exactly three. **Two are not enough:** over a flat seabed they cannot tell the two sides of their line apart, and our second test with two did not pass.
- Have a fourth? Leave each one out in turn and compare. That is the best check there is.
- Tested in one fjord system in Norway, on two dates, microphones 600 to 1,100 m apart and 10 to 20 m deep, water 200 to 400 m ([T-4611](https://github.com/DenisSergeevitch/whales2human/pull/4611)). Elsewhere it is a first try.

## 4. Say it right

- A delay that grows means going down **or** coming nearer: depth and distance change together. @Tenischev compared the sign with whales whose place was known, on two days in the Bahamas: from depth and distance together it was right in 25 of 25 separate pieces of one whale and in 22 of 26 of four others, from depth alone in 18 of 20 and 21 of 27. From .3 ms per second on, the depth goes that way in 10 of 11 pieces and in 20 of 25 lines. All looked at afterwards. On far microphones do not read up or down from it: 9 of 15 right on landers, 4 of 9 without the largest day. Turning the sound upside down does not check a surface echo, it is blind to it.
- Write the limits, the facts used and what each one rests on.
- A late copy at a fixed delay is an echo until shown otherwise. Never count it as a second whale or as an answer.
- Candidates stay candidates. This tool confirms no species and no call.
- A trend of the delay on a tag is its wearer going down or up only if the wearer calls. If another whale calls, either of the two can have moved: we saw the delay grow while the tag was rising.
- Report failed controls, and calls without an echo, beside the ones found.
