"""The circuit calculus, checked against enumeration where enumeration is
possible, and run where it is not.
Run: python3 src/test_circuits.py"""
from random import Random
import sic
from bdd import F, T, Fn
from circuits import *

rnd = Random(0)


def agrees(f, ids, n):
    """The symbolic answers equal the enumerated ones on all 2^n states."""
    X = range(2 ** n)
    R = sic.kernel(lambda x: run(f, x), X)
    step = lambda c, t: lambda x: x ^ t if run([c], x)[0] else None
    return (all(sound(f, c, t) for c, t in ids)
            and sic.orbits([step(c, t) for c, t in ids], X) == R
            and all(reduce(ids, x) == R[x] for x in X)
            and classes(ids, n) == len(set(R.values())))


def random_circuit(n, gates, outs):
    """Random AND / XOR / NOT gates over the inputs and earlier wires."""
    w = inputs(n)
    for _ in range(gates):
        a, b = rnd.choice(w), rnd.choice(w)
        w.append(rnd.choice([a & b, a ^ b, ~a]))
    return rnd.sample(w, outs)


# -- generation and completeness on the elementary gates ----------------------

a, b, c = inputs(3)

# XOR: one unconditional identity (flip both), complete.
assert same([a ^ b], 0b11) == T
assert gap([a ^ b], [(T, 0b11)], 2) is None

# AND: no unconditional identity, two conditional ones, complete together.
assert same([a & b], 0b01) == ~b and same([a & b], 0b10) == ~a
and_ids = [(~b, 0b01), (~a, 0b10)]
assert gap([a & b], and_ids, 2) is None and agrees([a & b], and_ids, 2)

# Partial coverage is detected, with a witness: 00 ~ 10 is the missing identity.
assert gap([a & b], and_ids[:1], 2) == (0b00, 0b10)

# An unsound identity is rejected: flipping a is visible when b = 1.
assert not sound([a & b], T, 0b01)

# derive finds complete identities unaided.
for f, n in ([a & b], 2), ([a | b], 2), ([a & b ^ c], 3), ([a & b, b & c], 3):
    assert agrees(f, derive(f, n), n)

# -- linear circuits: kernel and rank -----------------------------------------

# (x0^x1, x1^x2, x2^x0): one identity (flip all), rank 2.
lin = [a ^ b, b ^ c, c ^ a]
assert derive(lin, 3) == [(T, 0b111)] and bits(derive(lin, 3), 3) == 2

# Random linear maps: the identities are unconditional, as many as the nullity.
f = None
for _ in range(20):
    n = 8
    rows = [rnd.randrange(2 ** n) for _ in range(5)]
    f = [fold(Fn.__xor__, (x for i, x in enumerate(inputs(n)) if r >> i & 1), Fn(F))
         for r in rows]
    ids = derive(f, n)
    rank = sic.bits(sic.kernel(lambda x: run(f, x), range(2 ** n)))
    assert all(c == T for c, _ in ids) and len(ids) == n - rank == n - bits(ids, n)

# -- nonlinear circuits against enumeration -----------------------------------

for _ in range(40):
    n = rnd.randint(3, 7)
    f = random_circuit(n, 12, rnd.randint(1, 3))
    assert agrees(f, derive(f, n), n)

# -- composition --------------------------------------------------------------

f = None
for _ in range(20):
    n, m = 6, 3
    f, g = random_circuit(n, 10, m), random_circuit(m, 6, 2)
    gf = after(g, f)
    assert all(run(gf, x) == run(g, sum(y << j for j, y in enumerate(run(f, x))))
               for x in range(2 ** n))
    f_ids, g_ids = derive(f, n), derive(g, m)
    # monotonicity: what f erases stays erased, so its identities seed g.f
    assert all(sound(gf, c, t) for c, t in f_ids)
    assert agrees(gf, derive(gf, n, f_ids), n)
    for t in range(1, 2 ** n):
        # an identity of g, pulled back along any direction, is an identity of g.f
        assert all(sound(gf, *lift(f, c, s, t)) for c, s in g_ids)
        # chain rule: t is invisible to g.f where it moves f(x) by an s invisible to g
        assert same(gf, t) == any_of(lift(f, same(g, s), s, t)[0] for s in range(2 ** m))

# -- beyond enumeration -------------------------------------------------------

# 64 inputs: AND and parity each retain one bit; their identities number 64 and 63.
n = 64
xs = inputs(n)
conj, parity = derive([all_of(xs)], n), derive([fold(Fn.__xor__, xs)], n)
assert (len(conj), bits(conj, n)) == (64, 1) and (len(parity), bits(parity, n)) == (63, 1)
assert reduce(conj, 2 ** 64 - 2) == 0 and reduce(conj, 2 ** 64 - 1) == 2 ** 64 - 1

# A 32-bit adder (64 inputs, 33 outputs) retains exactly its 2^33 - 1 sums,
# and 63 conditional identities describe everything it erases.
k = 32
A, B = inputs(2 * k)[::2], inputs(2 * k)[1::2]
carry, total = Fn(F), []
for x, y in zip(A, B):
    total.append(x ^ y ^ carry)
    carry = x & y | carry & (x ^ y)
add = derive(total + [carry], 2 * k)
assert classes(add, 2 * k) == 2 ** (k + 1) - 1 and len(add) == 2 * k - 1
assert not any(c == T for c, _ in add)

# -- memory -------------------------------------------------------------------

# Collecting at every step changes no answer, and frees what nothing holds.
import bdd
bdd.floor = bdd.limit = 0
n = 6
f = None
collisions.cache_clear()
bdd.collect()
kept = len(bdd.nodes)
for _ in range(20):
    f = random_circuit(n, 12, 3)
    assert agrees(f, prune(f, derive(f, n), n), n)
del f
collisions.cache_clear()
bdd.collect()
assert len(bdd.nodes) == kept

print("ok")
