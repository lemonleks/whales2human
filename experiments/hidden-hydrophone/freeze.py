"""Run the registered horizontal selection, then store the unscored vertical predictions."""

from pathlib import Path
import sys
from hashlib import sha256
import csv
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import panel  # noqa:E402
import predict as p  # noqa:E402
from projection import classify  # noqa:E402


def run(folder, out):
    with out.open("x", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["recording", "a", "b", "g", "u", "z", "echo", "D", "root"])
        for record in panel.inventory():
            path = folder / record["file"]
            if not path.exists():
                print("missing", path.name)
                continue
            panel.verify(path, record)
            corner, x, y, mast = p.filtered(path, [2, 1, 3, 0])
            n, t, unit, _ = p.direction(corner, x, y)
            total, angle, support, links = p.repeated(t, unit)
            print(
                path.name,
                "peaks qualified combinations bearing supported assigned",
                n,
                len(t),
                total,
                angle,
                support,
                len(links),
                flush=True,
            )
            if links:
                index = np.array([[t[i], t[j]] for i, j, _ in links])
                chosen = classify(path, int(record["depth"]), index, corner, x, y, mast)
                for row in chosen:
                    writer.writerow([path.name, *row])
    print(sha256(out.read_bytes()).hexdigest(), out.name, flush=True)


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]))
