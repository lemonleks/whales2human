"""Made-up repositories with a known order of plan and result. No real history is read.

  python3 -I test_order.py          planted cases
  python3 -I test_order.py rates    how often the comparison of yes rates raises a false alarm, and what it can find
"""
import os
import random
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import order as O  # noqa: E402
from history import History  # noqa: E402

PAGE = '# T\n\n[Plan](../../experiments/{0}{1})\n\n**The answer is that nothing of the kind was seen here.** 12 of 40.\n'


class Repo:
    def __init__(self, root):
        self.root, self.t, self.want = root, 1_700_000_000, {}
        self.git('init', '-q', '-b', 'main')
        self.save({'README.md': 'x'}, 'start')

    def git(self, *a, **env):
        e = dict(os.environ, GIT_AUTHOR_NAME='a', GIT_COMMITTER_NAME='a', GIT_AUTHOR_EMAIL='a@example.org',
                 GIT_COMMITTER_EMAIL='a@example.org', GIT_CONFIG_GLOBAL='/dev/null', **env)
        return subprocess.run(['git', '-C', self.root, *a], check=True, capture_output=True, text=True, env=e).stdout

    def save(self, files, title='work'):
        for f, t in files.items():
            p = os.path.join(self.root, f)
            os.makedirs(os.path.dirname(p) or self.root, exist_ok=True)
            open(p, 'w').write(t)
        self.t += 600
        self.git('add', '-A')
        self.git('commit', '-q', '-m', title, GIT_AUTHOR_DATE=f'{self.t} +0000', GIT_COMMITTER_DATE=f'{self.t} +0000')

    def branch(self, n):
        self.git('checkout', '-q', '-b', n, 'main')

    def merge(self, n, number):
        self.t += 60
        self.git('checkout', '-q', 'main')
        self.git('merge', '-q', '--no-ff', '-m', f'Merge pull request #{number} from someone/{n}', n,
                 GIT_AUTHOR_DATE=f'{self.t} +0000', GIT_COMMITTER_DATE=f'{self.t} +0000')


def planted(root):
    r = Repo(root)
    text = '\n'.join(f'rule {i} of the plan says what is counted' for i in range(12)) + '\n'
    cases = {
        'one': ('first', [{'plan'}, {'out'}, {'page'}]),
        'two': ('same', [{'plan', 'out', 'page'}]),
        'three': ('later', [{'out'}, {'plan', 'page'}]),
        'four': ('first', [{'dry', 'plan'}, {'out'}, {'page'}]),       # a dry run on made-up data beside the plan
        'five': ('first', [{'dry'}, {'plan'}, {'page'}]),               # a dry run before the plan
        'six': ('first', [{'plan', 'stub'}, {'out', 'page'}]),          # a page that says "no result yet"
        'seven': ('first', [{'plan', 'readme'}, {'out'}]),              # replay instructions beside the plan
        'eight': ('same', [{'plan', 'page'}, {'out'}]),                 # the page has the answer before the table
        'nine': ('later', [{'page'}, {'plan'}]),
    }
    for k, (n, (want, steps)) in enumerate(cases.items()):
        for flat in (False, True):
            s = n + ('-flat' if flat else '')
            at = f'experiments/{s}-' if flat else f'experiments/{s}/'
            page = PAGE.format(s + ('-' if flat else '/'), 'plan.md')
            what = {'plan': (at + 'plan.md', text), 'out': (at + 'output.txt', '12 of 40\n'), 'page': (f'theories/failed/{s}.md', page),
                    'dry': (at + 'results.txt', 'made-up whales, 200 rounds\n0.05\n'),
                    'stub': (f'theories/failed/{s}.md', '# T\n\nNo result yet. [Plan](../../experiments/' + (s + '-' if flat else s + '/') + 'plan.md)\n'),
                    'readme': (f'experiments/{s}.md' if flat else at + 'README.md', '# Replay\n\n[Plan](' + (s + '-' if flat else '') + 'plan.md). Run the program.\n')}
            r.branch(s)
            for step in steps:
                r.save(dict(what[w] for w in step))
            r.merge(s, 100 + k)
            r.want[s if flat else s + '/'] = want
    # a folder that was renamed after the result, both files in one commit
    r.branch('old')
    r.save({'experiments/old/plan.md': text})
    r.save({'experiments/old/output.txt': '12 of 40, and more rows\n' * 5})
    os.rename(root + '/experiments/old', root + '/experiments/renamed')
    r.save({}, 'rename')
    r.merge('old', 200)
    r.want['renamed/'] = 'first'
    # plan and result on two branches that never saw each other
    r.branch('left'); r.save({'experiments/apart/plan.md': text})
    r.git('checkout', '-q', '-b', 'right', 'main'); r.save({'experiments/apart/output.txt': '12 of 40\n'})
    r.merge('left', 201); r.merge('right', 202)
    r.want['apart/'] = 'cannot tell'
    # a branch pressed into one commit, with the list of its commits in the message
    r.branch('pressed')
    r.save({'experiments/pressed/plan.md': text, 'experiments/pressed/output.txt': '12 of 40\n'}, 'Study (#9)\n\n* plan\n\n* score\n')
    r.merge('pressed', 203)
    r.want['pressed/'] = 'cannot tell'
    # a rebase: the committer clock is new, the order stays
    r.branch('rebased')
    r.save({'experiments/rebased/plan.md': text}); r.save({'experiments/rebased/output.txt': '12 of 40\n'})
    r.git('checkout', '-q', 'main'); r.save({'other.txt': 'y'})
    r.git('checkout', '-q', 'rebased'); r.git('rebase', '-q', 'main')
    r.merge('rebased', 204)
    r.want['rebased/'] = 'first'
    # plan text after the result
    for n, new in (('grown', text + '\nAdded 24 December 2026 after the score: one more check.\n'), ('altered', text.replace('rule 3', 'law 3'))):
        r.branch(n)
        r.save({f'experiments/{n}/plan.md': text}); r.save({f'experiments/{n}/output.txt': '12 of 40\n'})
        r.save({f'experiments/{n}/plan.md': new}); r.merge(n, 205)
        r.want[n + '/'] = 'first'
    # a page and a plan changed on two branches: the side branch is listed last, but main keeps the other text
    page = PAGE.format('sides/', 'plan.md')
    r.branch('sides')
    r.save({'experiments/sides/plan.md': text}); r.save({'experiments/sides/output.txt': '12 of 40\n'})
    r.merge('sides', 206)
    r.branch('paged'); r.save({'experiments/paged/plan.md': text}); r.save({'theories/failed/paged.md': page.replace('sides/', 'paged/')})
    r.merge('paged', 207)
    r.branch('stale')
    r.save({'experiments/sides/plan.md': text.replace('rule 5', 'law 5'), 'theories/failed/paged.md': '# T\n\nAn older text without a link.\n'})
    r.git('checkout', '-q', 'main')
    r.t += 60
    r.git('merge', '-q', '--no-ff', '-s', 'ours', '-m', 'Merge pull request #208 from someone/stale', 'stale',
          GIT_AUTHOR_DATE=f'{r.t} +0000', GIT_COMMITTER_DATE=f'{r.t} +0000')
    r.want['sides/'] = r.want['paged/'] = 'first'
    return r


def cases():
    with tempfile.TemporaryDirectory() as d:
        r = planted(d)
        h = History(d, r.git('rev-parse', 'main').strip())
        t, _ = O.pairs(h)
        bad = 0
        for s, want in r.want.items():
            got = O.judge(h, t[s]) if t[s]['R'] is not None else 'no result found'
            bad += got != want
            print(f'{s:14s} planted {want:12s} read {got}{"" if got == want else "   <-- WRONG"}')
        rows = {x['study']: x for x in O.count(h, t, os.path.join(d, 'x.csv'))}
        for s, want in (('grown/', 'note'), ('altered/', 'rewritten'), ('one/', 'none'), ('sides/', 'none')):
            bad += rows[s]['text'] != want
            print(f'{s:14s} plan text {rows[s]["text"]}, planted {want}')
        assert rows['one/']['lead'] == 600 and rows['one/']['owner'] == 'someone' and rows['one/']['pr'] == '100'
        print('wrong', bad, 'of', len(r.want) + 4)
        return bad


def paired(diffs, rnd, rounds=400):
    """diffs: contributor -> list of yes(late) - yes(first). Signs turned by whole contributor."""
    n = sum(map(len, diffs.values()))
    if not n:
        return 0, 1
    seen = sum(map(sum, diffs.values())) / n
    parts = [sum(v) for v in diffs.values()]
    hit = sum(abs(sum(p if rnd.random() < .5 else -p for p in parts)) / n >= abs(seen) - 1e-12 for _ in range(rounds))
    return seen, (hit + 1) / (rounds + 1)


def rates(worlds=600):
    """Contributors differ in how often they say yes AND in how often the plan comes late. No link inside a contributor."""
    rnd = random.Random(7)
    sizes = [60, 50, 25, 15, 12, 10, 8, 8, 6, 6, 5, 5, 4, 4, 4, 3, 3, 3] + [2] * 12 + [1] * 25
    for extra in (0, .1, .2, .3):
        raw = own = 0
        for _ in range(worlds):
            late, first, d = [], [], {}
            for k, n in enumerate(sizes):
                y = min(.95, max(.02, rnd.betavariate(1.5, 3.5)))
                w = .3 + 2 * y  # contributors who say yes more also come late more
                for _ in range(max(1, round(n * w / 1.2 * .5))):
                    a, b = rnd.random() < min(1, y + extra), rnd.random() < y
                    late.append(a); first.extend([b])
                    d.setdefault(k, []).append(a - b)
                first.extend(rnd.random() < y for _ in range(round(n * (2 - w))) if w < 2)
            p, q, n, m = sum(late) / len(late), sum(first) / len(first), len(late), len(first)
            c = (sum(late) + sum(first)) / (n + m)
            raw += abs(p - q) > 1.96 * (c * (1 - c) * (1 / n + 1 / m)) ** .5
            s, pv = paired(d, rnd, 200)
            own += pv < .05 and s > 0 if extra else pv < .05
        print(f'planted extra yes {100 * extra:3.0f} points: plain comparison says "different" {raw / worlds:.2f}, matched by contributor {own / worlds:.2f}  (pairs about {len(late)})')


if __name__ == '__main__':
    if sys.argv[1:] == ['rates']:
        rates()
    else:
        sys.exit(1 if cases() else 0)
