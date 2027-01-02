"""Display paired intervals for the 30 exclusions and their shared mean."""
import math
from pathlib import Path


def plot(lines):
    table = [line.split() for line in lines[2:33]]
    if [r[0] for r in table] != [str(i) for i in range(1, 31)]+["mean"]:
        raise ValueError("expected 30 exclusions and their mean")
    data = [(r[0], *(float(r[j])*1e6 for j in (3, 5, 6)), r[-1]) for r in table]
    low, high = min(r[2] for r in data), max(r[3] for r in data)
    if not high > low:
        raise ValueError("expected distinct endpoints")
    step = 10**math.floor(math.log10((high-low)/6))
    step *= next(k for k in (1, 2, 5, 10) if high-low <= 8*step*k)
    start, end = math.floor(low/step), math.ceil(high/step)

    def x(value):
        return round(130+606*(value/step-start)/(end-start), 2)

    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="1254" viewBox="0 0 1120 1254" role="img">',
           '<title>Calibration with the same 29 training sets per comparison</title>',
           '<desc>Positive reductions in RMSE favor the switch. Each row leaves out one training set. '
           'Intervals are simultaneous across all 31 comparisons. See pool29.txt for the full table.</desc>',
           '<rect width="1120" height="1254" fill="white"/>',
           '<g font-family="Arial, sans-serif" fill="#193551" font-size="18">']

    def text(px, py, value, anchor="start", style=""):
        svg.append(f'<text x="{px}" y="{py}" text-anchor="{anchor}" {style}>{value}</text>')

    bold = 'font-weight="bold"'
    text(30, 44, "Two averaged weights versus one averaged constant", style=bold+' font-size="30"')
    text(30, 81, "RMSE reduction in millionths of a correlation unit. Positive values favor the split at 0.580.")
    subtitle = "Both rules use the same 29 training sets. The intervals include a correction for 31 comparisons."
    if start > 0 or end < 0:
        subtitle += " Zero lies off scale."
    text(30, 110, subtitle)
    text(30, 161, "Omitted", style=bold)
    text(850, 161, "Gain", "end", bold)
    text(1082, 161, "95% interval", "end", bold)
    svg.append('<rect x="18" y="1173" width="1084" height="52" fill="#e0f2f4"/>')
    for tick in range(start, end+1):
        px = x(tick*step)
        color = "#516b82" if tick == 0 else "#d5e1ec"
        svg.append(f'<path d="M{px} 176V1225" stroke="{color}" stroke-width="{2 if tick == 0 else 1}"/>')
        text(px, 161, f"{tick*step:g}", "middle")
    colors = {"switch": "#00706c", "constant": "#ac3d16", "unresolved": "#5c6478"}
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
    source = Path(__file__).with_name("pool29.txt")
    source.with_suffix(".svg").write_text(plot(source.read_text(encoding="utf-8").splitlines()),
                                          encoding="utf-8", newline="\n")
