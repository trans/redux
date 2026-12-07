# Structural Information Calculus (SIC)

## Research Handover and Development Proposal

### An algebra of distinguishability, equivalence, and information erasure in deterministic computation

## 1. Origin and Motivation

The originating hypothesis is that deterministic computation cannot create independent information. It can preserve information, transform its representation, or destroy distinctions between possible inputs.

However, the apparent complexity of a computational state can increase dramatically without any corresponding increase in independent information.

The central problem is the yardstick.

Information may reside in structural relationships rather than in individual values. Furthermore, the appropriate representation of those relationships may depend on the algorithm itself.

A binary pattern may grow, become increasingly irregular, and appear increasingly random, even though the computation producing it has introduced no independent information.

The objective is to develop a constructive mathematical calculus that identifies, composes, and measures the distinctions that an algorithm preserves or destroys.

The research originated in an investigation of the Collatz conjecture, but its scope is intended to be substantially broader.

The guiding principle is:

> Information is not necessarily revealed by the values or apparent complexity of a computational state. It is revealed by the distinctions that the computation remains capable of preserving.

## 2. Relationship to Existing Mathematics

Relevant established disciplines include:

- Shannon information theory.
- Algorithmic information theory.
- Reversible computing.
- Landauer's principle.
- Kernel equivalence relations.
- Quotient sets and quotient algebras.
- Partition lattices.
- Abstract interpretation.
- Automata theory and minimization.
- Symbolic dynamics.
- Boolean algebra.
- Program equivalence.
- Nonlinear observability.
- Dynamical systems.
- Information geometry.

The individual mathematical ingredients are not necessarily novel.

The proposed contribution is a unified, constructive calculus capable of deriving and manipulating information-loss identities directly from the structure of an algorithm.

A literature review is required before making originality claims.

## 3. Fundamental Object: Distinguishability

Let

$$
f:X\to Y
$$

be a deterministic function.

Define its information kernel:

$$
\mathcal K_f=\{(x,y):f(x)=f(y)\}.
$$

Equivalently,

$$
x\sim_f y\iff f(x)=f(y).
$$

This is an equivalence relation on the input space.

Distinctions within an equivalence class are destroyed by the function. Distinctions between equivalence classes are preserved.

The quotient

$$
X/\mathcal K_f
$$

is naturally bijective with the image of $f$.

This provides a distribution-independent structural characterization of information loss.

The fundamental object is not necessarily the information content of an isolated state, but the distinctions between states that remain observable after computation.

## 4. Composition

For two deterministic functions $f$ and $g$,

$$
\mathcal K_f\subseteq\mathcal K_{g\circ f}.
$$

Once a distinction has been destroyed, subsequent deterministic computation cannot restore it without additional information.

More precisely,

$$
\mathcal K_{g\circ f}
=(f\times f)^{-1}(\mathcal K_g).
$$

Thus information-loss identities associated with a later computation can be transported backwards through an earlier computation.

This backward transport is one of the central proposed operations of the calculus.

An elementary equivalence established for one computational operation can potentially be lifted through another operation to derive a higher-order equivalence.

## 5. Reversible and Irreversible Factorization

Every deterministic function admits a factorization

$$
f=J\circ R,
$$

where:

- $R$ maps inputs to their equivalence classes.
- $J$ injectively maps those classes to their output representations.

The operation $R$ accounts for the loss of distinguishability.

The operation $J$ accounts for the transformation of surviving information.

With an appropriate ordering on the input space, $R$ can alternatively select a canonical representative from each equivalence class.

A central research question is whether useful algorithms admit compact, constructive descriptions of $R$ and $J$.

An ideal structural yardstick would be invariant under the injective component while remaining sensitive to the irreversible component.

However, invariance under every possible injective transformation would generally make a state-specific measure trivial. The intended invariance must therefore be relative to a specified algorithm, representation, or class of transformations.

## 6. The Proposed Calculus

The calculus should ideally support five fundamental operations.

### Generation

Derive elementary information-loss identities from an algorithm.

### Composition

Transport and combine identities through composed computations.

### Canonicalization

Reduce equivalent patterns to a common representative.

### Measurement

Quantify the distinctions retained or eliminated.

### Completeness

Determine whether the generated identities account for every equivalence induced by the algorithm.

Completeness is particularly important.

A calculus that identifies some redundant information is useful. A calculus that establishes that it has identified all redundant information is substantially more powerful.

## 7. Recurrent Computation

For a recurrent function

$$
f:X\to X,
$$

define

$$
x\sim_r y\iff f^r(x)=f^r(y).
$$

The corresponding equivalence relations form a nested hierarchy:

$$
\mathcal K_0\subseteq
\mathcal K_1\subseteq
\mathcal K_2\subseteq\cdots
$$

where $\mathcal K_0$ is equality.

Define the limiting equivalence:

$$
x\sim_\infty y
\iff
\exists r\geq0:f^r(x)=f^r(y).
$$

This limiting equivalence describes distinctions that eventually disappear under synchronous recurrence.

It need not have only one equivalence class.

For systems with periodic attractors, distinctions between cycle phases may survive indefinitely.

An asynchronous equivalence can alternatively be defined by allowing different iteration counts:

$$
x\approx_\infty y
\iff
\exists r,s\geq0:f^r(x)=f^s(y).
$$

The distinction between synchronous and asynchronous equivalence is important in recurrent systems.

## 8. Information Lifetime

Define the lifetime of a distinction:

$$
\tau_f(x,y)=
\inf\{r\geq0:f^r(x)=f^r(y)\},
$$

with $\tau_f(x,y)=\infty$ if the trajectories never merge synchronously.

This satisfies

$$
\tau_f(x,z)\leq
\max\{\tau_f(x,y),\tau_f(y,z)\}.
$$

Thus the lifetime function defines an extended ultrametric.

Information can be classified according to how long its corresponding distinctions survive.

Possible research directions include:

- Hierarchical clustering by information lifetime.
- Distributions of distinction lifetimes.
- Identification of finite-lifetime structural features.
- Distinction between transient and persistent information.
- Symbolic prediction of future information erasure.
- Geometry of progressively merging equivalence classes.

This introduces a temporal dimension to structural information.

## 9. Canonical Reduction

For an ordered state space, define

$$
R_r(x)=\min\{y:f^r(y)=f^r(x)\},
$$

when the minimum exists.

For positive integer state spaces,

$$
R_{r+1}(x)\leq R_r(x)\leq x.
$$

Therefore $R_r(x)$ eventually stabilizes for every $x$.

This is an exact, algorithm-relative, monotonically non-increasing structural quantity.

One possible measure is

$$
I_r(x)=\operatorname{bitlength}(R_r(x)).
$$

However, the stabilization value need not be a desired terminal state.

The practical challenge is to calculate canonical representatives symbolically rather than by enumerating equivalent inputs.

Also, the sequence $R_r$ is indexed by equivalence depth, not necessarily by the evolving computational state itself.

For a fixed finite depth, canonical reduction is computable on the positive integers by testing candidates no greater than the original integer.

The limiting canonical representative need not be computable for an arbitrary recurrent algorithm.

## 10. Shannon Information Accounting

For a discrete random input $X$ and deterministic output $Y=f(X)$, assuming finite entropy,

$$
H(X)=H(Y)+H(X\mid Y).
$$

Hence

$$
H(Y)\leq H(X).
$$

For a particular transition $x\to y$ with positive probability, define

$$
q(x)=-\log_2 P(X=x\mid Y=y).
$$

Equivalently,

$$
q(x)=\log_2\frac{P(Y=y)}{P(X=x)}.
$$

This is always nonnegative.

Along a recurrent trajectory, with $p_t$ the propagated probability distribution, define

$$
I_t(x_t)=-\log_2p_t(x_t).
$$

Then

$$
I_{t+1}(x_{t+1})+q_t(x_t)=I_t(x_t).
$$

Consequently,

$$
I_t(x_t)+\sum_{j=0}^{t-1}q_j(x_j)=I_0(x_0).
$$

This is an exact information conservation equation with an explicit dissipation term.

Its limitation is that it depends on an input distribution.

The original research objective is to find a useful structural counterpart that can be derived from the algorithm itself.

## 11. Algorithmic Information

Kolmogorov complexity provides another relevant foundation.

For a fixed computable function $f$,

$$
K(f(x))\leq K(x)+O(1).
$$

For recurrent computation,

$$
K(f^t(x))\leq K(x)+K(t)+O(1).
$$

An indefinitely growing deterministic trajectory can therefore have a compact description in terms of its initial state, recurrence, and iteration count.

This distinguishes numerical growth from independent information growth.

However, Kolmogorov complexity is generally uncomputable and does not supply the desired practical structural calculus.

A universal computable yardstick should not be assumed possible.

The proposed research instead emphasizes algorithm-specific, constructive measures.

## 12. Thermodynamic Interpretation

Landauer's principle associates irreversible information erasure with a minimum thermodynamic cost.

For ideal conditional erasure at temperature $T$,

$$
Q_{\min}=k_BT\ln(2)\,H(X\mid Y),
$$

subject to the appropriate thermodynamic assumptions.

A reversible implementation of an algorithm can:

1. Compute its output while retaining the input.
2. Retain sufficient auxiliary information for inversion.
3. Uncompute unnecessary intermediate information.
4. Erase only the distinctions not recoverable from the desired output.

This suggests a virtual calorimeter for deterministic computation.

It identifies where information is fundamentally erased rather than merely rearranged.

Ordinary physical heat dissipation is not equivalent to this ideal information-erasure cost.

The thermodynamic interpretation does not remove the need for an input distribution, but it gives information accounting a physical interpretation.

## 13. Boolean Circuit Analysis

Represent independent input bits as Boolean variables.

Propagate Boolean functions through a circuit:

$$
f_1,f_2,\ldots,f_m.
$$

Let $\mathcal A_t$ be the Boolean algebra generated by all output functions at recurrence $t$.

Then

$$
\mathcal A_{t+1}\subseteq\mathcal A_t,
$$

provided the complete computational state is retained.

The atoms of this algebra correspond to distinguishable classes of initial inputs.

For linear Boolean circuits, matrix rank gives an exact measure of retained information under uniform inputs.

For nonlinear circuits, the generated Boolean algebra provides an exact generalization, but can be exponentially expensive.

A major research objective is a compact, constructive nonlinear counterpart of kernel and rank.

Potential tools include:

- Algebraic normal form (ANF).
- Binary decision diagrams (BDDs).
- SAT and SMT solvers.
- Symbolic execution.
- Boolean ideals.
- Finite-state transducers.
- Term rewriting.
- Abstract interpretation.

## 14. Perturbation Annihilation

Another formulation studies transformations of inputs rather than individual states.

For an input transformation $G$, define its residual effect after $r$ recurrences:

$$
\Delta_r(G,x)=f^r(G(x))\oplus f^r(x)
$$

for binary-valued states.

When $\Delta_r=0$, the distinction introduced by $G$ has disappeared.

This generalizes ordinary single-bit perturbation analysis to structural perturbations.

The objective is to derive symbolic identities describing entire families of annihilated perturbations.

A perturbation may proliferate into many differing output bits without creating additional independent information.

Therefore Hamming distance is not generally a suitable information yardstick.

## 15. Primary Case Study: Syracuse

Define

$$
S_a(x)=\frac{ax+1}{2^{\nu_2(ax+1)}}
$$

for positive odd $x$ and odd $a>1$.

Let

$$
p=\operatorname{ord}_a(2).
$$

Then

$$
Q_a(x)=2^px+\frac{2^p-1}{a}
$$

satisfies

$$
S_a(Q_a(x))=S_a(x).
$$

Every first-order equivalence class is generated from its smallest positive odd representative by repeated application of $Q_a$.

Examples:

| Multiplier | Equivalence generator | Binary suffix |
|---|---|---|
| 3 | $4x+1$ | 01 |
| 5 | $16x+3$ | 0011 |
| 7 | $8x+1$ | 001 |

These are exact algorithm-specific structural redundancies.

Removing repeated admissible suffixes produces a canonical representative without changing the next output.

Higher-order equivalences can be constructed by transporting these identities backwards through inverse branches.

Syracuse is therefore a useful laboratory for developing the calculus.

A separate research handover develops this particular case in detail.

## 16. The Collatz Analog

The author's term "Collatz Analog" refers to the recurrence that retains trailing binary zeros instead of explicitly dividing them away:

$$
F_a(X)=aX+2^{\nu_2(X)}.
$$

Equivalently, in bitwise notation:

    F_a(X) = aX + (X & -X)

For $a=3$:

    F_3(X) = X + (X << 1) + (X & -X)

The odd part of $F_a(X)$ is $S_a(\operatorname{oddpart}(X))$.

The Collatz conjecture is equivalent to every positive integer eventually reaching a binary pattern containing exactly one set bit under $F_3$.

Absolute bit position is irrelevant to this terminal condition.

This representation is useful for circuit analysis because it avoids variable-distance normalization shifts.

It also illustrates the importance of distinguishing absolute information from information modulo a symmetry, such as translation.

The Analog is equivariant under binary translation:

$$
F_a(2^kX)=2^kF_a(X).
$$

## 17. Pairwise Boolean Dependency Ideals

Let $f_i$ be the output-bit functions of a Collatz Analog circuit.

Define the ideal

$$
\mathcal J_t=\langle f_if_j:i<j\rangle
$$

in the Boolean ring of functions of the initial inputs.

The ideal is generated by

$$
M_t=\bigvee_{i<j}(f_i\land f_j).
$$

The function $M_t$ identifies initial configurations whose current output contains more than one set bit.

Because single-bit states remain single-bit states under $F_3$,

$$
\mathcal J_{t+1}\subseteq\mathcal J_t.
$$

For a finite input ensemble, the dimension of $\mathcal J_t$ over $\mathbb F_2$ equals the number of inputs that have not yet reached the single-bit condition.

This is exact but does not independently solve the convergence problem.

The complete collection of pairwise products also retains essentially the entire original pattern whenever at least two bits remain set.

Thus it does not automatically provide a computational reduction.

## 18. Carry Propagation and KPG Algebra

For $a=2^d+1$, multiplication can be implemented by adding a binary pattern to its shifted copy.

Each interacting pair of bits induces one of three carry operators:

    K: 00       Kill carry
    P: 01,10    Propagate carry
    G: 11       Generate carry

These form a three-element monoid under composition.

An arbitrarily long sequence of carry operators reduces to the last non-propagating operator in the direction of carry propagation, or P if none exists.

This is established carry-lookahead circuit algebra.

It resolves the ambiguity of overlapping binary domains by describing the interactions rather than assigning bits to disjoint regions.

For the propagate field $p_i$ and carry-defect field

$$
e_i=c_i\oplus c_{i+1},
$$

the unnormalized output propagate field satisfies, away from boundary adjustments,

$$
p'_i=p_i\oplus p_{i-d}
\oplus\bigoplus_{j=1}^{d}e_{i-j}.
$$

For $d=1$, the defect-free component is Pascal's triangle modulo 2, equivalent to an elementary additive cellular automaton.

The author's earlier observations of a binary "zipper effect" correspond to the propagation of carries through alternating regions.

However, this primarily describes the mechanics of computation.

No useful monotonic information measure was established from it.

It should be considered a supporting technique rather than the main research direction.

## 19. Important Negative Results and Limitations

The following are not generally reliable information yardsticks:

- Numerical magnitude.
- Binary length.
- Number of set bits.
- Individual digit entropy.
- Hamming distance.
- Number of carry boundaries.
- Number of variable Boolean output wires.
- Apparent grammatical complexity.

Reversible transformations can increase these quantities without creating independent information.

Furthermore, information preservation or monotonicity alone does not imply convergence.

The function $f(x)=2x$ is injective and diverges indefinitely.

A successful theory must distinguish information erasure from the dynamical question of whether an algorithm eventually exposes all remaining information to its erasure mechanism.

For arbitrary algorithms, completeness and eventual equivalence may be undecidable.

The proposed calculus should therefore identify tractable subclasses and useful partial results rather than promise a universal decision procedure.

## 20. Potential Applications

### Compiler Optimization

Identify distinctions between program states that cannot influence subsequent observable results.

Potential applications include dead-state elimination, memory reduction, and equivalence-based optimization.

### Circuit Design

Identify precisely where irreversible information loss occurs and where apparent erasure can instead be uncomputed.

### Data Compression

Derive algorithm-specific representations retaining precisely the information needed for future computation.

This differs from ordinary lossless compression because equivalence is defined relative to a subsequent computational objective.

### Machine Learning

Characterize distinctions between inputs that become indistinguishable through successive deterministic neural network layers.

For probabilistic predictors, define equivalence relative to their predictive distributions.

Approximate equivalence will likely be more useful than exact equivalence in floating-point neural networks.

### Language Models and Recurrent Memory

Two contexts may be equivalent relative to a predictor if they induce identical future predictive behavior.

A constructive calculus could support:

- Context compression.
- Shared computation.
- Recurrent-state compression.
- Memory consolidation.
- Identification of redundant attention states.
- Algorithm-specific semantic representations.

Equivalence of next-token distributions alone is insufficient to guarantee equivalence over all future continuations.

### Dynamical Systems

Characterize convergence, attractors, persistent distinctions, and equivalence classes through structural information loss.

## 21. Proposed Research Program

### Phase 1: Formal Foundations

Develop precise definitions of:

- Information kernels.
- Equivalence generators.
- Composition and backward transport.
- Canonical representatives.
- Information lifetime.
- Completeness of rewrite systems.
- Measures on quotient spaces.
- Observable-dependent equivalence.

Distinguish clearly between structural, probabilistic, and algorithmic information.

### Phase 2: Elementary Test Systems

Use algorithms whose information-loss structures are already understood.

| Algorithm | Expected structural result |
|---|---|
| Multiplication by 2 | Complete preservation |
| Integer division by 2 | Explicit bit erasure |
| Modulo n | Periodic equivalence classes |
| Linear Boolean circuits | Kernel and rank |
| Nonlinear Boolean circuits | Conditional equivalence identities |
| Finite-state automata | State minimization |
| Syracuse | Recursive affine equivalences |

The calculus should reproduce established results through a common framework before attempting more difficult problems.

### Phase 3: Constructive Implementation

Develop a symbolic prototype capable of:

1. Accepting an algorithm or circuit representation.
2. Deriving elementary equivalence identities.
3. Transporting identities through composition.
4. Generating canonicalization rules.
5. Measuring equivalence-class coverage.
6. Checking proposed identities.
7. Distinguishing proven completeness from partial coverage.

Potential implementation techniques include term rewriting, symbolic execution, finite-state transducers, and SAT/SMT verification.

### Phase 4: Structural Yardsticks

Investigate candidate measures derived from:

- Quotient cardinality.
- Equivalence-class weights.
- Canonical representative complexity.
- Information lifetime.
- Minimal automaton descriptions.
- Symbolic generator complexity.
- Conditional entropy.
- Observable-dependent distinguishability.

A successful measure should be useful computationally, not merely mathematically definable.

### Phase 5: Advanced Case Studies

Return to difficult recurrent systems, including:

- Syracuse.
- Generalized Collatz maps.
- Cellular automata.
- Nonlinear recurrent circuits.
- Neural recurrent systems.

Determine whether the calculus reveals structural properties that conventional analysis does not expose efficiently.

## 22. Priority Research Questions

1. Can elementary information-loss identities be derived automatically from an algorithm?

2. Can higher-order equivalences be constructed compositionally without exponential enumeration?

3. Under what conditions do equivalence classes admit compact grammars or affine descriptions?

4. When does a complete canonical rewrite system exist?

5. Can information lifetime be predicted from structural features?

6. Can an algorithm-relative information measure be constructed without imposing an arbitrary probability distribution?

7. Can the calculus provide a practical nonlinear counterpart to matrix rank?

8. Can completeness be established for useful classes of algorithms?

9. Can the calculus distinguish information preservation from redundant structural growth?

10. Can it identify when remaining information is destined to be erased?

## 23. Research Status

Established:

- Kernel equivalence relations.
- Monotonicity under composition.
- Exact quotient factorization.
- Nested recurrent equivalence relations.
- Information lifetime inequality.
- Canonical representative monotonicity.
- Distribution-dependent information conservation.
- Boolean algebra inclusion.
- Elementary Syracuse equivalence generators.

Unresolved:

- A general constructive calculus.
- Compact representation of nonlinear information kernels.
- A useful intrinsic algorithm-relative yardstick.
- Efficient higher-order canonicalization.
- Completeness criteria.
- Originality relative to existing mathematical literature.
- Practical computational advantages.

Earlier exploratory numerical results should be independently reproduced before being cited or relied upon.

## 24. Final Perspective

The most valuable outcome of this research may not be a solution to the Collatz conjecture.

It may instead be a mathematical framework for understanding how deterministic computation progressively eliminates distinctions.

Shannon entropy tells us how much information has been lost under a specified distribution.

A structural information calculus would ideally tell us:

- Which information was lost.
- Why it was lost.
- How its loss can be represented symbolically.
- How individual losses compose.
- Which distinctions remain.
- Whether the characterization is complete.

The ambition is to derive the yardstick from the algorithm's own algebra rather than impose one from outside.

This is the central research objective of Structural Information Calculus.
