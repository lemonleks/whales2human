"""Read the pinned CC BY 4.0 WhAM audio release into the directory you choose.
Existing files are verified and never overwritten. No other downloads.
"""

import argparse
import hashlib
from pathlib import Path
from urllib.request import Request, urlopen

BASE = "https://huggingface.co/datasets/orrp/DSWP/resolve/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be/"
HERE = Path(__file__).resolve().parent
LIMIT = 16 * 1024 * 1024


def audio(folder, ids=()):
    manifest = {
        filename: digest
        for digest, filename in (
            s.split() for s in (HERE / "inputs.sha256").read_text().splitlines()
        )
        if filename.endswith(".wav")
    }
    assert len(manifest) == 86
    items = [str(k) + ".wav" for k in ids] if ids else list(manifest)
    if not set(items) <= manifest.keys():
        raise ValueError("This clip is outside the pinned subset.")
    folder.mkdir(exist_ok=True, parents=True)
    for k in items:
        f = folder / k
        if f.exists():
            if (
                f.stat().st_size > LIMIT
                or hashlib.sha256(f.read_bytes()).hexdigest() != manifest[k]
            ):
                raise ValueError(f"File already exists with different contents: {f}")
            continue
        with urlopen(
            Request(BASE + k, headers={"User-Agent": "DSWP-reproduction/1.0"}),
            timeout=90,
        ) as r:
            data = r.read(LIMIT + 1)
        if hashlib.sha256(data).hexdigest() != manifest[k]:
            raise ValueError(f"Unexpected file received: {k}")
        with f.open("xb") as handle:
            handle.write(data)
        print(k, "downloaded and verified", flush=True)
    print(
        len(items),
        "original WAVs verified. Collected by DSWP, distributed with WhAM, Paradise et al., CC BY 4.0.",
    )


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder", type=Path)
    cli.add_argument(
        "ids",
        type=int,
        nargs="*",
        help="optional clip numbers, default all 86 used here",
    )
    args = cli.parse_args()
    audio(args.folder, args.ids)
