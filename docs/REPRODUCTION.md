# Reproduction commands and interpretation

## Read-only checks

Start in a new extraction containing README.md and verify_package.py. The main README gives complete integrity and P1-checker commands. They need no package installation. Expected statuses and exit codes distinguish full P1 verification from conditional P2 validation. Run integrity checks before generating files inside a working copy.

## Linux or WSL: complete campaign

The following Bash commands start in the immutable extraction and make a separate working copy. They need an available Python 3.11+ with venv support and ordinary user write permissions. They do not require sudo. Network access is needed only if dependencies are not already cached or installed in the new environment.

```bash
python3 -m venv ../psp064-venv
../psp064-venv/bin/python -m pip install -r requirements.txt
cp -a . ../psp064-work
cd ../psp064-work/companion
PYTHONHASHSEED=0 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 ../../psp064-venv/bin/python reproduction/run_ac3.py --run-id READER_REPRO_01
```

The sibling names must be new or belong to this particular experiment. Choose another unused run ID for a subsequent run. The runner writes `companion/runs/READER_REPRO_01` in the working copy. Expected final status is `PASS_WITH_DECLARED_LIMITATIONS`, including 37 source tests, the fixed 190 classification cases and 225 objects, 102 negative arithmetic checks and 24 rejected mutations. The twelve P2 objects retain their conditional status.

The campaign also measures the three corrected shortest-path timing cases: 90 measured repetitions and nine warmups in total. The runner's timing batch identifier is a retained protocol label; the new run ID, UTC, source hashes and environment record identify the new execution. Do not treat this retained label as proof that new observations came from the historical execution. A fresh run is a new timing batch; no equality with stored timing values is expected. The source and protocol manifests before and after the run should agree. Keep the entire run directory, including failed attempts.

Run once with `-O` before the script name if testing the explicit guards under Python optimisation is required; that creates another separately named run, not an independent-machine replication. Repeating the campaign adds no new independent problem instances.

## Windows PowerShell 5.1

Read-only integrity and certificate checking use standard-library Python:

```powershell
py -3 -I -S verify_package.py .
py -3 -O -I -S verify_package.py .
py -3 -I -S companion/engine_v0.6.2/checker/verify_certificate.py --instance companion/runs/AC3_REPAIRED_20261017_01/results/instances/reference_explicit_tight_negative_p3.json --certificate companion/runs/AC3_REPAIRED_20261017_01/results/certificates/reference_explicit_tight_negative_p3.json --require-p1
```

A Python launcher is assumed only for these examples; substitute an installed Python executable if necessary. The full controlled campaign requires Linux facilities and should run inside an already available WSL/Linux environment using the preceding commands. No native Windows campaign, operating-system installation or administrator access is assumed.

## Fixed shortest-path comparison

The fixed corpus and original historical input manifest are included. The distributed `PRE_EXECUTION_MANIFEST.json` describes the current presentation after documented wording changes; `HISTORICAL_INPUT_MANIFEST.json` records the original frozen input identities. The scientific case data and reference algorithm are unchanged. The original source SHA-256 is fixed below.

From the immutable extraction root, first copy the comparison folder to a new sibling directory because its runner writes beside itself:

```bash
cp -a shortest_path_independent_qa ../psp064-graph-work
PYTHONDONTWRITEBYTECODE=1 python3 ../psp064-graph-work/run_invariant_qa.py --source-root companion/engine_v0.6.2 --frozen-oracle-sha256 f796349e5492aae893f315b2a8fe7ddcac924b15e4cf8da05b0b4e278ffa4696
```

Run this script **without `-O`**: it uses assertions for finite-reference checks. Expected counts are 3,703 cases, 18,515 scalar queries, 93 generator cases, 75 supported and 18 unsupported cases, with an empty failure list. Its run time is a completion measurement, not a study benchmark. Compare `CASE_RESULTS.jsonl` with the retained file byte for byte; the summary's local source path and current presentation-manifest identity naturally differ.

`prepare_cases.py` can regenerate the fixed corpus in a separate copy. It rewrites its local inputs and manifest, so do not execute it over the immutable extraction. Original preparation and execution identities remain historical records, not implied preregistration of a newly prepared copy.

## Evidence to retain

Keep commands, Python and package versions, UTC, exit codes, stdout/stderr, source/protocol identities, output files and failed attempts. Separate exact arithmetic/result equality from timing repeatability. Successful checks in one managed Linux runtime do not establish native Windows execution, a second physical machine or formal software verification.

## Standalone coefficient-bound checks

The two theory/ scripts run independently of the generator, using only the Python standard library. The main README gives complete commands with output directories outside the immutable extraction. Use --output with a distinct directory for every recorded run, and keep the module's generated source hashes, finite-domain results and explicit negative-control outcomes. Running under -O is supported for these two scripts; it does not disable their explicit checks.

Normal and optimised runs over the same finite domain are repeated implementation checks, not independent problem samples or independent-machine replication. Compare scientific fields while keeping execution timestamps, runtime measurements and optimisation mode distinct. The older companion construction records remain unchanged and retain their original matrix definitions.
