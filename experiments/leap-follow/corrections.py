"""Checks after a review of 24 December 2026, on top of leaps.py, which stays as scored.  See corrections.txt.
python3 -I corrections.py leaps.py DATA.csv          counts, seconds
python3 -I corrections.py leaps.py DATA.csv trial 400  made-up worlds under the written rule 8, minutes
"""
import sys, collections, csv, numpy as np
src = open(sys.argv[1]).read(); D = sys.argv[2]
OLD = 'j = j[ok[j]]'; NEW = 'j = j[ok[j] & (d[j] >= dist[0]) & (d[j] < dist[1])]'      # the one changed condition: distance asked at the comparison minutes too
assert src.count(OLD) == 1
def program(text): m = {'__name__': 'leaps'}; exec(compile(text, 'leaps', 'exec'), m); return m
A, B = program(src), program(src.replace(OLD, NEW)); READ = (('as scored', A), ('as written', B))
def line(name, M, m, rng): q = m['judge'](M, rng); s = M.sum(0); return (f"{name:52s} chances {q['n']:4d} days {q['days']:2d}  started {s[0]:3.0f} ({q['seen']:.3f})  expected {s[1]:5.1f} ({q['expected']:.3f})  "
                      f"extra {q['extra']:+.3f} ({q['lo']:+.3f} to {q['hi']:+.3f})  p {q['p']:.3f}  {q['verdict'] if 'PLANNED' in name else ''}")
G = A['prepare'](A['load'](D))[0]; ev = {g.name: (g.ev, g.kd) for g in G}

if len(sys.argv) > 3:                                    # power under the written reading, same worlds as leaps.py
    rng = np.random.default_rng(1); pool = [(t - t[0], k) for g in G for t, k in A['bouts'](g.ev, g.kd)]; runs = int(sys.argv[4])
    print('rule 8 as written, made-up worlds per row', runs)
    for pl in (0, .05, .1, .15, .2):
        r = [B['judge'](B['measure'](G, A['world'](G, rng, pool, plant=pl))[0], rng, 499) for _ in range(runs)]; v = np.array([x['verdict'] for x in r])
        print(f"set off {pl:.0%}: yes {np.mean(v == 'YES'):.2f}  no {np.mean(v == 'NO'):.2f}  undecided {np.mean(v == 'UNDECIDED'):.2f} | median extra {np.median([x['extra'] for x in r]):+.3f}, chances {np.median([x['n'] for x in r]):.0f}", flush=True)
    sys.exit()

print('1. RULE 8, two readings. As scored: distance asked at the start only. As written: also at the comparison minutes')
for name, kw in A['ROWS']:
    for lab, m in READ: print(line(f'{name[:40]} | {lab}', m['measure'](G, ev, **kw)[0], m, np.random.default_rng(2024)))

print('\n2. SAME WHALES NOTED BY TWO TEAMS. Every case, then starts within 10 min of each other joined into one event')
H = A['load'](D); drop = A['prepare'](H)[1]; by = {g.name: g for g in H}
for g in H: g.pairs = []
for a, b in drop.items():
    x, y = by[a], by[b]; dd = np.nan_to_num(A['km'](x.pos, y.pos), nan=np.inf); x.pairs, y.pairs = [(y, dd)], [(x, dd)]
info = []; A['measure']([by[x] for p in drop.items() for x in p], {g.name: (g.ev, g.kd) for g in H}, info=info)
last = {}; events = []
for a, b, t, km, x, e, n in sorted(info, key=lambda q: (q[0][:6], q[2])):
    o = by[b].ev; i = np.argmin(abs(o - t)) if len(o) else None; new = t - last.get(frozenset((a, b)), -9999) >= 600
    print(f"  {a} then {b}: start {t}, nearest act of the other {o[i] - t if len(o) else 'none'} s away, counted as started {x}, expected {e}{'' if new else '   (same event again)'}")
    if new: last[frozenset((a, b))] = t; events.append((x, e, a[:6]))
print(f"  cases {len(info)}, distinct events {len(events)} on {len({q[2] for q in events})} days, second record started in {sum(q[0] for q in events)}, expected {sum(q[1] for q in events):.2f}")

print('\n3. ROWS NAMED Surface.Activity, not mentioned in the plan, counted as slaps')
n = near = 0
for x in csv.reader(open(D, encoding='latin-1', newline='')):
    if x[24] == 'Surface.Activity': t = A['sec'](x[22]); n += 1; near += bool((abs(by[x[5]].ev - t) <= 600).any())
print(f'  {n} rows, {near} of them within 10 min of a named leap or slap of the same group')
for lab, m in READ:
    k = m['kind']; m['kind'] = lambda b, k=k: 'S' if b.strip().lower() == 'surface.activity' else k(b)
    K = m['prepare'](m['load'](D))[0]; print(line(f'  {lab}', m['measure'](K, {g.name: (g.ev, g.kd) for g in K})[0], m, np.random.default_rng(2024))); m['kind'] = k

print('\n4. GROUPS WITH TREATMENT CODE AT, and groups marked Analysis = N by the data owners')
code = {}; marked = {}; phase = collections.defaultdict(set)
for i, x in enumerate(csv.reader(open(D, encoding='latin-1', newline=''))):
    if i: code[x[5]] = x[15]; marked[x[5]] = x[8]; phase[x[5]].add(x[16])
    else: print('  columns used:', x[8], x[15], x[16])
at = {k for k, v in code.items() if v == 'AT'}; print('  codes', dict(collections.Counter(code.values())), '| AT groups marked N:', sum(marked[k] == 'N' for k in at), 'of', len(at), '| phases seen in them', sorted(set().union(*[phase[k] for k in at])))
info = []; A['measure'](G, ev, info=info, want=lambda a, b: not a.ship and not b.ship); print('  chances with neither group in a ship trial', len(info), '| of these with an AT group', [q[:2] for q in info if set(q[:2]) & at])
for lab, m in READ:
    for t, w in (('without AT groups', lambda a, b: not {a.name, b.name} & at), ('only groups marked Y', lambda a, b: marked[a.name] == marked[b.name] == 'Y')):
        print(line(f'  {t} | {lab}', m['measure'](G, ev, want=w)[0], m, np.random.default_rng(2024)))
