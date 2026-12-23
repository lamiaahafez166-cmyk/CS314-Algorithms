"""Unit tests for insertion_sort.py.  Run: python3 -m unittest -v"""

import random
import unittest

from insertion_sort import insertion_sort, merge_sort, theoretical_counts


class TestInsertionSort(unittest.TestCase):
    def test_lecture_trace_7_3_9_2_5(self):
        # CS314 slide "Worked example": total 8 comparisons, 6 shifts.
        out, comps, shifts = insertion_sort([7, 3, 9, 2, 5])
        self.assertEqual(out, [2, 3, 5, 7, 9])
        self.assertEqual((comps, shifts), (8, 6))

    def test_lecture_answer_key_worst_case(self):
        # Numerical problem (a): [4, 3, 2, 1] -> 6 comparisons, 6 shifts.
        out, comps, shifts = insertion_sort([4, 3, 2, 1])
        self.assertEqual(out, [1, 2, 3, 4])
        self.assertEqual((comps, shifts), (6, 6))

    def test_lecture_answer_key_best_case(self):
        # Numerical problem (b): [1, 2, 3, 4] -> 3 comparisons, 0 shifts.
        out, comps, shifts = insertion_sort([1, 2, 3, 4])
        self.assertEqual(out, [1, 2, 3, 4])
        self.assertEqual((comps, shifts), (3, 0))

    def test_best_and_worst_case_formulas(self):
        for n in (2, 5, 17, 100):
            sorted_input = list(range(n))
            _, comps, shifts = insertion_sort(sorted_input)
            self.assertEqual((comps, shifts), theoretical_counts(n, "sorted"))
            reversed_input = list(range(n, 0, -1))
            _, comps, shifts = insertion_sort(reversed_input)
            self.assertEqual((comps, shifts), theoretical_counts(n, "reverse"))

    def test_random_arrays_match_builtin_sorted(self):
        rnd = random.Random(2026)
        for _ in range(200):
            n = rnd.randrange(0, 60)
            data = [rnd.randrange(-50, 50) for _ in range(n)]
            out, _, _ = insertion_sort(data)
            self.assertEqual(out, sorted(data))

    def test_edge_cases(self):
        self.assertEqual(insertion_sort([]), ([], 0, 0))
        self.assertEqual(insertion_sort([42]), ([42], 0, 0))
        self.assertEqual(insertion_sort([2, 2, 2])[0], [2, 2, 2])

    def test_input_list_is_not_modified(self):
        data = [3, 1, 2]
        insertion_sort(data)
        self.assertEqual(data, [3, 1, 2])

    def test_stability_on_key_value_pairs(self):
        # Insertion sort must be stable: equal keys keep their input order.
        pairs = [(1, "a"), (0, "b"), (1, "c"), (0, "d")]
        out, _, _ = insertion_sort(pairs)
        self.assertEqual(out, [(0, "b"), (0, "d"), (1, "a"), (1, "c")])


class TestMergeSort(unittest.TestCase):
    def test_sorted_output(self):
        rnd = random.Random(7)
        for _ in range(100):
            data = [rnd.randrange(0, 500) for _ in range(rnd.randrange(0, 40))]
            self.assertEqual(merge_sort(data)[0], sorted(data))

    def test_comparison_count_is_n_log_n_ish(self):
        data = list(range(1024, 0, -1))
        _, comps = merge_sort(data)
        self.assertLess(comps, 1024 * 10)      # ~ n log2 n = 10 240
        self.assertGreater(comps, 1024)        # more than the Omega(n) bound


if __name__ == "__main__":
    unittest.main(verbosity=2)
