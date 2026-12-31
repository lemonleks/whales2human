# What you see and what we ask

Each picture shows 20 seconds of sound from one hydrophone, hung 400 to 475 m deep in the open ocean, where the sea floor lies at 4,200 m. You are not told when it was recorded, why it was chosen, or what a program said. Do not try to find out, do not open any other file, and do not look for this project. Judge each picture by itself.

- **Above:** time in seconds against frequency, 0 to 2,500 Hz. Bright is loud. The instrument is good up to about 2,000 Hz
- **Below left:** the 24 loudest sounds of these 20 seconds one under the other, in the order of time, each from 8 ms before to 26 ms after its loudest moment, in the band of 1,000 to 1,900 Hz. Every sound is scaled to its own peak, so a piece of plain noise has 24 "sounds", too
- **Below right:** their mean

**Clicks of sperm whales** are strongest at 3 to 15 kHz, so only their lower edge can be seen here: thin upright lines, mostly from 1,000 or 1,300 Hz up to the top of the picture. One whale clicks every 0.4 to 1.5 seconds, quite evenly, with an interval that changes slowly, and with a similar loudness from one click to the next. Several whales give several such rows at once. Below left a click may be followed by a second one, at the same distance in many of the sounds: an echo, or a further pulse of the click.

**What else is there:** wind and waves give broad noise without rows of lines. Ships give a steady hum with level lines, or noise that swells and fades. The calls of baleen whales lie mostly under 500 Hz. Most last for a second or longer, but a minke whale can make short pulses in a row, 0.3 to 0.8 s apart, for half a minute: each is a thump of 100 to 250 Hz, and close by it has an upright line above it. Dolphins whistle or click much faster than once in 0.4 s.

**Answer for every picture** one of three, exactly in these words: `row` (there is at least one row of clicks that you take for a sperm whale's), `none`, `cannot tell`.

Write the file that you are told, as CSV with the head `number,answer` and one line for each picture, the number without leading zeros. Nothing else goes into it.
