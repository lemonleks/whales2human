"""Replay the planned checks using Python 3.11+ with no third-party packages."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import controls
import inputs
import windows


def main(s19a_file, click_file, sensor_dir):
    rows = inputs.table(s19a_file)
    intervals = windows.windows(rows)
    tags = [tag for a, b, _ in controls.PAIRS for tag in (a, b)]
    scale, marks = inputs.clicks(click_file, tags)
    pressure = tuple(inputs.pressure(sensor_dir, tag) for tag in inputs.PRESSURE)
    print("Pressure test on sw15_061b/c")
    windows.report(pressure, intervals, marks["sw15_061c"], scale)
    print("Timing controls")
    controls.report(rows, marks, scale, intervals)


if __name__ == "__main__":
    main(*sys.argv[1:])
