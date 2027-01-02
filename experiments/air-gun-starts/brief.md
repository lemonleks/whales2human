# What you see and what we ask

Each picture shows 20 seconds of sound from one hydrophone on the sea floor, 1,000 to 2,000 m deep. You are not told where and when it was recorded, why it was chosen, or what a program said. Do not try to find out, do not open any other file, and do not look for this project. Judge each picture by itself.

- **Above:** time in seconds against frequency, 1,000 to 4,000 Hz. Bright is loud
- **Below left:** the 24 loudest sounds of these 20 seconds one under the other, in the order of time, each from 8 ms before to 26 ms after its loudest moment, in the band of 2,000 to 3,800 Hz. Every sound is scaled to its own peak, so a piece of plain noise has 24 "sounds", too
- **Below right:** their mean

**Clicks of sperm whales** are strongest at 3 to 15 kHz, so only their lower part can be seen here: thin upright lines, mostly from 1,500 or 2,500 Hz up to the top of the picture. One whale clicks every 0.4 to 1.5 seconds, quite evenly, with an interval that changes slowly, and with a similar loudness from one click to the next. Several whales give several such rows at once. The end of a row can be a hum of clicks closer and closer together.

**What else is there:** wind and rain give broad noise without rows of lines. Ships give a steady hum with level lines, or noise that swells and fades. Shots of air guns are thuds every ten seconds or so, a second long and longer, brightest at the bottom of the picture. Dolphins and pilot whales whistle, curved lines, or click much faster than once in 0.4 s and with uneven loudness.

**Answer for every picture** one of three, exactly in these words: `row` (there is at least one row of clicks that you take for a sperm whale's), `none`, `cannot tell`.

Write the file that you are told, as CSV with the head `number,answer` and one line for each picture, the number without leading zeros. Nothing else goes into it.
