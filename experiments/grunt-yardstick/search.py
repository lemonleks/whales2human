"""Written AFTER the review of 25 December 2026. The search for whale listener tests, in a form that can be repeated.
git show 1f45ec44f:LOG.md > LOG-1f45.md ; python -I search.py LOG-1f45.md
Rule: dated LOG rows that link a page of theories/failed/ and hold two counts "a/b" or "a of b" (b at least 4) that stand
within 40 characters of a joining word (vs, v, versus, against, and, to, but, slower, than, compared with).
Every page found was then read in the log, and in doubt on its own page. The reason it is in or out stands in WHY."""
import csv, os, re, sys
NUM = r'(\d[\d,]*)\s*(?:/|of|out of)\s*(\d[\d,]*)'
JOIN = r'(?:[^|/]{0,40}?)\b(?:vs\.?|v|versus|against|and|to|but|slower|than|compared with)\b(?:[^|/]{0,40}?)'
PAT = re.compile(r'(?<![\d/.-])' + NUM + JOIN + r'(?<![\d/.-])' + NUM, re.I)
found = {}
for i, l in enumerate(open(sys.argv[1], encoding='utf-8').read().split('\n'), 1):
    m = re.findall(r'\(theories/failed/([\w-]+)\.md', l)
    if not re.match(r'\| 20\d\d-', l) or not m: continue
    t = re.sub(r'\]\([^)]*\)', ']', l)
    c = [tuple(int(v.replace(',', '')) for v in x.groups()) for x in PAT.finditer(t)]
    if any(a <= b and x <= y and b >= 4 and y >= 4 for a, b, x, y in c): found.setdefault(m[0], []).append(i)
here = os.path.dirname(os.path.abspath(__file__))
T = {r['page']: r['list'] for r in csv.DictReader(open(os.path.join(here, 'whale-tests.csv')))}
REASON = {'own': "the cue is not another whale's sound but the whale's own, or a movement", 'joint': 'the outcome belongs to both whales together, is not a yes or no, or is not an act of the listener',
          'counts': 'the two counts are not cases with and without the cue (before and after, observed and expected, one rule against another, matched uses)',
          'again': 'an audit of a test that is already in the list', 'unknown': 'the page says that encounters cannot be counted', 'method': 'a question about measuring, clocks, detection or names'}
WHY = {}
def put(k, s): WHY.update({p: k for p in s.split()})
put('own', 'last-buzz listener-follow w01-count-clock w02-every-coda bearing-reversal bleik-clangs caller-ascent clan-shared-ending closing-clock depth-disagreement depthsign dive-state fast-call-below first-down pause-lead prefix-code raw-final-gap-within-type rank-spacing spanish-bearing w02-conditional-survival who-comes-next mismatch-risk')
put('joint', 'anticipated-ending before-joining calling-together close-start-precision coda-1518 coda-context gap-change heard-codas-next-move near-collision norway-click-beat overlap-tempo remembered-openings reply-shortening sequence-cue sustained-lead vertical-persistence bend-minute matched-settling pulse-turn-5s dcpp-phase')
put('counts', 'buzz-search calf-contact coda-1549 count-copy hawaii-within-group-join identified-floor identity-reply join-opening-match join-pulse joint-search last-minute overlap-ending pace-triangles paired-swing search-gap start-before-turn stop-or-turn-back address-memory buzz-agreement buzz-bend buzz-choice buzz-switch coda-1485 coda-1516 coda-1580 count-convergence dive-anchored final-slowdown finish-lead floor-holding fourth-budget gap-activity gulf-presence heading-audit lag-window length-and-voice off-beat-audit own-return-clock reciprocal remote-reply-gap returning-partner short-return sound-travel sync-buildup tempo-sign-bridge three-cadence trio-replies turn-reversal-placebo veto')
put('again', 'overlap-audit listener-clock obs403')
put('unknown', 'duet-history')
print(f'{len(found)} pages of theories/failed/ found by the words')
for k in ('24', 'more'): print(f'in the list "{k}": {sum(v == k for v in T.values())}, of them found by the words {sum(T.get(p) == k for p in found)}, not found:', ', '.join(sorted(p for p, v in T.items() if v == k and p not in found)) or 'none')
print('(the pages not found are from T-970, their log rows give no such counts)')
left = sorted(p for p in found if p not in T)
for k, w in REASON.items():
    q = [p for p in left if WHY.get(p, 'method') == k]; print(f'\nout, {w}: {len(q)}\n ', ' '.join(q))
bad = [p for p in WHY if p not in found or p in T]; print('\ncheck, names in WHY that the words do not find:', bad or 'none')
