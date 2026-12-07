"""Structural Information Calculus -- minimal prototype.

One primitive: the kernel of a function, represented by its canonical
reduction R (each input -> least member of its equivalence class).
Everything else (measurement, transport, lifetime, minimization,
completeness) is built from it.
"""
from itertools import count
from math import inf, log2


# -- finite calculus ---------------------------------------------------------

def kernel(f, X):
    """Canonical reduction R of f on X: x -> min{y in X : f(y) = f(x)}."""
    rep = {}
    for x in sorted(X):
        rep.setdefault(f(x), x)
    return {x: rep[f(x)] for x in X}


def bits(R):
    """Distinctions retained, in bits: log2 |X / K|."""
    return log2(len(set(R.values())))


def transport(f, Rg, X):
    """Pull the kernel of g back through f: K_{g.f} = (f x f)^-1 K_g."""
    return kernel(lambda x: Rg[f(x)], X)


def lifetime(f, x, y, cap=10_000):
    """Least r with f^r(x) = f^r(y); inf if none within cap."""
    for r in range(cap):
        if x == y:
            return r
        x, y = f(x), f(y)
    return inf


def minimize(states, step, observe, alphabet):
    """Observable-dependent kernel (Moore minimization) as a kernel fixpoint."""
    R = kernel(observe, states)
    while True:
        R2 = kernel(lambda s: (R[s], *(R[step(s, a)] for a in alphabet)), states)
        if R2 == R:
            return R
        R = R2


def coverage(rule, f, X):
    """How much of f's kernel a rewrite rule accounts for.

    rule(x) returns an f-equivalent smaller state, or None at normal form.
    Returns |image| / |normal forms|: 1.0 means the rule is complete on X.
    Raises if the rule is unsound.
    """
    def normal(x):
        while (y := rule(x)) is not None:
            assert f(y) == f(x), f"unsound: {x} -> {y}"
            x = y
        return x
    return len({f(x) for x in X}) / len({normal(x) for x in X})


# -- Syracuse ----------------------------------------------------------------

def syracuse(a):
    """S_a(x) = oddpart(a x + 1) on positive odd x."""
    def S(x):
        y = a * x + 1
        return y // (y & -y)
    return S


def strip(a):
    """Inverse of the generator Q_a(x) = 2^p x + (2^p - 1)/a, p = ord_a(2)."""
    p = next(p for p in count(1) if pow(2, p, a) == 1)
    c = (2**p - 1) // a
    def rule(x):
        y, r = divmod(x - c, 2**p)
        return y if r == 0 and y > 0 and y % 2 else None
    return rule


def preimages(a, z):
    """Odd y with S_a(y) = z, ascending. Empty if 1/z is not a power of 2 mod a."""
    hits = [j for j in range(1, a) if (pow(2, j, a) * z - 1) % a == 0]
    if hits:
        p = next(p for p in count(1) if pow(2, p, a) == 1)
        for j in count(hits[0], p):
            yield (2**j * z - 1) // a


def least(a, z, r, best=inf):
    """min{y : S_a^r(y) = z}, by branch and bound over inverse branches.

    Each inverse step shrinks by at most a/2, so a branch through y cannot
    beat `best` once y (2/a)^(r-1) > best + 1.
    """
    if r == 0:
        return min(z, best)
    for y in preimages(a, z):
        if y * 2**(r - 1) >= (best + 1) * a**(r - 1):
            break
        best = least(a, y, r - 1, best)
    return best


def canon(a, x, r):
    """R_r(x) = min{y : S_a^r(y) = S_a^r(x)}, without enumerating inputs."""
    S, z = syracuse(a), x
    for _ in range(r):
        z = S(z)
    return least(a, z, r, x)
