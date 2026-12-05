# Fixed shortest-path validation

This scientific account presents the retained 17 October 2026 validation evidence. It is derived from the original post-execution record; its original hash and provenance are preserved privately. It does not identify a new execution or independent human review.

The fixed corpus passed 18,515 scalar queries on 3,703 feasible graphs. A separate complete simple-path reference checked exact optima and potentials. The selected 93 generator cases produced 75 supported and 18 unsupported classifications, all accepted by the matching P1 checker. No failed assertion or exception was recorded. The fixed case SHA-256 is `52c41901ec901f01ad9e4715fcf60cb2bba3fa3435bfe52a07710b8f8dcd39a7`; the oracle SHA-256 is `f796349e5492aae893f315b2a8fe7ddcac924b15e4cf8da05b0b4e278ffa4696`.

The recorded execution had CPU soft/hard caps of 580/585 seconds, a 600-second wall cap and a 512 MiB address-space cap. Its approximately 4.49-second completion time is not a timing benchmark. Nine consulted project Python files, including the checker, were unchanged before and after execution. The original frozen QA input manifest is separately retained as `shortest_path_independent_qa/HISTORICAL_INPUT_MANIFEST.json`.

## Source and invariant

In the recorded `oracles.py`, lines 260–263 preserve the exact-key stale-entry skip. Lines 268–276 now explicitly retain the existing predecessor on equal distance and update/enqueue only if the head is unreached or its label strictly decreases. Sorted outgoing edges (251–252) and heap `(distance,node)` keys remain. Reconstruction (280–291) is unchanged and has no cycle guard; its termination follows from the predecessor settlement-rank invariant, not from a new positive-cost restriction.

The proof is checked against the exact recorded condition. A distance-based argument requiring strict increase along every predecessor edge would be invalid for zero weights and zero-cost cycles; the retained proof uses settlement ranks instead. Strict enqueueing plus the existing stale-key skip ensures each reachable node is processed non-stale once even without an explicit settled set. A retained predecessor must come from an earlier settled node, so reconstruction is acyclic and uses at most |V|−1 edges. The predecessor edges attain the exact distance and furnish valid shortest-path potentials. The proof covers self-loops, parallel arcs, source/target outgoing edges, unreachable components, zero coordinates of simplex weights and the existing non-negative canonical edge domain.

## Independent finite reference and observed coverage

The reference code enumerates simple edge paths directly from the JSON graph, independently of the project's enumeration, feasibility and objective-evaluation functions. It applies objective senses, multipliers, offsets and constants itself. Every returned native path had to be one of these feasible simple paths, have the independently recomputed objective vector and attain the minimum exact scalar value over the complete independent path list.

Each native P1 potential payload was also checked directly: potential nodes equal the independently determined reachable set; the source potential is zero; every reachable-tail edge satisfies the exact scalar potential inequality; the returned path attains the target potential; and the affine constant plus path value equals the declared minimum. These checks were applied on all 18,515 scalar queries, including **7,406 boundary-weight queries** with a zero weight. The largest enumerated graph had 34 simple source-to-target edge paths.

The case count comprises seven named cases, 3,648 feasible members of the exhaustive 4,096 three-node graph/cost structures and 48 seeded graphs with four to six nodes. The 448 structures with no feasible source-to-target path were excluded by the fixed protocol before native execution; they are not claimed as successful feasible-oracle queries. The seeds are 7311–7358 and no seed selection used native output. The full generator/checker subset was also fixed before execution, using all named and seeded cases plus exhaustive graph codes divisible by 97. The candidate rule was the lexicographically largest simple edge-ID path, not a selection based on its classification.

The 93 generated certificates were compared with a separate exact bi-objective supportability calculation on the complete independently enumerated image. Negative certificates additionally underwent direct feasibility, coefficient-positivity and coordinate-inequality checks. Positive certificates additionally underwent exact candidate-optimum and potential-proof checks. The scalar-call count was bounded against the number of distinct outcomes in every selected case.

## Counterexamples retained as regressions

| Fixed case | Previously failing structure | Successor observation |
|---|---|---|
| N01_selfloop_target_zero | Target self-loop of cost (0,0), whose edge ID previously overwrote the incoming predecessor | All five weights return simple path `[z]`, scalar minimum 1 and valid P1 potentials. Full generation returns a fully verified supported certificate in one scalar call. |
| N02_two_internal_zero_cycle | Two-node internal zero cycle, without self-loops | All five weights return simple path `[z1,t1]`, scalar minimum 1 and valid P1 potentials. Full generation returns a fully verified supported certificate in one scalar call. |
| N03_parallel_ties_and_source_loop | Parallel optimal arcs and a zero source loop | Native paths remain simple and attain the exact zero optimum. |
| N04_zero_weight_cycle | Canonically positive coordinates become scalar zero under a boundary weight | Boundary and interior weights agree with independent enumeration. Full generation reaches a fully verified non-negative supporting weight in two calls. |
| N05_disconnected_cycle | Unreachable zero cycle | Potential-node set matches the reachable component; feasible path and proof remain valid. |
| N07_mixed_sense_affine | Maximisation sign conversion, positive multipliers, negative raw costs and nonzero constants/offsets | All exact scalar optima and affine adjustments agree independently; full P1 verification passes. |

Detailed edge paths, weights and exact scalar values are retained in `shortest_path_independent_qa/results/CASE_RESULTS.jsonl`. Counts, source identities and the empty failure list are in `shortest_path_independent_qa/results/SUMMARY.json`.

## Limits

The evidence consists of native execution in one managed Linux environment, a separately implemented finite exact reference and a mathematical invariant argument. These are not independent human certification or proof-assistant formalisation. Finite case coverage does not prove implementation correctness for all graphs. No native Windows validation or designed second-machine replication is claimed. No benchmark observations from this auxiliary comparison enter the study's timing corpus.
