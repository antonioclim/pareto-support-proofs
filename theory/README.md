# Exact coefficient bounds: proofs and finite validation

This module accompanies two mathematical results about integer certificates that a feasible decision is unsupported by any non-negative weighted sum: an exact bi-objective worst-case mass bound and coefficient growth in a higher-dimensional problem whose outcomes are all nondominated.

## Scientific contents

- `biobjective_mass_bound_proof.md`: a complete elementary proof that the exact worst-case mass is `max(2B+1, 4B-4)`, including the bounds one and two, zero entries, sharp examples and the distinction between minimum mass and maximum margin.
- `efficient_certificate_bounds_proof.md`: a unimodular construction for integer `p >= 3` and `B >= 1`, with exact minimum coefficients, mass and explicit binary coefficient-length consequences.
- `validate_biobjective_mass_bound.py`: two separate routines for constructing bounded witnesses and computing the minimum mass of each crossing pair by exact search.
- `validate_efficient_certificate_bounds.py`: construction checks, rational determinant calculation, exhaustive small-instance minima and adverse controls.
- `biobjective_results/` and `results/`: results from ordinary execution.
- `biobjective_results_optimised/` and `results_optimised/`: corresponding executions with Python optimisation enabled.
- `THEORY_VALIDATION_MANIFEST.json`: byte counts and SHA-256 values for the module files; the manifest excludes itself.

## Reproduce from a new output directory

Python 3.10 or later is required. Only the standard library is used; there are no network calls or external solver requirements. Use a separate working copy of this module for these commands; keep the verified distribution extraction unchanged. From this module's directory, run:

```bash
python validate_biobjective_mass_bound.py --output reproduced_biobjective
python validate_efficient_certificate_bounds.py --output reproduced_efficient
```

On Windows, replace `python` with the installed Python launcher `py -3`. To repeat the executable checks under optimisation, use:

```bash
python -O validate_biobjective_mass_bound.py --output reproduced_biobjective_optimised
python -O validate_efficient_certificate_bounds.py --output reproduced_efficient_optimised
```

Both programs refuse to overwrite existing result files. Their validation conditions use explicit exceptions, rather than assertions that disappear under optimisation. Every result records its source SHA-256, runtime environment and execution timestamp. Elapsed time is audit metadata and is not a performance benchmark.

## Expected finite evidence

| Check | Declared finite domain | Expected result |
|---|---|---|
| All crossing pairs | Integer `B=1,...,12`; `a,d=0,...,B`; `b,c=1,...,B`; `bc>ad` | 42,324 pairs; every constructed witness valid; independently computed extremal mass matches the formula |
| Crossing-pair input controls | Four invalid parameter cases | All rejected |
| Unimodular construction | `p=3,...,12`, `B=1,...,25` | 250 cases; determinant minus one; exact coordinate sums minus one; all outcomes nondominated; stated mass, primitivity and binary-length bounds |
| Exhaustive coefficient search | `(p,B)=(3,1),(3,2),(3,3),(3,4),(4,1),(4,2)` | 180,414 non-negative coefficient vectors; six exact minima attained by the stated vectors |
| Construction controls | Five invalid domains and three altered objects | All rejected by the relevant validity, inequality or efficiency check |
| Adverse boundary case | Alternatives `(2,-2)` and `(-2,1)`, `B=2` | Minimum mass five; the proposed bound `4B-4=4` is false at this boundary |
| Nonminimal margin witness | Alternatives `(3,-3)` and `(-3,2)` | Margin-maximising primitive coefficients `(5,6)` have mass eleven; minimum mass is seven, attained by `(3,4)` |

The exhaustive coefficient procedure includes zero coefficients and evaluates the matrix inequalities directly. It does not assume in advance that every alternative must appear. Its optimum agrees with the formula in each of the six declared instances. General necessity of all alternatives follows from the written proof.

The bit-length calculation uses exact integer `bit_length()` operations. It concerns explicit binary coefficient lists. It is not a lower bound for compressed descriptions, separately encoded decisions or every term in a total certificate-encoding upper bound.

## Evidence and implementation limits

The unbounded mathematical statements rely on the written proofs. Finite enumeration and exact arithmetic are supporting computational evidence, not formal verification or a test of novelty relative to the literature. The retained executions use one managed environment; they do not establish native Windows acceptance or independent-machine replication.

A minimum-mass existence theorem does not impose that mass on every primitive certificate returned by a margin-maximising generator. The nonminimal example is retained to make that distinction explicit. The constructive bi-objective routine supplies a witness within the bound, but this validation module does not change a separate generator's output contract.

These are new validation records for the stated mathematical constructions. They do not replace earlier experimental corpora, certificates or timings. The adverse boundary result is intentionally retained alongside the positive results.

Code follows the project's BSD-3-Clause licence. Original prose and generated validation records follow its CC BY 4.0 content licence. These statements do not relicense third-party material or the manuscript.
