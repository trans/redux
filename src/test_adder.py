"""Run: python3 src/test_adder.py"""
from random import Random
from adder import *
from circuits import classes, derive, gap, irreducible, reduce, same, sound

rnd = Random(0)

for k in range(1, 33):
    f, ids = adder(k), identities(k)
    # sound, with the widest possible guards; complete and canonical
    assert all(sound(f, c, t) and c == same(f, t) for c, t in ids)
    assert gap(f, ids, 2 * k) is None
    # the irreducible states are the bijective binary numerals, one per sum
    assert irreducible(ids) == normal(k)
    assert classes(ids, 2 * k) == 2 ** (k + 1) - 1
    # derive, knowing nothing about addition, finds exactly these
    assert set(derive(f, 2 * k)) == set(ids)
    # rewriting reaches the numeral of the sum
    for _ in range(20):
        a, b = rnd.randrange(2 ** k), rnd.randrange(2 ** k)
        assert reduce(ids, state(a, b, k)) == canon(a + b)

print("ok")
