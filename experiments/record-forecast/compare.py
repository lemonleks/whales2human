"""Run the individual forecast test from the repository root."""

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from record_scores import batch, forecasts, locked, output, replay


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["--predict"]):
        raise SystemExit("Usage: compare.py [--predict]")
    with ProcessPoolExecutor(max_workers=5) as pool:
        replay(batch(pool, "replay"))
        predictions = batch(pool, "predict")
        if sys.argv[1:]:
            print(forecasts(predictions))
        else:
            locked(predictions, Path(__file__).with_name("forecast.txt"))
            output(predictions, batch(pool, "observe"))
