"""Insertion sort with operation counters, plus merge sort for comparison.

Counting convention follows the CS314 lecture trace (slide "Worked example:
sorting [7, 3, 9, 2, 5]"): every test of the key against a neighbour is one
comparison, including the test that fails and ends the shift loop, and every
element moved one position to the right is one shift.
"""


def insertion_sort(values):
    """Return (sorted_list, comparisons, shifts). Input list is not modified."""
    a = list(values)
    comparisons = 0
    shifts = 0
    for j in range(1, len(a)):
        key = a[j]
        i = j - 1
        while i >= 0:
            comparisons += 1
            if a[i] > key:
                a[i + 1] = a[i]
                shifts += 1
                i -= 1
            else:
                break
        a[i + 1] = key
    return a, comparisons, shifts


def merge_sort(values):
    """Return (sorted_list, comparisons). Used as the O(n log n) reference."""
    a = list(values)
    counter = [0]
    _merge_sort(a, 0, len(a), counter)
    return a, counter[0]


def _merge_sort(a, lo, hi, counter):
    if hi - lo <= 1:
        return
    mid = (lo + hi) // 2
    _merge_sort(a, lo, mid, counter)
    _merge_sort(a, mid, hi, counter)
    _merge(a, lo, mid, hi, counter)


def _merge(a, lo, mid, hi, counter):
    left = a[lo:mid]
    right = a[mid:hi]
    i = j = 0
    k = lo
    n_left = len(left)
    n_right = len(right)
    while i < n_left and j < n_right:
        counter[0] += 1
        if left[i] <= right[j]:
            a[k] = left[i]
            i += 1
        else:
            a[k] = right[j]
            j += 1
        k += 1
    while i < n_left:
        a[k] = left[i]
        i += 1
        k += 1
    while j < n_right:
        a[k] = right[j]
        j += 1
        k += 1


def theoretical_counts(n, case):
    """Closed forms from the lecture for the three input shapes."""
    if case == "sorted":
        return n - 1, 0                       # best case: Omega(n)
    if case == "reverse":
        return n * (n - 1) // 2, n * (n - 1) // 2   # worst case: O(n^2)
    raise ValueError("no closed form for case %r" % (case,))
