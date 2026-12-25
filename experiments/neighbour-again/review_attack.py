"""T-2830, reviewer. The author's own program and rule (neighbour.py, not changed) with other families, and its forecast on made-up seas.
python3 -I review_attack.py PHOTOS FAMILIES [deals]"""
import importlib.util
import os
import re
import sys
import numpy as np
sys.dont_write_bytecode = True
s = importlib.util.spec_from_file_location('neighbour', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'neighbour.py'))
m = importlib.util.module_from_spec(s)
s.loader.exec_module(m)
deals = int(sys.argv[3]) if len(sys.argv) > 3 else 400


class Other(m.Data):
    change = {}

    def extend(self):
        if self.change == 'told':
            for k, f in list(self.fam.items()):
                for w in re.findall(r'\d{4,5}', k) if '_' in k else ():
                    self.fam.setdefault(w, f)
            return
        super().extend()
        for w, f in self.change.items():
            if f:
                self.fam[w] = f
            else:
                self.fam.pop(w, None)


D3 = {'5973': 'D', '6069': 'D', '6087': 'D', '5988': None}
for name, ch in (('AS PLANNED', {}), ('5973, 6069, 6087 IN D AS LISTED, 5988 IN NO FAMILY', D3), ('THE SAME AND 5742 IN D', {**D3, '5742': 'D'}), ('ONLY 5973, 6069, 6087 IN D', {k: v for k, v in D3.items() if v}),
                 ('ONLY 5988 IN NO FAMILY', {'5988': None}), ('ONLY WHALES WHOSE FAMILY THE TABLE GIVES, ALONE OR IN A TWO-WHALE SAMPLE', 'told')):
    Other.change = ch
    X = Other(*sys.argv[1:3])
    print('\n' + name, flush=True)
    m.show(m.rule(m.parts(X.day, X), m.deals(X, deals, 0), 10000))
print('\nWhat the forecast score gives when friends are made up (error taken off, base to near; mean of 10 seas)')
X = m.Data(*sys.argv[1:3])
for sea in ('deal', 'fixed:1', 'fixed:2'):
    r = {k: [] for k in m.WINDOWS}
    for i in range(10):
        t = m.tables(m.world(X, sea, np.random.default_rng([5, i])), X.times, X.fam)
        for k, w in m.WINDOWS.items():
            q = m.skill(t, *w, np.random.default_rng(0), 50)[0]
            r[k].append([q['base -> near'][0], q['base -> past'][0]])
    print(sea, {k: 'near %+.1f%%, past %+.1f%%' % tuple(100 * np.mean(v, 0)) for k, v in r.items()}, flush=True)
