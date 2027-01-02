"""Score planned and historical filters separately on three releases."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import balance
import influence
import rotate
import screens
from recount import inventory, cells, TARGETS
from forecast import train, print_scores


def main(root):
    panels, base, raw, legacy, agreement = inventory(root)
    screens.diagnose(raw["later"], panels["later"], legacy)
    model = train(panels["train"])
    print("sharp quick base expanded")
    for (a, b), (base_p, expanded) in model.items():
        print(a, b, "%.8f %.8f" % (base_p, expanded))
    results = []
    for name in ("older", "later"):
        rows = panels[name]
        print_scores(model, name, rows)
        results.append(influence.assess(panels["train"], rows))
        balance.decompose(model, rows)
        print("variable strata %d of %d, rows %d, rotated minus actual loss %+.8f"
              % rotate.contrast(model, rows))
    print("planned verdicts", *results, "agreement", agreement)
    print("legacy cells reconcile", cells(legacy) == TARGETS["later"])
    screens.run(panels, base, raw, legacy)
    return panels, base, raw, legacy, agreement


if __name__ == "__main__":
    main(Path(sys.argv[1]))
