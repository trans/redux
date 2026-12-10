"""When do the identities of g, pulled back through f, describe g . f?

The theorem (docs/paper.md, section 5, Theorem 4). Let H generate the kernel of f and
let G be sound identities of g. Draw G's steps between the states f can
produce and no others. Then H with every lift of G generates the kernel of
g . f exactly when that drawing joins every two producible states that g
does not separate. The number of joins missing is the *defect*.

Checked here against enumeration, with its corollaries:
  onto            if f is onto, lifts always suffice
  linear onto     and one lift per identity will do: nullity(f) + |G| in all
  linear          lifts of a basis G suffice iff the members of G inside the
                  image of f span (kernel of g) & (image of f)
  adapted         some sound G always has defect 0
  the Analog      the adder behind its fan-out has defect 15 at 6 bits; the
                  two-carry identities added to the adder's bring it to 0
Run: python3 src/test_composition.py
"""
from random import Random
from adder import add
from analog import identities, lowbit
from bdd import F, T, Fn
from circuits import *

rnd = Random(7)
number = lambda bits: sum(b << i for i, b in enumerate(bits))


def parts(points, steps):
    """The partition of points that steps (pairs of points) generate, as a
    set of frozensets."""
    root = {p: p for p in points}
    def find(p):
        while root[p] != p:
            root[p] = root[root[p]]
            p = root[p]
        return p
    for p, q in steps:
        root[find(p)] = find(q)
    groups = {}
    for p in points:
        groups.setdefault(find(p), set()).add(p)
    return {frozenset(g) for g in groups.values()}


def by_value(points, value):
    groups = {}
    for p in points:
        groups.setdefault(value(p), set()).add(p)
    return {frozenset(g) for g in groups.values()}


def table(f, n):
    return [number(run(f, x)) for x in range(2 ** n)]


def holds(c, y):
    return run([c], y)[0]


def defect(f, g, G, n):
    """Joins missing: parts of the image under G's steps that stay in it,
    less the parts g itself makes of the image."""
    fx, gy = table(f, n), {}
    image = set(fx)
    for y in image:
        gy[y] = run(g, y)
    steps = [(y, y ^ s) for c, s in G for y in image if y ^ s in image and holds(c, y)]
    return len(parts(image, steps)) - len(by_value(image, gy.get))


def lifts_generate(f, g, G, H, n):
    """Do H and every lift of G, along every direction, generate the kernel
    of g . f? By enumeration."""
    X, fx = range(2 ** n), table(f, n)
    applies = {(i, y): holds(c, y) for i, (c, _) in enumerate(G) for y in set(fx)}
    steps = [(x, x ^ t) for c, t in H for x in X if holds(c, x)]
    steps += [(x, x ^ t) for x in X for t in range(1, 2 ** n) for i, (_, s) in enumerate(G)
              if applies[i, fx[x]] and fx[x ^ t] == fx[x] ^ s]
    return parts(X, steps) == by_value(X, lambda x: run(g, fx[x]))


def random_circuit(n, gates, outs):
    w = inputs(n)
    for _ in range(gates):
        a, b = rnd.choice(w), rnd.choice(w)
        w.append(rnd.choice([a & b, a ^ b, ~a]))
    return rnd.sample(w, outs)


def linear(n, rows):
    xs = inputs(n)
    return [fold(Fn.__xor__, (x for i, x in enumerate(xs) if r >> i & 1), Fn(F)) for r in rows]


def rank(vs):
    basis = []
    for v in vs:
        for b in basis:
            v = min(v, v ^ b)
        if v:
            basis.append(v)
    return len(basis)


# -- the theorem --------------------------------------------------------------

# Lifts generate the kernel of g . f exactly when the defect is 0. Both
# outcomes occur among random circuits.
n, m = 5, 4
seen = set()
for _ in range(60):
    f, g = random_circuit(n, 8, m), random_circuit(m, 6, 2)
    G, H = prune(g, derive(g, m), m), derive(f, n)
    d = defect(f, g, G, n)
    assert lifts_generate(f, g, G, H, n) == (d == 0)
    seen.add(d == 0)
assert seen == {True, False}

# -- onto ---------------------------------------------------------------------

# If f is onto there is nothing outside the image to pass through.
found = 0
while found < 10:
    f = random_circuit(n, 8, 3)
    if len(set(table(f, n))) < 8:
        continue
    found += 1
    g = random_circuit(3, 5, 1)
    G, H = prune(g, derive(g, 3), 3), derive(f, n)
    assert defect(f, g, G, n) == 0 and lifts_generate(f, g, G, H, n)

# Linear and onto: one lift per identity. Pick any t that f sends to s; then
# (c . f, t) is an identity of g . f, and nullity(f) + |G| of them generate.
for _ in range(20):
    rows = [rnd.randrange(1, 2 ** n) for _ in range(3)]
    if rank(rows) < 3:
        continue
    f, g = linear(n, rows), random_circuit(3, 5, 1)
    gf, fx = after(g, f), table(linear(n, rows), n)
    G, H = prune(g, derive(g, 3), 3), derive(f, n)
    one = [(after([c], f)[0], fx.index(s)) for c, s in G]
    assert all(c == T for c, _ in H) and len(H) == n - 3
    assert all(sound(gf, c, t) for c, t in H + one)
    X = range(2 ** n)
    steps = [(x, x ^ t) for c, t in H + one for x in X if holds(c, x)]
    assert parts(X, steps) == by_value(X, lambda x: run(gf, x))

# -- linear: the obstruction needs no nonlinearity -----------------------------

# g = a ^ b ^ c behind f: x -> (x, 0, x). The kernel of g has the basis
# {a b, b c}; the image of f is {0, a c}; neither basis vector lies in it,
# though their sum does. Lifts of that basis give nothing; g . f erases x.
g, f = linear(3, [0b111]), linear(1, [1, 0, 1])
G = [(Fn(T), 0b011), (Fn(T), 0b110)]
assert gap(g, G, 3) is None
assert defect(f, g, G, 1) == 1 and not lifts_generate(f, g, G, [], 1)
# A basis that contains a basis of (kernel of g) & (image of f) has defect 0.
G = [(Fn(T), 0b101), (Fn(T), 0b110)]
assert all(sound(g, c, s) for c, s in G) and rank([s for _, s in G]) == 2
assert defect(f, g, G, 1) == 0 and lifts_generate(f, g, G, [], 1)

# In general, for linear f and g and a basis G of the kernel of g: defect 0
# iff the members of G inside the image span (kernel of g) & (image of f).
seen = set()
for _ in range(60):
    f_rows = [rnd.randrange(2 ** 4) for _ in range(5)]
    g_rows = [rnd.randrange(2 ** 5) for _ in range(2)]
    f, g = linear(4, f_rows), linear(5, g_rows)
    G = derive(g, 5)
    assert all(c == T for c, _ in G)
    image = set(table(f, 4))
    kernel_in_image = [y for y in image if not any(run(g, y))]
    inside = [s for _, s in G if s in image]
    spans = rank(inside) == rank(kernel_in_image)
    assert (defect(f, g, G, 4) == 0) == spans
    seen.add(spans)
assert seen == {True, False}

# -- adapted identities --------------------------------------------------------

# Adding to G the widest identity of g along y ^ y', for producible y and y'
# that g does not separate, always brings the defect to 0.
for _ in range(20):
    f, g = random_circuit(n, 8, m), random_circuit(m, 6, 2)
    G = prune(g, derive(g, m), m)
    image = sorted(set(table(f, n)))
    extra = {y ^ z for y in image for z in image if y < z and run(g, y) == run(g, z)}
    adapted = G + [(same(g, s), s) for s in extra]
    assert all(sound(g, c, s) for c, s in adapted)
    assert defect(f, g, adapted, n) == 0

# -- the Analog ----------------------------------------------------------------

# F_3 = g . f, f the fan-out X -> (X, 2X, lowbit X), g a three-operand adder.
n = 6
x = inputs(n)
f = x + [Fn(F)] + x + lowbit(x)
w = inputs(len(f))
g = add(add(w[:n], w[n:2 * n + 1]), w[2 * n + 1:])[:n + 2]
G = prune(g, derive(g, len(f)), len(f))
# No step of the adder's identities joins two producible states: the defect
# is everything the Analog erases, 64 states less 49 classes.
assert defect(f, g, G, n) == 2 ** n - (3 * 2 ** (n - 2) + 1) == 15
# The Analog's identities, seen from the adder, are flips of four wires.
fx = table(f, n)
moves = {fx[x ^ t] ^ fx[x] for c, t in identities(n) for x in range(2 ** n) if holds(c, x)}
assert all(bin(s).count("1") == 4 for s in moves)
# Each is sound for the adder with its widest guard, and with them added the
# adder's identities are adapted to the fan-out.
adapted = G + [(same(g, s), s) for s in moves]
assert defect(f, g, adapted, n) == 0

print("ok")
