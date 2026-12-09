"""Boolean functions as reduced ordered decision diagrams.

The symbolic engine; no calculus content. A function is an int naming a
node, and equal functions have equal names, so equivalence is ==.

Memory. A function to keep must be held as an Fn: the Fn objects alive in
the program are the roots, and nodes no root reaches are freed when the
table has grown past `limit`. A bare int name (from var, ite or node) is
safe only until the next operator on an Fn. Names are never reused, so a
stale one fails with KeyError, not with a wrong answer.
"""
import gc
from functools import cache
from itertools import count as counter

F, T = 0, 1
nodes = {}                      # name -> (variable, low, high)
names = {}                      # (variable, low, high) -> name
fresh = counter(2)
held = {}                       # name -> number of live Fn objects
floor = 100_000                 # never collect below this many nodes
limit = floor                   # collect when the table passes this
busy = 0                        # inside compose: bare names in flight


def node(v, lo, hi):
    if lo == hi:
        return lo
    lo, hi = int(lo), int(hi)   # the table must hold no Fn, or it roots itself
    if (v, lo, hi) not in names:
        names[v, lo, hi] = u = next(fresh)
        nodes[u] = v, lo, hi
    return names[v, lo, hi]


def collect(*keep):
    """Free every node unreachable from a live Fn or from keep."""
    global limit
    ite.cache_clear()           # first: its keys hold Fn objects alive,
    gc.collect()                # and so do the closures compose leaves
    live, todo = set(), [u for u in (*held, *keep) if u > T]
    while todo:
        u = todo.pop()
        if u not in live:
            live.add(u)
            todo += [w for w in nodes[u][1:] if w > T]
    for u in [u for u in nodes if u not in live]:
        del names[nodes.pop(u)]
    limit = max(floor, 2 * len(nodes))


def room(*keep):
    """Called where no bare name is in flight except keep."""
    if len(nodes) > limit and not busy:
        collect(*keep)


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
    """A named function with the Boolean operators. While it lives, its
    nodes are kept."""
    def __new__(cls, u):
        held[u] = held.get(u, 0) + 1
        return int.__new__(cls, u)

    def __del__(self, held=held):
        if held[self] == 1:
            del held[self]
        else:
            held[self] -= 1

    def __and__(a, b):
        room(a, b)
        return Fn(ite(a, b, F))

    def __or__(a, b):
        room(a, b)
        return Fn(ite(a, T, b))

    def __xor__(a, b):
        room(a, b)
        return Fn(ite(a, ite(b, F, T), b))

    def __invert__(a):
        room(a)
        return Fn(ite(a, F, T))


def compose(u, sub):
    """u with each variable v replaced by the function sub(v)."""
    global busy
    @cache
    def go(u):
        if u <= T:
            return u
        v, lo, hi = nodes[u]
        return ite(sub(v), go(hi), go(lo))
    room(u)
    busy += 1
    try:
        return Fn(go(u))
    finally:
        busy -= 1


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
