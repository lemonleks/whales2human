"""Render the 30 simultaneous intervals from same30.txt as a static SVG."""
import math
from pathlib import Path


def plot(lines):
    data = []
    for line in lines[2:33]:
        label, _, _, gain, _, lo, hi, _, _, verdict = line.split()
        data.append((label, float(gain)*1e6, float(lo)*1e6, float(hi)*1e6, verdict))
    if [row[0] for row in data] != [str(i) for i in range(1, 31)]+["mean"]:
        raise ValueError("expected 30 runs and their mean")
    left = min(-1, math.floor(min(r[2] for r in data)))
    right = max(1, math.ceil(max(r[3] for r in data)))
    step = max(1, math.ceil((right-left)/12))
    left, right = math.floor(left/step)*step, math.ceil(right/step)*step

    def x(v):
        return round(116+632*(v-left)/(right-left), 2)

    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="1254" viewBox="0 0 1120 1254" role="img">',
           '<title>Shared test of 30 frozen noise calibration rules</title>',
           '<desc>Positive differences favor the switch. Lines show simultaneous 95% intervals. '
           'The bottom row averages the 30 paired differences. All values are in same30.txt.</desc>',
           '<rect width="1120" height="1254" fill="white"/>',
           '<g font-family="Arial, sans-serif" fill="#172f42" font-size="18">']

    def text(px, py, value, anchor="start", style=""):
        svg.append(f'<text x="{px}" y="{py}" text-anchor="{anchor}" {style}>{value}</text>')

    bold = 'font-weight="bold"'
    text(32, 45, "Two weights versus one constant on the same test set", style=bold+' font-size="30"')
    text(32, 81, "Gain in millionths of a correlation unit. Positive values favor the switch.")
    text(32, 110, "Each line shows a simultaneous 95% interval. All 30 comparisons share the same histories.")
    text(32, 161, "Run", style=bold)
    text(862, 161, "Gain", "end", bold)
    text(1082, 161, "95% interval", "end", bold)
    svg.append('<rect x="18" y="1173" width="1084" height="52" fill="#e4f1f4"/>')
    for tick in range(left, right+1, step):
        px = x(tick)
        color = "#405368" if tick == 0 else "#dde5e9"
        svg.append(f'<path d="M{px} 176V1225" stroke="{color}" stroke-width="{2 if tick == 0 else 1}"/>')
        text(px, 161, tick, "middle")

    colors = {"switch": "#006f73", "constant": "#aa401d", "unresolved": "#5c6478"}
    for i, (label, gain, lo, hi, verdict) in enumerate(data):
        y = 196+33*i+(13 if label == "mean" else 0)
        style = bold if label == "mean" else ""
        color = colors[verdict]
        text(32, y+6, label.capitalize(), style=style)
        svg.append(f'<path d="M{x(lo)} {y}H{x(hi)}" stroke="{color}" stroke-width="4" stroke-linecap="round"/>')
        svg.append(f'<circle cx="{x(gain)}" cy="{y}" r="6" fill="{color}" stroke="white"/>')
        text(862, y+6, f"{gain:+.3f}", "end", style)
        text(1082, y+6, f"[{lo:+.3f}, {hi:+.3f}]", "end", style)
    return "\n".join(svg+["</g>", "</svg>", ""])


if __name__ == "__main__":
    source = Path(__file__).with_name("same30.txt")
    figure = plot(source.read_text(encoding="utf-8").splitlines())
    source.with_suffix(".svg").write_text(figure, encoding="utf-8", newline="\n")
