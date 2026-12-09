"""Structural Information Calculus on Boolean circuits, without enumeration.

A state is an int, bit i the value of input i. A circuit f is a list of
output functions of the inputs. An *identity* of f is a guarded flip (c, t):

    wherever c holds,  f(x ^ t) = f(x)

The widest identity in direction t has the guard same(f, t), the set where
the Boolean derivative of f along t vanishes. For a linear circuit that
guard is constant and the identities are the kernel vectors; a nonlinear
circuit has conditional ones.

An identity *reduces* x when it applies and makes x smaller, which is when
c(x) holds and x has the top bit of t. States no identity reduces are
*irreducible*. If the identities are sound and f separates the irreducible
states, then the identities are complete (they generate the kernel of f) and
canonical (rewriting ends at the least member of the class, whatever the
order of steps). That is one satisfiability question, gap(), and its answer
when it fails is a pair of states that names the missing identity. derive()
closes the loop.

Laws (each is a test in test_circuits.py):

  soundness     same(f, t) is the weakest guard of a sound identity along t
  completeness  gap(f, ids) is None  =>  orbits = kernel, reduce = canonical R
  rank          bits(ids) = rank for linear circuits; len(ids) = nullity
  monotonicity  identities of f are identities of g.f
  chain rule    same(g.f, t) = OR_s [f(x^t) = f(x)^s] and same(g, s) at f(x)
"""
from functools import lru_cache, reduce as fold
from math import log2
from bdd import F, T, Fn, compose, count, model, value, var

# Input i is variable 2i; variable 2i+1 is its twin, input i of a second state.

def inputs(n):
    return [Fn(var(2 * i)) for i in range(n)]


def run(f, x):
    """f at the state x, as a tuple of bits."""
    return tuple(value(u, lambda v: x >> v // 2 & 1) for u in f)


def all_of(us):
    return fold(Fn.__and__, us, Fn(T))


def any_of(us):
    return fold(Fn.__or__, us, Fn(F))


def flipped(f, t):
    """x -> f(x ^ t)."""
    return [compose(u, lambda v: ~Fn(var(v)) if t >> v // 2 & 1 else var(v)) for u in f]


def twin(f):
    """f read from the second state."""
    return [compose(u, lambda v: var(v + 1)) for u in f]


def after(g, f):
    """g . f, the outputs of f wired to the inputs of g."""
    return [compose(u, lambda v: f[v // 2]) for u in g]


def equal(f, g, s=0):
    """Where f = g ^ s."""
    return all_of(~(a ^ b) if not s >> j & 1 else a ^ b
                  for j, (a, b) in enumerate(zip(f, g)))


# -- generation ---------------------------------------------------------------

def same(f, t):
    """Where flipping t is invisible to f: the guard of the widest identity
    in direction t."""
    return equal(f, flipped(f, t))


def sound(f, c, t):
    return c & ~same(f, t) == F


# -- canonicalization ---------------------------------------------------------

def top(t):
    return t.bit_length() - 1


def irreducible(ids):
    """The states no identity makes smaller."""
    return ~any_of(c & var(2 * top(t)) for c, t in ids)


def reduce(ids, x):
    """Rewrite x downwards until no identity applies."""
    holds = lambda c, x: value(c, lambda v: x >> v // 2 & 1)
    while t := next((t for c, t in ids if x >> top(t) & 1 and holds(c, x)), 0):
        x ^= t
    return x


# -- completeness -------------------------------------------------------------

@lru_cache(maxsize=4)
def collisions(f, n):
    """The pairs of distinct states f does not separate. Kept between calls:
    derive and prune ask about the same f many times."""
    xs = inputs(n)
    return equal(f, twin(f)) & ~equal(xs, twin(xs))


def gap(f, ids, n):
    """Two distinct irreducible states f does not separate, or None. With
    sound identities, None proves them complete and canonical."""
    N = irreducible(ids)
    m = model(N & twin([N])[0] & collisions(tuple(f), n))
    state = lambda k: sum(m.get(2 * i + k, 0) << i for i in range(n))
    return m and (state(0), state(1))


def derive(f, n, ids=()):
    """Extend ids to a complete canonical set of identities of f: each gap
    found names a direction, and the widest identity along it closes it."""
    ids = list(ids)
    while pair := gap(f, ids, n):
        t = pair[0] ^ pair[1]
        ids.append((same(f, t), t))
    return ids


def prune(f, ids, n):
    """Drop identities the rest make redundant, widest flips first. What is
    left is complete, canonical and irredundant (not necessarily smallest)."""
    ids = list(ids)
    for i in sorted(ids, key=lambda i: -bin(i[1]).count("1")):
        rest = [j for j in ids if j != i]
        if gap(f, rest, n) is None:
            ids = rest
    return ids


# -- measurement --------------------------------------------------------------

def classes(ids, n):
    """Number of irreducible states: with complete canonical identities,
    the number of distinctions f retains."""
    return count(irreducible(ids), 2 * n) >> n


def bits(ids, n):
    return log2(classes(ids, n))


# -- composition --------------------------------------------------------------

def lift(f, c, s, t):
    """Pull the identity (c, s) of g back along direction t: an identity of
    g.f, holding where t moves f(x) by exactly s and c holds at f(x)."""
    return after([c], f)[0] & equal(flipped(f, t), f, s), t
