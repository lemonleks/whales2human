"""Second implementation. Verify ranks and paired counts on local synthetic scores."""
import argparse
import heapq
import itertools
import json
from pathlib import Path
import numpy as np


def audit(work):
    data = json.loads((work / 'cross.json').read_text(encoding='utf-8'))
    for tag in map(''.join, itertools.product('WL', repeat=3)):
        row = data['rows'][tag]
        scores = np.load(work / ('scores' + tag + '.npy'), allow_pickle=False)
        assert scores.shape == (32000,) and np.isfinite(scores).all()
        blocks = scores.reshape(8, 4000).tolist()
        top = [heapq.nlargest(22, block)[-3:] for block in blocks]
        assert top == row['rank_20_21_22']
        cutoff = max(t[1] for t in top)
        assert cutoff == row['cut']
        at = [(i, 80000+j) for i, block in enumerate(blocks)
              for j, score in enumerate(block) if score == cutoff]
        calls = [{j for j, score in enumerate(block) if score > cutoff} for block in blocks]
        assert [len(x) for x in calls] == row['counts']
        assert [block.count(cutoff) for block in blocks] == row['ties']
        current = {(i, j) for i, ids in enumerate(calls) for j in ids}
        if tag == 'WWW':
            initial = current
        both = len(initial & current)
        lost = len(initial - current)
        gained = len(current - initial)
        assert lost + gained == row['changed'] and both + gained == row['total']
        print(tag, 'cell and index', at, 'both lost gained', both, lost, gained)


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--work', type=Path, required=True)
    audit(parser.parse_args().work)
