# R1 execution resolution — before new scientific runs

The canonical Phase-3 JSON is unchanged. The computational engine remains exactly
v0.6.1; no mathematical generator, checker, field or adapter is modified. A new,
separately identified R1-candidate.1 reproduction layer is used. Output roots are
redirected into a create-only run directory. Historical results remain under the
preserved engine and are never reported as new executions.

All relevant source, schema, protocol and fixture bytes are recorded before and
after the run. Exact imports, run commands and actual environment are retained.
A 600-second per-case local wall limit retains a censored failure, never a negative
mathematical claim. The engine's own max-iteration limit remains in force.

Timing uses the exact eight upstream case definitions in their defined order,
three warmups and 30 measurements each. Generator timing encloses only the call
itself; the watchdog is armed outside the timer. Canonical serialisation, certificate
hashing and file writing are outside both timers. The current generated certificate
is written before the in-process checker_file call, which includes reading,
parsing and verification but not interpreter startup. Order/cache effects are
acknowledged. Warmups and all measured observations are retained.

For descriptive intervals, use 3000 paired-index bootstrap samples for each
case, one sequential Random(20261017) stream, empirical percentile endpoints at
floor(0.025*2999) and floor(0.975*2999). Quartiles use linear interpolation at
(n-1)q. No observations are trimmed. This does not establish population or
cross-machine uncertainty.

The independently written negative arithmetic verifier is deliberately broader
than the historical sparse/primitive envelope. It confirms feasibility, transformed
objectives and the strict integer inequality, not schema completeness, cryptographic
authenticity or positive optimality. Nonprimitive/nonsparse valid combinations are
tested explicitly so a format rejection is not called mathematical invalidity.

The preserved software tightness construction (-p on the diagonal and +1 elsewhere)
and the manuscript construction (2p-3 on the diagonal and -2 elsewhere) are distinct
families. Both get labelled direct checks; neither is silently substituted for the
other. Generator experiments remain p=2,...,5. Direct checks extend to p=8.

Representative compatibility tests use genuine v060/v061 input snapshots. This
is not another replay of the entire v060 corpus. Old payloads are not migrated or
resealed. All unchanged original engines remain available with their own formats.
