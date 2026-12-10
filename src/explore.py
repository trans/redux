"""Synchronous vs asynchronous equivalence and lifetimes on Syracuse a = 3.
Run: python3 src/explore.py"""
from collections import Counter, defaultdict
from math import comb, inf
from random import Random
from statistics import mean, median
from sic import merge, path
from syracuse import syracuse

S, X = syracuse(3), range(3, 20001, 2)
traj = {x: list(path(S, x))[:-1] for x in X}        # up to, excluding, 1
sigma = {x: len(t) for x, t in traj.items()}
assert all(S(t[-1]) == 1 for t in traj.values())
total = comb(len(X), 2)

# -- is the canonical representative blind before x reaches 1? ----------------
# first[v][r] = least y that sits on v after at most r steps
visits = defaultdict(dict)
for y in X:
    for r, v in enumerate(traj[y]):
        visits[v].setdefault(r, y)                   # X ascending: least y first
exact, first = visits, {}
for v, at in visits.items():
    best, first[v] = inf, []
    for r in range(max(at) + 1):
        best = min(best, at.get(r, inf))
        first[v].append(best)
upto = lambda v, r: first[v][min(r, len(first[v]) - 1)]

sync = lambda x: min(exact[v].get(s, inf) for s, v in enumerate(traj[x]))
descent = lambda x: min(traj[x])
asyn = lambda x: min(upto(v, sigma[x] - 1) for v in traj[x])
print("inputs with no smaller representative before reaching 1, of", len(X))
for name, rep in (("synchronous", sync), ("own descent only", descent), ("asynchronous", asyn)):
    blind = [x for x in X if rep(x) >= x]
    print(f"  {name:17} {len(blind):5}  e.g. {blind[:6]}")
print("  27 ->", "sync", sync(27), "| descent", descent(27), "| async", asyn(27))

# -- synchronous lifetime distribution ----------------------------------------
print("\nsynchronous lifetime: share of pairs merged by depth r (before 1 / at 1)")
before = at_one = 0
for r in range(1, max(sigma.values()) + 1):
    here = Counter(traj[x][r] for x in X if r < sigma[x])
    prev = Counter(traj[x][r - 1] for x in X if r < sigma[x])
    before += sum(comb(n, 2) for n in here.values()) - sum(comb(n, 2) for n in prev.values())
    done = sum(sigma[x] <= r for x in X)
    at_one = comb(done, 2)
    if r in (1, 2, 4, 8, 16, 32, 64, 128):
        print(f"  r={r:3}  {before / total:6.2%}  {at_one / total:6.2%}")
print(f"  ever merged before reaching 1: {before / total:.2%}")

# -- asynchronous merging -----------------------------------------------------
last = Counter(t[-1] for t in traj.values())
through = 1 - sum(comb(n, 2) for n in last.values()) / total
print(f"\nasynchronous: pairs meeting only at 1: {through:.2%}; last value before 1:",
      [(v, f"{n / len(X):.1%}") for v, n in last.most_common(3)])
rnd, d, shift, saved = Random(0), [], [], []
for _ in range(20000):
    x, y = rnd.sample(X, 2)
    r, s = merge(S, x, y)
    d.append(r + s); shift.append(abs(r - s))
    saved.append(1 - (r + s) / (sigma[x] + sigma[y]))
print(f"  merge distance r+s: median {median(d)}, mean {mean(d):.1f}")
print(f"  phase shift |r-s|:  median {median(shift)}, zero in {shift.count(0) / len(shift):.2%}")
print(f"  share of the two trajectories that is common: mean {mean(saved):.1%}")
