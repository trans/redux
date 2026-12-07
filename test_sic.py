"""Phase 2: the calculus reproduces known results. Run: python3 test_sic.py"""
from math import inf
from sic import *

N = range(1, 257)

# Elementary systems: preservation, bit erasure, periodic classes.
assert bits(kernel(lambda x: 2 * x, N)) == 8
assert bits(kernel(lambda x: x // 2, range(256))) == 7
assert bits(kernel(lambda x: x % 12, N)) == log2(12)

# Linear Boolean circuit: retained bits = rank. (x0^x1, x1^x2, x2^x0) has rank 2.
lin = lambda x: (x ^ (x >> 1) ^ ((x & 1) << 2)) & 7
assert bits(kernel(lin, range(8))) == 2

# Nonlinear: AND gate keeps log2(2) = 1 of 2 bits; no rank needed.
assert bits(kernel(lambda x: x & (x >> 1) & 1, range(4))) == 1

# Backward transport equals the kernel of the composite.
f, g = (lambda x: x * x % 97), (lambda y: y % 5)
assert transport(f, kernel(g, {f(x) for x in N}), N) == kernel(lambda x: g(f(x)), N)

# Recurrence: nested kernels and the lifetime ultrametric.
h = lambda x: x // 2
assert lifetime(h, 5, 4) == 1 and lifetime(h, 8, 15) == 3
assert lifetime(lambda x: x + 1, 0, 1, cap=50) == inf
assert all(lifetime(h, x, z) <= max(lifetime(h, x, y), lifetime(h, y, z))
           for x in range(16) for y in range(16) for z in range(16))

# Automaton minimization: mod-6 counter observed mod 2 has 2 states...
R = minimize(range(6), lambda s, a: (s + a) % 6, lambda s: s % 2, (1,))
assert len(set(R.values())) == 2
# ...observed at zero it needs all 6.
R = minimize(range(6), lambda s, a: (s + a) % 6, lambda s: s == 0, (1,))
assert len(set(R.values())) == 6

# Syracuse: suffix stripping is sound and complete for a = 3, 5, 7, 9, 11.
odd = range(1, 20001, 2)
for a in (3, 5, 7, 9, 11):
    assert coverage(strip(a), syracuse(a), odd) == 1.0
# An incomplete rule is detected: for a = 3, stripping 0101 only does half the job.
half = lambda x: (x - 5) // 16 if x % 16 == 5 and x > 5 and (x - 5) // 16 % 2 else None
assert coverage(half, syracuse(3), odd) < 1.0

# Higher-order canonicalization agrees with brute-force enumeration.
def brute(a, x, r):
    S = syracuse(a)
    def it(y):
        for _ in range(r):
            y = S(y)
        return y
    return next(y for y in range(1, x + 1, 2) if it(y) == it(x))

for a in (3, 5, 7):
    for r in range(5):
        for x in range(1, 600, 2):
            assert canon(a, x, r) == brute(a, x, r), (a, x, r)

print("ok")
