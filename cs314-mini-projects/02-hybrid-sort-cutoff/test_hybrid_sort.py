"""Unit tests for hybrid_sort.py.  Run: python3 -m unittest -v"""

import random
import unittest

from hybrid_sort import (Stats, hybrid_sort, insertion_sort_only, merge,
                         merge_sort)


class TestHybridSort(unittest.TestCase):
    def test_matches_builtin_sorted_for_every_cutoff(self):
        rnd = random.Random(314)
        for _ in range(60):
            data = [rnd.randrange(-100, 100) for _ in range(rnd.randrange(0, 200))]
            for k in (1, 2, 3, 7, 16, 64, 1000):
                out, _ = hybrid_sort(data, k)
                self.assertEqual(out, sorted(data), "k=%d" % k)

    def test_k1_is_plain_merge_sort(self):
        data = [5, 1, 9, 3, 7, 2]
        self.assertEqual(hybrid_sort(data, 1), merge_sort(data))

    def test_k_ge_n_is_plain_insertion_sort(self):
        data = [5, 1, 9, 3, 7, 2]
        self.assertEqual(hybrid_sort(data, len(data)), insertion_sort_only(data))

    def test_sorted_input_costs_n_minus_1_comparisons(self):
        self.assertEqual(insertion_sort_only(list(range(50)))[1], 49)

    def test_reverse_sorted_insertion_worst_case(self):
        n = 40
        self.assertEqual(insertion_sort_only(list(range(n, 0, -1)))[1], n * (n - 1) // 2)

    def test_hybrid_beats_plain_insertion_on_big_random_data(self):
        rnd = random.Random(9)
        data = [rnd.randrange(10 ** 6) for _ in range(2000)]
        best = min(hybrid_sort(data, k)[1] for k in (1, 4, 8, 16, 32))
        self.assertLess(best, insertion_sort_only(data)[1] / 10)

    def test_empty_and_single(self):
        self.assertEqual(hybrid_sort([], 8), ([], 0))
        self.assertEqual(hybrid_sort([7], 8), ([7], 0))

    def test_duplicates_are_kept(self):
        out, _ = hybrid_sort([3, 1, 3, 3, 1, 2], 4)
        self.assertEqual(out, [1, 1, 2, 3, 3, 3])

    def test_bad_cutoff_rejected(self):
        with self.assertRaises(ValueError):
            hybrid_sort([1, 2], 0)

    def test_merge_step_counts_one_comparison_per_choice(self):
        a = [1, 3, 5, 2, 4, 6]
        st = Stats()
        merge(a, 0, 3, 6, st, [0] * 6)
        self.assertEqual(a, [1, 2, 3, 4, 5, 6])
        self.assertEqual(st.comparisons, 5)   # 1v2, 3v2, 3v4, 5v4, 5v6; then 6 is copied


if __name__ == "__main__":
    unittest.main(verbosity=2)
