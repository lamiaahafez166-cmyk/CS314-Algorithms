"""Mini project: empirical analysis of insertion sort (CS314, Lecture 1).

Times insertion sort for n = 100 .. 5000 on sorted, reverse-sorted and random
inputs, counts key comparisons and element shifts, compares the measured curve
with O(n) and O(n^2), and times merge sort on the same inputs.

Run:  python3 experiment.py
Writes: results.csv, plot_runtime.png
"""

import csv
import os
import random
import time

from insertion_sort import insertion_sort, merge_sort
from plot_png import save_figure

SIZES = [100, 200, 300, 400, 500, 750, 1000, 1250, 1500, 2000, 2500, 3000, 4000, 5000]
CASES = ["sorted", "reverse", "random"]
SEED = 2026
HERE = os.path.dirname(os.path.abspath(__file__))

COLORS = {
    "sorted": (40, 90, 200),
    "reverse": (200, 40, 40),
    "random": (30, 140, 70),
    "merge": (120, 60, 180),
}


def make_input(n, case, rnd):
    if case == "sorted":
        return list(range(n))
    if case == "reverse":
        return list(range(n, 0, -1))
    data = list(range(n))
    rnd.shuffle(data)
    return data


def time_call(fn, data, repeats):
    """Best wall-clock time of `repeats` runs, in milliseconds."""
    best = None
    result = None
    for _ in range(repeats):
        start = time.perf_counter()
        result = fn(data)
        elapsed = time.perf_counter() - start
        if best is None or elapsed < best:
            best = elapsed
    return best * 1000.0, result


def main():
    rnd = random.Random(SEED)
    rows = []
    print("Insertion sort: empirical analysis")
    print("Python %s" % __import__("sys").version.split()[0])
    print("input shapes: sorted, reverse-sorted, random (seed %d)" % SEED)
    print("time = best of 3 runs for n <= 1000, single run above (milliseconds)")
    print("")
    header = ("%6s  %-8s %12s %12s %9s %11s %11s %8s" %
              ("n", "case", "comparisons", "shifts", "time_ms", "comps/(n^2/2)", "merge_ms", "m_comps"))
    print(header)
    print("-" * len(header))

    for n in SIZES:
        repeats = 3 if n <= 1000 else 1
        for case in CASES:
            data = make_input(n, case, rnd)
            ms, (out, comps, shifts) = time_call(insertion_sort, data, repeats)
            assert out == sorted(data), "insertion sort produced a wrong result"
            merge_ms, (merge_out, merge_comps) = time_call(merge_sort, data, repeats)
            assert merge_out == sorted(data), "merge sort produced a wrong result"
            rows.append({
                "n": n, "case": case, "comparisons": comps, "shifts": shifts,
                "time_ms": ms, "merge_time_ms": merge_ms, "merge_comparisons": merge_comps,
            })
            print("%6d  %-8s %12d %12d %9.3f %11.3f %11.3f %8d" %
                  (n, case, comps, shifts, ms, comps / (n * n / 2.0), merge_ms, merge_comps))

    write_csv(rows)
    print("")
    growth_report(rows)
    print("")
    make_plot(rows)
    print("wrote results.csv and plot_runtime.png")


def write_csv(rows):
    path = os.path.join(HERE, "results.csv")
    with open(path, "w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=[
            "n", "case", "comparisons", "shifts", "time_ms",
            "merge_time_ms", "merge_comparisons"])
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def growth_report(rows):
    """Doubling ratio: a curve that doubles with n is linear, one that
    quadruples is quadratic."""
    print("Growth check: time ratio when n doubles")
    print("%-8s %10s %10s %12s" % ("case", "n: 1000", "n: 2000", "ratio"))
    by_key = {(r["n"], r["case"]): r for r in rows}
    for case in CASES + ["merge"]:
        small = by_key.get((1000, case)) or by_key.get((1000, "sorted"))
        big = by_key.get((2000, case)) or by_key.get((2000, "sorted"))
        t_small = small["time_ms"] if case != "merge" else small["merge_time_ms"]
        t_big = big["time_ms"] if case != "merge" else big["merge_time_ms"]
        ratio = t_big / t_small if t_small else float("nan")
        print("%-8s %10.3f %10.3f %12.2f" % (case, t_small, t_big, ratio))
    print("")
    print("Comparisons vs the lecture's closed forms (n = 5000):")
    last = {r["case"]: r for r in rows if r["n"] == 5000}
    for case in ("sorted", "reverse"):
        n = 5000
        expected = (n - 1) if case == "sorted" else n * (n - 1) // 2
        print("  %-8s measured %9d   formula %9d   %s" %
              (case, last[case]["comparisons"], expected,
               "match" if last[case]["comparisons"] == expected else "MISMATCH"))


def make_plot(rows):
    by_key = {(r["n"], r["case"]): r for r in rows}
    series_specs = []
    for case in CASES:
        xs = [r["n"] for r in rows if r["case"] == case]
        ys = [r["time_ms"] for r in rows if r["case"] == case]
        series_specs.append((case, xs, ys, COLORS[case]))
    merge_xs = [r["n"] for r in rows if r["case"] == "random"]
    merge_ys = [r["merge_time_ms"] for r in rows if r["case"] == "random"]
    series_specs.append(("merge sort", merge_xs, merge_ys, COLORS["merge"]))

    n_max = max(r["n"] for r in rows)
    # Reference curves anchored on the data at n_max so the shapes line up:
    # the linear reference through the sorted case (the one that grows like n),
    # the quadratic reference through the random case.
    ref_quad = by_key[(n_max, "random")]
    ref_lin = by_key[(n_max, "sorted")]
    c_quad = ref_quad["time_ms"] / float(n_max ** 2)
    c_lin = ref_lin["time_ms"] / float(n_max)
    quad_xs = [100, n_max]
    quad_ys = [c_quad * 100 ** 2, c_quad * n_max ** 2]
    lin_ys = [c_lin * 100, c_lin * n_max]

    linear_series = []
    log_series = []
    for label, xs, ys, color in series_specs:
        linear_series.append({"xs": xs, "ys": ys, "color": color, "label": label})
        log_series.append({"xs": xs, "ys": ys, "color": color, "label": label})
    linear_series.append({"xs": quad_xs, "ys": quad_ys, "color": (90, 90, 90),
                          "label": "O(n^2) fit", "dashed": True, "markers": False,
                          "thickness": 2})
    linear_series.append({"xs": quad_xs, "ys": lin_ys, "color": (150, 150, 150),
                          "label": "O(n) fit", "dashed": True, "markers": False,
                          "thickness": 2})
    # On the log-log panel, draw the pure reference slopes through the same anchor.
    log_series.append({"xs": quad_xs, "ys": quad_ys, "color": (90, 90, 90),
                       "label": "slope 2 (n^2)", "dashed": True, "markers": False,
                       "thickness": 2})
    log_series.append({"xs": quad_xs, "ys": lin_ys, "color": (150, 150, 150),
                       "label": "slope 1 (n)", "dashed": True, "markers": False,
                       "thickness": 2})

    y_max = max(max(s[2]) for s in series_specs)
    y_max = y_max * 1.15
    panels = [
        {"box": (120, 90, 690, 500), "xlim": (0, n_max * 1.02), "ylim": (0, y_max),
         "title": "RUNNING TIME VS N (LINEAR AXES)", "xlabel": "n (ELEMENTS)",
         "ylabel": "TIME (MS)",
         "series": linear_series, "legend": "upper left"},
        {"box": (880, 90, 1450, 500), "xlim": (80, n_max * 1.3), "ylim": (0.02, y_max),
         "logx": True, "logy": True,
         "title": "SAME DATA, LOG-LOG: SLOPE = GROWTH ORDER",
         "xlabel": "n (ELEMENTS)", "ylabel": "TIME (MS)",
         "series": log_series, "legend": "upper left"},
    ]
    save_figure(os.path.join(HERE, "plot_runtime.png"), 1540, 590, panels,
                suptitle="INSERTION SORT: EMPIRICAL ANALYSIS (CS314, LECTURE 1)")


if __name__ == "__main__":
    main()
