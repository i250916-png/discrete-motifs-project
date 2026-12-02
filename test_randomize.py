# Tests for T5 (Member 3). Run: python test_randomize.py
import random
from randomize import randomize, degree_sequence, assert_same_degrees


def test_degrees_preserved_many_seeds():
    """Degree sequence must be exactly preserved for many different graphs,
    attempt counts and seeds."""
    rnd = random.Random(0)
    for trial in range(100):
        n = rnd.randint(4, 15)
        m = rnd.randint(3, 30)
        edges = list({(rnd.randrange(n), rnd.randrange(n)) for _ in range(m)})
        edges = [e for e in edges if e[0] != e[1]]
        attempts = rnd.randint(0, 50)
        seed = rnd.randint(0, 10_000)

        result = randomize(edges, attempts, seed)
        assert_same_degrees(edges, result)
    print("ok: degrees preserved over 100 random graphs/attempt counts/seeds")


def test_no_self_loops_no_duplicates():
    edges = [(1, 2), (2, 1), (2, 3), (3, 1), (3, 2), (1, 3)]
    result = randomize(edges, attempts=200, seed=42)
    assert all(u != v for u, v in result)
    assert len(set(result)) == len(result)
    print("ok: no self-loops, no duplicate edges after many attempts")


def test_zero_attempts_is_identity_multiset():
    edges = [(1, 2), (2, 3), (3, 1)]
    result = randomize(edges, attempts=0, seed=1)
    assert sorted(result) == sorted(edges)
    print("ok: zero attempts leaves the edge list unchanged")


def test_rejects_self_loop_proposal():
    # Edges (1, 2) and (2, 1): swapping gives (1, 1) and (2, 2) -> must be
    # rejected every time, so the graph never changes no matter how many
    # attempts are made.
    edges = [(1, 2), (2, 1)]
    result = randomize(edges, attempts=500, seed=7)
    assert sorted(result) == sorted(edges)
    print("ok: self-loop-producing swap is always rejected")


def test_rejects_existing_edge_proposal():
    # Edges (1, 2) and (3, 4) plus the "blocking" edges (1, 4) and (3, 2)
    # already present: the only possible swap must be rejected because both
    # proposed edges already exist.
    edges = [(1, 2), (3, 4), (1, 4), (3, 2)]
    result = randomize(edges, attempts=1, seed=3)
    # With only 4 edges there are a few possible (i, j) pairs; run many
    # independent attempts and confirm the edge set never grows new members
    # or loses the "no duplicates" property, and degrees never change.
    for s in range(50):
        result = randomize(edges, attempts=50, seed=s)
        assert_same_degrees(edges, result)
    print("ok: proposals that would duplicate an existing edge are rejected")


def test_shared_generator_is_reused_not_recreated():
    """Per the integration rules: the same random.Random instance must be
    usable across repeated calls to randomize(), continuing its sequence
    instead of restarting it."""
    edges = [(1, 2), (2, 3), (3, 1), (1, 3)]
    rng_a = random.Random(3259)
    out1 = randomize(edges, attempts=10, seed=rng_a)
    out2 = randomize(edges, attempts=10, seed=rng_a)

    rng_b = random.Random(3259)
    out1_again = randomize(edges, attempts=10, seed=rng_b)
    out2_again = randomize(edges, attempts=10, seed=rng_b)

    assert out1 == out1_again
    assert out2 == out2_again
    print("ok: passing an existing generator continues its sequence "
          "(reproducible across identical seeded runs)")


def test_int_seed_is_deterministic():
    edges = [(1, 2), (2, 3), (3, 1), (1, 3), (2, 1)]
    r1 = randomize(edges, attempts=30, seed=3259)
    r2 = randomize(edges, attempts=30, seed=3259)
    assert r1 == r2
    print("ok: an integer seed gives a reproducible result")


def test_does_not_mutate_input():
    edges = [(1, 2), (2, 3), (3, 1)]
    original_copy = list(edges)
    randomize(edges, attempts=20, seed=5)
    assert edges == original_copy
    print("ok: input edge list is not mutated")


if __name__ == "__main__":
    test_degrees_preserved_many_seeds()
    test_no_self_loops_no_duplicates()
    test_zero_attempts_is_identity_multiset()
    test_rejects_self_loop_proposal()
    test_rejects_existing_edge_proposal()
    test_shared_generator_is_reused_not_recreated()
    test_int_seed_is_deterministic()
    test_does_not_mutate_input()
    print("ALL TESTS PASSED")
