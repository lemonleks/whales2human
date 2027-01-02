"""Plot the two contributions and net gain for each run from sides45.txt."""
from pathlib import Path
import math


def plot(lines):
    rows = []
    for line in lines[5:11]:
        label, gain, _, lo, hi, _, _, sign = line.split()
        rows.append((label, float(gain)*1e9, float(lo)*1e9, float(hi)*1e9, sign))
    if [r[0] for r in rows] != ["L11", "H11", "D11", "L22", "H22", "D22"]:
        raise ValueError("expected the six within-run comparisons")
    extent = max(abs(x) for row in rows for x in row[2:4])
    step = 50*max(1, math.ceil(extent/150))

    def x(value):
        return round(516+value*94/step, 2)

    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="600" viewBox="0 0 1120 600" role="img">',
           '<title>Two contributions to the change in mean squared error</title>',
           '<desc>Each run starts from its own constant. Positive values favor the change. '
           'The last row in each group sums the two contributions. See sides45.txt for exact values.</desc>',
           '<rect width="1120" height="600" fill="#fff"/>',
           '<g font-family="Arial, sans-serif" fill="#172f42" font-size="18">']

    def text(px, py, value, anchor="start", style=""):
        svg.append(f'<text x="{px}" y="{py}" text-anchor="{anchor}" {style}>{value}</text>')

    bold = 'font-weight="bold"'
    text(32, 50, "Where does the error change?", style=bold+' font-size="32"')
    text(32, 88, "Gain relative to each fitted constant, in billionths of mean squared error. Positive values mean less error.")
    text(32, 132, "RMS gap", style=bold)
    text(886, 132, "Gain", "end", bold)
    text(1088, 132, "95% interval", "end", bold)
    for y in (289, 473):
        svg.append(f'<rect x="18" y="{y}" width="1084" height="46" fill="#eef4f6"/>')
    for tick in range(-3, 4):
        px = x(tick*step)
        stroke = "#314e65" if tick == 0 else "#d2e0e8"
        svg.append(f'<path d="M{px} 147V523" stroke="{stroke}" stroke-width="{2 if tick == 0 else 1}"/>')
        text(px, 132, tick*step, "middle")
    colors = {"positive": "#006f73", "negative": "#a43f17", "unresolved": "#616674"}
    labels = {"L": "Below 0.580", "H": "At least 0.580", "D": "Both changes"}
    for i, (label, gain, lo, hi, sign) in enumerate(rows):
        y = 212+50*(i%3)+184*(i//3)
        if i%3 == 0:
            text(32, y-31, "Run "+label[1:], style=bold+' font-size="20"')
        style = bold if label[0] == "D" else ""
        text(32, y+6, labels[label[0]], style=style)
        color = colors[sign]
        svg.append(f'<path d="M{x(lo)} {y}H{x(hi)}" stroke="{color}" stroke-width="5" stroke-linecap="round"/>')
        svg.append(f'<circle cx="{x(gain)}" cy="{y}" r="7" fill="{color}" stroke="white"/>')
        text(886, y+6, f"{gain:+.1f}", "end", style)
        text(1088, y+6, f"[{lo:+.1f}, {hi:+.1f}]", "end", style)
    text(32, 567, "Simultaneous 95% intervals across ten comparisons. All gains use the full sample as the denominator.")
    return "\n".join(svg+["</g>", "</svg>", ""])


if __name__ == "__main__":
    source = Path(__file__).with_name("sides45.txt")
    figure = plot(source.read_text(encoding="utf-8").splitlines())
    source.with_suffix(".svg").write_text(figure, encoding="utf-8", newline="\n")
