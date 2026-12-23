"""Hybrid merge sort: switch to insertion sort for subarrays of size <= k.

This is the "Hybrid Sort: Find the Cutoff" project from CS314 Lecture 2
(divide and conquer).  k = 1 is plain merge sort; k >= n is plain insertion
sort.  The interesting question is which k minimises the work in between.
"""


class Stats(object):
    """Counts key comparisons across the whole sort."""

    __slots__ = ("comparisons",)

    def __init__(self):
        self.comparisons = 0


def insertion_sort(a, lo, hi, stats):
    """Sort a[lo:hi] in place with insertion sort, counting comparisons."""
    for j in range(lo + 1, hi):
        key = a[j]
        i = j - 1
        while i >= lo:
            stats.comparisons += 1
            if a[i] > key:
                a[i + 1] = a[i]
                i -= 1
            else:
                break
        a[i + 1] = key


def merge(a, lo, mid, hi, stats, buffer_):
    """Merge the two sorted runs a[lo:mid] and a[mid:hi] using a scratch list."""
    buffer_[lo:hi] = a[lo:hi]
    i = lo
    j = mid
    k = lo
    while i < mid and j < hi:
        stats.comparisons += 1
        if buffer_[i] <= buffer_[j]:
            a[k] = buffer_[i]
            i += 1
        else:
            a[k] = buffer_[j]
            j += 1
        k += 1
    while i < mid:
        a[k] = buffer_[i]
        i += 1
        k += 1
    while j < hi:
        a[k] = buffer_[j]
        j += 1
        k += 1


def _sort(a, lo, hi, k, stats, buffer_):
    if hi - lo <= k:
        insertion_sort(a, lo, hi, stats)
        return
    mid = (lo + hi) // 2
    _sort(a, lo, mid, k, stats, buffer_)
    _sort(a, mid, hi, k, stats, buffer_)
    merge(a, lo, mid, hi, stats, buffer_)


def hybrid_sort(values, k=16):
    """Return (sorted_list, comparisons) for the hybrid sort with cutoff k."""
    if k < 1:
        raise ValueError("k must be at least 1")
    a = list(values)
    stats = Stats()
    _sort(a, 0, len(a), k, stats, [0] * len(a))
    return a, stats.comparisons


def merge_sort(values):
    """Plain merge sort (the k = 1 member of the family)."""
    return hybrid_sort(values, 1)


def insertion_sort_only(values):
    """Plain insertion sort (the k = n member of the family)."""
    a = list(values)
    stats = Stats()
    insertion_sort(a, 0, len(a), stats)
    return a, stats.comparisons
