# Insertion Sort: Empirical Analysis

Counts the work insertion sort really does, times it, and checks the measured
curve against the O(n) and O(n^2) bounds from the lecture.

Mini project from CS314 Lecture 1, last slide: *"Empirical analysis of insertion
sort: implement it and count comparisons and shifts; time it for n = 100 to
5,000 on sorted, reverse-sorted and random inputs; plot running time against n
and compare the curves with O(n) and O(n^2); report the findings and compare
with merge sort."*

## Run it

```
python3 experiment.py      # the experiment: table + results.csv + plot_runtime.png
python3 -m unittest -v     # unit tests
```

Python 3.8 or newer. Standard library only: nothing to install.

## What the program does

| file | what it is |
| --- | --- |
| `insertion_sort.py` | insertion sort that returns `(sorted, comparisons, shifts)`, plus merge sort for comparison |
| `experiment.py` | runs every size and input shape, writes `results.csv` and `plot_runtime.png` |
| `plot_png.py` | small chart renderer that writes PNG with `zlib` only, so the project needs no plotting library |
| `test_insertion_sort.py` | unit tests, including the two answer-key traces from the lecture |
| `results.csv` | one row per (n, input shape): comparisons, shifts, time, merge sort time |
| `sample_output.txt` | the full console output of one run |

## Counting rules

One **comparison** is one test of the current key against a neighbour, including
the test that fails and stops the shifting. One **shift** is one element moved
one position to the right. These are the rules used by the lecture's own trace,
and the tests pin them:

| input | comparisons | shifts | source |
| --- | --- | --- | --- |
| `[7, 3, 9, 2, 5]` | 8 | 6 | slide "Worked example" |
| `[4, 3, 2, 1]` | 6 | 6 | numerical problem (a), answer key |
| `[1, 2, 3, 4]` | 3 | 0 | numerical problem (b), answer key |

## Results (one run, Python 3.10, n = 5000)

| input | comparisons | shifts | time |
| --- | --- | --- | --- |
| sorted | 4,999 | 0 | 0.6 ms |
| reverse-sorted | 12,497,500 | 12,497,500 | 1,530 ms |
| random | 6,382,895 | 6,377,900 | 784 ms |
| random, merge sort | 55,296 | - | 11.6 ms |

- Sorted input is linear: n - 1 comparisons, zero shifts.
- Reverse-sorted input is exactly n(n - 1)/2 comparisons and the same number of
  shifts: both match the lecture's formulas to the unit.
- Random input sits at n^2/4 comparisons (measured ratio 0.511 of n^2/2).
- Doubling n from 1,000 to 2,000 multiplies reverse and random time by 4.07 and
  4.02, and sorted time by 2.04: the quadratic and linear curves are visible in
  the measurement, not only in the theory.
- Merge sort does the same job at n = 5000 in 11.6 ms instead of 784 ms, about
  68 times faster, with 55,296 comparisons instead of 6.4 million.

![running time vs n](plot_runtime.png)

Left: running time against n on linear axes, with an O(n^2) reference through the
random curve and an O(n) reference through the sorted one. Right: the same data
on log-log axes, where the slope of each curve is its growth order.

Full discussion in [REPORT.md](REPORT.md).
