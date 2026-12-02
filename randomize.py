# CS1005 Discrete Structures - Fall 2026 - Course Project
# R = 3259 (916 + 586 + 838 + 919)
# Member 3 (25I-0838): T5 randomize(edges, attempts, seed)
#
# One swap attempt (fixed by the handout):
#   pick two directed edges (a, b) and (c, d) uniformly at random from the
#   current edge list, and propose replacing them with (a, d) and (c, b).
#   Reject the attempt (graph unchanged) if any of these hold:
#     a == d            -> (a, d) would be a self-loop
#     c == b            -> (c, b) would be a self-loop
#     (a, d) is already an edge
#     (c, b) is already an edge
#   Rejected attempts still count towards the number of attempts.
#
# A double-edge swap removes (a, b) and (c, d) and adds (a, d) and (c, b).
# Node a keeps the same out-degree (it still has exactly one outgoing edge
# among these two, now to d instead of b). Node b keeps the same in-degree
# (it still receives exactly one of these two edges, now from c instead of
# a). The same argument applies to c (keeps in-degree) and d (keeps
# out-degree). Every other node is untouched. So every node's in-degree and
# out-degree sequence is exactly preserved, for every accepted swap, and
# therefore after any number of attempts.

import random


def randomize(edges, attempts, seed):
    """T5: randomize a directed edge list with `attempts` double-edge-swap
    attempts, preserving every node's in-degree and out-degree exactly.

    edges   : iterable of (u, v) directed edges (no self-loops, no
              duplicates). The input is never modified.
    attempts: number of swap attempts to perform (rejected attempts still
              count).
    seed    : either an int (a fresh random.Random(seed) is created) or an
              existing random.Random instance (reused as-is, so a single
              generator can be shared across many calls to randomize, as
              required for the sequence of randomized-network runs).

    Returns a new list of (u, v) edges with the same in-/out-degree sequence
    as the input.
    """
    if isinstance(seed, random.Random):
        rng = seed
    else:
        rng = random.Random(seed)

    edge_list = list(edges)
    edge_set = set(edge_list)

    n = len(edge_list)
    if n < 2:
        return edge_list

    for _ in range(attempts):
        i = rng.randrange(n)
        j = rng.randrange(n)

        if i == j:
            continue  # same edge picked twice: nothing to swap, reject

        a, b = edge_list[i]
        c, d = edge_list[j]

        if a == d or c == b:
            continue  # would create a self-loop

        if (a, d) in edge_set or (c, b) in edge_set:
            continue  # one of the new edges already exists (no duplicates)

        # Accept the swap.
        edge_set.discard((a, b))
        edge_set.discard((c, d))
        edge_set.add((a, d))
        edge_set.add((c, b))

        edge_list[i] = (a, d)
        edge_list[j] = (c, b)

    return edge_list


def degree_sequence(edges):
    """Returns (in_degree, out_degree) dictionaries for a directed edge list.
    Used only to verify that randomize() preserved degrees; it is not part
    of the randomization itself."""
    in_deg = {}
    out_deg = {}
    for u, v in edges:
        out_deg[u] = out_deg.get(u, 0) + 1
        in_deg[v] = in_deg.get(v, 0) + 1
    return in_deg, out_deg


def assert_same_degrees(original_edges, new_edges):
    """T5: verify (via assert) that every node's in-degree and out-degree is
    unchanged between original_edges and new_edges."""
    orig_in, orig_out = degree_sequence(original_edges)
    new_in, new_out = degree_sequence(new_edges)

    assert orig_in == new_in, "in-degree sequence changed"
    assert orig_out == new_out, "out-degree sequence changed"
    assert len(original_edges) == len(new_edges), "edge count changed"
    assert len(set(new_edges)) == len(new_edges), "duplicate edge introduced"
    assert all(u != v for u, v in new_edges), "self-loop introduced"


if __name__ == "__main__":
    # Small hand-checkable demo.
    demo_edges = [(10, 20), (20, 10), (20, 30), (30, 10)]
    print("Original edges:", demo_edges)

    rng = random.Random(3259)
    result = randomize(demo_edges, attempts=6 * len(demo_edges), seed=rng)
    print("Randomized edges:", result)

    assert_same_degrees(demo_edges, result)
    print("ok: in-degree and out-degree sequences unchanged")
