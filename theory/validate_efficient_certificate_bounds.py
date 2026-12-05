#!/usr/bin/env python3
"""Exact checks for coefficient growth with a Pareto-efficient candidate.

This program provides finite validation of a proved construction. It is not a
formal proof checker. Only the Python standard library is required.
SPDX-License-Identifier: BSD-3-Clause
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import platform
import sys
from datetime import datetime, timezone
from fractions import Fraction
from pathlib import Path
from time import perf_counter


def positive_integer(value: int, name: str, minimum: int) -> None:
    if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
        raise ValueError(f"{name} must be an integer at least {minimum}")


def difference_matrix(p: int, bound: int) -> list[list[int]]:
    """Return the efficient construction; its domain is p >= 3, bound >= 1."""
    positive_integer(p, "p", 3)
    positive_integer(bound, "bound", 1)
    matrix = [[0] * p for _ in range(p)]
    for row in range(p - 1):
        matrix[row][row] = bound
        matrix[row][row + 1] = -1
    matrix[-1][0] = -1
    matrix[-1][-2] = -bound
    matrix[-1][-1] = 1
    return matrix


def attaining_coefficients(p: int, bound: int) -> list[int]:
    positive_integer(p, "p", 3)
    positive_integer(bound, "bound", 1)
    return [2 * bound ** index + sum(bound ** power for power in range(index))
            for index in range(p)]


def coordinate_sums(matrix: list[list[int]], coefficients: list[int]) -> list[int]:
    if not matrix or any(len(row) != len(coefficients) for row in matrix):
        raise ValueError("The matrix and coefficient dimensions must agree")
    if any(isinstance(v, bool) or not isinstance(v, int) for row in matrix for v in row):
        raise ValueError("All matrix entries must be integers")
    if any(isinstance(v, bool) or not isinstance(v, int) or v < 0 for v in coefficients):
        raise ValueError("Coefficients must be non-negative integers")
    return [sum(entry * coefficient for entry, coefficient in zip(row, coefficients))
            for row in matrix]


def is_negative_certificate(matrix: list[list[int]], coefficients: list[int]) -> bool:
    return all(value <= -1 for value in coordinate_sums(matrix, coefficients))


def zero_is_efficient(matrix: list[list[int]]) -> bool:
    """Check zero against the explicitly supplied alternative columns."""
    if not matrix or not matrix[0] or any(len(row) != len(matrix[0]) for row in matrix):
        raise ValueError("The matrix must be nonempty and rectangular")
    return not any(all(row[column] <= 0 for row in matrix)
                   and any(row[column] < 0 for row in matrix)
                   for column in range(len(matrix[0])))


def all_outcomes_are_nondominated(matrix: list[list[int]]) -> bool:
    outcomes = [[0] * len(matrix)] + [list(column) for column in zip(*matrix)]
    return not any(all(a <= b for a, b in zip(left, right))
                   and any(a < b for a, b in zip(left, right))
                   for left in outcomes for right in outcomes)


def exact_determinant(matrix: list[list[int]]) -> Fraction:
    size = len(matrix)
    if any(len(row) != size for row in matrix):
        raise ValueError("A determinant requires a square matrix")
    work = [[Fraction(value) for value in row] for row in matrix]
    result = Fraction(1)
    for column in range(size):
        pivot = next((row for row in range(column, size) if work[row][column]), None)
        if pivot is None:
            return Fraction(0)
        if pivot != column:
            work[column], work[pivot] = work[pivot], work[column]
            result = -result
        diagonal = work[column][column]
        result *= diagonal
        for row in range(column + 1, size):
            ratio = work[row][column] / diagonal
            for trailing in range(column, size):
                work[row][trailing] -= ratio * work[column][trailing]
    return result


def compositions(total: int, length: int):
    """Enumerate all non-negative vectors of the specified total mass."""
    if length == 1:
        yield (total,)
        return
    for first in range(total + 1):
        for tail in compositions(total - first, length - 1):
            yield (first,) + tail


def exhaustive_minimum(matrix: list[list[int]], maximum_mass: int) -> dict:
    """Exhaustive search; no recurrence or optimality formula is used here."""
    dimension = len(matrix[0])
    tested = 0
    minimum = None
    minimisers = []
    for mass in range(maximum_mass + 1):
        for vector in compositions(mass, dimension):
            tested += 1
            if is_negative_certificate(matrix, list(vector)):
                if minimum is None:
                    minimum = mass
                if minimum == mass:
                    minimisers.append(list(vector))
    expected_count = math.comb(maximum_mass + dimension, dimension)
    if tested != expected_count:
        raise RuntimeError("The exhaustive enumeration count is inconsistent")
    return {"maximum_mass_checked": maximum_mass, "vectors_checked": tested,
            "combinatorial_count": expected_count, "minimum_mass": minimum,
            "minimisers": minimisers}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


def run_validation() -> tuple[dict, list[dict]]:
    started = perf_counter()
    cases = []
    for p in range(3, 13):
        for bound in range(1, 26):
            matrix = difference_matrix(p, bound)
            vector = attaining_coefficients(p, bound)
            sums = coordinate_sums(matrix, vector)
            mass = sum(vector)
            formula_mass = sum((p + 1 - power) * bound ** power for power in range(p))
            determinant = exact_determinant(matrix)
            maximum_entry = max(abs(value) for row in matrix for value in row)
            binary_coefficient_bits = sum(value.bit_length() for value in vector)
            binary_lower_bound_bits = sum(1 + (bound ** power).bit_length() for power in range(p))
            all_columns_have_positive_entry = all(any(row[column] > 0 for row in matrix)
                                                  for column in range(p))
            ok = (sums == [-1] * p and mass == formula_mass and determinant == -1
                  and maximum_entry <= bound and zero_is_efficient(matrix)
                  and all_outcomes_are_nondominated(matrix)
                  and all_columns_have_positive_entry and math.gcd(*vector) == 1
                  and binary_coefficient_bits >= binary_lower_bound_bits)
            require(ok, f"Construction check failed at p={p}, B={bound}")
            cases.append({"p": p, "B": bound, "mass": mass,
                          "largest_coefficient": max(vector),
                          "maximum_absolute_difference": maximum_entry,
                          "determinant": str(determinant),
                          "zero_is_pareto_efficient": True,
                          "all_p_plus_one_outcomes_are_nondominated": True,
                          "all_coordinate_sums_are_minus_one": True,
                          "minimum_explicit_binary_coefficient_bits": binary_coefficient_bits,
                          "binary_coefficient_lower_bound_bits": binary_lower_bound_bits,
                          "coefficient_gcd": math.gcd(*vector), "passed": ok})

    exhaustive = []
    for p, bound in [(3, 1), (3, 2), (3, 3), (3, 4), (4, 1), (4, 2)]:
        vector = attaining_coefficients(p, bound)
        check = exhaustive_minimum(difference_matrix(p, bound), sum(vector))
        require(check["minimum_mass"] == sum(vector), "Exhaustive minimum differs")
        require(check["minimisers"] == [vector], "Exhaustive minimiser differs")
        exhaustive.append({"p": p, "B": bound, **check, "passed": True})

    controls = []
    for label, p, bound in [("dimension_two", 2, 2), ("bound_zero", 3, 0),
                            ("noninteger_bound", 3, 2.0),
                            ("boolean_dimension", True, 2),
                            ("boolean_bound", 3, True)]:
        try:
            difference_matrix(p, bound)
        except ValueError as error:
            controls.append({"case": label, "rejected": True, "error": str(error)})
        else:
            raise RuntimeError(f"Invalid domain accepted: {label}")

    matrix = difference_matrix(4, 2)
    vector = attaining_coefficients(4, 2)
    matrix[-1][0] = 0
    altered_sums = coordinate_sums(matrix, vector)
    require(not is_negative_certificate(matrix, vector), "Altered last inequality accepted")
    controls.append({"case": "last_row_coefficient_minus_one_changed_to_zero",
                     "rejected": True, "coordinate_sums": altered_sums})

    matrix = difference_matrix(4, 2)
    vector = attaining_coefficients(4, 2)
    vector[0] = 0
    require(not is_negative_certificate(matrix, vector), "Zero first coefficient accepted")
    controls.append({"case": "first_coefficient_changed_to_zero", "rejected": True,
                     "coordinate_sums": coordinate_sums(matrix, vector)})

    matrix = difference_matrix(4, 2)
    matrix[-1][-1] = 0
    require(not zero_is_efficient(matrix), "Dominating column escaped efficiency check")
    controls.append({"case": "last_positive_column_entry_removed",
                     "efficiency_claim_rejected": True})

    # An adverse case: the tempting universal claim A <= 4B-4 fails at B=2.
    adverse_matrix = [[2, -2], [-2, 1]]
    adverse = exhaustive_minimum(adverse_matrix, 5)
    require(adverse["minimum_mass"] == 5 and adverse["minimisers"] == [[2, 3]],
            "The preserved bi-objective adverse case is inconsistent")
    require(zero_is_efficient(adverse_matrix), "The adverse candidate is not efficient")
    adverse.update({"difference_matrix": adverse_matrix, "B": 2,
                    "zero_is_pareto_efficient": True,
                    "rejected_conjectured_universal_bound": 4,
                    "finding": "The claim A <= 4B-4 for every B >= 2 is false"})

    result = {
        "validation": "Exact coefficient growth with a nondominated finite outcome set",
        "generated_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "environment": {"python": sys.version, "implementation": platform.python_implementation(),
                        "platform": platform.platform(), "optimisation_level": sys.flags.optimize, "dependencies": "Python standard library only"},
        "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "construction_cases": len(cases), "construction_domain": {"p": [3, 12], "B": [1, 25]},
        "exhaustive_minimum_cases": exhaustive,
        "exhaustive_vectors_checked": sum(item["vectors_checked"] for item in exhaustive),
        "negative_controls": controls, "adverse_biobjective_case": adverse,
        "elapsed_seconds": perf_counter() - started,
        "status": "PASS",
        "interpretation": "Finite exact-integer validation supplements the written proof; it is not formal verification or independent-machine replication.",
        "limits": ["Exhaustive mass searches cover only the six explicitly listed small cases",
                   "The general minimum and efficiency claims rely on the written proof",
                   "The bit-length lower bound concerns explicit binary coefficient lists, not compressed descriptions, decision-encoding costs or the p-squared log-p term",
                   "The bi-objective adverse case refutes a conjecture; it does not prove a universal optimum",
                   "No original experimental record or timing has been altered"]}
    return result, cases


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("certificate_bound_validation"),
                        help="New output directory; existing result files are not overwritten")
    args = parser.parse_args()
    filenames = ["efficient_certificate_bounds_results.json", "efficient_certificate_bounds_cases.csv"]
    if any((args.output / name).exists() for name in filenames):
        raise SystemExit("Refusing to overwrite an existing validation result; choose a new directory")
    result, cases = run_validation()
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / filenames[0]).write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    with (args.output / filenames[1]).open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(cases[0]))
        writer.writeheader()
        writer.writerows(cases)
    print(json.dumps({"status": result["status"], "construction_cases": len(cases),
                      "exhaustive_minimum_cases": len(result["exhaustive_minimum_cases"]),
                      "exhaustive_vectors_checked": result["exhaustive_vectors_checked"],
                      "negative_controls": len(result["negative_controls"]),
                      "adverse_minimum_mass": result["adverse_biobjective_case"]["minimum_mass"],
                      "elapsed_seconds": result["elapsed_seconds"],
                      "output": str(args.output.resolve())}, ensure_ascii=False))


if __name__ == "__main__":
    main()
