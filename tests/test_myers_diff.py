from string_diff_tool import diff


def _dp_min_edit_distance(a, b):
    n, m = len(a), len(b)
    dp = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            if a[i - 1] == b[j - 1]:
                dp[i][j] = dp[i - 1][j - 1] + 1
            else:
                dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
    lcs_len = dp[n][m]
    return (n - lcs_len) + (m - lcs_len)


class TestDiff:
    def test_reconstructs_both_original_sequences_from_the_edit_script(self):
        a = list("ABCABBA")
        b = list("CBABAC")
        ops = diff(a, b)
        assert [v for op, v in ops if op in ("equal", "delete")] == a
        assert [v for op, v in ops if op in ("equal", "insert")] == b

    def test_edit_count_matches_an_independently_computed_minimal_edit_distance(self):
        a = list("ABCABBA")
        b = list("CBABAC")
        ops = diff(a, b)
        num_edits = sum(1 for op, _ in ops if op != "equal")
        assert num_edits == _dp_min_edit_distance(a, b)

    def test_identical_sequences_produce_only_equal_operations(self):
        same = list("hello world")
        ops = diff(same, same)
        assert all(op == "equal" for op, _ in ops)

    def test_disjoint_sequences_have_zero_equal_operations_but_still_reconstruct(self):
        a, b = list("xyz"), list("abc")
        ops = diff(a, b)
        assert sum(1 for op, _ in ops if op == "equal") == 0
        assert [v for op, v in ops if op in ("equal", "delete")] == a
        assert [v for op, v in ops if op in ("equal", "insert")] == b

    def test_random_cases_match_the_independent_minimal_edit_distance(self):
        """The strongest available correctness check: a separate,
        simple DP-based minimal edit distance (via longest common
        subsequence) is computed independently and must match the
        edit count Myers' algorithm produces, across many random
        short sequences."""
        import random

        rng = random.Random(9)
        for _ in range(50):
            a = [rng.choice("abc") for _ in range(rng.randint(1, 15))]
            b = [rng.choice("abc") for _ in range(rng.randint(1, 15))]
            ops = diff(a, b)
            assert [v for op, v in ops if op in ("equal", "delete")] == a
            assert [v for op, v in ops if op in ("equal", "insert")] == b
            num_edits = sum(1 for op, _ in ops if op != "equal")
            assert num_edits == _dp_min_edit_distance(a, b)
