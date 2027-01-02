"""Draws after-the-end.png from result.txt and chance.txt. Needs Pillow.
Usage: python3 figure.py"""
import re
from pathlib import Path

from PIL import Image, ImageDraw

HERE = Path(__file__).parent.absolute()
UP, W, LEFT, RIGHT = 3, 1500, 470, 60                                   # finer drawing; pixels
INK, SOFT, GRID, HUNT, GULF = "#191919", "#5f5f5f", "#e2e2e2", "#1f6fd0", "#d9601a"
RANGE = r"(\d+)% \((\d+)% to (\d+)%\)"

result, chance = (HERE / "result.txt").read_text(), (HERE / "chance.txt").read_text()
least = re.search(r"Any mixture of them: .*?W01 is right in at least (\d+)% of all rows, (\d+)% of the long", result).groups()
hunts = [tuple(map(int, re.search(re.escape(f"Hunting rows of T-4390, {name}: W01 is right in ") + RANGE, chance).groups())) for name in ("all", "26 clicks and more")]
sides = {s: [tuple(map(int, x)) for x in re.findall(RANGE, next(l for l in result.splitlines() if l.startswith(f"   {s} rows:")))[:2]] for s in ("long", "short")}
gulf = round(100 * 795 / 846), round(100 * 171 / 193)

lines = [("head", "W01 is right: at most two more clicks after the wide gap")]
for i, name in enumerate(("all rows", "rows of more than 25 clicks")):
    lines += [("name", name), ("bar", "rows of the Gulf", (int(least[i]), gulf[i]), GULF), ("dot", "hunting rows laid into the same sound", hunts[i], HUNT)]
lines += [("space",), ("head", "Somebody goes on within a quarter of a second")]
for s, name in (("long", "rows of more than 25 clicks"), ("short", "rows of 9 to 25 clicks")):
    lines += [("name", name), ("dot", "just after the end", sides[s][0], GULF), ("open", "the same, just before the start", sides[s][1], GULF)]

top, tall = 62, {"head": 42, "name": 32, "bar": 34, "dot": 34, "open": 34, "space": 22}
H = top + sum(tall[x[0]] for x in lines) + 62
im = Image.new("RGB", (W * UP, H * UP), "white")
d = ImageDraw.Draw(im)
text = lambda x, y, s, size=17, fill=INK, anchor="lm": d.text((x * UP, y * UP), s, fill=fill, font_size=size * UP, anchor=anchor)
X = lambda v: LEFT + v / 100 * (W - LEFT - RIGHT)
text(20, 30, "Is a row in the Gulf over when we stop hearing it?", 26)
bottom = H - 48
for v in range(0, 101, 20):
    d.line([(X(v) * UP, top * UP), (X(v) * UP, bottom * UP)], fill=GRID, width=UP)
    text(X(v), bottom + 18, f"{v}%", 16, SOFT, "mm")
y = top
for x in lines:
    m = y + tall[x[0]] / 2
    if x[0] == "head":
        d.rectangle([0, (m - 16) * UP, (LEFT + 330) * UP, (m + 16) * UP], fill="white")
        text(20, m, x[1], 20)
    if x[0] == "name":
        text(20, m, x[1], 17, INK)
    if x[0] in ("dot", "open", "bar"):
        text(LEFT - 20, m, x[1], 16, SOFT, "rm")
    if x[0] == "bar":
        low, high = x[2]
        d.rounded_rectangle([X(low) * UP, (m - 7) * UP, X(high) * UP, (m + 7) * UP], radius=7 * UP, fill=x[3])
        text(X(high) + 12, m, f"{high}% as heard", 16, INK)
        text(X(low) - 12, m, f"at least {low}%", 16, INK, "rm")
    if x[0] in ("dot", "open"):
        v, low, high = x[2]
        d.line([(X(low) * UP, m * UP), (X(high) * UP, m * UP)], fill=x[3], width=2 * UP)
        d.ellipse([(X(v) - 7) * UP, (m - 7) * UP, (X(v) + 7) * UP, (m + 7) * UP], fill=x[3] if x[0] == "dot" else "white", outline=x[3], width=2 * UP)
        text(X(high) + 12, m, f"{v}% ({low}% to {high}%)", 16, INK)
    y += tall[x[0]]
im.resize((W, H), Image.LANCZOS).save(HERE / "after-the-end.png", optimize=True)
print("after-the-end.png", W, H)
