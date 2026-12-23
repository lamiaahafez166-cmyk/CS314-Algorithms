# Hybrid Sort: Find the Cutoff

Merge sort that stops dividing at size k and finishes each small block with
insertion sort. This project measures which k is best, and why the answer is not
the same for comparisons and for seconds.

Mini project from CS314 Lecture 2 (divide and conquer), project list: *"Hybrid
Sort: Find the Cutoff - switch to insertion sort below size k. Find the best k."*

## Run it

```
python3 find_cutoff.py     # the experiment: tables + results_*.csv + plot_cutoff.png
python3 -m unittest -v     # unit tests
```

Python 3.8 or newer. Standard library only: nothing to install.

## What the program does

| file | what it is |
| --- | --- |
| `hybrid_sort.py` | the hybrid sort: `hybrid_sort(values, k)` returns `(sorted, comparisons)`; `k = 1` is plain merge sort |
| `find_cutoff.py` | sweeps k from 1 to 128 for three sizes and three input shapes, times the promising cutoffs, finds the best k |
| `plot_png.py` | small chart renderer that writes PNG with `zlib` only, so the project needs no plotting library |
| `test_hybrid_sort.py` | unit tests, including a check that every k returns exactly `sorted()` |
| `results_comparisons.csv`, `results_timing.csv`, `results_patterns.csv` | the raw numbers of the last run |
| `sample_output.txt` | the full console output of one run |

## Results (one run, Python 3.10)

**By key comparisons** (random input, seed 314):

| n | best k | comparisons | plain merge sort (k=1) | change |
| --- | --- | --- | --- | --- |
| 1,000 | 3 | 8,717 | 8,719 | -0.02% |
| 5,000 | 3 | 55,203 | 55,210 | -0.01% |
| 20,000 | 3 | 261,004 | 261,031 | -0.01% |

**By wall-clock time** (random input, best of 3):

| n | best k | time | plain merge sort (k=1) | faster by |
| --- | --- | --- | --- | --- |
| 1,000 | 8 | 1.591 ms | 2.180 ms | 27% |
| 5,000 | 12 | 10.152 ms | 13.256 ms | 23% |
| 20,000 | 16 | 48.018 ms | 60.112 ms | 20% |

**By input shape** (n = 5,000):

| input | best k | comparisons | merge sort (k=1) |
| --- | --- | --- | --- |
| random | 3 | 55,177 | 55,189 |
| sorted | 80 | 19,924 | 29,804 (-33%) |
| reverse-sorted | 1 | 32,004 | 32,004 |

The honest headline: the hybrid saves about 20% of the *time* while saving
almost none of the *comparisons*. Insertion sort's comparisons are cheap; merge
sort's are expensive. And the best k depends on the data: a large k wins on
sorted input, plain merge sort wins on reversed input.

![comparisons and time against k](plot_cutoff.png)

Full discussion in [REPORT.md](REPORT.md).
