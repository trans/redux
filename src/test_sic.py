"""The laws of the calculus, checked across unrelated systems.
Run: python3 src/test_sic.py"""
from itertools import product
from math import inf, isclose, log2
from random import Random
from sic import *

rnd = Random(0)
N = range(256)
bit = lambda i: lambda x: x ^ (1 << i)

# -- generation: elementary identities and their completeness -----------------

# Each primitive comes with identities; orbits == kernel says they are complete.
assert orbits([], N) == kernel(lambda x: 2 * x, N)                  # preservation
assert orbits([bit(0)], N) == kernel(lambda x: x // 2, N)           # bit erasure
assert orbits([lambda x: x + 12], N) == kernel(lambda x: x % 12, N) # periodic
assert orbits([bit(i) for i in (0, 1, 6)], N) == kernel(lambda x: x & 0b10111100, N)

# Linear circuit (x0^x1, x1^x2, x2^x0): one identity (flip all), rank 2.
lin = lambda x: (x ^ (x >> 1) ^ ((x & 1) << 2)) & 7
assert orbits([lambda x: x ^ 7], range(8)) == kernel(lin, range(8))
assert bits(kernel(lin, range(8))) == 2

# Nonlinear gate: AND has no unconditional identity, only conditional ones:
# "if a = 0, b is free" and "if b = 0, a is free".
B2 = list(product((0, 1), repeat=2))
AND = lambda s: s[0] & s[1]
and_ids = [lambda s: (s[0], 1 - s[1]) if not s[0] else None,
           lambda s: (1 - s[0], s[1]) if not s[1] else None]
assert orbits(and_ids, B2) == kernel(AND, B2)
# Partial coverage is detected, not assumed: one identity alone is sound, incomplete.
half = orbits(and_ids[:1], B2)
assert refines(half, kernel(AND, B2)) and half != kernel(AND, B2)

# -- composition: identities of a circuit from identities of its gates --------

# out = (a AND b) XOR c, built as g . f with f = (a AND b, c), g = XOR.
B3 = list(product((0, 1), repeat=3))
f = lambda s: (s[0] & s[1], s[2])
g = lambda t: t[0] ^ t[1]
f_ids = [lambda s: (s[0], 1 - s[1], s[2]) if not s[0] else None,
         lambda s: (1 - s[0], s[1], s[2]) if not s[1] else None]
g_ids = [lambda t: (1 - t[0], 1 - t[1])]
derived = orbits(f_ids + [lift(f, H, B3) for H in g_ids], B3)
assert derived == kernel(lambda s: g(f(s)), B3)

# The same law on random nonlinear maps, with identities taken from the kernels.
for _ in range(50):
    X, Y = range(64), range(16)
    tf, tg = [rnd.choice(Y) for _ in X], [rnd.choice(range(6)) for _ in Y]
    f, g = tf.__getitem__, tg.__getitem__
    im = sorted(set(tf))
    Rf, Rg = kernel(f, X), kernel(g, im)
    Rgf = kernel(lambda x: g(f(x)), X)
    assert transport(f, Rg, X) == Rgf
    assert orbits([Rf.get, lift(f, Rg.get, X)], X) == Rgf
    # rank-like laws for a second observation h of the same input
    th = [rnd.choice(range(6)) for _ in X]
    Rh = kernel(th.__getitem__, X)
    assert meet(Rf, Rh) == kernel(lambda x: (tf[x], th[x]), X)       # pairing
    assert max(bits(Rf), bits(Rh)) <= bits(meet(Rf, Rh)) <= bits(Rf) + bits(Rh) + 1e-9
    assert bits(Rgf) <= min(bits(Rf), bits(Rg))                      # data processing
    assert refines(Rf, join(Rf, Rh)) and refines(meet(Rf, Rh), Rf)   # lattice order
    XY = list(product(X, Y))                                         # product
    assert isclose(bits(kernel(lambda p: (f(p[0]), g(p[1])), XY)),
                   bits(Rf) + bits(kernel(g, Y)))

# -- recurrence ---------------------------------------------------------------

h = lambda x: x // 2
assert lifetime(h, 5, 4) == 1 and lifetime(h, 8, 15) == 3
assert lifetime(lambda x: x + 1, 0, 1, cap=50) == inf
assert all(lifetime(h, x, z) <= max(lifetime(h, x, y), lifetime(h, y, z))
           for x in range(16) for y in range(16) for z in range(16))

# The lifetime distribution is the pair count of the kernel hierarchy.
X, k = range(64), lambda r: kernel(lambda x: x >> r, range(64))
for r in range(8):
    assert pairs(k(r)) == sum(lifetime(h, x, y) <= r for x in X for y in X if x < y)

# Asynchronous merging: r + s is a metric but, unlike lifetime, not an
# ultrametric, and its depth-bounded form is not even transitive.
d = lambda x, y: sum(merge(h, x, y))
assert merge(h, 4, 1) == (2, 0) and merge(h, 5, 6) == (2, 2)
assert all(d(x, z) <= d(x, y) + d(y, z) for x in range(16) for y in range(16) for z in range(16))
assert d(4, 1) > max(d(4, 2), d(2, 1))

# Limits on random maps: synchronous classes are the periodic points,
# asynchronous classes the cycles; the gap between them is phase.
for _ in range(50):
    X = range(200)
    t = [rnd.choice(X) for _ in X]
    f = t.__getitem__
    periodic = {x for x in X if x in list(path(f, f(x)))}
    Rs, Ra = eventual(f, X), connected(f, X)
    assert len(set(Rs.values())) == len(periodic)
    assert len(set(Ra.values())) == len(set(connected(f, periodic).values()))
    assert refines(Rs, Ra)
    assert all((merge(f, x, y) is not None) == (Ra[x] == Ra[y]) for x in X[:20] for y in X[:20])

# Observer-relative kernels. A mod-6 counter read mod 2 is a 2-state machine;
# read at zero it needs all 6.
tick = lambda s, a: (s + a) % 6
assert bits(observable(range(6), tick, lambda s: s % 2, (1,))) == 1
assert bits(observable(range(6), tick, lambda s: s == 0, (1,))) == log2(6)

# Dead state in a program: (i, acc, scratch) where scratch never reaches the
# output. The calculus finds exactly the identity "scratch is free".
P = list(product(range(4), range(8), range(4)))
run = lambda s, _: ((s[0] + 1) % 4, (s[1] + s[0]) % 8, (s[2] * 3 + s[1]) % 4)
free = lambda s: (s[0], s[1], (s[2] + 1) % 4)
assert observable(P, run, lambda s: s[1], (0,)) == orbits([free], P)

print("ok")
