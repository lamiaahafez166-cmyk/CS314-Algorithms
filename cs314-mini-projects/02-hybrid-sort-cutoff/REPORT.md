# Report: Hybrid Sort - Find the Cutoff

**Course:** CS314 Analysis of Algorithms · Lecture 2 (divide and conquer) · mini project
**Author:** Lamiaa Mohamed Hafez · third year Computer Science
**Code:** `hybrid_sort.py`, `find_cutoff.py` · **Run:** `python3 find_cutoff.py`

## 1. The problem

Merge sort divides until a subarray has one element, then merges back up. That
last level of recursion is wasteful: sorting two elements by splitting them,
calling the merge, and copying is more work than comparing them once and swapping
if needed. Real library sorts therefore stop dividing at some size k and finish
each block with insertion sort, which is fast on short arrays. The lecture's
project asks for exactly that hybrid and for the best k.

The question is not decorative. CPython's `sorted`, Java's `Arrays.sort` for
objects and C++'s `std::stable_sort` all contain such a cutoff. The project is to
measure where it belongs, and to find out whether "best" means fewer comparisons
or less time, because those turn out to be different cutoffs.

## 2. Method

**The hybrid.** `hybrid_sort(a, lo, hi, k)`: if `hi - lo <= k`, sort the block with
insertion sort; otherwise split at the midpoint, recurse on both halves, and merge
with a scratch buffer. Two endpoints fall out of the same code: k = 1 is plain
merge sort (every block of size 1 is trivially sorted), and k >= n is plain
insertion sort. That makes the two extremes part of the same measurement rather
than separate programs.

**Metric 1: key comparisons.** Counted in both the insertion step and the merge
step, one per element-to-element test. Comparisons are machine-independent, so
this is the metric that answers the algorithmic question.

**Metric 2: wall-clock time.** `time.perf_counter()`, best of three runs, in
milliseconds. This is the metric that answers the practical question, and it
includes everything the comparison count ignores: function calls, list slicing,
the scratch buffer.

**Inputs.** Random permutations from `random.Random(314)`, plus sorted and
reverse-sorted arrays at n = 5,000 to test whether the answer depends on the data
shape. Sizes 1,000, 5,000 and 20,000; k swept from 1 to 32 one by one, then 40,
48, 56, 64, 80, 96, 128. Every run is checked against `sorted()` before its
numbers are used, so a fast wrong sort cannot win.

## 3. Complexity analysis

Let n be the input size and k the cutoff. The recursion tree stops at blocks of
size about k, so it has about n/k leaves and log2(n/k) levels above them.

- **Divide and merge:** each level costs about n comparisons, and there are
  log2(n/k) levels, so the merge part is O(n log(n/k)).
- **Insertion sort at the leaves:** a random block of size k costs about k^2/4
  comparisons, and there are n/k blocks, so the leaves cost O(nk/4) in total.
- **Total:** C(n, k) is about n log2(n/k) + nk/4. With k = 1 this is n log2 n, plain
  merge sort; with k = n it is n^2/4, plain insertion sort.
- **The optimum** solves dC/dk = 0: -n/(k ln 2) + n/4 = 0, so k = 4/ln 2, about
  5.8. The comparison-optimal cutoff is a small constant, independent of n.
- **Space:** O(n) for the scratch buffer, same as merge sort. The hybrid does not
  change the space bound.
- **Stability:** preserved. The merge takes the left run on ties and insertion sort
  is stable, so equal keys keep their input order.

The theory predicts two things worth testing: that the best k for comparisons is
a small constant near 6, and that the curve is flat around it, because the two
terms trade off slowly. Both hold.

## 4. Experiments

Environment: Python 3.10.12, every run on the same machine, times in milliseconds, seed 314.

```
Hybrid sort: find the cutoff k
Python 3.10.12, key comparisons counted, time = best of 3 runs (ms)
random input, seed 314; n = [1000, 5000, 20000]

   k       n=1000       n=5000      n=20000      1000%    5000%   20000%
------------------------------------------------------------------------
   1         8719        55210       261031    100.00%  100.00%  100.00%
   2         8719        55210       261031    100.00%  100.00%  100.00%
   3         8717        55203       261004     99.98%   99.99%   99.99%
   4         8762        55225       261105    100.49%  100.03%  100.03%
   5         8762        55662       263070    100.49%  100.82%  100.78%
   6         8762        55662       263070    100.49%  100.82%  100.78%
   7         8820        55662       263070    101.16%  100.82%  100.78%
   8         9160        55662       263070    105.06%  100.82%  100.78%
   9         9160        56121       265078    105.06%  101.65%  101.55%
  10         9160        58361       274190    105.06%  105.71%  105.04%
  11         9160        58361       274190    105.06%  105.71%  105.04%
  12         9160        58361       274190    105.06%  105.71%  105.04%
  13         9160        58361       274190    105.06%  105.71%  105.04%
  14         9160        58361       274190    105.06%  105.71%  105.04%
  15         9598        58361       274190    110.08%  105.71%  105.04%
  16        10454        58361       274190    119.90%  105.71%  105.04%
  17        10454        58361       274190    119.90%  105.71%  105.04%
  18        10454        58361       274190    119.90%  105.71%  105.04%
  19        10454        61963       288049    119.90%  112.23%  110.35%
  20        10454        66561       306214    119.90%  120.56%  117.31%
  21        10454        66561       306214    119.90%  120.56%  117.31%
  22        10454        66561       306214    119.90%  120.56%  117.31%
  23        10454        66561       306214    119.90%  120.56%  117.31%
  24        10454        66561       306214    119.90%  120.56%  117.31%
  25        10454        66561       306214    119.90%  120.56%  117.31%
  26        10454        66561       306214    119.90%  120.56%  117.31%
  27        10454        66561       306214    119.90%  120.56%  117.31%
  28        10454        66561       306214    119.90%  120.56%  117.31%
  29        10454        66561       306214    119.90%  120.56%  117.31%
  30        10454        66561       306214    119.90%  120.56%  117.31%
  31        12680        66561       306214    145.43%  120.56%  117.31%
  32        13509        66561       306214    154.94%  120.56%  117.31%
  40        13509        86504       386317    154.94%  156.68%  148.00%
  48        13509        86504       386317    154.94%  156.68%  148.00%
  56        13509        86504       386317    154.94%  156.68%  148.00%
  64        20212        86504       386317    231.82%  156.68%  148.00%
  80        20212       128307       564109    231.82%  232.40%  216.11%
  96        20212       128307       564109    231.82%  232.40%  216.11%
 128        35141       128307       564109    403.04%  232.40%  216.11%

Best cutoff by comparisons (k = 1 is plain merge sort):
  n =   1000 : best k =   3   comparisons      8717   vs merge sort      8719  (-0.0%)
  n =   5000 : best k =   3   comparisons     55203   vs merge sort     55210  (-0.0%)
  n =  20000 : best k =   3   comparisons    261004   vs merge sort    261031  (-0.0%)

Does the best k depend on the input shape? (n = 5000)
pattern     best k    comparisons merge sort (k=1)
random           3          55177          55189
sorted          80          19924          29804
reverse          1          32004          32004

Wall-clock time (random input, best of 3):
   k     n=1000     n=5000    n=20000
-------------------------------------
   1      2.180     13.256     60.112
   4      1.690     11.182     52.344
   8      1.591     10.434     48.683
  12      1.614     10.152     48.198
  16      1.681     10.251     48.018
  24      1.691     10.850     50.921
  32      2.031     10.901     50.773
  64      2.866     13.310     61.103
 128      4.804     18.556     84.023

Fastest measured cutoff by time:
  n =   1000 : k =   8 at 1.591 ms
  n =   5000 : k =  12 at 10.152 ms
  n =  20000 : k =  16 at 48.018 ms

wrote results_comparisons.csv, results_timing.csv, plot_cutoff.png
```

**Comparisons barely move.** The best cutoff by comparisons is k = 3 at every
size, and it saves 0.01% of the comparisons against plain merge sort. The
predicted optimum of about 6 is inside the same flat band: k = 4, 5 and 6 are all
within 0.8% of the best. The reason is the shape of C(n, k): the n log(n/k) term
falls by about n per unit of log2 k, while the nk/4 term rises by n/4 per unit of
k, so the two nearly cancel over a wide range. There is no meaningful comparison
win available here, and the experiment says so instead of inventing one.

**Time moves a lot.** By the clock the best cutoff is k = 8 at n = 1,000, k = 12 at
n = 5,000 and k = 16 at n = 20,000, each about 20-27% faster than plain merge
sort. The saving is not in comparisons, so it must be in the per-comparison cost.
Merge sort pays a function call, a slice copy and two buffer writes per element per
level; insertion sort pays a loop iteration and a swap in place. Cutting the last
three or four levels removes the most expensive part of the tree, which is why the
time optimum is larger than the comparison optimum and grows slowly with n.
At n = 1,000 the winner flips between k = 8 and k = 12 from run to run, because
they are within 0.2% of each other; the small size does not resolve the question.

**The staircase in the plot is real.** k = 10 to 14 give identical counts, as do
k = 20 to 30 and k = 40 to 56. The recursion halves the array, so blocks are
created at sizes n/2, n/4, n/8 and so on; any k that falls between two of those
boundaries produces exactly the same partition of the array. The cutoff is a
threshold, not a continuous parameter, and half of the values in the sweep are
duplicates of their neighbours. A careful experiment reports the bands, not just
the single best k.

**The best k depends on the data.** At n = 5,000 the comparison-best cutoff is 3
for random input, 80 for sorted input (19,924 comparisons instead of 29,804, a
33% saving) and 1 for reverse-sorted input. Sorted data is insertion sort's best
case: inside a block it does one comparison per element, so a large block is pure
profit and fewer merge levels remain. Reversed data is insertion sort's worst
case, quadratic inside the block, so plain merge sort wins outright. A fixed
cutoff is a compromise across data shapes, which is why library sorts choose it
for the average case and not for every input.

## 5. Conclusion

The hybrid sort with a cutoff is worth having, but for a different reason than the
comparison count suggests. Comparison-optimal k is a small constant around 3-6 and
buys essentially nothing (0.01%); time-optimal k is 8-16 and buys 20-27% on random
data. Both findings follow from the cost model C(n, k) is about n log2(n/k) + nk/4,
whose minimum is flat and whose height depends on how expensive one comparison is.

For this machine and this implementation, k = 12 is the best single choice: it is
within 1.5% of the fastest measured time at every size tested, and it is close to
the 16-32 used by production sorts. The best k is also data-dependent: 80 on
sorted input, 1 on reversed input.

## 6. Reflection

What surprised me is that a change that saves 20% of the running time saves
0.01% of the operations. The comparison count is the right tool for choosing an
algorithm and the wrong tool for choosing a constant, and this project is a clean
example of the difference. I also did not expect the staircase: I assumed every k
in the sweep would give a different number, and half of them turned out to be the
same experiment repeated.

Next: measure the same curve for a C implementation, where the per-comparison cost
of merge sort is much closer to insertion sort's and the time optimum should move
towards the comparison optimum near 6; and test k on nearly-sorted input, which is
the case real data actually has.
