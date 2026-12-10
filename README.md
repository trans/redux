# Structural Information Calculus

How compactly can you describe what a computation forgets? Certified rewrite
rules for the kernels of Boolean circuits, a composition theorem, and worked
cases: the adder, multiplicative hashing, the multiplier, and an analogue of
the Collatz map.

- [docs/proposal.md](docs/proposal.md) sets the programme.
- [docs/paper.md](docs/paper.md) explains what has been built and found, with
  each claim marked proved, checked, observed or open.

The code is in [src/](src), Python 3.8 or later, standard library only.
From the repository root, each test prints `ok`:

    for t in src/test_*.py; do python3 $t; done

Run the larger experiments under a memory limit:
`(ulimit -v 2097152; python3 src/explore_analog.py 16 6)`.
