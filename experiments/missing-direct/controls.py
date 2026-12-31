"""Construct delayed copies in memory, then erase a direct or delayed packet."""

import itertools
import sys
from array import array
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import screen as wav
from verify import BASE as CFG
from verify import original


def verify_pressure(audio):
    power, lo, hi = wav.energy(audio)
    fs, a, b = audio
    h = round(fs / 4000)
    for i in [*range(lo, hi + 1, 331), hi]:
        assert (
            sum(
                (ch[j] - ch[j - 1]) ** 2
                for ch in [a, b]
                for j in range(i - h, i + h + 1)
            )
            == power[i]
        )
    return power, lo, hi


def fixtures(audio):
    fs = audio[0]
    assert fs == 120000
    verify_pressure(audio)
    result = []
    # No resynthesis of a coda. Copy a real single packet, taper toward
    # zero at both edges and change the spacing between repeated plants.
    for loc in (60004, 81645):
        template = []
        for ch in audio[1:]:
            v = ch[loc - 120 : loc + 121]
            mu = sum(v) / len(v)
            template.append(
                [
                    round(0.6 * (x - mu) * min(1, i / 30, (240 - i) / 30))
                    for i, x in enumerate(v)
                ]
            )
        for move, amp, drop in itertools.product((-12, 0, 12), (1.0, 0.25), (0, 1, 2)):
            x = [array("h", [0]) * 180000 for _ in [1, 2]]
            for j, u in enumerate([58000, 68431, 85219, 118624, 143129]):
                for echo in (False, True):
                    if drop == 1 and echo and j == 2:
                        continue
                    if drop == 2 and not echo and j == 1:
                        continue
                    mark = (
                        u + round(fs * 0.185 + (u - 58000) * move / 1000) if echo else u
                    )
                    for k in (0, 1):
                        z = template[1 - k if echo else k]
                        x[k][mark - 120 : mark + 121] = array(
                            "h", [round(q * (amp if echo else 1)) for q in z]
                        )
            sample = (fs, *x)
            power = verify_pressure(sample)
            marks = [r for r in wav.detect(sample, power, CFG) if not r["fail"]]
            ans = wav.score(power, marks, fs, CFG, ratios=(1, 10, 10000, 100000))
            # Planted later follows a measured earlier at no greater power
            # within rounding. Omitting an early wave destructively changes
            # this condition and is intentionally reported as a stress test.
            # The last two distinct arrivals can fall inside 20 ms.
            # They are both present in the waveform but only the stronger
            # one can be detected under the frozen rule.
            merged = int(
                143129 - 118624 - round(fs * 0.185 + (118624 - 58000) * move / 1000)
                <= fs // 50
            )
            assert len(marks) == 10 - int(drop > 0) - merged and ans["status"] == "test"
            if drop != 2:
                assert ans["reject_db"] is None or ans["reject_db"] == 0
            result.append(
                {
                    "template": loc,
                    "drift": move,
                    "scale": amp,
                    "omit": ("none", "late", "early")[drop],
                    "n": len(marks),
                    "merged": merged,
                    "reject": ans["reject_db"],
                }
            )

    for kind, expected in [("none", 0), ("late", 0), ("early", 12)]:
        group = [r for r in result if r["omit"] == kind]
        rejected = sum((r["reject"] or 0) >= 40 for r in group)
        assert len(group) == 12 and rejected == expected
        print("Omit", kind, "reject 40 dB", rejected, "of", len(group))


if __name__ == "__main__":
    if not __debug__ or len(sys.argv) != 2:
        raise SystemExit("Use python3 -IB controls.py PATH_TO_1387.wav")
    fixtures(original(Path(sys.argv[1]), "1387.wav"))
