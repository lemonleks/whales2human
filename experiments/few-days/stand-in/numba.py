"""A stand-in for numba that compiles nothing: the marked functions run as plain Python, with the same numbers but slower. It lets programs run where
numba is not installed. Put this file where Python finds it."""


def njit(*args, **options):
    return args[0] if len(args) == 1 and callable(args[0]) and not options else lambda f: f


jit, prange = njit, range
