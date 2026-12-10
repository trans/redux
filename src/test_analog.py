"""Run: python3 src/test_analog.py"""
from random import Random
from adder import add
from analog import *
from circuits import *
from syracuse import order

rnd = Random(0)
number = lambda bits: sum(b << i for i, b in enumerate(bits))

# -- one round: Syracuse's generator, in place --------------------------------

for a in (3, 5, 7, 9, 11):
    for n in range(order(a) + 1, order(a) + 9):
        f, ids = analog(inputs(n), a), identities(n, a)
        assert all(number(run(f, x)) == a * x + (x & -x) for x in rnd.sample(range(2 ** n), 8))
        # sound with the widest guards, complete and canonical, n - p of them
        assert all(sound(f, c, t) and c == same(f, t) for c, t in ids)
        assert gap(f, ids, n) is None and len(ids) == n - order(a)
        # and what derive finds, once its redundant identities are pruned
        assert set(prune(f, derive(f, n), n)) == set(ids)

# 64 bits, a = 3: a quarter of all states are erased into the rest.
f, ids = analog(inputs(64)), identities(64)
assert gap(f, ids, 64) is None and classes(ids, 64) == 3 * 2 ** 62 + 1

# -- what the fan-out does to the adder's identities --------------------------

# F_3 = g . f with f the fan-out X -> (X, 2X, lowbit X), g a three-operand adder.
n = 6
x = inputs(n)
f = x + [Fn(F)] + x + lowbit(x)                     # n + (n + 1) + n wires
w = inputs(len(f))
g = add(add(w[:n], w[n:2 * n + 1]), w[2 * n + 1:])[:n + 2]
gf = after(g, f)
assert gf == analog(x)
g_ids = prune(g, derive(g, len(f)), len(f))
directions = range(1, 2 ** n)
# No identity of the adder, pulled back along any direction, applies anywhere:
# each one leads out of the image of the fan-out.
assert all(lift(f, c, s, t)[0] == F for c, s in g_ids for t in directions)
# Yet the composite erases. Each of its identities moves four wires at once,
# a product of the adder's identities whose middle states are not in the image.
for c, t in identities(n):
    moved = {number(run(f, x ^ t)) ^ number(run(f, x)) for x in range(2 ** n) if run([c], x)[0]}
    assert len(moved) == 1 and bin(moved.pop()).count("1") == 4
    for x in (x for x in range(2 ** n) if run([c], x)[0]):
        u, v = number(run(f, x)), number(run(f, x ^ t))
        assert u != v and reduce(g_ids, u) == reduce(g_ids, v)

# -- more rounds --------------------------------------------------------------

# What r rounds erase, r + 1 rounds erase: earlier identities seed later ones.
n, f, ids = 10, inputs(10), []
for r in range(1, 4):
    f = analog(f)
    assert all(sound(f, c, t) for c, t in ids)
    ids = derive(f, n, ids)
    assert all(number(run(f, x)) == number(run(f, reduce(ids, x))) for x in range(2 ** n))

# -- the steady state ----------------------------------------------------------

# F(y) <= 4y, with equality exactly at powers of 2: the height never rises.
# Below 2^12 the kernel settles on the level sets of the final height.
from explore_steady import F as F3, descent, height
assert all((F3(y) <= 4 * y) and ((F3(y) == 4 * y) == (y & (y - 1) == 0)) for y in range(1, 2 ** 12))
assert descent(12)[-1] == len({height(x)[0] for x in range(1, 2 ** 12)}) == 34

print("ok")
