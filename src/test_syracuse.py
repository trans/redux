"""Run: python3 src/test_syracuse.py"""
from sic import kernel, orbits
from syracuse import *

# Suffix stripping is a complete set of identities for a = 3, 5, 7, 9, 11.
odd = range(1, 20001, 2)
for a in (3, 5, 7, 9, 11):
    assert orbits([strip(a)], odd) == kernel(syracuse(a), odd)

# Higher-order canonicalization agrees with enumeration.
def brute(a, x, r):
    S = syracuse(a)
    def it(y):
        for _ in range(r):
            y = S(y)
        return y
    return next(y for y in range(1, x + 1, 2) if it(y) == it(x))

assert all(canon(a, x, r) == brute(a, x, r)
           for a in (3, 5, 7) for r in range(5) for x in range(1, 600, 2))
print("ok")
