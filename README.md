# Structural Information Calculus

A calculus of what deterministic computation erases: which distinctions
between inputs a function destroys, how to describe that loss by a small set
of rules, and how to prove the description complete.

- [docs/proposal.md](docs/proposal.md) sets the programme.
- [docs/paper.md](docs/paper.md) explains what has been built and found, with
  each claim marked proved, checked, observed or conjecture.

Python 3.8 or later, standard library only. Each test prints `ok`:

    for t in test_*.py; do python3 $t; done

The decision-diagram tables in `bdd.py` only grow. Run the experiments under
a memory limit: `(ulimit -v 2097152; python3 explore_analog.py 16 4)`.
