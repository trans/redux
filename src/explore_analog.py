"""How the erasure of the Collatz Analog (a = 3) grows with the rounds.
Run: python3 src/explore_analog.py [bits] [rounds]     (defaults 12 and 4)"""
import sys
from analog import analog
from circuits import classes, derive, inputs, prune

n, rounds = (int(v) for v in sys.argv[1:] + ["12", "4"][len(sys.argv) - 1:])
shape = lambda t: t // (t & -t)             # a direction, up to translation

print(f"{n}-bit inputs; identities are pruned, so irredundant but not minimal")
print("rounds  identities  shapes  widest flip  classes  share retained")
f, ids = inputs(n), []
for r in range(1, rounds + 1):
    f = analog(f)
    ids = prune(f, derive(f, n, ids), n)
    shapes, widest = len({shape(t) for _, t in ids}), max(bin(t).count("1") for _, t in ids)
    print(f"{r:6}  {len(ids):10}  {shapes:6}  {widest:11}  {classes(ids, n):7}  {classes(ids, n) / 2 ** n:.4f}")
