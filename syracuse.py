"""Case study: Syracuse maps S_a as a client of the calculus."""
from itertools import count
from math import inf


def order(a):
    return next(p for p in count(1) if pow(2, p, a) == 1)


def syracuse(a):
    """S_a(x) = oddpart(a x + 1) on positive odd x."""
    def S(x):
        y = a * x + 1
        return y // (y & -y)
    return S


def strip(a):
    """Erasure identity: inverse of Q_a(x) = 2^p x + (2^p - 1)/a."""
    p = order(a)
    c = (2**p - 1) // a
    def G(x):
        y, r = divmod(x - c, 2**p)
        return y if r == 0 and y > 0 and y % 2 else None
    return G


def preimages(a, z):
    """Odd y with S_a(y) = z, ascending."""
    hits = [j for j in range(1, a) if (pow(2, j, a) * z - 1) % a == 0]
    if hits:
        for j in count(hits[0], order(a)):
            yield (2**j * z - 1) // a


def least(a, z, r, best=inf):
    """min{y : S_a^r(y) = z} by branch and bound: an inverse step shrinks
    by at most a/2, so prune once y (2/a)^(r-1) > best + 1."""
    if r == 0:
        return min(z, best)
    for y in preimages(a, z):
        if y * 2**(r - 1) >= (best + 1) * a**(r - 1):
            break
        best = least(a, y, r - 1, best)
    return best


def canon(a, x, r):
    """R_r(x) without enumerating inputs."""
    S, z = syracuse(a), x
    for _ in range(r):
        z = S(z)
    return least(a, z, r, x)
