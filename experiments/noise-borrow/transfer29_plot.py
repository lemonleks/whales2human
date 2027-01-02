"""Plot the margins for the midpoint rule. Adapted from #5458."""
import math
from pathlib import Path


def plot(lines):
    rows = [line.split() for line in lines]
    table = [r for r in rows if len(r) == 9 and r[1] == "margin"]
    if [r[0] for r in table] != [str(i) for i in range(1, 31)]+["mean"]:
        raise ValueError("expected 30 exclusions and their mean")
    data = [(r[0], *(float(r[j])*1e6 for j in (2, 4, 5)), r[-1]) for r in table]
    low, high = min(0, min(r[2] for r in data)), max(0, max(r[3] for r in data))
    if not high > low:
        raise ValueError("expected distinct endpoints")
    step = 10**math.floor(math.log10((high-low)/6))
    step *= next(k for k in (1, 2, 5, 10) if high-low <= 8*step*k)
    start, end = math.floor(low/step), math.ceil(high/step)

    def x(value):
        return round(130+606*(value/step-start)/(end-start), 2)

    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="1254" viewBox="0 0 1120 1254" role="img">',
           '<title>Margin above 90% of the full calibration gain at a shift of 0.50</title>',
           '<desc>Negative margins fall short of the target. Each row leaves out one training set. '
           'Intervals are simultaneous across all 155 comparisons. See transfer29.txt for the full table.</desc>',
           '<rect width="1120" height="1254" fill="white"/>',
           '<g font-family="Arial, sans-serif" fill="#193551" font-size="18">']

    def text(px, py, value, anchor="start", style=""):
        svg.append(f'<text x="{px}" y="{py}" text-anchor="{anchor}" {style}>{value}</text>')

    bold = 'font-weight="bold"'
    text(30, 44, "Does the midpoint retain 90% of the gain at a shift of 0.50?", style=bold+' font-size="30"')
    text(30, 81, "Gain from the midpoint rule minus 90% of the full gain, in millionths of a correlation unit.")
    text(30, 110, "Zero marks the target. A positive full gain is also required. Intervals account for 155 comparisons.")
    text(18, 161, "Omitted", style=bold)
    text(850, 161, "Margin", "end", bold)
    text(1082, 161, "95% interval", "end", bold)
    svg.append('<rect x="18" y="1173" width="1084" height="52" fill="#e0f2f4"/>')
    for tick in range(start, end+1):
        px = x(tick*step)
        color = "#516b82" if tick == 0 else "#d5e1ec"
        svg.append(f'<path d="M{px} 176V1225" stroke="{color}" stroke-width="{2 if tick == 0 else 1}"/>')
        text(px, 161, f"{tick*step:g}", "middle")
    colors = {"positive": "#00706c", "negative": "#ac3d16", "unresolved": "#5c6478"}
    for i, (label, gain, lo, hi, verdict) in enumerate(data):
        y = 196+33*i+(13 if label == "mean" else 0)
        style = bold if label == "mean" else ""
        color = colors[verdict]
        text(30, y+6, label.capitalize(), style=style)
        svg.append(f'<path d="M{x(lo)} {y}H{x(hi)}" stroke="{color}" stroke-width="4" stroke-linecap="round"/>')
        svg.append(f'<circle cx="{x(gain)}" cy="{y}" r="6" fill="{color}" stroke="white"/>')
        text(850, y+6, f"{gain:+.3f}", "end", style)
        text(1082, y+6, f"[{lo:+.3f}, {hi:+.3f}]", "end", style)
    return "\n".join(svg+["</g>", "</svg>", ""])


if __name__ == "__main__":
    source = Path(__file__).with_name("transfer29.txt")
    source.with_suffix(".svg").write_text(plot(source.read_text(encoding="utf-8").splitlines()),
                                          encoding="utf-8", newline="\n")
