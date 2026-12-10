"""Case study: the k-bit adder as a client of the circuit calculus.

A state holds the two addends interleaved: bit 2i is a_i, bit 2i+1 is b_i.
Everything the adder erases follows from two identities per position:

  swap    a_i != b_i           flip a_i, b_i          (1 + 0 = 0 + 1)
  carry   a_i = b_i != a_i+1   flip a_i, b_i, a_i+1   (2^i + 2^i = 2^(i+1))

The irreducible states have digits d_i = a_i + b_i with no 0 below a nonzero
digit: the sum written in bijective base 2 (digits 1 and 2, no zero). Every
number has exactly one such numeral, which is why the identities are complete
and canonical for every k.
"""
from bdd import F, Fn
from circuits import all_of, inputs


def state(a, b, k):
    return sum((a >> i & 1) << 2 * i | (b >> i & 1) << 2 * i + 1 for i in range(k))


def add(a, b):
    """The sum of two bit lists, one bit longer than the longer of them."""
    n = max(len(a), len(b))
    carry, total = Fn(F), []
    for x, y in zip(a + [Fn(F)] * (n - len(a)), b + [Fn(F)] * (n - len(b))):
        total.append(x ^ y ^ carry)
        carry = x & y | carry & (x ^ y)
    return total + [carry]


def adder(k):
    """a + b as k sum bits and the carry out."""
    x = inputs(2 * k)
    return add(x[::2], x[1::2])


def identities(k):
    x = inputs(2 * k)
    a, b = x[::2], x[1::2]
    swap = [(a[i] ^ b[i], 0b11 << 2 * i) for i in range(k)]
    carry = [(~(a[i] ^ b[i]) & (a[i] ^ a[i + 1]), 0b111 << 2 * i) for i in range(k - 1)]
    return swap + carry


def normal(k):
    """The states that are bijective binary numerals: a digit 1 is written
    in a (b_i implies a_i), and no 0 lies below a nonzero digit."""
    x = inputs(2 * k)
    a, b = x[::2], x[1::2]
    return all_of(~b[i] | a[i] for i in range(k)) & all_of(~a[i + 1] | a[i] for i in range(k - 1))


def canon(s):
    """The canonical state with sum s, computed from s alone."""
    x, i = 0, 0
    while s:
        d = 2 - s % 2
        x |= (1, 3)[d - 1] << 2 * i
        s, i = (s - d) // 2, i + 1
    return x
