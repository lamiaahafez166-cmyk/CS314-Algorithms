# CS314 Analysis of Algorithms - Mini Projects

Five mini projects, one from each lecture deck that contains project ideas. Each
one is a small, self-contained program with its own README, its own tests and its
own report. Python 3.8 or newer, standard library only: nothing to install, no
network access needed.

**Author:** Lamiaa Mohamed Hafez · third year Computer Science

## The projects

| # | folder | source lecture | project | run it with |
| --- | --- | --- | --- | --- |
| 01 | `01-insertion-sort-analysis` | Lecture 1: analysis and design, insertion sort | Empirical analysis of insertion sort: comparisons, shifts, timing, O(n) against O(n^2), merge sort as a reference | `python3 experiment.py` |
| 02 | `02-hybrid-sort-cutoff` | Lecture 2: divide and conquer | Hybrid Sort: find the cutoff k where merge sort hands over to insertion sort | `python3 find_cutoff.py` |
| 03 | `03-top-k-frequent-words` | Lecture 3: heaps and priority queues | Top-K frequent words with a min-heap of size k, without sorting every word | `python3 main.py` |
| 04 | `04-course-planner` | Lecture 4: graphs | Course Planner: topological order of a prerequisite graph, impossible plans reported with the cycle | `python3 course_planner.py` |
| 05 | `05-huffman-mini-zip` | Greedy algorithms | Mini ZIP Compressor: Huffman coding, lossless compression, byte-identical round trip | `python3 huffman_zip.py demo` |

Every folder also runs its tests with `python3 -m unittest -v` from inside the
folder, and every folder holds the full console output of a real run
(`sample_output.txt`, or the demo output in the case of project 05).

## What is in each folder

```
<project>/
  README.md            what it is, how to run it, the measured results
  REPORT.md            two-page report: problem, method, complexity, experiments, conclusion
  <code>.py            the program
  test_*.py            unit tests
  sample_output.txt    the real output of one run, the same text quoted in the report
  results*.csv         the raw numbers behind the report tables (projects 01, 02)
  plot_*.png           the figures (projects 01, 02)
```

Project 05 keeps its report as `Mini_ZIP_Compressor_Report.pdf` and its test as a
built-in `selftest` command, which is how it was submitted.

## Quick start

```bash
# 1. empirical analysis of insertion sort (~7 s, writes results.csv + plot_runtime.png)
cd 01-insertion-sort-analysis && python3 experiment.py

# 2. hybrid sort cutoff (~6 s, writes three CSV files + plot_cutoff.png)
cd 02-hybrid-sort-cutoff && python3 find_cutoff.py

# 3. top-k frequent words (~4 s, demo + benchmarks)
cd 03-top-k-frequent-words && python3 main.py

# 4. course planner (~2 s, three catalogues + benchmark)
cd 04-course-planner && python3 course_planner.py

# 5. mini zip compressor
cd 05-huffman-mini-zip && python3 huffman_zip.py demo
```

## The one-line findings

1. **Insertion sort** matches the lecture's closed forms exactly (n - 1 comparisons
   on sorted input, n(n-1)/2 on reversed input), doubles its time when n doubles on
   sorted data and quadruples it on reversed and random data, and loses to merge
   sort by about 68 times at n = 5,000.
2. **Hybrid sort** saves about 20% of the wall-clock time with a cutoff of 12 while
   saving essentially no comparisons, because insertion sort's comparisons are
   cheap and merge sort's are expensive; the best k is data-dependent.
3. **Top-K** with a heap of size 10 selects 3-4 times faster than sorting every
   word, and stops winning once k approaches the size of the vocabulary.
4. **Course Planner** orders 100,000 courses in 151 ms and reports a cycle instead
   of an order when the prerequisites are circular.
5. **Mini ZIP** cuts the sample files by between 32% and 72% of their original size
   and decompresses them byte-identically.

## A note on the lecture list

The course deck for *Informed search* contains practice exercises only, with no
project ideas, so there is no project for it here. The five folders above cover
every deck that proposes projects.
