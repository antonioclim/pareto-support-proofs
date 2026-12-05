# Pareto Support Proofs

**Distribution 0.6.4 · generator 0.6.2 · standalone checker 0.6.1**

This distribution supports *Sparse Exact Certificates for Weighted-Sum Unsupportedness in Finite Multi-Objective Optimisation* by Antonio Clim. It provides exact certificate generation, a separate arithmetic checker, scientific inputs and retained results, protocols, regression evidence and figure sources. The supplied candidate must be feasible. Supportability is assessed for non-negative, non-zero weights; a zero weight coordinate does not establish Pareto efficiency.

The source and data are usable offline after installing the stated dependencies. Read-only integrity and certificate checking use only the Python standard library. No service credentials, private paths or access to the development workspace are needed. The root VERSION identifies this scientific distribution. Historical component metadata keep their original identities and dates; they do not identify the current distribution.

## Start with the immutable extraction

Extract the archive into a new empty directory and open a terminal there. Keep this copy unchanged. Python 3.11 or newer is required. Run:

```text
python -I -S verify_package.py .
python -O -I -S verify_package.py .
```

The expected result is `status: PASS`, an empty `failures` array and exit code 0. The verifier reads every declared content file and rejects missing, changed or unexpected files. It also checks the ZIP itself if its path is supplied instead of `.`. It does not import package code, validate mathematical claims or authenticate authorship. Installing a virtual environment or generating results inside the extraction adds unexpected files; use a separate working copy for experiments.

Check one retained negative P1 certificate:

```text
python -I -S companion/engine_v0.6.2/checker/verify_certificate.py --instance companion/runs/AC3_REPAIRED_20261017_01/results/instances/reference_explicit_tight_negative_p3.json --certificate companion/runs/AC3_REPAIRED_20261017_01/results/certificates/reference_explicit_tight_negative_p3.json --require-p1
```

Expected: `VERIFIED`, `P1_FULLY_CHECKABLE`, checker version `0.6.1`, exit code 0. The checker version intentionally differs from the generator version. On Windows PowerShell 5.1, the same arguments work with `py -3` in place of `python`; Linux uses `python3` if `python` is unavailable. These read-only commands do not execute an optimiser.

## What the proof levels mean

A fully checkable P1 object contains enough elementary evidence to check its complete claim with exact arithmetic. A negative object records feasible alternatives and positive integer coefficients whose combined objective differences are strictly negative in every coordinate. Positive P1 objects include adapter-specific scalar-optimality evidence.

A positive P2 object supplies consistency and feasibility evidence while relying on a declared trusted scalar oracle for global optimality. Ordinary checking returns `VALIDATED_NOT_FULLY_VERIFIED` and exit code 2; `--require-p1` rejects it. Agreement with a complete-image baseline in a small test does not convert the retained object into P1.

## Scientific content

| Path | Purpose |
|---|---|
| `companion/engine_v0.6.2/` | Active generator source, unchanged checker and schemas, tests and explicitly historical component records |
| `companion/engine_v0.6.1/` | Historical engine, input corpus and evidence, including known limitations |
| `companion/reproduction/` | Create-only controlled reproduction runner and supplementary exact checks |
| `companion/protocol/`, `companion/fixtures/` | Retained scientific protocols and compatibility fixtures |
| `companion/runs/AC3_REPAIRED_20261017_01/` | Retained repaired scientific run |
| `companion/runs/R1_01/` | Earlier scientific run, kept as a distinct batch |
| `shortest_path_independent_qa/` | Fixed graph cases, separate exact-reference code, invariant argument and zero-cycle regression evidence |
| `historical_timing/`, `tables/` | Distinct timing batches, complete raw observations and derived tables |
| `figures/` | Figure 1 data, plotting source, SVG, EPS, PDF and original raster |
| `docs/` | Current reproduction instructions, provenance, limitations and record-derivation map |
| `theory/` | Standalone exact construction checks, proof notes and separately retained results for the coefficient bounds |

The main corpus contains 190 classifications: 100 efficient cases with strictly positive supporting weights, 17 efficient unsupported cases and 73 dominated cases. The 225 retained proof objects comprise those 190 cases, 27 scaling objects and eight timing-case objects; the nine reference examples are already counted in 190. There are 213 P1 objects and 12 conditional positive P2 objects. These counts describe the retained corpus, not independent samples created by repeated checks.

The supplementary graph corpus contains 3,703 feasible graphs and 18,515 exact scalar queries, including 7,406 boundary-weight queries. Its selected 93 full generator/checker cases comprise 75 supported and 18 unsupported cases. This finite comparison is additional evidence, not formal verification or independent human review. See CORRECTED_SUCCESSOR_VALIDATION.md and docs/Shortest_Path_Validation.md for the retained source identities and limitations.


## Exact coefficient-bound constructions

The independent theory/ module supplies two standard-library validation scripts and their proof notes. The bi-objective result has exact worst-case minimum mass max(2B + 1, 4B - 4) for integer B >= 1. The efficient unimodular family, for p >= 3 and integer B >= 1, requires all p alternatives and minimum mass sum((p + 1 - j) * B**j for j in range(p)). Its outcome set is nondominated. The proof notes state the assumptions, constructions and arguments; the finite checks do not substitute for those proofs.

Run the modules from the extraction root with new output directories outside the immutable payload:

~~~text
python -I -S theory/validate_biobjective_mass_bound.py --output ../psp064-biobjective-check
python -I -S theory/validate_efficient_certificate_bounds.py --output ../psp064-efficient-check
~~~

Both use exact integer or rational arithmetic and need no dependency installation, optimiser or access to the existing engine. The same commands with -O before the script name test that explicit checks remain active under Python optimisation. See theory/README.md for the checked finite domains, expected results, negative controls and source identities. Use distinct unused output paths for separate runs.

These construction checks are separate from the retained corpus of 190 classification cases and 225 objects. The historical chain in companion/reproduction/diagnostics.py has a dominated candidate and remains unchanged; its old records are not relabelled as evidence for the efficient unimodular matrix. The new family also gives an order p**2 * log(B) lower bound for coefficients recorded explicitly in binary, with the representation qualifications in its proof note. This is not a claim about compressed coefficient descriptions or the complete decision encoding.

## Reproduction

A complete controlled campaign requires Linux or WSL because the existing runner uses resource and signal facilities. Native Windows execution of that campaign is not claimed. Windows read-only checking is supported by standard-library commands; the complete campaign should use the Linux instructions in docs/REPRODUCTION.md.

For a new campaign, copy the extraction to a new working directory and prepare a virtual environment outside it. Root requirements.txt pins the five validation dependencies to the versions used for the current package check, including Pillow 13.0.0. The engine subtree's requirements-validation.txt is a retained historical file containing Pillow 12.2.0; it is not the current tested environment specification. Exact Python/runtime and timing context should always be recorded with a new run.

The controlled runner refuses an existing output directory. It preserves any failed attempt instead of treating it as a negative mathematical result. New measurements should be compared only under their recorded environment and protocol. Their timings need not equal retained timings; no cross-machine speed ranking is claimed.

## Optional Figure 1 reconstruction

The figure source uses CairoSVG separately from the five campaign-validation dependencies. In a disposable working copy, with an available system Cairo library, run:

```bash
python -m pip install -r requirements-figures.txt
python figures/make_figure.py
```

This regenerates SVG, PDF, the original-size PNG and coordinate JSON beside the source. It overwrites those working-copy exports, so preserve the immutable extraction separately. `requirements-figures.txt` pins CairoSVG 2.8.2, the version used with Cairo 1.18.4 for the local reconstruction check. The SVG, coordinate JSON and PNG matched the supplied bytes; PDF rendering metadata can differ. The EPS is a retained vector conversion of the PDF; if Poppler is available, `pdftops -eps figures/Fig1.pdf figures/Fig1.eps` regenerates that format. Native Windows figure reconstruction has not been executed. Viewing the retained exports needs no reconstruction dependencies.

## Provenance and limitations

The repaired shortest-path predecessor policy keeps an incumbent predecessor on equal distance and changes it only on strict improvement. This admits zero-cost edges, cycles, self-loops, parallel edges and zero weight coordinates while preventing cyclic predecessor reconstruction. The historical failure evidence is retained. The historical engine 0.6.1 runner-hash gap remains unresolved; later source manifests do not repair it retrospectively.

The narrow-interval baseline comprises three intervals tested on three finite grid resolutions: nine interval–grid tests, all missing the exact support region. These are not nine independent intervals. The two retained tightness constructions are distinct and labelled. The coefficient upper bound is existential: not every valid primitive certificate must satisfy that bound.

The current runner has explicit execution guards active with or without `-O`; the fixed graph comparison script uses assertions and must be run without `-O`. Read docs/PROVENANCE.md before interpreting old metadata, source manifests or derived portable runtime records. No scientific observations are silently relabelled as newly generated.

## Rights and citation

Code, tests and verifiers use BSD-3-Clause. Original data, results, figures and prose use CC BY 4.0, subject to component notices. See RIGHTS.md, LICENSE and LICENSE-DATA.md. Current citation details are in CITATION.cff and CITATION.md. The existing project is https://github.com/antonioclim/pareto-support-proofs; the published antecedent is https://doi.org/10.5281/zenodo.23440598. Neither identifies distribution 0.6.4 as already published.

Scientific contact: **Antonio Clim**, antonio.clim@csie.ase.ro, ORCID https://orcid.org/0000-0003-4745-0431.
