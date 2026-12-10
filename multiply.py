"""Case study: the k-bit multiplier, x*y.

As a circuit it is an adder tree g behind the partial products
f: (x, y) -> (x_i AND y_j), and f produces almost nothing: the image is the
rank-one bit matrices, (2^k - 1)^2 + 1 of 2^(k*k). So Theorem 6 applies with
a large defect, as for the Collatz Analog. The difference is the repair.

In arithmetic, the members of a class of x*y are factorizations of one
product, and the natural moves between them are *exchanges*: give x a
factor u of y and y a factor v of x,

    (x, y) -> (x*u/v, y*v/u),        u, v coprime, results below 2^k,

with the swap (x, y) -> (y, x) free. For the Analog a bounded number of
moves repairs every round, whatever the width. Here the moves needed grow
with the width: the class of p*p, for a prime p with p*p < 2^k, has the
members (1, p*p) and (p, p) up to swap, and only the exchange of p for 1
joins them. So at least one exchange per such prime is needed (proved);
the irredundant sets found below roughly double with each bit (observed).
"""
from math import gcd, isqrt
from adder import add
from bdd import F, Fn
from circuits import inputs


def multiplier(k):
    """x*y as 2k bits; inputs interleaved, x_i at 2i and y_i at 2i + 1."""
    xs = inputs(2 * k)
    x, y = xs[::2], xs[1::2]
    total = [Fn(F)] * (2 * k)
    for i in range(k):
        total = add(total, [Fn(F)] * i + [x[i] & b for b in y])[:2 * k]
    return total


def split(k):
    """The multiplier as g . f: f the k*k partial products (wire i*k + j is
    x_i AND y_j), g their sum with weights 2^(i+j)."""
    xs = inputs(2 * k)
    x, y = xs[::2], xs[1::2]
    f = [x[i] & y[j] for i in range(k) for j in range(k)]
    w = inputs(k * k)
    g = [Fn(F)] * (2 * k)
    for i in range(k):
        for j in range(k):
            g = add(g, [Fn(F)] * (i + j) + [w[i * k + j]])[:2 * k]
    return f, g


def primes(b):
    return [p for p in range(2, b + 1) if all(p % q for q in range(2, isqrt(p) + 1))]


def squares(k):
    """The primes p with p*p < 2^k: each needs an exchange of its own."""
    return primes(isqrt((1 << k) - 1))


def classes(k):
    """The classes of x*y on operands 1 .. 2^k - 1 with more than one member
    up to swap, each as a list of pairs x <= y."""
    K, C = 1 << k, {}
    for x in range(1, K):
        for y in range(x, K):
            C.setdefault(x * y, []).append((x, y))
    return [m for m in C.values() if len(m) > 1]


def exchange(a, b):
    """The exchanges that take the pair a to b or to b swapped, each as
    (u, v) in lowest terms and up to inversion."""
    out = []
    for bx in b:
        g = gcd(a[0], bx)
        u, v = bx // g, a[0] // g
        out.append(min((u, v), (v, u)))
    return out


def connected(members, allowed):
    root = list(range(len(members)))
    def find(i):
        while root[i] != i:
            root[i] = root[root[i]]
            i = root[i]
        return i
    for i in range(len(members)):
        for j in range(i + 1, len(members)):
            if any(e in allowed for e in exchange(members[i], members[j])):
                root[find(i)] = find(j)
    return len({find(i) for i in range(len(members))}) == 1


def exchanges(k):
    """An irredundant set of exchanges that, with the swap, generates the
    kernel of x*y on nonzero operands: all of them, then the largest dropped
    first while the rest still join every class."""
    C, uses = classes(k), {}
    for c, m in enumerate(C):
        for i in range(len(m)):
            for j in range(i + 1, len(m)):
                for e in exchange(m[i], m[j]):
                    uses.setdefault(e, set()).add(c)
    allowed = set(uses)
    for e in sorted(uses, key=lambda e: -e[0] * e[1]):
        if all(connected(C[c], allowed - {e}) for c in uses[e]):
            allowed.discard(e)
    return allowed
