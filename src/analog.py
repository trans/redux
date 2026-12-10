"""Case study: the Collatz Analog F_a(X) = aX + lowbit(X) (proposal §16).

The Analog keeps the trailing zeros Syracuse divides away, so it is a plain
circuit: an adder behind a fan-out, X -> (X, 2X, lowbit X) for a = 3. The
fan-out is what makes it interesting. No single identity of the adder
survives it, yet the composite circuit still erases.

What one round erases, for p = ord_a(2) and q = (2^p - 1) / a:

  below the lowest set bit of X, the p zeros next to it may be overwritten
  with the pattern q                                   (a = 3: 100 ~ 101)

This is Syracuse's generator x -> 2^p x + q (proposal §15) seen in place.
One such identity per position, n - p in all, is complete and canonical.
"""
from adder import add
from bdd import F, Fn
from circuits import all_of, any_of, inputs
from syracuse import order


def lowbit(x):
    """The lowest set bit of x, alone."""
    return [b & ~any_of(x[:i]) for i, b in enumerate(x)]


def analog(x, a=3):
    """F_a on a list of bits; the result is longer by the bit length of a."""
    total = lowbit(x)
    for i in range(a.bit_length()):
        if a >> i & 1:
            total = add(total, [Fn(F)] * i + x)
    return total[:len(x) + a.bit_length()]


def identities(n, a=3):
    p = order(a)
    q, x = (2 ** p - 1) // a, inputs(n)
    def identity(j):
        window = x[j - p:j]
        blank = all_of(~b for b in window)
        written = all_of(b if q >> i & 1 else ~b for i, b in enumerate(window))
        return x[j] & ~any_of(x[:j - p]) & (blank | written), q << j - p
    return [identity(j) for j in range(p, n)]
