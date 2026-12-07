"""Boolean functions as reduced ordered decision diagrams.

The symbolic engine; no calculus content. A function is an int naming a
node, and equal functions have equal names, so equivalence is ==.
"""
from functools import cache

F, T = 0, 1
nodes = [None, None]            # name -> (variable, low, high)
names = {}


def node(v, lo, hi):
    if lo == hi:
        return lo
    if (v, lo, hi) not in names:
        names[v, lo, hi] = len(nodes)
        nodes.append((v, lo, hi))
    return names[v, lo, hi]


def var(v):
    return node(v, F, T)


def split(u, v):
    """The two cofactors of u on variable v."""
    return nodes[u][1:] if u > T and nodes[u][0] == v else (u, u)


@cache
def ite(c, a, b):
    """If c then a else b: every connective is a case of this."""
    if c == T or a == b:
        return a
    if c == F:
        return b
    v = min(nodes[u][0] for u in (c, a, b) if u > T)
    (c0, c1), (a0, a1), (b0, b1) = split(c, v), split(a, v), split(b, v)
    return node(v, ite(c0, a0, b0), ite(c1, a1, b1))


class Fn(int):
    """A named function with the Boolean operators."""
    __and__ = lambda a, b: Fn(ite(a, b, F))
    __or__ = lambda a, b: Fn(ite(a, T, b))
    __xor__ = lambda a, b: Fn(ite(a, ite(b, F, T), b))
    __invert__ = lambda a: Fn(ite(a, F, T))


def compose(u, sub):
    """u with each variable v replaced by the function sub(v)."""
    @cache
    def go(u):
        if u <= T:
            return u
        v, lo, hi = nodes[u]
        return ite(sub(v), go(hi), go(lo))
    return Fn(go(u))


def value(u, bit):
    """u at the assignment v -> bit(v)."""
    while u > T:
        v, lo, hi = nodes[u]
        u = hi if bit(v) else lo
    return u


def model(u):
    """Some assignment satisfying u, as {variable: bit}; None if there is none.
    Variables it leaves out are free."""
    if u == F:
        return None
    m = {}
    while u != T:
        v, lo, hi = nodes[u]
        m[v], u = (0, lo) if lo != F else (1, hi)
    return m


def count(u, n):
    """Number of assignments to variables 0..n-1 satisfying u."""
    @cache
    def go(u, v):
        if u <= T:
            return u << (n - v)
        w, lo, hi = nodes[u]
        return go(lo, w + 1) + go(hi, w + 1) << (w - v)
    return go(u, 0)
