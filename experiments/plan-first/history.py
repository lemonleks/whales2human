"""Read the project's git history: the commit graph and every version of every file. Standard library only."""
import re
import subprocess

AREAS = ('experiments', 'theories', 'discoveries')


class History:
    def __init__(self, root, at):
        self.root, self.at = str(root), at
        self.index, self.parents, self.when, self.saved, self.author, self.title = {}, [], [], [], [], []
        self.names = []
        self.before = []  # bit set of ancestors for each commit
        for line in self.git('log', at, '--topo-order', '--reverse', '--format=%H%x09%P%x09%at%x09%ct%x09%an%x09%s').split('\n'):
            if not line:
                continue
            h, p, a, c, who, title = line.split('\t', 5)
            i = len(self.names)
            self.index[h] = i
            self.names.append(h)
            ps = [self.index[x] for x in p.split()]
            bits = 0
            for x in ps:
                bits |= self.before[x] | (1 << x)
            self.before.append(bits)
            self.parents.append(ps)
            self.when.append(int(a))
            self.saved.append(int(c))
            self.author.append(who)
            self.title.append(title)
        # path -> blob at the pinned commit. The last entry of versions can be a side branch's text, so it is not used for this.
        self.now = {}
        for line in self.git('ls-tree', '-r', at, '--', *AREAS).split('\n'):
            if line:
                head, path = line.split('\t', 1)
                self.now[path] = head.split()[2]
        self.files = set(self.now)
        self.adds = {}      # path -> [(commit, old path or None)]
        self.versions = {}  # path -> [(commit, blob)], parents first
        self.read_changes()

    def git(self, *args):
        r = subprocess.run(['git', '-C', self.root, '-c', 'core.quotepath=off', *args], capture_output=True, check=True)
        return r.stdout.decode('utf-8', 'replace')

    def read_changes(self):
        common = ['--full-history', '--topo-order', '--reverse', '--raw', '--no-abbrev', '--format=@%H']
        seen = []
        for extra in (['--no-merges', '-M50%'], ['--merges', '-c', '--no-renames']):
            now = None
            for line in self.git('log', self.at, *common, *extra, '--', *AREAS).split('\n'):
                if line.startswith('@'):
                    now = self.index[line[1:]]
                elif line.startswith(':'):
                    head, *paths = line.split('\t')
                    n = len(head) - len(head.lstrip(':'))
                    part = head.lstrip(':').split()
                    blob, kind = part[2 * n + 1], part[-1]
                    seen.append((now, kind, blob, paths))
        seen.sort(key=lambda x: x[0])
        for now, kind, blob, paths in seen:
            f = paths[-1]
            if set(blob) == {'0'}:
                continue
            self.versions.setdefault(f, []).append((now, blob))
            if kind[0] == 'R':
                self.adds.setdefault(f, []).append((now, paths[0]))
            elif set(kind) == {'A'}:
                self.adds.setdefault(f, []).append((now, None))

    def is_before(self, a, b):
        """True if commit a is an ancestor of commit b."""
        return bool(self.before[b] >> a & 1)

    def earliest(self, commits):
        """The commit with no other of the set before it; if several, the one with the earliest author time."""
        roots = [c for c in commits if not any(self.is_before(x, c) for x in commits if x != c)]
        return min(roots, key=lambda c: (self.when[c], c))

    def first(self, path, limit=None, depth=0):
        """Commit in which a file first appears, followed back through renames."""
        adds = [(c, old) for c, old in self.adds.get(path, []) if limit is None or self.is_before(c, limit)]
        if not adds:
            return None
        c = self.earliest([c for c, _ in adds])
        old = dict(adds)[c]
        if old and depth < 8:
            older = self.first(old, c, depth + 1)
            if older is not None:
                return older
        return c

    def text_at(self, wanted):
        """(commit, path) -> blob of the file as it stood in that commit, None if it was not there."""
        wanted = sorted(set(wanted))
        ask = '\n'.join(f'{self.names[c]}:{f}' for c, f in wanted) + '\n'
        r = subprocess.run(['git', '-C', self.root, 'cat-file', '--batch-check=%(objectname) %(objecttype)'], input=ask.encode(),
                           capture_output=True, check=True).stdout.decode().split('\n')
        return {k: (x.split()[0] if x.endswith(' blob') else None) for k, x in zip(wanted, r)}

    def blobs(self, wanted):
        """Texts of many blobs in one call."""
        wanted = sorted(set(wanted))
        r = subprocess.run(['git', '-C', self.root, 'cat-file', '--batch'], input='\n'.join(wanted).encode() + b'\n',
                           capture_output=True, check=True).stdout
        out, at = {}, 0
        for b in wanted:
            end = r.index(b'\n', at)
            head = r[at:end].split()
            size = int(head[2])
            out[b] = r[end + 1:end + 1 + size].decode('utf-8', 'replace')
            at = end + 2 + size
        return out


def order(h, plan, result):
    """Class of a plan commit against a result commit."""
    if plan is None or result is None:
        return 'cannot tell'
    if plan == result:
        return 'cannot tell' if len(h.parents[plan]) > 1 else 'same'
    if h.is_before(plan, result):
        return 'first'
    if h.is_before(result, plan):
        return 'later'
    return 'cannot tell'
