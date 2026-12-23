"""Hybrid Sort: find the cutoff k (CS314 Lecture 2 mini project).

Compares the number of key comparisons of the hybrid sort for every cutoff
k from 1 to 128 on random, sorted and reverse-sorted input, and times the
promising cutoffs.  k = 1 is plain merge sort; a large k is plain insertion
sort.

Run:  python3 find_cutoff.py
Writes: results_comparisons.csv, results_timing.csv, plot_cutoff.png
"""

import csv
import os
import random
import time

from hybrid_sort import hybrid_sort
from plot_png import save_figure

SIZES = [1000, 5000, 20000]
K_GRID = list(range(1, 33)) + [40, 48, 56, 64, 80, 96, 128]
TIMED_K = [1, 4, 8, 12, 16, 24, 32, 64, 128]
TIMED_REPEATS = 3
SEED = 314
HERE = os.path.dirname(os.path.abspath(__file__))


def make_input(n, pattern, rnd):
    if pattern == "sorted":
        return list(range(n))
    if pattern == "reverse":
        return list(range(n, 0, -1))
    data = list(range(n))
    rnd.shuffle(data)
    return data


def time_hybrid(data, k, repeats=TIMED_REPEATS):
    best = None
    for _ in range(repeats):
        start = time.perf_counter()
        out, comps = hybrid_sort(data, k)
        elapsed = time.perf_counter() - start
        if best is None or elapsed < best:
            best = elapsed
    assert out == sorted(data), "wrong result at k=%d" % k
    return best * 1000.0, comps


def main():
    rnd = random.Random(SEED)
    print("Hybrid sort: find the cutoff k")
    print("Python %s, key comparisons counted, time = best of %d runs (ms)"
          % (__import__("sys").version.split()[0], TIMED_REPEATS))
    print("random input, seed %d; n = %s" % (SEED, SIZES))
    print("")

    comp_rows = []
    inputs = {n: make_input(n, "random", rnd) for n in SIZES}
    results = {n: {} for n in SIZES}

    header = "%4s %12s %12s %12s   %8s %8s %8s" % (
        "k", "n=1000", "n=5000", "n=20000", "1000%", "5000%", "20000%")
    print(header)
    print("-" * len(header))
    for k in K_GRID:
        counts = []
        for n in SIZES:
            _, comps = hybrid_sort(inputs[n], k)
            results[n][k] = comps
            comp_rows.append({"n": n, "k": k, "comparisons": comps})
            counts.append(comps)
        base = [results[n][1] for n in SIZES]
        print("%4d %12d %12d %12d   %7.2f%% %7.2f%% %7.2f%%" % (
            k, counts[0], counts[1], counts[2],
            100.0 * counts[0] / base[0], 100.0 * counts[1] / base[1],
            100.0 * counts[2] / base[2]))

    print("")
    print("Best cutoff by comparisons (k = 1 is plain merge sort):")
    best_k = {}
    for n in SIZES:
        k_best = min(results[n], key=lambda kk: (results[n][kk], kk))
        best_k[n] = k_best
        base = results[n][1]
        print("  n = %6d : best k = %3d   comparisons %9d   vs merge sort %9d  (%+.1f%%)"
              % (n, k_best, results[n][k_best], base,
                 100.0 * (results[n][k_best] - base) / base))

    print("")
    print("Does the best k depend on the input shape? (n = 5000)")
    print("%-9s %8s %14s %14s" % ("pattern", "best k", "comparisons", "merge sort (k=1)"))
    pattern_rows = []
    pattern_results = {}
    for pattern in ("random", "sorted", "reverse"):
        data = make_input(5000, pattern, rnd)
        counts = {}
        for k in K_GRID:
            _, comps = hybrid_sort(data, k)
            counts[k] = comps
            pattern_rows.append({"n": 5000, "pattern": pattern, "k": k, "comparisons": comps})
        k_best = min(counts, key=lambda kk: (counts[kk], kk))
        pattern_results[pattern] = counts
        print("%-9s %8d %14d %14d" % (pattern, k_best, counts[k_best], counts[1]))

    print("")
    print("Wall-clock time (random input, best of %d):" % TIMED_REPEATS)
    header2 = "%4s %10s %10s %10s" % ("k", "n=1000", "n=5000", "n=20000")
    print(header2)
    print("-" * len(header2))
    timing_rows = []
    for k in TIMED_K:
        cells = []
        for n in SIZES:
            ms, comps = time_hybrid(inputs[n], k)
            timing_rows.append({"n": n, "k": k, "time_ms": ms, "comparisons": comps})
            cells.append(ms)
        print("%4d %10.3f %10.3f %10.3f" % (k, cells[0], cells[1], cells[2]))
    best_ms = {}
    for n in SIZES:
        cand = [r for r in timing_rows if r["n"] == n]
        best_ms[n] = min(cand, key=lambda r: r["time_ms"])
    print("")
    print("Fastest measured cutoff by time:")
    for n in SIZES:
        print("  n = %6d : k = %3d at %.3f ms" % (n, best_ms[n]["k"], best_ms[n]["time_ms"]))

    write_csv(comp_rows, pattern_rows, timing_rows)
    print("")
    make_plot(results, pattern_results)
    print("wrote results_comparisons.csv, results_timing.csv, plot_cutoff.png")


def write_csv(comp_rows, pattern_rows, timing_rows):
    with open(os.path.join(HERE, "results_comparisons.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["n", "k", "comparisons"])
        w.writeheader()
        w.writerows(comp_rows)
    with open(os.path.join(HERE, "results_timing.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["n", "k", "time_ms", "comparisons"])
        w.writeheader()
        w.writerows(timing_rows)
    with open(os.path.join(HERE, "results_patterns.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["n", "pattern", "k", "comparisons"])
        w.writeheader()
        w.writerows(pattern_rows)


def make_plot(results, pattern_results):
    sizes = sorted(results)
    colors = {1000: (40, 90, 200), 5000: (30, 140, 70), 20000: (200, 40, 40)}
    ks = sorted(results[sizes[0]])

    panel_a = []
    for n in sizes:
        panel_a.append({"xs": ks, "ys": [results[n][k] for k in ks],
                        "color": colors[n], "label": "n = %d" % n})
    y_max = max(max(results[n].values()) for n in sizes) * 1.05

    panel_b = []
    pcolors = {"random": (200, 40, 40), "sorted": (40, 90, 200), "reverse": (30, 140, 70)}
    for pattern in ("random", "sorted", "reverse"):
        counts = pattern_results[pattern]
        base = counts[1]
        panel_b.append({"xs": ks, "ys": [100.0 * counts[k] / base for k in ks],
                        "color": pcolors[pattern], "label": pattern})
    yb_min = min(min(100.0 * pattern_results[p][k] / pattern_results[p][1] for k in ks)
                 for p in pattern_results)
    yb_max = max(max(100.0 * pattern_results[p][k] / pattern_results[p][1] for k in ks)
                 for p in pattern_results)

    panels = [
        {"box": (130, 90, 700, 500), "xlim": (0, 130), "ylim": (0, y_max),
         "title": "KEY COMPARISONS VS CUTOFF K (RANDOM INPUT)",
         "xlabel": "K (INSERTION SORT CUTOFF)", "ylabel": "COMPARISONS",
         "series": panel_a, "legend": "upper right"},
        {"box": (900, 90, 1470, 500), "xlim": (0, 130), "ylim": (yb_min * 0.985, yb_max * 1.02),
         "title": "SAME K, THREE INPUT SHAPES (N = 5000, % OF MERGE SORT)",
         "xlabel": "K (INSERTION SORT CUTOFF)", "ylabel": "% OF MERGE SORT",
         "series": panel_b, "legend": "upper left"},
    ]
    save_figure(os.path.join(HERE, "plot_cutoff.png"), 1560, 590, panels,
                suptitle="HYBRID SORT: FINDING THE CUTOFF K (CS314, LECTURE 2)")


if __name__ == "__main__":
    main()
