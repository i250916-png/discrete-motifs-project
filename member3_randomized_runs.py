# CS1005 Discrete Structures - Fall 2026 - Course Project
# R = 3259 (916 + 586 + 838 + 919)
# Member 3 (25I-0838): T5 - run the randomized-network null model.
#
# For each department:
#   - generate 24 randomized networks (num_networks = 20 + (R mod 31) = 24),
#     each one starting from a FRESH copy of that department's original
#     subgraph (never chained from the previous randomized result);
#   - each randomized network is produced with
#     (5 + (R mod 6)) x number_of_edges = 6 x number_of_edges swap attempts;
#   - one random.Random(3259) generator is created ONCE and reused across
#     every call to randomize(), for both departments, so the sequence of
#     random draws is never restarted mid-run;
#   - after every randomize() call we assert that in-/out-degree sequences
#     were preserved (T5's required check);
#   - Member 2's count_triads(edges) is run on the randomized edge list to
#     get that network's 13 class counts.
#
# Output: randomized_counts.json, containing for each department the list
# of 24 thirteen-count vectors. This is exactly what Member 4 needs for T6
# (mean, population standard deviation and Z-scores per class).
#
# Run: python member3_randomized_runs.py

import json
import random

from part1_data import main as load_project
from triad import count_triads
from randomize import randomize, assert_same_degrees

R = 3259


def run_department(name, dept_edges, num_networks, attempts, rng):
    """Generate num_networks randomized versions of dept_edges (each from a
    fresh copy of the original), check degree preservation, and return the
    list of 13-count vectors (one per randomized network)."""
    count_vectors = []

    for run_index in range(num_networks):
        fresh_copy = list(dept_edges)  # fresh start every time
        randomized_edges = randomize(fresh_copy, attempts, rng)

        # T5's required check: in-/out-degree sequences unchanged.
        assert_same_degrees(dept_edges, randomized_edges)

        counts = count_triads(randomized_edges)
        count_vectors.append(counts)

        print("Department %s | run %2d/%d | swap attempts = %d | "
              "degrees OK | triad counts = %s" %
              (name, run_index + 1, num_networks, attempts, counts))

    return count_vectors


def main():
    data = load_project()
    parameters = data["parameters"]

    num_networks = parameters["num_networks"]          # 24
    attempt_multiplier = parameters["attempt_multiplier"]  # 6

    assert parameters["R"] == R
    assert num_networks == 24
    assert attempt_multiplier == 6

    # One generator, created once, reused for every randomize() call across
    # BOTH departments - never re-seeded mid-sequence.
    rng = random.Random(parameters["seed"])

    print("T5: Randomized-network null model (R = %d)" % R)
    print("Random networks per department:", num_networks)
    print("Swap-attempt multiplier:", attempt_multiplier, "x number of edges")
    print("Seed:", parameters["seed"])

    results = {}

    for name in ["A", "B"]:
        dept = data["departments"][name]
        dept_edges = dept["edges"]
        attempts = attempt_multiplier * len(dept_edges)

        print("\nDepartment %s (ID %d): %d nodes, %d edges, %d swap attempts "
              "per randomized network" %
              (name, dept["department_id"], len(dept["nodes"]),
               len(dept_edges), attempts))

        count_vectors = run_department(name, dept_edges, num_networks,
                                        attempts, rng)

        results[name] = {
            "department_id": dept["department_id"],
            "num_networks": num_networks,
            "swap_attempts_per_network": attempts,
            "counts": count_vectors,
        }

    with open("randomized_counts.json", "w") as f:
        json.dump(results, f, indent=2)

    print("\nSaved randomized_counts.json "
          "(%d networks x 13 classes, for each of Department A and B)"
          % num_networks)
    print("Ready for Member 4 (T6: mean, population standard deviation, "
          "Z-scores).")


if __name__ == "__main__":
    main()
