"""Plot the gains from averaging each remaining weight from four29.txt."""
import math
from pathlib import Path


def plot(lines):
    labels = [str(i) for i in range(1, 31)]+["mean"]
    rows = [line.split() for line in lines]
    tests = {r[0]: r[-1] for r in rows if len(r) == 7 and r[0] in labels}
    if list(tests) != labels:
        raise ValueError("expected 30 fits and their mean")

    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1180" height="1284" viewBox="0 0 1180 1284" role="img">',
           '<title>Averaging both weights compared with averaging just one</title>',
           '<desc>Lines show simultaneous 95% intervals. Positive differences favor the average. '
           'The final column reports the joint prediction. See four29.txt for exact scores.</desc>',
           '<rect width="1180" height="1284" fill="white"/>',
           '<g font-family="Arial, sans-serif" fill="#183447" font-size="18">']

    def text(x, y, value, align="start", style=""):
        svg.append(f'<text x="{x}" y="{y}" text-anchor="{align}" {style}>{value}</text>')

    bold = 'font-weight="bold"'
    text(30, 43, "Does averaging both weights beat averaging just one?", style=bold+' font-size="30"')
    text(30, 79, "RMSE reduction in millionths of a correlation unit. Positive values favor averaging both weights.")
    text(30, 107, "Lines show simultaneous 95% intervals. Both plots use the same scale.")
    text(30, 158, "Fit", style=bold)
    text(1068, 158, "Joint test", "middle", bold)
    for i, label in enumerate(labels):
        y = 220+32*i
        style = bold if label == "mean" else ""
        if label == "mean" or i % 2 == 0:
            color = "#dbeef1" if style else "#f2f6f8"
            svg.append(f'<rect x="18" y="{y-16}" width="1144" height="32" fill="{color}"/>')
        text(30, y+6, label.capitalize(), style=style)
        text(1068, y+6, tests[label].capitalize(), "middle", style)

    colors = {"positive": "#006c70", "negative": "#ac3d16", "unresolved": "#606a80"}
    values = [float(r[j])*1e6 for r in rows if len(r) == 9 and r[1] in ("U-B", "L-B") for j in (4, 5)]
    left, right = min(0, min(values)), max(0, max(values))
    step = 10**math.floor(math.log10((right-left)/5))
    step *= next(factor for factor in (1, 2, 5, 10) if right-left <= 7*step*factor)
    left, right = math.floor(left/step)*step, math.ceil(right/step)*step
    for key, title, origin in [("U-B", "Add lower averaging (U - B)", 112), ("L-B", "Add upper averaging (L - B)", 556)]:
        data = [r for r in rows if len(r) == 9 and r[1] == key]
        if [r[0] for r in data] != labels:
            raise ValueError("unexpected contrast order")
        points = [[float(r[j])*1e6 for j in (2, 4, 5)] for r in data]
        def x(v):
            return round(origin+330*(v-left)/(right-left), 2)

        text(origin+165, 158, title, "middle", bold)
        for j in range(1+round((right-left)/step)):
            value = round(left+j*step, 10)
            px = x(value)
            color = "#445a70" if value == 0 else "#cfdae0"
            svg.append(f'<path d="M{px} 200V1196" stroke="{color}" stroke-width="{2 if value == 0 else 1}"/>')
            text(px, 188, f"{value:g}", "middle")
        for i, (gain, lo, hi) in enumerate(points):
            y = 220+32*i
            color = colors[data[i][-1]]
            svg.append(f'<path d="M{x(lo)} {y}H{x(hi)}" stroke="{color}" stroke-width="4" stroke-linecap="round"/>')
            svg.append(f'<circle cx="{x(gain)}" cy="{y}" r="5.5" fill="{color}" stroke="white"/>')
            text(origin+410, y+6, f"{gain:+.3f}", "end", bold if labels[i] == "mean" else "")

    text(30, 1233, "The joint test also requires a gain over the original pair (F - B). A clear loss on any comparison counts as failure.")
    text(30, 1261, "All 30 fits share one new simulated sample. The mean gives each fit equal weight.")
    return "\n".join(svg+["</g>", "</svg>", ""])


if __name__ == "__main__":
    source = Path(__file__).with_name("four29.txt")
    source.with_suffix(".svg").write_text(plot(source.read_text(encoding="utf-8").splitlines()),
                                          encoding="utf-8", newline="\n")
