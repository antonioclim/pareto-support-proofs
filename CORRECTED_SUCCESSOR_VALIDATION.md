# Corrected successor and retained validation

Engine **0.6.2** corrects shortest-path predecessor handling while preserving the historical **0.6.1** engine, certificates, traces and measurements. The recorded reproduction lineage is **AC3-candidate.1**. The current distribution adds explicit execution guards; this account distinguishes retained scientific observations from later packaging checks. The correction keeps the original model domain: finite graphs with non-negative canonical edge costs, including zero costs, cycles, self-loops and parallel edges, and non-negative, non-zero weight vectors that may have zero coordinates. A classifier call uses a supplied feasible simple source-to-target path.

## Why strict relaxation fixes reconstruction

The adapter retains an existing predecessor when a new route has the same exact scalar distance. It changes a predecessor only on first reaching a vertex or on a strict distance decrease. Sorted outgoing edges and the heap's `(distance, node)` order remain deterministic.

For non-negative scalar costs, the first non-stale minimum extraction finalises a vertex's distance. A strict relaxation from that vertex can attach only an unsettled vertex. Thus every retained predecessor has an earlier settlement rank than its child. Following predecessors backwards strictly decreases rank, even when distances are equal along zero-cost edges; reconstruction reaches the source after at most `|V|−1` edges and returns a simple attaining path. No positive-edge-cost assumption or exclusion of zero weights is needed. The full argument is retained in `shortest_path_independent_qa/INVARIANT_PROOF.md`.

## Failure evidence and regression results

Two valid inputs exposed the old equal-distance replacement rule: a zero-cost target self-loop and a two-vertex zero-cost cycle without self-loops. Static inspection identifies the cyclic predecessor chain. In separate native runs, the unmodified 0.6.1 generator produced no certificate and was killed with return code **−9** under CPU 2 s, wall 3 s and address-space 256 MiB limits. These bounded executions alone establish failure to finish within their limits; the reconstruction analysis explains the nonterminating loop.

On the same unchanged fixtures, version 0.6.2 returns the simple paths `[z]` and `[z1,t1]`, respectively. Both have outcome `(1,1)`, scalar value 1 under weights `(1/2,1/2)` and a fully checked P1 positive certificate after one exchange call. The unchanged standalone checker verifies both. Old/new native comparisons and fixtures are retained in `shortest_path_independent_qa/native_regressions/`.

The full validation passed **37 unit tests**, including the new zero-cycle regressions. A prospectively fixed supplemental comparison covered **3,703 feasible small graphs under five rational weights**, or **18,515 scalar queries**. An independently written complete simple-path enumerator checked returned paths, objective transformations and exact scalar minima; additional arithmetic checked every P1 potential proof. This included **7,406 queries with a zero weight coordinate**. A fixed 93-case generator/checker subset produced 75 supported and 18 unsupported answers, all fully verified P1. The scripts, fixed seeds/cases, pre-execution hashes and retained outputs are in `shortest_path_independent_qa/`.

These finite checks support the general invariant; they are neither formal verification of the implementation nor independent human review. Their counts are separate from the main corpus and timing observations.

## Main corpus and verification boundary

Run `AC3_REPAIRED_20261017_01` revalidated the existing **190 candidate classifications** and regenerated **225 objects** on unchanged instances and candidates. All 225 mathematical certificate payloads match the retained `R1_01` payloads, and all 225 generation traces are byte-identical. New certificate provenance identifies the corrected engine and run; complete new certificate files are not claimed byte-identical to old files.

| Candidate class | Cases |
|---|---:|
| Efficient, with strictly positive supporting weights | 100 |
| Efficient, unsupported | 17 |
| Dominated | 73 |
| Total | 190 |

The 225 objects comprise these 190 cases, 27 structural scaling objects and eight timing-case objects. The nine reference examples are already included in 190. The matching checker reports **213 fully verified P1 objects and 12 conditional positive P2 binary-linear objects**. Complete-image baseline agreement establishes the small-case classifications but does not add a missing autonomous scalar-optimality proof to a P2 object. The separate arithmetic verifier rechecked 102 negative objects; 24 resealed mutations were rejected at their documented checking layers. Rechecks and reruns are not additional independent candidate cases.

## Separate timing batches

The ratio is `R = median(generation_ms) / median(checking_ms)`. Component medians below are milliseconds; R uses unrounded medians. Checking includes file reading, JSON parsing and in-process validation but excludes interpreter startup. Serialisation and writes are outside the measured generator and checker intervals. Generation precedes checking, retaining possible cache and order effects. Bootstrap summaries are descriptive paired-index summaries within each batch.

### Retained R1_01: engine 0.6.1, CPython 3.13.5

Eight fixed cases, 30 measured repetitions and three warmups per case: **240 measurements and 24 warmups**. All observations are retained.

| Case | Generation | Checking | R |
|---|---:|---:|---:|
| Assignment n=40, p=3, supported | 18.003 | 14.851 | 1.212261 |
| Assignment n=60, p=4, supported | 46.436 | 41.053 | 1.131102 |
| Shortest path L=400, p=3, supported | 78.112 | 79.490 | 0.982665 |
| Shortest path L=400, p=3, unsupported | 119.820 | 60.093 | 1.993905 |
| Shortest path L=400, p=4, unsupported | 187.400 | 79.084 | 2.369634 |
| Tight explicit image p=4 | 9.438 | 0.424 | 22.281733 |
| Narrow interval q=1,000,000 | 0.637 | 0.324 | 1.964418 |
| Binary negative p=2 | 0.853 | 0.333 | 2.559144 |

### Corrected adapter: engine 0.6.2, CPython 3.12.14

Only the three affected shortest-path cases received new timing measurements: **90 measurements and nine warmups**, with 30 measured repetitions and three warmups per case. The other five timing objects were regenerated for correctness without being measured again.

| Case | Generation | Checking | R |
|---|---:|---:|---:|
| Shortest path L=400, p=3, supported | 85.573 | 88.340 | 0.968679 |
| Shortest path L=400, p=3, unsupported | 131.657 | 68.554 | 1.920478 |
| Shortest path L=400, p=4, unsupported | 219.333 | 90.993 | 2.410436 |

Checking has the higher median in the supported p=3 shortest-path case in **both** batches. The batches have different recorded managed Linux environments and remain separate. They establish no portable speed ranking, algorithmic speed improvement or designed second-machine replication.

## Provenance retained

The historical 0.6.1 runner gap remains: its recorded hash differs from the distributed script and the missing matching source has not been recovered. Corrected execution fixes its own source/protocol identities; it does not repair historical provenance retrospectively. The original manuscript interval **0.994–14.0** came from the v0.6.0 timing batch although it cited the v0.6.1 archive. Historical v0.6.0, v0.6.1 and R1_01 measurements remain separately identified. The corrected adapter batch is separately identified as `OPTL_AC3_REPAIRED_SHORTEST_20261017_01`.

## Reproduction and record provenance

Current executable instructions, dependencies and expected statuses are in README.md and docs/REPRODUCTION.md. The independent graph comparison input manifest for this presentation is regenerated after documented wording changes; the original frozen input identities are retained in shortest_path_independent_qa/HISTORICAL_INPUT_MANIFEST.json. The fixed case data and mathematical result files remain unchanged. Portable path representations in a small set of historical execution records are labelled in docs/RECORD_DERIVATIONS.json; they do not represent new historical executions.
