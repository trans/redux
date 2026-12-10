"""Case study: multiplicative hashing, h(x) = the top m bits of a*x mod 2^n.

Theorem 4 with no defect. For odd a, x -> a*x mod 2^n is a bijection, so
every identity of "keep the top m bits" lifts and the lifts generate the
kernel of h. Keeping the top m bits has n - m identities, one flip per low
bit. Behind the bijection each of them shatters: the direction that moves
a*x by one low bit depends on x, through the carries.

In arithmetic the lift is a single step. Adding a^-1 to x adds 1 to a*x,
which keeps the top bits unless the low n - m bits of a*x are all ones:

    x -> x + a^-1 (mod 2^n),  where a*x mod 2^(n-m) is not 2^(n-m) - 1

generates the kernel, whatever n is.
"""
from math import isqrt
from adder import add
from bdd import F, Fn
from circuits import inputs


def constant(n):
    """Knuth's multiplier: 2^n divided by the golden ratio, made odd."""
    return (isqrt(5 << 2 * n) - (1 << n)) // 2 | 1


def times(x, a):
    """a*x mod 2^n, on a list of n bits."""
    n = len(x)
    total = [Fn(F)] * n
    for i in range(n):
        if a >> i & 1:
            total = add(total, [Fn(F)] * i + x[:n - i])[:n]
    return total


def hashed(n, m, a):
    """The circuit h: the top m bits of a*x mod 2^n."""
    return times(inputs(n), a)[n - m:]


def step(x, n, m, a):
    """The arithmetic identity at x: x + a^-1, or None where it does not apply."""
    low = 1 << n - m
    return None if a * x % low == low - 1 else (x + pow(a, -1, 1 << n)) % (1 << n)
