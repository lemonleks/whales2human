"""Run a program as it is, but with fairer bands from few redrawn units: wider.py K PROGRAM ARGUMENTS.

A band is often made by drawing the n days (tags, groups) again many times and taking the 2.5% and 97.5% points of the results. With few days
it is too narrow. K = 1 moves those two points outward to the shares of the expanded percentile interval (Hesterberg 2015, The American
Statistician 69, 371): the normal probability of -sqrt(n/(n-1)) t(n-1). K = 0 changes nothing. In both cases the file named by MENDED_LOG says
which n each band had and which inputs were opened.

Bands taken from a sorted list by position, v[int(.025 * B)] or v[249], are moved in the same way: the source of the program and of the project's
modules is read, and such a subscript looks up its place through at().

How n is known: draws with replacement of n out of n are counted for each n. A list of B results fits n if n out of n was drawn B times, or a whole
multiple of B. If several n fit, the smallest one counts. If none fits, a list of n to the power n results is read as every redraw of n units."""
import ast
import builtins
import concurrent.futures
import importlib.machinery
import multiprocessing
import multiprocessing.context
import os
import random
import runpy
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.stats import norm, t as student

K, PROGRAM = int(sys.argv[1]), sys.argv[2]
LOG = os.open(os.environ["MENDED_LOG"], os.O_WRONLY | os.O_APPEND | os.O_CREAT)
whole, single, used = Counter(), Counter(), [False]


def note(text):
    os.write(LOG, (text + " 1\n").encode())


def drawn(n, size):
    """Remember that `size` numbers were drawn with replacement from n units."""
    try:
        n = int(n)
        size = size if size is None or isinstance(size, tuple) else tuple(size) if hasattr(size, "__len__") else int(size)
    except (TypeError, ValueError):
        return
    if n < 3:                                                      # two sides are a coin, as in a sign flip, not two days
        return
    if used[0]:                                                    # a new round of draws after a band was taken
        whole.clear(), single.clear()
        used[0] = False
    if size is None:
        single[n] += 1
    elif isinstance(size, int):
        if size == n or n > 2 and size > n and size % n == 0:
            whole[n] += size // n
    elif n in size:
        whole[n] += int(np.prod(size)) // n


def units(length):
    """n of the list of results, or None."""
    for have in ({n: c for n, c in whole.items()}, {n: c / n for n, c in single.items()}):
        fit = sorted(n for n, c in have.items() if 1 <= (r := c / length) and (r < 1.12 or abs(r - round(r)) < 1e-9))
        if fit:
            return fit
    return [n for n in range(4, 9) if length == n ** n]            # every possible redraw listed once, product(days, repeat=n)


def moved(p, n):
    """The share that takes the place of p."""
    if not (0 < p <= .1 or .9 <= p < 1):
        return p
    return float(norm.cdf((n / (n - 1)) ** .5 * student.ppf(p, n - 1)))


ENDS = (.025, .975, .05, .95, .005, .995, .01, .99)


def at(v, index):
    """v[index()], where the place is moved outward if v is a sorted list of results from few redrawn units and the place is one of the usual ends."""
    i = index()
    try:
        if not isinstance(v, (list, tuple, np.ndarray)) or (size := len(v)) < 100 or type(i) is bool or not np.issubdtype(np.asarray(i).dtype, np.integer):
            return v[i]
        places = [int(j) % size for j in np.ravel(i)]
        want = [min(ENDS, key=lambda e: abs((j + .5) / size - e)) for j in places]
        if np.ndim(i) > 1 or not all(abs((j + .5) / size - e) <= 2 / size for j, e in zip(places, want)):
            return v[i]
        x = np.asarray(v)
        if x.dtype.kind not in "fiu" or (np.diff(x, axis=0) < 0).any():
            return v[i]
    except (TypeError, ValueError, IndexError):
        return v[i]
    fit = units(size)
    note(f"[band n={fit[0] if fit else 0} by place{' several' if len(fit) > 1 else ''}]")
    if not fit:
        return v[i]
    used[0] = True
    if not K:
        return v[i]
    new = [min(max(round(moved(e, fit[0]) * size - .5), 0), size - 1) for e in want]
    return v[new[0]] if np.ndim(i) == 0 else v[new]


class Place(ast.NodeTransformer):
    """v[index] -> at(v, lambda: index), if the index may be the place of an end: it holds a share such as .025, a product, a division by 20, 40, ..., or is a number."""

    def visit_Subscript(self, node):
        self.generic_visit(node)
        i = node.slice
        whole = lambda x: isinstance(x, ast.Constant) and type(x.value) is int and x.value >= 1 or isinstance(x, ast.UnaryOp) and isinstance(x.op, ast.USub) and whole(x.operand)
        plain = whole(i) and (abs(ast.literal_eval(i)) >= 4) or isinstance(i, ast.List) and i.elts and all(whole(e) and abs(ast.literal_eval(e)) >= 4 for e in i.elts)
        share = isinstance(i, (ast.Call, ast.BinOp)) and any(isinstance(x, ast.Constant) and (type(x.value) is float and any(abs(x.value - e) < 1e-9 for e in (*ENDS, 2.5, 97.5))
                or type(x.value) is int and x.value in (20, 40, 100, 200, 1000)) or isinstance(x, ast.Mult) for x in ast.walk(i))
        if not isinstance(node.ctx, ast.Load) or not (plain or share) or any(isinstance(x, (ast.NamedExpr, ast.Await, ast.Yield)) for x in ast.walk(i)):
            return node
        none = ast.arguments(posonlyargs=[], args=[], kwonlyargs=[], kw_defaults=[], defaults=[])
        return ast.copy_location(ast.Call(ast.Name("__at__", ast.Load()), [node.value, ast.Lambda(none, i)], []), node)


def reread(source, path):
    return compile(ast.fix_missing_locations(Place().visit(ast.parse(source, path))), path, "exec", dont_inherit=True)


builtins.__at__ = at
as_usual = importlib.machinery.SourceFileLoader.source_to_code
importlib.machinery.SourceFileLoader.source_to_code = lambda self, data, path, **k: (
    reread(data, path) if isinstance(data, bytes) and "/repo/" in str(path) and b"[" in data else as_usual(self, data, path, **k))
runpy._get_code_from_file = lambda *a: (lambda c: c if len(a) == 1 else (c, a[1]))(reread(Path(a[-1]).read_bytes(), str(a[-1])))


def quantile(real, scale):
    def f(a, q, axis=None, *args, **k):
        try:
            x = np.asarray(a)
            length = x.size if axis is None else x.shape[axis]
            p = np.asarray(q, float) / scale
            ends = bool(((p > 0) & (p <= .1) | (p >= .9) & (p < 1)).any())
        except (TypeError, ValueError, IndexError):
            return real(a, q, axis, *args, **k)
        if ends and length >= 100:
            fit = units(length)
            note(f"[band n={fit[0] if fit else 0}{' several' if len(fit) > 1 else ''}]")
            if fit:
                used[0] = True
                if K:
                    q = np.vectorize(lambda v: moved(v, fit[0]), otypes=[float])(p) * scale
                    q = float(q) if q.ndim == 0 else q
        return real(a, q, axis, *args, **k)
    return f


for name, scale in (("quantile", 1), ("percentile", 100), ("nanquantile", 1), ("nanpercentile", 100)):
    setattr(np, name, quantile(getattr(np, name), scale))

nr, Old, OldState, old_rng = np.random, np.random.Generator, np.random.RandomState, np.random.default_rng


def population(a):
    return a if np.ndim(a) == 0 else len(a)


class Generator(Old):
    def integers(self, low, high=None, size=None, dtype=np.int64, endpoint=False):
        if np.ndim(low) == 0 and np.ndim(high) == 0:
            drawn((low if high is None else high - low) + endpoint, size)
        return super().integers(low, high, size, dtype, endpoint)

    def choice(self, a, size=None, replace=True, p=None, axis=0, shuffle=True):
        if replace:
            drawn(population(a), size)
        return super().choice(a, size, replace, p, axis, shuffle)

    def multinomial(self, n, pvals, size=None):
        if np.ndim(n) == 0 and np.ndim(pvals) == 1 and n == len(pvals):
            drawn(n, (int(np.prod(size or 1)), int(n)))
        return super().multinomial(n, pvals, size)


class State(OldState):
    def randint(self, low, high=None, size=None, dtype=int):
        if np.ndim(low) == 0 and np.ndim(high) == 0:
            drawn(low if high is None else high - low, size)
        return super().randint(low, high, size, dtype)

    def choice(self, a, size=None, replace=True, p=None):
        if replace:
            drawn(population(a), size)
        return super().choice(a, size, replace, p)


def default_rng(seed=None):
    return seed if isinstance(seed, Old) else Generator(old_rng(seed).bit_generator)


main = State(nr.mtrand._rand._bit_generator)
nr.default_rng, nr.Generator, nr.RandomState, nr.randint, nr.choice = default_rng, Generator, State, main.randint, main.choice

old_choices, old_choice, old_range = random.Random.choices, random.Random.choice, random.Random.randrange


def choices(self, population, weights=None, *, cum_weights=None, k=1):
    drawn(len(population), k)
    return old_choices(self, population, weights, cum_weights=cum_weights, k=k)


def choice(self, seq):
    drawn(len(seq), None)
    return old_choice(self, seq)


def randrange(self, start, stop=None, step=1):
    drawn(start if stop is None else stop - start, None)
    return old_range(self, start, stop, step) if stop is not None else old_range(self, start)


random.Random.choices, random.Random.choice, random.Random.randrange = choices, choice, randrange
random.choices, random.choice, random.randrange = random._inst.choices, random._inst.choice, random._inst.randrange


def hook(event, args):
    if event == "open" and isinstance(args[0], (str, bytes, os.PathLike)):
        path = os.path.abspath(os.fsdecode(args[0]))
        if "/repo/" not in path and Path(path).suffix in (".csv", ".mat", ".txt", ".zip", ".npz", ".Rdata"):
            note(path)


os.cpu_count = multiprocessing.cpu_count = lambda: 2               # many programs run at a time, each may start two workers
pool, futures = multiprocessing.context.BaseContext.Pool, concurrent.futures.ProcessPoolExecutor.__init__
multiprocessing.context.BaseContext.Pool = lambda self, processes=None, *a, **k: pool(self, min(processes or 2, 2), *a, **k)
concurrent.futures.ProcessPoolExecutor.__init__ = lambda self, max_workers=None, *a, **k: futures(self, min(max_workers or 2, 2), *a, **k)
if "fork" in multiprocessing.get_all_start_methods():
    multiprocessing.set_start_method("fork")                       # the workers of a pool count and move as their parent does
    multiprocessing.Pool = multiprocessing.get_context("fork").Pool
sys.addaudithook(hook)
sys.argv = sys.argv[2:]
sys.path.insert(0, str(Path(PROGRAM).resolve().parent))
runpy.run_path(PROGRAM, run_name="__main__")
