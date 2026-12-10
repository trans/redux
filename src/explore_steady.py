"""The steady state of the Collatz Analog F(x) = 3x + lowbit(x): what no
number of rounds erases.

F(x) = (3 + 1/w) x, where w is the odd part of x, so F(x) <= 4x, with
equality exactly when x is a power of 2. So the height

    H_r(x) = log2 F^r(x) - 2r

never rises. It falls by at least log2(6/5) each round until the odd part
reaches 1, and from then on F only multiplies by 4 and erases nothing. Two
inputs that both reach that loop end up equal exactly when their final
heights are equal, so on any range where every orbit reaches 1 the kernel
of F^r settles on the level sets of the final height. Collatz holds exactly
when H stays bounded below on every orbit: a cycle or divergent orbit other
than the loop halves too seldom, and its height falls without end.

This prints how many bits of the input survive r rounds, for inputs below
2^n, until the steady state.
Run: python3 src/explore_steady.py [bits ...]     (default 8 12 16 20)
"""
import sys
from math import log2

F = lambda x: 3 * x + (x & -x)


def height(x):
    """The final height of x and the round at which its odd part reaches 1."""
    r = 0
    while x & (x - 1):
        x, r = F(x), r + 1
    return x.bit_length() - 1 - 2 * r, r


def descent(n):
    """The number of classes of F^r on inputs below 2^n, round by round,
    until nothing more is erased. The classes of F^(r+1) are the images of
    the classes of F^r, so only distinct values are carried."""
    values, counts = set(range(1, 2 ** n)), []
    while True:
        counts.append(len(values))
        if all(v & (v - 1) == 0 for v in values):
            return counts
        values = {F(v) for v in values}


if __name__ == "__main__":
    widths = [int(v) for v in sys.argv[1:]] or [8, 12, 16, 20]
    marks = [0, 1, 2, 4, 8, 16, 32, 64, 128, 256]
    print("bits kept after r rounds, inputs below 2^n; the last column is the steady state")
    print("   n  " + "".join(f"{r:>7}" for r in marks) + "   rounds  steady  heights  slowest input")
    for n in widths:
        counts = descent(n)
        H = {x: height(x) for x in range(1, 2 ** n)}
        slowest = max(H, key=lambda x: H[x][1])
        row = "".join(f"{log2(counts[r]):7.2f}" if r < len(counts) else " " * 7 for r in marks)
        heights = len({h for h, _ in H.values()})
        assert counts[-1] == heights                    # the steady state is the height
        print(f"{n:4}  {row}   {len(counts) - 1:6}  {log2(counts[-1]):6.2f}  {heights:7}  {slowest}", flush=True)
