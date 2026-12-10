# Describing what a computation erases

*Working draft, 2026-12-10. Companion to [proposal.md](proposal.md), which
sets the programme; this document reports what has been built and found.
Every claim is marked* **proved**, **checked** *(asserted by a test in this
repository),* **observed** *(seen in a run, not asserted) or* **open**.
*Results due to others are credited where they appear.*

## Abstract

A deterministic computation can keep or destroy the distinctions between
its inputs, never create them. What it destroys is its *kernel*: the pairs
of inputs it sends to the same output. We ask how compactly a kernel can be
*described*, as a set of local rules that transform an input without
changing the output, and when such a description is *complete*. For
Boolean circuits, completeness is one satisfiability question (a finite
case of Plaisted's semantic confluence test), and a short loop derives a
certified description from the circuit alone. The $k$-bit adder needs
exactly $2k - 1$ rules, and its canonical inputs are the numerals of
bijective base 2. A composition theorem says exactly when the rules of the
parts describe the whole: when the outer rules can connect the states the
inner map produces without leaving them. Three cases separate what the
theorem allows. Multiplicative hashing has no obstruction, and its large
bit-level description collapses to one arithmetic rule. An analogue of the
Collatz map has an obstruction, repaired round after round by a bounded
number of arithmetic rules. The multiplier has one too, but its repair
grows with the width. Whether a description is compact depends on the
units it is written in, and the composition theorem says where to look for
the right ones.

## 1. Introduction

If $f(x) = f(y)$, nothing computed from $f$'s output can tell $x$ from $y$.
The set

$$
\mathcal K_f = \{(x, y) : f(x) = f(y)\}
$$

is an equivalence relation, the *kernel* of $f$, and it says exactly which
information $f$ loses, with no probability distribution involved. It is easy
to define and expensive to hold: for a circuit with 64 inputs it is a
relation on $2^{64}$ states.

This paper is about describing kernels compactly. Three questions organise
it:

1. **Completeness.** Given some rules that preserve the output, can we prove
   they account for everything $f$ erases, without listing states?
2. **Composition.** When do the rules of the parts of a computation describe
   the whole?
3. **Compactness.** When is a small description possible at all, and in
   what terms?

**What the paper shows.**

- A finite form of a known completeness test (Proposition 1): rules are
  complete for $f$ when $f$ is one-to-one on the inputs no rule can lower.
  For a circuit this is one solver query, and its counterexamples drive a
  loop that derives a complete, canonical rule set from the circuit alone
  (Proposition 2).
- A closed form for the adder (Theorem 3): $2k - 1$ rules, whose normal
  forms are the numerals of the sum in bijective base 2.
- A composition theorem (Theorem 4): the rules of $g$, pulled back through
  $f$, describe $g \circ f$ exactly when they connect the states $f$ can
  produce without leaving them. The obstruction is an inner map that is not
  onto. It appears already in linear algebra.
- Three cases that separate what the theorem allows (§6):

| Case | Inner map | Obstruction | Rules as bit flips | Rules as arithmetic moves |
|---|---|---|---|---|
| Adder, $k$ bits | | | $2k - 1$ (proved) | 1 (proved) |
| Hashing: top half of $ax \bmod 2^n$ | a bijection | none | 11 at $n = 6$, 218 at $n = 16$ (observed) | 1 at every width (proved) |
| Collatz analogue, $r$ rounds | $r - 1$ rounds, not onto | repaired by a bounded number of moves | roughly doubling with $r$ (observed) | per round at most about $3r/2 + 1$, at every width (proved, with a bound due to the Collatz project) |
| Multiplier, $k$ bits | partial products, not onto | repair grows with the width | 5 at $k = 2$, 257 at $k = 6$ (observed) | at least the number of primes below $2^{k/2}$ (proved); 104 at $k = 9$ (observed) |

None of the tools is new: kernels as information, completeness tests for
rewriting, conditional symmetries and counterexample-guided discovery all
have literatures (§7). What we did not find elsewhere is their use to ask
how compactly an erasure can be described, the closed forms, the
composition theorem in this setting, and the cases.

## 2. Kernels and identities

**An example.** The AND gate sends $00$, $01$ and $10$ to $0$ and $11$ to
$1$. Two rules describe what it erases: if $b = 0$, flipping $a$ changes
nothing; if $a = 0$, flipping $b$ changes nothing. Each is true, and
together they connect $00$, $01$ and $10$, which is all there is to
connect. Either alone is true but incomplete. XOR needs one rule, with no
condition: flip both. Linear circuits have unconditional rules, the kernel
vectors of linear algebra. Nonlinear circuits need conditions.

**Identities.** Write a state of an $n$-input circuit as a bit vector $x$
and a set of input bits as a mask $t$, so that $x \oplus t$ is $x$ with
those bits flipped. An *identity* of $f$ is a pair $(c, t)$ of a condition
$c$ on states and a mask $t \neq 0$ with

$$
c(x) \implies f(x \oplus t) = f(x).
$$

For each direction $t$ the widest such condition is

$$
\mathrm{same}_f(t) = \{x : f(x \oplus t) = f(x)\},
$$

where the Boolean derivative of $f$ along $t$ vanishes. A set of identities
*generates* the smallest equivalence relation with $x \sim x \oplus t$
whenever some $(c, t)$ in the set has $c(x)$. Sound identities generate a
relation inside the kernel; they are *complete* when they generate all of
it. Every direction with its widest condition is trivially complete and
useless, $2^n - 1$ rules. The interest is in small complete sets.

**Moves.** Bit flips are one choice of unit. More generally, a *move* of
$f$ is any relation $\mu$ on states with $f(x) = f(x')$ whenever
$(x, x') \in \mu$, such as $(x, y) \mapsto (x + 1, y - 1)$ for an adder of
two numbers. Generation and completeness mean the same for moves. Sections
2 to 4 count bit flips; §5 and §6 need moves.

## 3. Certifying a description

Order states as binary numbers. An identity $(c, t)$ *lowers* $x$ if $c(x)$
holds and $x$ has the top bit of $t$, for then $x \oplus t < x$. A state no
identity in the set lowers is *irreducible*.

**Proposition 1** (proved; due to Plaisted, see below). *Let the identities
be sound. If $f$ takes different values on every two distinct irreducible
states, then the identities are complete, and they are canonical: lowering
any $x$ step by step, in any order, ends at the least member of its class.*

*Proof.* Each step lowers $x$, so lowering stops, at an irreducible state
with the same output (soundness). If $f(x) = f(y)$, the two end states are
irreducible with equal outputs, hence equal; so $x$ and $y$ are connected,
and the end state is unique. The least member of a class is irreducible,
since a step would give a smaller member; so it is that end state. ∎

This is Plaisted's semantic confluence test (1985, Theorem 3.1: a
terminating rewriting system that is valid in a theory which separates its
irreducible terms is confluent), in the case where the theory is a single
finite function. In his general setting most of the work is to show that
the theory separates irreducible terms. Here that is one question to a
solver: *is there a pair $x \neq y$, both irreducible, with $f(x) = f(y)$?*
In this repository the solver is a decision-diagram package (`bdd.py`); a
SAT solver would serve equally.

When the answer is yes, the pair is useful: its difference $t = x \oplus y$
is a direction the rules do not yet cover.

**Proposition 2** (proved). *Starting from any sound set, repeatedly adding
$(\mathrm{same}_f(t), t)$ for the difference $t$ of a returned pair ends,
with a set that is sound, complete and canonical.*

*Proof.* The new identity is sound by construction and lowers the larger of
the two states, which was irreducible. So the irreducible states strictly
shrink each round, and there are finitely many. ∎

This is `derive` in `circuits.py`; it needs no knowledge of what the
circuit computes. `prune` then drops identities the rest make redundant, by
asking the question again without them. The result is irredundant, not
necessarily smallest.

**Measurement.** With a complete canonical set the irreducible states are
one per class, and a decision diagram counts them exactly: the number of
distinctions $f$ keeps. For a linear circuit that is $2^{\mathrm{rank}}$,
and the identities number the nullity (checked on random linear maps). The
number of identities is a second figure: how compactly the erasure is
described.

## 4. A first case: the adder

Take the $k$-bit adder $(a, b) \mapsto a + b$, with $2k$ inputs and $k + 1$
outputs. `derive` returns exactly $2k - 1$ identities at every width from 1
to 32, and they are these:

| Rule | Condition | Flip | Why it is true |
|---|---|---|---|
| swap | $a_i \neq b_i$ | $a_i, b_i$ | $1 + 0 = 0 + 1$ |
| carry | $a_i = b_i \neq a_{i+1}$ | $a_i, b_i, a_{i+1}$ | $2^i + 2^i = 2^{i+1}$ |

**Theorem 3** (proved; checked for $k \le 32$). *Swap at each of the $k$
positions and carry at each of the lower $k - 1$ are sound, complete and
canonical for the $k$-bit adder. With the state ordered as
$\ldots b_1 a_1 b_0 a_0$, the irreducible states are the numerals of the sum
in bijective base 2.*

Read position $i$ as a digit $d_i = a_i + b_i \in \{0, 1, 2\}$. Swap forces a
digit 1 to be written in $a$; carry forbids a 0 below a nonzero digit. What
remains is a string of digits 1 and 2 followed by zeros: *bijective base 2*,
the numeral system without a zero digit, in which every natural number has
exactly one numeral.

*Proof.* Both rules preserve $a + b$. The irreducible states are the
bijective numerals of at most $k$ digits, which represent
$0, 1, \ldots, 2^{k+1} - 2$ once each: all the possible sums. So the adder
separates irreducible states, and Proposition 1 applies. ∎

So everything a 32-bit adder erases, a relation on $2^{64}$ states with
$2^{33} - 1$ classes, is described by 63 local rules, found and certified in
half a second. As arithmetic, one move suffices: $(a, b) \mapsto
(a + 1, b - 1)$ where it stays in range, since the inputs with a given sum
form a line along which it steps. The canonical form depends on the bit
order; other orders give other numeral systems and have not been explored.

## 5. Composition

For $g \circ f$ the kernel can only grow, so the identities of $f$ remain
identities of $g \circ f$ (checked). What is new comes from $g$, and a chain
rule (checked at small sizes) says exactly where: flipping $t$ is invisible
to $g \circ f$ at $x$ when the change it causes in $f(x)$, call it $s$, is
invisible to $g$ at $f(x)$:

$$
\mathrm{same}_{g \circ f}(t) =
\bigcup_s \{x : f(x \oplus t) = f(x) \oplus s \text{ and } f(x) \in \mathrm{same}_g(s)\}.
$$

It is tempting to conclude that rules complete for $g$, pulled back through
$f$, are complete for $g \circ f$. They are not. The first example found
was the Collatz analogue of §6.2, $F(X) = 3X + \mathrm{lowbit}(X)$, a
three-operand adder fed by one input three ways, $X$, $2X$ and
$\mathrm{lowbit}(X)$. **No identity of the adder, pulled back along any
direction, applies at any state (checked at 6 bits)**: each leads to a
triple not of the form $(X, 2X, \mathrm{lowbit}\,X)$. Yet $F$ erases a
quarter of its inputs. Its identities move four wires of the adder at once,
two carries in a row, and the state between the two carries is one the
fan-out cannot produce.

**Lifting.** Let $Y$ be the states $g$ reads and $\mathrm{Im} f \subseteq Y$
those $f$ can produce. A move $\mu$ of $g$ *lifts* to the move of
$g \circ f$

$$
\{(x, x') : (f(x), f(x')) \in \mu\}.
$$

For an identity $(c, s)$ of $g$ the lift is the union, over directions $t$,
of the identities $(\{x : c(f(x)),\ f(x \oplus t) = f(x) \oplus s\},\ t)$.

**Defect.** Let $G$ be a set of moves of $g$. Draw an edge between $y$ and
$y'$ whenever $(y, y') \in \mu$ for some $\mu \in G$ **and both lie in
$\mathrm{Im} f$**. The *defect* of $G$ on $f$ is the number of connected
pieces of $\mathrm{Im} f$ in this drawing less the number of values $g$
takes on $\mathrm{Im} f$. It is never negative, since moves preserve $g$.

**Theorem 4** (proved; checked against enumeration on random circuits, for
bit flips). *Let $H$ generate the kernel of $f$, and $G$ be moves of $g$.
Then $H$ together with the lifts of $G$ generates the kernel of $g \circ f$
if and only if the defect of $G$ on $f$ is zero.*

*Proof.* A lifted move joins $x$ to $x'$ exactly when $f(x)$ and $f(x')$ are
joined by an edge; $H$ joins inputs with the same image. So the pieces these
make of the input space are the preimages of the pieces of
$\mathrm{Im} f$. The classes of $g \circ f$ are the preimages of the sets
on which $g$ is constant. The two agree exactly when the pieces of
$\mathrm{Im} f$ are those sets, which is defect zero. ∎

The proof is elementary, connectivity of a graph restricted to a subset; no
source for it in this setting was looked for. What it says is that the
question "do the rules of $g$ describe $g \circ f$?" has nothing to do with
the rules being incomplete for $g$. It is whether they connect the
producible states *without leaving them*.

**Corollaries** (each checked; `test_composition.py`).

1. *If $f$ is onto and $G$ is complete for $g$, the lifts suffice.* There
   is nothing outside the image to pass through.
2. *If $f$ is also linear, one lift per identity suffices.* For each
   $(c, s) \in G$ pick any $t$ with $f(t) = s$; then $(c \circ f, t)$ is an
   identity of $g \circ f$, and $\mathrm{nullity}(f) + |G|$ of them
   generate its kernel. Description sizes add.
3. *The obstruction needs no nonlinearity.* For linear $f$ and $g$ and a
   basis $G$ of $\ker g$, the defect is zero exactly when the members of $G$
   lying in $\mathrm{Im} f$ span $\ker g \cap \mathrm{Im} f$. Smallest
   failure: $g = a \oplus b \oplus c$ behind $f : x \mapsto (x, 0, x)$. The
   basis $\{ab, bc\}$ of $\ker g$ has no member in the image $\{0, ac\}$,
   though $ab \oplus bc = ac$ does. A basis of a space need not contain a
   basis of a subspace; the analogue's two carries are the nonlinear form of
   the same fact.
4. *An adapted set always exists.* Adding to $G$ the widest identity of $g$
   along $y \oplus y'$ for each two producible states $g$ does not separate
   gives defect zero. For the analogue at 6 bits the adder's pruned
   identities have defect 15, with no edge at all inside the image, and
   adding the four-wire identities brings it to zero (checked).

So composition of descriptions is exact when the inner map is onto, and
additive when it is also linear. Otherwise the description of $g \circ f$
has to come from a description of $g$ adapted to what $f$ produces, and the
question becomes: *when does a compact $G$ have a compact adapted
extension?* The cases answer it three ways.

Two limits. The theorem is about generating the kernel, not about a
canonical form: lifted rules need not lower states, and Proposition 1 has
to be asked afresh for $g \circ f$. And it does not count how many lifts
are needed, beyond corollary 2.

## 6. Three cases

### 6.1 Hashing: no defect, and the cost of the wrong units

Knuth's multiplicative hashing keeps the top $m$ bits of $ax \bmod 2^n$ for
an odd constant $a$ (here $2^n$ divided by the golden ratio, made odd; `hashing.py`).
It is $g \circ f$ with $f(x) = ax \bmod 2^n$, a bijection, and $g$ the
truncation to the top $m$ bits. Truncation is as simple as erasure gets:
$n - m$ unconditional identities, one per low bit. By corollary 1 they lift
with no defect.

As bit flips the lifts are expensive. A flip of one low bit of $ax$ comes
from a flip of $x$ that depends on $x$ through the carries, so each rule of
$g$ shatters. With $m = n/2$ (observed; pruned sets):

| $n$ | 6 | 8 | 10 | 12 | 14 | 16 |
|---|---|---|---|---|---|---|
| classes | 8 | 16 | 32 | 64 | 128 | 256 |
| bit-flip rules | 11 | 12 | 45 | 79 | 134 | 218 |
| truncation alone | 3 | 4 | 5 | 6 | 7 | 8 |

As arithmetic the lift is one move.

**Proposition 5** (proved; checked at $n = 6$ to 12 and at 16). *The move
$x \mapsto x + a^{-1} \pmod{2^n}$, applied where the low $n - m$ bits of
$ax$ are not all ones, generates the kernel of the hash at every width.*

*Proof.* The classes of truncation are intervals of consecutive integers, so
$y \mapsto y + 1$, where the low bits are not all ones, is a complete move
of $g$. Its lift through the bijection $f$ is $x \mapsto
f^{-1}(f(x) + 1) = x + a^{-1}$, and by corollary 1 it generates. ∎

The erasure was simple all along; the bit-level description was large only
because bit flips are the wrong units for multiplication. The composition
theorem said which units to use: those of $g$, carried through $f$.

### 6.2 The Collatz analogue: a defect with bounded repair

The proposal (§16) introduces the *Collatz analogue*

$$
F_a(X) = aX + \mathrm{lowbit}(X),
$$

with $\mathrm{lowbit}(X)$ the lowest set bit of $X$. Writing $X = w \cdot 2^e$
with $w$ odd, $F_3(X) = T(w) \cdot 2^{e + v}$, where $T$ is the Syracuse map
on odd numbers and $v$ the power of 2 it divides out. The analogue keeps
that power where Syracuse discards it, which makes it a plain circuit.

**One round.** For odd $a > 1$ let $p$ be the order of 2 modulo $a$ and
$q = (2^p - 1)/a$ (for $a = 3$: $p = 2$, $q = 1$).

**Theorem 6** (proved; checked for $a = 3, 5, 7, 9, 11$, and at 64 bits for
$a = 3$). *One round of $F_a$ on $n$-bit inputs erases exactly this: the
$p$ zeros directly below the lowest set bit of $X$ may be overwritten with
the pattern $q$. One such identity for each position of the lowest set bit,
$n - p$ in all, is sound, complete and canonical.*

*Proof.* Write $X = 2^j u$ with $u$ odd; then $F_a(X) = 2^j (au + 1)$. If
$2^j (au + 1) = 2^i (av + 1)$ with $j > i$, then $2^{j-i} \equiv 1
\pmod a$, so $j - i = pe$, and $v$ comes from $u$ by $e$ applications of
$u \mapsto 2^p u + q$. That map, applied to $2^j u$ while shifting down by
$p$, writes $q$ into the $p$ zeros below bit $j$. ∎

$u \mapsto 2^p u + q$ is the known generator of the fibres of the Syracuse
map ($4u + 1$ for $a = 3$, from $T(4u + 1) = T(u)$). In the analogue it acts
*in place*, as a local rewrite at the lowest set bit, and nothing else is
erased. `derive` and `prune` find exactly these identities unaided. At 64
bits one round keeps $3 \cdot 2^{62} + 1$ classes, three quarters of the
states.

**More rounds, as bit flips.** Each round's identities seed the next
(checked). At 16 bits ($a = 3$; observed):

| Rounds | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| pruned bit-flip rules | 14 | 25 | 57 | 72 | 105 | 139 |
| distinct flip shapes | 1 | 3 | 7 | 15 | 31 | 49 |
| share of states kept | 0.7500 | 0.6094 | 0.5098 | 0.4380 | 0.3837 | 0.3408 |

The shapes (directions up to translation) roughly double. They are not a
property of the kernel, though: they belong to whichever irredundant set
`prune` keeps, and at 12 bits the set for round 3 shares only one of its
seven shapes with rounds 1 and 2. The shares $3/4$ and $39/64$ are exact.

**More rounds, as moves.** For $a = 3$, Theorem 6 says the kernel of one
round is generated by one move on $(w, e)$:

$$
\sigma : (w, e) \mapsto (4w + 1,\ e - 2),
$$

so each class of $F$ is a *chain* $y, \sigma y, \sigma^2 y, \ldots$ Round
$r + 1$ is $F$ after $F^r$. By Theorem 4 its kernel is that of $F^r$ with
$\sigma$ lifted through $F^r$, provided $\sigma$ joins the states $F^r$
produces without leaving them.

**Proposition 7** (proved). *It does not, already for $r = 1$: $F$ never
produces a multiple of 3, and every third point of every chain is one.*

*Proof.* $3X + \mathrm{lowbit}(X) \equiv \mathrm{lowbit}(X) \not\equiv 0
\pmod 3$, and $4w + 1 \equiv w + 1 \pmod 3$. ∎

So there is a defect, and it is repaired by jumps: $\sigma^2$, lifted,
steps over a missing point. If the longest run of chain points missing from
the image of $F^r$ has length $L_r$, the jumps $\sigma, \ldots,
\sigma^{L_r + 1}$ suffice for round $r + 1$, since consecutive present
points of a chain are then at most $L_r + 1$ apart. Measured with plain
integers (`explore_rounds.py`; observed at 12, 16 and 20 bits for rounds up
to 6, at 20 bits for 7 and 8):

| Round | 1 | 2 | 3 to 6 | 7 | 8 |
|---|---|---|---|---|---|
| jumps needed | $\sigma$ | up to $\sigma^2$ | up to $\sigma^3$ | up to $\sigma^4$ | up to $\sigma^5$ |

**Why the runs stay short.** This part is the work of the Collatz project,
which studies the Syracuse map itself; it is checked here on its witnesses
and against the measurements above, and its proofs have been read but not
redone. Let $I_r$ be the image of $F^r$.

- *Membership.* For odd $w \ge (3/2)^r$, $w \cdot 2^e \in I_r$ exactly when
  $e \ge m_r(w \bmod 3^r)$, where $m_r(c)$ is the least total valuation of
  an $r$-step Syracuse history that can end in the class $c$; $m_r$ is
  infinite on multiples of 3 and finite elsewhere.
- *Along a chain* the class of $w$ modulo $3^r$ runs through all $3^r$
  classes in a fixed order while $e$ falls by 2.
- *Bound.* Let $M_r$ be the largest finite value of $m_r$. A point with
  $3 \nmid w$ and $e \ge M_r$ is present, a point with $e < r$ is absent,
  and multiples of 3 are never adjacent on a chain. So a run holds at most
  one point with $e \ge M_r$, and its other points have exponents of one
  parity in $[r + 2, M_r - 1]$: $L_r \le \lceil (M_r - r)/2 \rceil$. With
  the proved $M_r \le 4r - 2$, $L_r \le \lceil (3r - 2)/2 \rceil$. The
  bound is attained at $r = 2$.
- *Exactly*, over all classes modulo $3^r$, $L_r = 1, 2, 2, 2, 2, 3, 4, 4,
  4, 5, 5$ for $r = 1, \ldots, 11$, agreeing with the table above: within
  one of $r/2$ throughout. Over the same range $M_r = 2r + 4$ or $2r + 5$
  from $r = 5$ on.

The argument is written up in the Collatz treatise (`3_03_coverage.tex`,
"The cost of a residue class").

**Consequence** (proved, granting the bound). Round $r + 1$ adds at most
$L_r + 1 \le 3r/2 + 1$ lifted moves, independently of the width. Counted as
moves the repeated erasure is compact; counted as bit flips it roughly
doubles each round. In the data $L_r$ is about $r/2$; the proof gives about
$3r/2$, and no lower bound is proved. The Collatz project's conjecture
$M_r \le 2r + c$ would give $L_r \le r/2 + c/2$, matching the data. That
conjecture is **open**.

### 6.3 The multiplier: a defect whose repair grows

The $k$-bit multiplier is an adder tree $g$ behind the partial products
$f : (x, y) \mapsto (x_i \wedge y_j)$, and $f$ produces almost nothing: its
image is the rank-one bit matrices, $(2^k - 1)^2 + 1$ of $2^{k^2}$. Like the
analogue it has a defect. At $k = 3$ the image has 50 states, the adder
tree's pruned identities join them into 38 pieces, and there are 26
products: defect 12 (checked). At $k = 4$: 226 states, 199 pieces, 90
products, defect 109 (observed).

As bit flips (observed; pruned):

| $k$ | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|
| classes (distinct products) | 7 | 26 | 90 | 340 | 1238 |
| bit-flip rules | 5 | 11 | 30 | 84 | 257 |

In arithmetic, the members of a class are the factorizations of one product
with both factors below $2^k$, and the natural moves are the swap
$(x, y) \mapsto (y, x)$ and *exchanges*: give $x$ a factor $u$ of $y$ and
$y$ a factor $v$ of $x$,

$$
(x, y) \mapsto (xu/v,\ yv/u), \qquad \gcd(u, v) = 1,
$$

where the results are integers below $2^k$. Moving a single prime is the
exchange $(p, 1)$. Prime moves alone do not suffice: at $k = 4$,
$72 = 6 \cdot 12 = 9 \cdot 8$, and $(6, 12)$ reaches $(9, 8)$ by trading a
factor 2 of 6 for a factor 3 of 12, but every single prime move from either
pair leaves the range or merely swaps it.

**Proposition 8** (proved; the sets found for $k \le 7$ contain these
exchanges, checked). *On operands
$1, \ldots, 2^k - 1$, any set of exchanges that with the swap generates the
kernel of $x \cdot y$ contains $(p, 1)$ for every prime $p$ with
$p^2 < 2^k$.*

*Proof.* The class of $p^2$ is $\{(1, p^2), (p, p), (p^2, 1)\}$. An exchange
taking $(1, p^2)$ or $(p^2, 1)$ to $(p, p)$ must multiply one factor by
exactly $p$ and divide the other by $p$: that is $(p, 1)$. ∎

So the number of moves needed is at least the number of primes below
$2^{k/2}$, which grows with the width, unlike the hash and the analogue.
The irredundant sets actually found grow faster (`multiply.py`; observed):

| $k$ | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|---|
| exchanges (irredundant) | 0 | 1 | 3 | 7 | 14 | 27 | 50 | 104 |
| lower bound (Prop. 8) | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 8 |

roughly doubling with each bit, like a square root of the $4^k$ input
states.

The lower bound is for exchanges, moves that each change the factors by one
fixed ratio. A richer language, with a single rule "exchange any common
factor" parameterised by the factor, would count as one rule, and so would
a rule that rewrites to the factorization with the smallest first factor.
Counting rules depends on what is allowed to be one rule. Within fixed moves
the distinction is real: the hash and the analogue need a number of moves
independent of the width, the multiplier does not.

The class count is itself the classical *multiplication table problem*:
the number of distinct products in an $N \times N$ table, whose order of
magnitude was found by Ford (2008), settling a question of Erdős. It falls
short of $N^2$ by only a power of $\log N$: multiplication keeps almost
every distinction, and what it erases is scattered.

### 6.4 What the cases show

The composition theorem says where a description of $g \circ f$ comes from:
the moves of $g$, carried through $f$, and repaired where $f$'s image has
holes. The cases separate the possibilities.

- **No holes, cheap moves.** The adder, and the hash once its moves are
  carried through the bijection: one arithmetic move each. The hash's
  bit-level description grows with the width only because the units are
  wrong.
- **Structured holes.** The analogue's image misses the multiples of 3, and
  after $r$ rounds a pattern of classes modulo $3^r$. The holes on a chain
  come in short runs, so a bounded number of jumps repairs each round.
- **Scattered holes.** The multiplier's image is the rank-one matrices, and
  in arithmetic its classes are factorizations, joined only by moves tied
  to particular primes. The repair grows with the width.

This is the answer we can give to the proposal's question of whether the
higher-order identities of a repeated computation are compact: in bit flips
the analogue's are not, in moves they are, and the composition theorem is
what finds the moves.

## 7. Related work

The search was a first pass: one web search per topic, then nine papers read
in full or in their relevant sections (Backes, Köpf and Rybalchenko;
Crawford et al. with Luks and Roy's sequel; Gent et al. 2007 with the 2005
paper; Plaisted; Aloul et al. two papers; Zhang and Freuder; Meng and Smith;
and the surveys of Klop and of Dershowitz and Jouannaud on completion).
Most were read by assistant agents, with the decisive passages checked
against the text; Plaisted was read directly. Other rows of the table rest
on summaries. Theorem 4 was not searched for.

| Here | Known as | Where |
|---|---|---|
| Kernel as information; the lattice of kernels | The *lattice of information* | Landauer and Redmond, 1993; partition pairs for machines, Hartmanis and Stearns, 1966 |
| Counting destroyed pairs | *Dits*, logical entropy | Ellerman |
| Retained bits = log of the number of classes | Leakage of a deterministic program, by counting the classes of its kernel | Quantitative information flow: Backes, Köpf and Rybalchenko, 2009; Klebanov, 2012 |
| $\mathrm{same}_f(t)$ for one bit | Boolean difference; *observability don't cares* | Logic synthesis: Damiani and De Micheli; Savoj |
| Unconditional identities | *Linear structures*; *autosymmetry* | Evertse, 1987; Bernasconi et al., 2002 (unread) |
| Identities with two-bit conditions | Classical and skew *symmetries*, by cofactors | Mishchenko, 2003; Kettle and King, 2008 |
| Identities with conditions | *Conditional symmetries* and their groupoid; *conditional interchangeability* | Gent et al., 2005 and 2007; Zhang and Freuder, 2004 |
| Irreducible states | *Lex-leaders*; generators alone are known to be insufficient in general | Crawford, Ginsberg, Luks and Roy, 1996; Aloul et al., 2003 and 2006 |
| Proposition 1 | *Semantic confluence* | Plaisted, 1985, Theorem 3.1 |
| `derive` | *Completion* (Knuth and Bendix), from overlaps of rules; *rule inference from a model* (QuickSpec, Ruler), without a normal-form guarantee | Rewriting; program synthesis |
| Multiplicative hashing | Fibonacci hashing | Knuth, *The Art of Computer Programming*, vol. 3 |
| Classes of the multiplier | The multiplication table problem | Erdős; Ford, 2008 |
| $T(4u + 1) = T(u)$; bijective base 2 | Known | Collatz literature; Smullyan, 1961; Böhm, 1964 |

**The nearest work, and how it differs.**

- *Backes, Köpf and Rybalchenko (2009)* compute the same object by a
  counterexample loop with the program as oracle, then count classes. So
  counterexample-guided discovery of the kernel is theirs. Their loop splits
  from the coarsest relation and need not terminate; `derive` merges from
  the finest and does. Their relation is a formula over pairs; there are no
  output-preserving rules, no normal form and no interest in the size of
  the description.
- *Plaisted (1985)* has Proposition 1 in a far more general setting, and
  sketches completion "with user interaction", or by enumerating smaller
  terms "for theoretical reasons". `derive` is a finite, automatic instance:
  the failed separation query returns the pair, the rule added is the
  widest for its direction, and the loop stops.
- *Crawford et al. (1996)* and *Aloul et al. (2003, 2006)* break symmetry by
  keeping the least member of each class, and show that generators alone
  can leave several; they give no test for when generators suffice, no
  conditional symmetries, and treat symmetries of a clause set, not of a
  function.
- *Gent et al. (2005, 2007)* define conditional symmetries (of which an
  identity is an instance) and their groupoid. The symmetries are supplied
  by hand and broken during search; there is no completeness test for a
  generating set, no widest condition, no count, no circuits.
- *QuickSpec and Ruler* infer rewrite rules from a model, as `derive` does,
  without a guarantee of unique normal forms (read through a summary only).

**Not found:** describing the kernel of a Boolean function by rules with a
certificate of completeness, and the number of rules as a measure;
Theorems 3 and 6; the analogue as a studied object; Theorem 4 in this
setting; the comparison of §6.

## 8. Open questions

1. **Adapted extensions.** When does a compact set of moves have a compact
   extension adapted to a given inner map? How many lifts are needed when
   the inner map is onto but not linear? A version of Theorem 4 for
   canonical sets.
2. **The analogue's runs.** Is $L_r$ about $r/2$, as the data says? That
   would follow from the Collatz project's conjecture $M_r \le 2r + c$; a
   lower bound would be needed as well. Closed forms for the
   share of states kept. How equality after $r$ rounds, which compares both
   odd parts and total shifts, relates to the synchronous and asynchronous
   equivalences of the proposal (§7).
3. **Units.** A principled notion of "one rule" across bit flips and
   arithmetic moves, so that the counts of §6 can be compared, and the
   multiplier's growth stated outside the language of exchanges.
4. **Minimality.** `prune` gives irredundant sets, not smallest ones, and
   every bit-flip count depends on the bit order.
5. **Scale.** Decision diagrams reach six analogue rounds at 16 bits in
   1.5 GB, the multiplier at $k = 6$ and the hash at $n = 16$.
6. **The proposal's other threads**, untouched: Shannon accounting (§10),
   dependency ideals (§17), carry algebra (§18).
7. **Literature.** Full readings behind the remaining rows of §7, and a
   search for Theorem 4.

## 9. Reproducing

The code is in `src/`: Python 3.8 or later, standard library only. Run
each file from the repository root, as `python3 src/test_circuits.py`; each
test prints `ok`.

| File | Holds |
|---|---|
| `bdd.py` | Decision diagrams, with garbage collection |
| `circuits.py`, `test_circuits.py` | §2, §3: identities, the completeness query `gap`, `derive`, `prune`, counting, the chain rule |
| `adder.py`, `test_adder.py` | §4 |
| `test_composition.py` | §5: Theorem 4 and its corollaries |
| `hashing.py`, `multiply.py`, `test_cases.py`, `explore_cases.py` | §6.1, §6.3 |
| `analog.py`, `test_analog.py`, `explore_analog.py`, `explore_rounds.py` | §5, §6.2 |
| `sic.py`, `test_sic.py`, `syracuse.py`, `test_syracuse.py`, `explore.py` | The calculus on enumerated state spaces, and Syracuse (earlier work) |

Run the larger experiments under a memory limit, for example
`(ulimit -v 2097152; python3 src/explore_analog.py 16 6)`.

## Sources

- Hunt, Sands and Stucki, *Reconciling Shannon and Scott with a Lattice of
  Computable Information* (for Landauer and Redmond's lattice):
  <https://arxiv.org/pdf/2211.10099>
- Backes, Köpf, Rybalchenko, *Automatic Discovery and Quantification of
  Information Leaks*, IEEE S&P 2009:
  <https://software.imdea.org/~bkoepf/papers/oakland09.pdf>
- Klebanov, *Precise Quantitative Information Flow Analysis Using Symbolic
  Model Counting*: <https://formal.kastel.kit.edu/~klebanov/pubs/qasa2012.pdf>
- Ellerman, *Information as Distinctions*: <https://arxiv.org/pdf/1301.5607>
- Hartmanis and Stearns, *Algebraic Structure Theory of Sequential
  Machines*, 1966:
  <https://bibbase.org/network/publication/hartmanis-stearns-algebraicstructuretheoryofsequentialmachines-1966>
- Damiani and De Micheli, observability don't cares:
  <https://si2.epfl.ch/~demichel/publications/archive/1991/CSL-TR-90-424.pdf>
- Savoj, *Don't Cares in Multi-Level Network Optimization*:
  <https://www2.eecs.berkeley.edu/Pubs/TechRpts/1992/ERL-92-122.pdf>
- Linear structures (Evertse 1987), lecture notes:
  <https://www.staff.uni-mainz.de/pommeren/Cryptology/Bitblock/Fourier/LinStruct.pdf>
- Mishchenko, *Fast Computation of Symmetries in Boolean Functions*:
  <https://people.eecs.berkeley.edu/~alanmi/publications/2003/tcad03.pdf>;
  Kettle and King, generalized symmetry detection in ROBDDs:
  <https://www.cs.kent.ac.uk/pubs/2008/2602/content.pdf>; Kravets and
  Sakallah, *Generalized Symmetries in Boolean Functions*:
  <https://www.eecs.umich.edu/techreports/cse/00/CSE-TR-420-00.pdf>
- Gent et al., *Conditional Symmetry Breaking*, CP 2005:
  <https://sites.cs.st-andrews.ac.uk/people/ipg1/papers/CP05CondSymm.pdf>;
  *Groupoids and Conditional Symmetry*, CP 2007:
  <https://sites.cs.st-andrews.ac.uk/people/ipg1/papers/CP07.pdf>
- Zhang and Freuder, *Conditional Interchangeability and Substitutability*,
  SymCon 2004:
  <http://web.archive.org/web/20050517042511id_/http://www.cs.ttu.edu:80/~yzhang/publications/condInterchangeability-symcon04.pdf>
- Crawford, Ginsberg, Luks, Roy, *Symmetry-Breaking Predicates for Search
  Problems*, KR 1996: <https://ix.cs.uoregon.edu/~luks/symmetrybreaking.pdf>;
  Luks and Roy, *The Complexity of Symmetry-Breaking Formulas*:
  <https://ix.cs.uoregon.edu/~luks/symmetry.pdf>
- Aloul, Sakallah, Markov, *Efficient Symmetry Breaking for Boolean
  Satisfiability*, IEEE Trans. Computers 2006:
  <https://web.eecs.umich.edu/~imarkov/pubs/jour/tc06-sym.pdf>; Aloul,
  Ramani, Markov, Sakallah, TCAD 2003:
  <https://web.eecs.umich.edu/~imarkov/pubs/jour/tcad03-symJ.pdf>
- Plaisted, *Semantic Confluence Tests and Completion Methods*, Information
  and Control 65, 1985: <https://doi.org/10.1016/S0019-9958(85)80005-X>
- Klop, term rewriting systems: <https://ir.cwi.nl/pub/6129/6129D.pdf>;
  Dershowitz and Jouannaud, *Rewrite Systems*:
  <https://www.math.tau.ac.il/~nachumd/papers/survey-draft.pdf>
- Nandi et al., *Rewrite Rule Inference Using Equality Saturation* (Ruler):
  <https://arxiv.org/abs/2108.10436>
- Meng and Smith, *Calculating Bounds on Information Leakage Using Two-Bit
  Patterns*, PLAS 2011:
  <http://web.archive.org/web/20120103123921id_/http://users.cis.fiu.edu/~smithg/papers/plas11.pdf>
- Ford, *The distribution of integers with a divisor in a given interval*,
  Annals of Mathematics 2008: <https://arxiv.org/abs/math/0401223>; and
  *Integers with a divisor in (y, 2y]*, for the multiplication table:
  <https://arxiv.org/abs/math/0607473>
- *On the 3x+1 conjecture* (for $T(4u + 1) = T(u)$):
  <https://arxiv.org/pdf/1605.02634>
- Bijective numeration: <https://en.wikipedia.org/wiki/Bijective_numeration>
- The Collatz project's answer on runs along chains: redux
  `.ai/mail/received/`, message `b88a7fdc` (2026-12-10); its sources are in
  the collatz treatise, `3_02_relay.tex`.
