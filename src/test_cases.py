"""The two further cases of docs/paper.md section 6: multiplicative hashing
and the multiplier, checked against enumeration at small sizes.
Run: python3 src/test_cases.py
"""
from bdd import F, Fn
from circuits import classes as count, derive, prune, run, gap
from hashing import constant, hashed, step
from multiply import (classes, connected, exchanges, multiplier, split,
                      squares)

number = lambda bits: sum(b << i for i, b in enumerate(bits))


def pieces(N, edges):
    root = list(range(N))
    def find(p):
        while root[p] != p:
            root[p] = root[root[p]]
            p = root[p]
        return p
    for p, q in edges:
        root[find(p)] = find(q)
    return find


# -- hashing ------------------------------------------------------------------

assert [constant(n) for n in (6, 8, 16)] == [39, 159, 40503]
for n in (6, 8, 10, 12):
    m, a = n // 2, constant(n)
    h = hashed(n, m, a)
    assert all(number(run(h, x)) == (a * x % 2 ** n) >> (n - m) for x in range(2 ** n))
    # One arithmetic step generates the kernel, at every width.
    find = pieces(2 ** n, [(x, y) for x in range(2 ** n) if (y := step(x, n, m, a)) is not None])
    groups = {}
    for x in range(2 ** n):
        groups.setdefault(find(x), set()).add(number(run(h, x)))
    assert len(groups) == 2 ** m and all(len(g) == 1 for g in groups.values())
    # In bit flips it takes many more than the n - m of plain truncation.
    ids = prune(h, derive(h, n), n)
    assert count(ids, n) == 2 ** m
    assert len(ids) == {6: 11, 8: 12, 10: 45, 12: 79}[n]
    plain = hashed(n, m, 1)
    assert len(prune(plain, derive(plain, n), n)) == n - m

# -- the multiplier -----------------------------------------------------------

for k in (2, 3, 4):
    f = multiplier(k)
    assert all(number(run(f, sum((x >> i & 1) << 2 * i | (y >> i & 1) << 2 * i + 1 for i in range(k))))
               == x * y for x in range(2 ** k) for y in range(2 ** k))
ids = prune(multiplier(4), derive(multiplier(4), 8), 8)
assert count(ids, 8) == len({x * y for x in range(16) for y in range(16)}) == 90 and len(ids) == 30

# Theorem 4: the partial products produce 50 of 512 states at k = 3, and the
# adder tree's identities leave 12 joins missing among them.
f, g = split(3)
image = sorted({number(run(f, s)) for s in range(64)})
G = prune(g, derive(g, 9), 9)
find = pieces(512, [(v, v ^ s) for c, s in G for v in image if v ^ s in image and run([c], v)[0]])
assert len(image) == 50 and len({find(v) for v in image}) - len({x * y for x in range(8) for y in range(8)}) == 12

# Exchanges: each found set generates, contains the exchange (p, 1) for every
# prime p with p * p < 2^k, and is irredundant.
sizes = []
for k in range(2, 8):
    E, C = exchanges(k), classes(k)
    assert all(connected(m, E) for m in C)
    assert all((1, p) in E for p in squares(k))
    assert all(not all(connected(m, E - {e}) for m in C) for e in E)
    sizes.append(len(E))
assert sizes == [0, 1, 3, 7, 14, 27]

print("ok")
