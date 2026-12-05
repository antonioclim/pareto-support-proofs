# Pareto Support Proofs — engine 0.6.2 historical source snapshot

This subtree preserves the engine source and metadata prepared on 17 October 2026. The original component metadata described a then-unpublished successor. The later distribution OPTL-R1-20261017 is archived at https://doi.org/10.5281/zenodo.23440598. Those dated component metadata are retained for provenance; current distribution metadata are at the package root. This presentation update does not change generator code, checker code or mathematical results.

Pareto Support Proofs provides exact proof objects for deciding whether a selected feasible outcome is supportable by a non-negative weighted sum in a finite multi-objective optimisation problem. The source contains a deterministic generator, a standalone generator-independent checker and machine-readable schemas.

## Version and evidence boundaries

| Component | Identity and interpretation |
|---|---|
| Current generator source and package metadata | `0.6.2`, source identity of the repaired generator |
| Retained `examples/`, `results/`, `protocol/` and `validation/` | Historical `0.6.1` evidence, preserved byte for byte; not successor outputs or current-source manifests |
| Standalone `checker/verify_certificate.py` | Preserved `0.6.1` checker, unchanged; its reported version remains `0.6.1` |
| `schemas/` | Preserved historical schema `1.0.0`, unchanged |
| New AC3 outputs | Separate new run directory identified by the wrapper run ID and its source/environment manifests |

The adjacent historical engine tree remains `../engine_v0.6.1/`. Do not rewrite a retained object's provenance to `0.6.2` or treat an old validation manifest as the manifest of this successor. The historical DOI `10.5281/zenodo.20832039` identifies the older archived `0.6.1` release, not this source or new AC3 outputs.

## Mathematical scope

For a candidate outcome `y0` and challenger differences `d(y)=y-y0`, supportability asks whether a simplex weight `lambda` satisfies

```text
lambda^T d(y) >= 0 for every feasible challenger y.
```

A successful generator execution returns one of the following objects.

- A positive object containing an exact weight and adapter-specific scalar-optimality evidence. P1 adapters provide a locally checkable proof while P2 objects retain a declared trusted-oracle assumption.
- A negative object containing at most `p` feasible challengers and primitive positive integer coefficients whose weighted coordinate sum is strictly negative.

Unsupportedness is not a domination statement. Support by a non-negative weight is not, by itself, a Pareto-efficiency proof when some weight is zero.

## Trust levels

`P1_FULLY_CHECKABLE` means the complete claim is replayed by the standalone checker using exact arithmetic and adapter-specific elementary conditions.

`P2_TRUSTED_ORACLE` means feasibility and internal consistency are checked but global scalar optimality remains an explicit external assumption. A strict consumer may reject P2 objects. Rechecking or completely enumerating an old case does not add a missing proof to its retained P2 object.

## Active create-only reproduction workflow

From the **distribution root**, enter the companion directory and use `reproduction/run_ac3.py` in the environment specified by the root requirements.txt. Choose a new run ID:

```bash
cd companion
python reproduction/run_ac3.py --run-id AC3_REPRO_02
```

The wrapper's protocol and source/environment records define the run. New outputs belong in its new run directory, not in this engine's retained `results/` or `validation/`. Read the wrapper's own instructions before execution. The historical scripts and Makefile targets are retained for provenance; they are not the recommended successor reproduction workflow. In particular, do not run historical study/reset commands over the preserved corpus.

For a standalone check of an existing retained example, from this engine directory:

```bash
python -I -S checker/verify_certificate.py \
  --instance examples/instances/explicit_tight_negative_p3.json \
  --certificate examples/certificates/explicit_tight_negative_p3_certificate.json
```

This read-only check concerns a retained `0.6.1` object; it does not manufacture new `0.6.2` study evidence. The generator and standalone checker use the Python standard library. Schema validation and test dependencies are recorded by the active AC3 environment; installing historical optional pins does not reconstruct that environment automatically.

## Source and retained tree

- `src/pareto_support_proofs/` — current `0.6.2` generator, master programmes and oracle adapters
- `checker/` and `schemas/` — unchanged checker and schema bytes
- `examples/`, `results/`, `protocol/` and `validation/` — historical `0.6.1` records
- `tests/` — source tests, with current metadata distinguished from retained generator/checker identities
- `scripts/`, `REPRODUCE.md` and `Makefile` — retained historical workflow descriptions; use the companion wrapper above for AC3
- `figures/` — retained figures, not regenerated by a metadata update

## Citation and licences

The component `CITATION.cff`, `.zenodo.json` and `codemeta.json` preserve the dated prepublication metadata snapshot. Cite the current distribution using the root CITATION.cff and CITATION.md; do not insert later identifiers into frozen historical objects.

Source code is licensed under BSD-3-Clause. Retained instances, proof objects, generated results, figures and prose documentation are licensed under CC BY 4.0. See `LICENSE` and `LICENSE-DATA.md`. Scientific responsibility and final approval remain with Antonio Clim. No independent human verification or article acceptance is implied.
