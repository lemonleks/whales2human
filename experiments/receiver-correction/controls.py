"""Scene deletion and coincident-peak sensitivity, never replacements."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import blocks
import picks
import recordings
import rotations
from study import describe
from transfer import encode


def run(s04, s130):
    _, folder = recordings.checked(s04, s130)
    strict = []
    for panel in blocks.mauritius(folder, print):
        name, ms, qc, candidates = picks.screen(panel)
        full, _ = encode(ms, candidates)
        for scene in sorted({s for s, _, _ in candidates}):
            for keep, text in [(True, 'only'), (False, 'omit')]:
                rows = [s for s in full if (s.scene == scene) == keep]
                print(name, text, scene)
                describe(rotations.estimates(rows))
        rows, unused = encode(ms, candidates, strict=True)
        retained = unused + sum(len(s.d) for s in rows)
        print(name, 'within 0.5 ms', retained, 'excluded', qc['accepted'] - retained,
              'unused', unused)
        strict.append(rotations.estimates(rows))
        describe(strict[-1])
    print('strict sensitivity', rotations.verdict(strict))


if __name__ == '__main__':
    run(*sys.argv[1:])
