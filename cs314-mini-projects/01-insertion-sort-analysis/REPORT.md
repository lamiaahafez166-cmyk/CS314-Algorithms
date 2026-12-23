# Report: Empirical Analysis of Insertion Sort

**Course:** CS314 Analysis of Algorithms · Lecture 1 · mini project
**Author:** Lamiaa Mohamed Hafez · third year Computer Science
**Code:** `insertion_sort.py`, `experiment.py` · **Run:** `python3 experiment.py`

## 1. The problem

The lecture derives three bounds for insertion sort: best case Ω(n) when the
input is already sorted, worst case O(n²) when it is reversed, and average Θ(n²).
Those bounds are statements about the number of elementary steps, not about
seconds. This project asks whether the steps and the clock agree. The task on the
last slide is to implement insertion sort and count comparisons and shifts, time
it for n = 100 to 5,000 on sorted, reverse-sorted and random input, plot running
time against n, compare the curves with O(n) and O(n²), and compare the result
with merge sort.

The answer matters practically: insertion sort is the fallback every real sorting
library uses for short runs, so knowing where its quadratic term starts to bite,
and how far the constant factor is from the theoretical count, is the difference
between using it correctly and using it by habit.

## 2. Method

**Counting.** One comparison is one test of the current key against a neighbour,
including the failing test that ends the shift loop; one shift is one element
moved one position right. These are the lecture's own rules, and the tests check
them against both traces printed in the deck: `[7, 3, 9, 2, 5]` must give 8
comparisons and 6 shifts, `[4, 3, 2, 1]` must give 6 and 6, `[1, 2, 3, 4]` must
give 3 and 0. All three match.

**Inputs.** Sorted (`0..n-1`), reverse-sorted (`n-1..0`) and a uniformly random
permutation from `random.Random(2026)`, so every run of the program sees the same
data and the numbers are reproducible. Sizes: 100, 200, 300, 400, 500, 750, 1000,
1250, 1500, 2000, 2500, 3000, 4000, 5000, fourteen sizes, three shapes, 42 runs.

**Timing.** `time.perf_counter()`, best of three runs for n ≤ 1000 and a single
run above that, in milliseconds. Best-of-three removes most of the noise at small
n where a single sort takes microseconds.

**Reference.** The same data is sorted with merge sort, counting its comparisons
too, so the two algorithms are measured on the same machine in the same process.

## 3. Complexity analysis

Let n be the number of elements. The outer loop runs n - 1 times. For the j-th
key, the inner loop compares against the sorted prefix from the right and stops at
the first smaller element.

- **Best case** (sorted input): every key fails its first comparison, so there are
  n - 1 comparisons and no shifts. T(n) = Θ(n).
- **Worst case** (reverse-sorted input): the j-th key walks the whole prefix, so
  comparisons are 1 + 2 + ... + (n-1) = n(n-1)/2, and every comparison also moves
  an element, so shifts are also n(n-1)/2. T(n) = Θ(n²).
- **Average case** (random input): a key inserted into a prefix of length j moves
  about half of it, giving n²/4 comparisons and shifts in total, still Θ(n²).
- **Space:** Θ(1) extra, in place. Merge sort needs Θ(n) extra.

Measured at n = 5000 the two closed forms are exact: 4,999 comparisons on sorted
input and 12,497,500 comparisons on reverse input, the latter equal to
5000·4999/2 to the unit. Random input lands at 6,382,895, which is 0.511·(n²/2),
that is, the expected n²/4. Merge sort's 55,296 comparisons sit just under
n·log₂n = 5000·12.3 = 61,500, as the recurrence predicts.

## 4. Experiments

Environment: Python 3.10.12, every run on the same machine, times in milliseconds, seed 2026.

```
Insertion sort: empirical analysis
Python 3.10.12
input shapes: sorted, reverse-sorted, random (seed 2026)
time = best of 3 runs for n <= 1000, single run above (milliseconds)

     n  case      comparisons       shifts   time_ms comps/(n^2/2)    merge_ms  m_comps
---------------------------------------------------------------------------------------
   100  sorted             99            0     0.012       0.020       0.120      316
   100  reverse          4950         4950     0.603       0.990       0.122      356
   100  random           2606         2511     0.299       0.521       0.140      539
   200  sorted            199            0     0.022       0.010       0.262      732
   200  reverse         19900        19900     2.297       0.995       0.267      812
   200  random          10216        10025     1.173       0.511       0.314     1280
   300  sorted            299            0     0.033       0.007       0.407     1180
   300  reverse         44850        44850     5.238       0.997       0.416     1308
   300  random          22116        21823     2.588       0.491       0.502     2116
   400  sorted            399            0     0.046       0.005       0.559     1664
   400  reverse         79800        79800    10.038       0.998       0.572     1824
   400  random          38050        37655     4.477       0.476       0.680     2967
   500  sorted            499            0     0.058       0.004       0.728     2216
   500  reverse        124750       124750    14.749       0.998       0.730     2272
   500  random          62817        62325     7.458       0.503       0.883     3858
   750  sorted            749            0     0.088       0.003       1.133     3457
   750  reverse        280875       280875    33.492       0.999       1.157     3769
   750  random         147467       146727    17.828       0.524       1.393     6250
  1000  sorted            999            0     0.120       0.002       1.566     4932
  1000  reverse        499500       499500    59.499       0.999       1.562     5044
  1000  random         254809       253818    30.662       0.510       1.915     8713
  1250  sorted           1249            0     0.160       0.002       2.001     6201
  1250  reverse        780625       780625    94.195       0.999       2.049     6751
  1250  random         393031       391784    47.823       0.503       2.487    11328
  1500  sorted           1499            0     0.182       0.001       2.464     7664
  1500  reverse       1124250      1124250   135.860       0.999       2.485     8288
  1500  random         572189       570697    69.857       0.509       3.023    13951
  2000  sorted           1999            0     0.245       0.001       3.385    10864
  2000  reverse       1999000      1999000   242.139       1.000       3.367    11088
  2000  random        1006069      1004076   123.250       0.503       4.176    19434
  2500  sorted           2499            0     0.306       0.001       4.299    13652
  2500  reverse       3123750      3123750   379.430       1.000       4.351    14752
  2500  random        1554059      1551567   190.283       0.497       5.354    25093
  3000  sorted           2999            0     0.362       0.001       5.207    16828
  3000  reverse       4498500      4498500   569.947       1.000       5.306    18076
  3000  random        2302323      2299332   282.494       0.512       6.525    30933
  4000  sorted           3999            0     0.498       0.000       7.180    23728
  4000  reverse       7998000      7998000   978.367       1.000       7.247    24176
  4000  random        4038811      4034823   496.136       0.505       9.017    42862
  5000  sorted           4999            0     0.609       0.000       9.112    29804
  5000  reverse      12497500     12497500  1530.106       1.000       9.312    32004
  5000  random        6382895      6377900   783.710       0.511      11.602    55296

Growth check: time ratio when n doubles
case        n: 1000    n: 2000        ratio
sorted        0.120      0.245         2.04
reverse      59.499    242.139         4.07
random       30.662    123.250         4.02
merge         1.566      3.385         2.16

Comparisons vs the lecture's closed forms (n = 5000):
  sorted   measured      4999   formula      4999   match
  reverse  measured  12497500   formula  12497500   match

wrote results.csv and plot_runtime.png
```

**The measured curve has the theoretical shape.** Doubling n from 1,000 to 2,000
multiplies reverse-sorted time by 4.07 and random time by 4.02: quadruple the work
for double the input, which is the signature of n². Sorted time is multiplied by
2.04, the signature of n. Merge sort is multiplied by 2.16, slightly above 2
because of the log factor: (2n·log 2n)/(n·log n) = 2·(1 + 1/log₂n) = 2.2 at
n = 1000.

**The constant factor matters as much as the order.** At n = 5000 reverse-sorted
input takes 1,530 ms and sorted input takes 0.6 ms: the same code, the same n, a
factor of about 2,500. That gap is the whole argument for checking whether data is
already close to sorted before choosing a sort.

**Comparison with merge sort.** At n = 5000 on random input, insertion sort needs
6,382,895 comparisons and 784 ms; merge sort needs 55,296 comparisons and 11.6 ms.
That is 115 times fewer comparisons and 68 times less time. The gap keeps growing
with n: insertion sort does about n^2/4 comparisons and merge sort about n log2 n,
so their ratio is about n/(4 log2 n), which is 102 at n = 5000 and keeps rising. Insertion sort stays ahead only for small n and nearly
sorted data, where its inner loop is short and merge sort's bookkeeping is not
worth paying.

**Where the time goes.** Shifts and comparisons are almost equal in number on
random and reversed input, but the shifts are the expensive half: each one is a
read and a write in the list, while a comparison is only a read. On sorted input
there are no shifts at all and the run is dominated by loop overhead, which is
why 4,999 comparisons still cost 0.6 ms rather than nothing.

## 5. Conclusion

The measurement agrees with the analysis on every point that the analysis makes a
claim about. Insertion sort is linear on sorted data, quadratic on reversed data,
and quadratic with a factor of 1/4 on random data; its worst case is exactly
n(n-1)/2 comparisons and shifts, and its best case exactly n - 1 comparisons and
no shifts. Doubling n quadruples the time in the two quadratic cases and doubles
it in the linear one. Against merge sort it loses by two orders of magnitude at
n = 5000 and by an amount that grows linearly with n.

The practical reading: insertion sort is the right tool for short arrays and for
data that is already almost sorted, and the wrong tool for anything large and
shuffled. That is exactly the role it plays inside hybrid sorts, which is the
next project.

## 6. Reflection

What surprised me is how far the wall clock is from the operation count. The
counts match the formulas to the unit, but the same 6.4 million comparisons cost
784 ms on random data and the same order of magnitude of comparisons cost 1,530 ms
on reversed data, because half of the operations there are memory writes rather
than reads. Counting steps predicts the shape of the curve and nothing about its
height.

Next: measure the crossover against merge sort directly, and test whether a
cutoff in a hybrid sort saves time even when it saves almost no comparisons.
