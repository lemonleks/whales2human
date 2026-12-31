"""Replay the frozen Reader 2 follower on one synthetic channel-support panel."""

import ast
import hashlib
import subprocess
from statistics import median

import numpy as np


BLOB = "18466793df8e3ee8d412a528d7ff4a7d244bc1d6"
SHA256 = "f03a826c950ae5984d0522d3f6c3f210b8bcef2a8d9070ce710a69b45cfa3174"
FS = 50_000
N = 100_000
DELAYS = (0, 8, 41)
PULSE = (0, 1, 1, -2, -5, -3, 5, 9, 2, -9, -10, 0, 8, 6, -1, -3, -1, 0)
SEED = (*range(20_000, 40_000, 2_500), 43_500)
SUFFIX = (49_500, 55_500, 61_500)
HORIZON_END = 93_500
CUTOFF = 44_750


def pinned_reader():
    source = subprocess.check_output(["git", "cat-file", "blob", BLOB])
    if hashlib.sha256(source).hexdigest() != SHA256:
        raise ValueError("Pinned extractor SHA-256 mismatch")
    tree = ast.parse(source, filename=BLOB)
    functions = {
        node.name: node
        for node in tree.body
        if isinstance(node, ast.FunctionDef)
    }
    settings = {
        node.targets[0].id: node.value
        for node in tree.body
        if isinstance(node, ast.Assign)
        and isinstance(node.targets[0], ast.Name)
    }
    cfg = ast.literal_eval(settings["DEFAULT_CFG"])
    if ast.literal_eval(settings["FS"]) != FS:
        raise ValueError("Pinned sample rate mismatch")

    # Execute only the two reviewed numerical functions, not module imports or I/O.
    follower = "reader2_beamform_follow"
    subset = ast.Module(
        body=[functions["beamform_cut"], functions[follower]], type_ignores=[]
    )
    scope = {"np": np, "median": median, "FS": FS}
    exec(compile(subset, BLOB, "exec"), scope)
    return scope[follower], cfg


def fixture(gains):
    array = np.zeros((3, N), dtype=np.int32)
    for row, delay in enumerate(DELAYS):
        for center in SEED + SUFFIX:
            start = center + delay - 9
            gain = 1 if center <= SEED[-1] else gains[row]
            array[row, start:start + len(PULSE)] = [gain * v for v in PULSE]
    return array


def channel_checks(array):
    """Cosine and energy gates, checked against exact integer pulse shapes."""
    passed = []
    independent = []
    for center in SUFFIX:
        by_cosine = []
        by_integer_scale = []
        for row, delay in enumerate(DELAYS):
            begin = center + delay - 9
            seed_begin = SEED[-1] + delay - 9
            window = array[row, begin:begin + len(PULSE)]
            template = array[row, seed_begin:seed_begin + len(PULSE)]
            energy = int(window @ window)
            seed_energy = int(template @ template)
            dot = int(window @ template)
            by_cosine.append(
                dot > 0
                and 16 * dot * dot >= 9 * seed_energy * energy
                and 16 * energy >= seed_energy
            )

            # A positive integral scale on these fixtures satisfies both gates.
            # Recover it from the first nonzero template sample rather than dot products.
            samples = window.tolist()
            pulse = template.tolist()
            scale = samples[1]
            by_integer_scale.append(scale > 0 and samples == [scale * v for v in pulse])
        passed.append(tuple(by_cosine))
        independent.append(tuple(by_integer_scale))
    if passed != independent:
        raise ValueError("Channel-support calculations disagree")
    return passed


def main():
    follow, cfg = pinned_reader()
    scene = {
        "coherent": (1, 1, 1),
        "A-only": (3, 0, 0),
        "B-only": (0, 3, 0),
        "C-only": (0, 0, 3),
        "silence": (0, 0, 0),
    }
    first9 = [{"t": center / FS, "dt_ab": DELAYS[1], "dt_far": DELAYS[2]}
              for center in SEED]
    print(f"Seed centers: {SEED}")
    reference = fixture(scene["coherent"])
    # Each reference-row vector is identical after alignment. The peer-row
    # slices are summed using integers, independently of the follower arithmetic.
    stop = N - DELAYS[-1]
    beam_total = 3 * reference[0, :stop]
    outputs = {}
    centers = {}
    support = {}
    for name, gains in scene.items():
        array = fixture(gains)
        if not np.array_equal(array[:, :CUTOFF + 1], reference[:, :CUTOFF + 1]):
            raise ValueError(f"Prefix differs in {name}")
        if name != "silence":
            aligned_total = sum(array[row, delay:delay + stop]
                                for row, delay in enumerate(DELAYS))
            if not np.array_equal(aligned_total, beam_total):
                raise ValueError(f"Integer beam sum differs in {name}")

        outputs[name] = follow(array, 0.0, first9, cfg)
        returned = tuple(round(t * FS) for t in outputs[name][0])
        if returned[:len(SEED)] != SEED:
            raise ValueError(f"Reader 2 seed changed in {name}")
        centers[name] = tuple(t for t in returned if SEED[-1] < t <= HORIZON_END)
        phones = channel_checks(array)
        support[name] = sum(all(mask) for mask in phones)
        result = "hit" if len(centers[name]) <= 2 else "miss"
        mask_text = ",".join("".join(str(int(value)) for value in mask) for mask in phones)
        print(f"{name}: R2 {len(centers[name])} {centers[name]} ({result}); "
              f"3-phone {support[name]}/3; A/B/C masks {mask_text}")

    print(f"Independent check: {stop} aligned integer samples per non-silent case; "
          "18-sample per-phone comparator agrees with exact pulse scaling")
    for name in ("A-only", "B-only", "C-only"):
        print(f"{name} returned times and loudness exactly equal: "
              f"{outputs[name] == outputs['coherent']}")

    if (centers["coherent"] != SUFFIX or centers["silence"]
            or support["coherent"] != len(SUFFIX) or support["A-only"]):
        print("INCONCLUSIVE: fixture controls failed")
    elif outputs["A-only"] != outputs["coherent"]:
        print("ALIAS UNSUPPORTED by this replay")
    else:
        print("COUNTEREXAMPLE: same Reader 2 output with three-phone and one-phone suffix")


if __name__ == "__main__":
    main()
