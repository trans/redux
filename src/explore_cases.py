"""The tables of docs/paper.md section 6 for hashing and the multiplier.
Run: python3 src/explore_cases.py [hash bits] [multiplier bits] [exchange bits]
     (defaults 14, 5 and 9; 16 and 6 take about two minutes)"""
import sys
from circuits import classes, derive, prune
from hashing import constant, hashed
from multiply import exchanges, multiplier, squares

h, k, e = (int(v) for v in sys.argv[1:] + ["14", "5", "9"][len(sys.argv) - 1:])

print("multiplicative hashing, top n/2 bits of a*x mod 2^n (one arithmetic rule at every n)")
print("   n  classes  bit-flip rules")
for n in range(6, h + 1, 2):
    f = hashed(n, n // 2, constant(n))
    ids = prune(f, derive(f, n), n)
    print(f"{n:4}  {classes(ids, n):7}  {len(ids):14}", flush=True)

print("\nthe k-bit multiplier")
print("   k  classes  bit-flip rules")
for j in range(2, k + 1):
    f = multiplier(j)
    ids = prune(f, derive(f, 2 * j), 2 * j)
    print(f"{j:4}  {classes(ids, 2 * j):7}  {len(ids):14}", flush=True)

print("\n   k  exchanges (irredundant)  lower bound: primes p, p*p < 2^k")
for j in range(2, e + 1):
    print(f"{j:4}  {len(exchanges(j)):23}  {len(squares(j)):6}", flush=True)
