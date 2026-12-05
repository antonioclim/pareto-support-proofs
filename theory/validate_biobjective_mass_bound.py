#!/usr/bin/env python3
"""Finite exact checks of the worst-case bi-objective certificate mass.

All crossing pairs within each integer bound are enumerated. The minimum-mass
search and the constructive upper-bound routine are separate implementations.
SPDX-License-Identifier: BSD-3-Clause
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path
from time import perf_counter


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def check_domain(a: int, b: int, c: int, d: int, bound: int) -> None:
    if any(isinstance(v, bool) or not isinstance(v, int) for v in (a, b, c, d, bound)):
        raise ValueError("All parameters must be integers")
    if bound < 1 or not (0 <= a <= bound and 0 <= d <= bound
                          and 1 <= b <= bound and 1 <= c <= bound):
        raise ValueError("Parameters are outside the crossing-pair domain")
    if b * c <= a * d:
        raise ValueError("The pair has no strictly negative combination")


def upper_bound_witness(a: int, b: int, c: int, d: int, bound: int) -> tuple[int, int]:
    check_domain(a, b, c, d, bound)
    if bound == 1:
        witness = {(0, 0): (1, 1), (0, 1): (2, 1), (1, 0): (1, 2)}[(a, d)]
    elif a + b + c + d <= 4 * bound - 4:
        witness = (c + d, a + b)
    elif b == c == bound:
        if a < bound and d < bound:
            witness = (1, 1)
        elif d == bound:
            witness = (bound + 1, bound)
        else:
            witness = (bound, bound + 1)
    elif b == bound and c == bound - 1:
        swapped = upper_bound_witness(d, c, b, a, bound)
        witness = (swapped[1], swapped[0])
    else:
        require(b == bound - 1 and c == bound and a + d == 2 * bound - 2,
                "Unexpected near-bound case")
        if a == bound - 2:
            witness = (3, 1) if bound == 2 else (bound - 1, bound - 2)
        elif a == bound - 1:
            witness = (bound + 1, bound)
        elif a == bound:
            witness = (bound - 1, bound)
        else:
            raise RuntimeError("Unexpected positive-coordinate pattern")
    alpha, beta = witness
    require(alpha >= 1 and beta >= 1, "A returned coefficient is not positive")
    require(a * alpha - c * beta <= -1 and -b * alpha + d * beta <= -1,
            "The constructed witness does not certify strict negativity")
    require(alpha + beta <= max(2 * bound + 1, 4 * bound - 4),
            "The constructed witness exceeds the claimed bound")
    return witness


def independent_minimum(a: int, b: int, c: int, d: int) -> tuple[int, int, int]:
    """Search all relevant alpha values, without using the piecewise bound.

    The elementary witness (c+d,a+b) supplies a search ceiling S. Any certificate
    with mass no larger than S has alpha <= S-1. For a fixed alpha, beta must be
    at least floor(a*alpha/c)+1. Raising beta cannot improve the second inequality
    because d >= 0, so that least beta is sufficient for a minimum-mass search.
    """
    ceiling = a + b + c + d
    best = None
    for alpha in range(1, ceiling):
        beta = (a * alpha) // c + 1
        if b * alpha - d * beta >= 1 and alpha + beta <= ceiling:
            candidate = (alpha + beta, alpha, beta)
            if best is None or candidate < best:
                best = candidate
    if best is None:
        raise RuntimeError("The independently searched interval has no certificate")
    return best


def run_validation() -> tuple[dict, list[dict]]:
    start = perf_counter()
    rows = []
    for bound in range(1, 13):
        pairs = efficient_pairs = 0
        largest_minimum = 0
        efficient_largest = None
        attaining = None
        for a in range(bound + 1):
            for d in range(bound + 1):
                for b in range(1, bound + 1):
                    for c in range(1, bound + 1):
                        if b * c <= a * d:
                            continue
                        pairs += 1
                        constructed = upper_bound_witness(a, b, c, d, bound)
                        mass, alpha, beta = independent_minimum(a, b, c, d)
                        require(mass <= sum(constructed), "Minimum search contradicts a witness")
                        require(mass <= max(2 * bound + 1, 4 * bound - 4), "Universal bound falsified")
                        if mass > largest_minimum:
                            largest_minimum = mass
                            attaining = {"u": [a, -b], "v": [-c, d],
                                         "coefficients": [alpha, beta]}
                        if a > 0 and d > 0:
                            efficient_pairs += 1
                            efficient_largest = max(efficient_largest or 0, mass)
        expected = max(2 * bound + 1, 4 * bound - 4)
        require(largest_minimum == expected, "The extremal value is not attained")
        require(efficient_largest == (None if bound == 1 else expected),
                "The efficient subclass has an unexpected extremal value")
        rows.append({"B": bound, "crossing_pairs": pairs,
                     "efficient_candidate_pairs": efficient_pairs,
                     "maximum_minimum_mass": largest_minimum,
                     "efficient_maximum_minimum_mass": efficient_largest,
                     "claimed_extremal_mass": expected,
                     "attaining_example": attaining, "passed": True})

    controls = []
    for label, args in [("bound_zero", (0, 1, 1, 0, 0)),
                        ("zero_negative_magnitude", (0, 0, 1, 0, 1)),
                        ("zero_separation_determinant", (1, 1, 1, 1, 1)),
                        ("boolean_bound", (0, 1, 1, 0, True))]:
        try:
            upper_bound_witness(*args)
        except ValueError as error:
            controls.append({"case": label, "rejected": True, "error": str(error)})
        else:
            raise RuntimeError(f"Invalid case accepted: {label}")
    adverse = independent_minimum(2, 2, 2, 1)
    require(adverse == (5, 2, 3), "The B=2 adverse case was not preserved")
    nonminimal = independent_minimum(3, 3, 3, 2)
    require(nonminimal == (7, 3, 4), "The minimum-mass comparison case is inconsistent")
    require(3 * 5 - 3 * 6 == -3 and -3 * 5 + 2 * 6 == -3,
            "The margin-optimal comparison witness is inconsistent")
    result = {
        "validation": "Exact worst-case bi-objective certificate mass",
        "generated_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "environment": {"python": sys.version, "platform": platform.platform(),
                        "optimisation_level": sys.flags.optimize,
                        "dependencies": "Python standard library only"},
        "enumeration": "All a,d in {0,...,B}, b,c in {1,...,B}, with bc-ad>0, for every integer B from1 through12",
        "total_crossing_pairs": sum(row["crossing_pairs"] for row in rows),
        "bound_summaries": rows,
        "negative_controls": controls,
        "preserved_adverse_case": {"u": [2, -2], "v": [-2, 1], "B": 2,
                                    "minimum_mass": adverse[0], "minimising_coefficients": list(adverse[1:]),
                                    "refuted_conjectured_bound_4B_minus_4": 4},
        "nonminimal_margin_witness": {"u": [3, -3], "v": [-3, 2], "B": 3,
                                       "margin_maximising_coefficients": [5, 6],
                                       "margin_maximising_mass": 11,
                                       "margin_maximising_coordinate_sums": [-3, -3],
                                       "minimum_mass": 7, "minimum_mass_coefficients": [3, 4],
                                       "minimum_mass_coordinate_sums": [-3, -1],
                                       "interpretation": "Maximising the normalised separation margin does not minimise integer coefficient mass"},
        "elapsed_seconds": perf_counter() - start, "status": "PASS",
        "limits": ["Finite integer enumeration; no conclusion of general validity follows from enumeration alone",
                   "The general result relies on the separate written proof and its reduction to a crossing pair",
                   "No claim of novelty or priority is tested", "One managed environment, not independent-machine replication"]}
    return result, rows


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("biobjective_mass_validation"))
    args = parser.parse_args()
    names = ["biobjective_mass_results.json", "biobjective_mass_cases.csv"]
    if any((args.output / name).exists() for name in names):
        raise SystemExit("Refusing to overwrite an existing validation result; choose a new directory")
    result, rows = run_validation()
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / names[0]).write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    csv_rows = [{**row, "attaining_example": json.dumps(row["attaining_example"], separators=(",", ":"))}
                for row in rows]
    with (args.output / names[1]).open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(csv_rows[0]))
        writer.writeheader(); writer.writerows(csv_rows)
    print(json.dumps({"status": result["status"], "crossing_pairs": result["total_crossing_pairs"],
                      "B_range": [1, 12], "negative_controls": len(result["negative_controls"]),
                      "elapsed_seconds": result["elapsed_seconds"],
                      "optimisation_level": sys.flags.optimize, "output": str(args.output.resolve())}))


if __name__ == "__main__":
    main()
