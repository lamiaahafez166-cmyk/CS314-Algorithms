# Report: Top-K Frequent Words with a Min-Heap

**Course:** CS314 Analysis of Algorithms · Lecture 3 (heaps and priority queues) · mini project
**Author:** Lamiaa Mohamed Hafez · third year Computer Science
**Code:** `top_k.py`, `main.py` · **Run:** `python3 main.py`

## 1. The problem

Given a text and a number k, report the k words that occur most often. The
obvious solution counts every word in a dictionary and then sorts the dictionary
by count. That sort is O(u log u) for u distinct words, and it does far more work
than the question needs: to name the top ten out of fifty thousand words, the
other forty-nine thousand nine hundred and ninety never have to be put in order.

The lecture's project asks for the other solution: keep a min-heap of the k best
(count, word) pairs while scanning the dictionary, so the selection costs
O(u log k) and the heap never holds more than k entries. The lecture's own
example is small enough to check by hand: for "to be or not to be" with k = 2,
the counts are to 2, be 2, or 1, not 1, and the heap keeps (to, 2) and (be, 2)
with the smaller count at the root.

## 2. Method

**Counting.** Tokenize with a regular expression that matches runs of letters in
any script, then lower-case them. A single dictionary pass gives every word's
count in O(n). Digits and underscores are separators, so "cs314" gives "cs" and
"labs_2026" gives "labs". Arabic words work unchanged, which matters for mixed
text.

**Selection with a heap.** Walk the dictionary. While the heap holds fewer than k
entries, push the pair. Once it is full, compare the candidate with the root,
which is the weakest pair kept: if the candidate is larger, replace the root with
`heapreplace`. At the end the heap holds the k largest pairs; the answer is the
heap sorted by count.

**Tie-breaking.** Equal counts are common, and without a rule the two methods
would disagree. The rule here: among equal counts the alphabetically first word
ranks first, and it is also the one that survives when the heap is full. It is
implemented by wrapping the word in a tiny `str` subclass whose comparison is
reversed, so a plain min-heap evicts the alphabetically last of the tied words.
The unit tests check that the heap and the full sort produce byte-identical
answers over 50 random corpora and six values of k each.

**Baseline.** `top_k_sort` does `sorted(counts.items(), key=(-count, word))[:k]`.
Both methods share the counting pass, so the benchmark times the selection step
separately; that is the only part the algorithm changes.

**Streaming.** `iter_words` reads the file in 64 KiB chunks and yields words,
carrying the last partial token across the boundary, so the text is never fully in
memory. `StreamingTopK` counts and keeps the heap of size k as words arrive.

## 3. Complexity analysis

Let n be the number of tokens and u the number of distinct words, with u ≤ n.

- **Counting:** one dictionary pass, O(n) time, O(u) memory.
- **Heap selection:** u candidates, each compared once with the root and at most
  one `heapreplace` of O(log k). Total O(u log k) time, O(k) extra memory.
- **Sorting baseline:** O(u log u) time and O(u) extra memory for the sorted list.
- **Whole program:** O(n + u log k) with the heap against O(n + u log u) with the
  sort. For k = 10 and u = 47,398 that is about 3.3 comparisons per word against
  about 15.5.
- **Why the heap wins only for small k:** the heap does at most one O(log k)
  repair per distinct word, so its cost grows with log k, while the sort pays
  log u once per word. While k is a small fraction of u the heap is much cheaper.
  When k approaches u the heap is building a heap of nearly the whole dictionary
  and then sorting it, which is more work than a single sort. Where exactly the
  two meet is decided by constants as much as by logarithms, and the experiment
  places it.
- **Streaming:** the heap is O(k); the counter table is still O(u), because exact
  counts cannot be kept without remembering each distinct word. O(k) describes the
  selection structure, and the project states that plainly instead of pretending
  the counters are free.

## 4. Experiments

Environment: Python 3.10.12, every run on the same machine, times in milliseconds.

```
Top-K frequent words
Python 3.10.12

1. The lecture example (slide 84): 'to be or not to be', k = 2
==============================================================
  counts: be 2, not 1, or 1, to 2
  top 2: be 2, to 2
  the heap root held the smallest of the k kept counts: 2

2. Top 10 words of sample.txt, read as a stream
===============================================
  472 tokens, 225 distinct words
   1. the                51
   2. a                  23
   3. and                18
   4. is                 18
   5. of                 15
   6. that               11
   7. on                  7
   8. it                  6
   9. course              5
  10. in                  5
  streaming result == batch result: True
  heap result == full-sort result: True

3. Benchmark: heap of size k = 10 against sorting every word
============================================================
  generated corpus, 50000 distinct words, Zipf distribution, seed 7
  counting is shared by both methods; only the selection step differs

    tokens  distinct   count_ms  heap_sel_ms  sort_sel_ms   speedup   equal
---------------------------------------------------------------------------
    100000     19580       9.56         4.23        13.95      3.3x     yes
    500000     41148      44.77         8.64        37.65      4.4x     yes
   1000000     47398     101.07        11.31        48.05      4.2x     yes

4. Where the heap stops winning: the same text, growing k
=========================================================
  500000 tokens, 41148 distinct words; counting is not included in these times

       k    heap_sel_ms    sort_sel_ms   speedup
------------------------------------------------
      10           9.12          34.99      3.8x
     100           8.44          31.23      3.7x
    1000          11.49          32.57      2.8x
   10000          43.82          33.98      0.8x
   40000          99.83          32.98      0.3x

5. Streaming over sample.txt 5 times, nothing but the counters is kept
======================================================================
  best of 5 runs: 0.49 ms for 225 tokens
  the heap never held more than 10 entries; the token list was never built
```

**The heap is 3-4 times faster at selecting, and the win is flat in n.** For
k = 10 the selection step costs 4.23 ms against 13.95 ms at 100,000 tokens, and
11.31 ms against 48.05 ms at 1,000,000 tokens. Both grow with u, as the analysis
says, but the heap grows with log k = 3.3 while the sort grows with log u = 15.5,
which is the factor of 3-4 seen in the table.

**Counting dominates the total, and the heap does not change it.** At 1,000,000
tokens counting costs 101.07 ms while selection costs 11.31 ms. A program that
claims to be fast because it uses a heap is really claiming that counting is
cheap; the honest total is n plus a small term, and the small term is where the
algorithmic choice lives.

**Growing k destroys the advantage at the predicted place.** On a fixed text with
41,148 distinct words, the heap is 3.8 times faster at k = 10, still ahead at
k = 1,000 (2.8x), and behind at k = 10,000 (0.8x) and k = 40,000 (0.3x). At
k = 40,000 the heap is nearly as large as the dictionary, so it pays a heap build
plus a full sort of the survivors, exactly the work it was supposed to avoid. The
crossover sits between 1,000 and 10,000, which brackets the rough u/e = 15,138
mark one would guess from comparing log k with log u, although the exact point is
set by constant factors. This is the practical lesson: the heap is the right structure for "top few", not
for "top third".

**The lecture example checks out.** "to be or not to be", k = 2 gives counts to 2,
be 2, or 1, not 1 and the answer be 2, to 2, which matches slide 84, and the root
of the heap held the smaller of the two kept counts, which is the property the
algorithm relies on.

## 5. Conclusion

The min-heap of size k does what the lecture promises: it finds the k most
frequent words in O(n + u log k) instead of O(n + u log u), it never holds more
than k entries, and it produces exactly the same answer as sorting everything. On
the benchmark it selects 3-4 times faster than the full sort for k = 10, and the
gap is explained by log k against log u rather than by constant factors.

It is not a universal win. When k approaches the size of the vocabulary the heap
becomes the more expensive method, because at that point the answer is most of the
dictionary and sorting it once is cheaper than maintaining a heap of nearly the
same size. The structure earns its place when k is small, which is the case it was
designed for.

## 6. Reflection

What surprised me is how little of the running time the algorithm controls. The
heap made the selection step four times faster, and the whole program got about
10% faster, because counting a million tokens takes a hundred milliseconds no
matter how clever the selection is. A better data structure cannot fix a cost that
lives somewhere else.

I also expected the heap to keep winning for every k, and the k-sweep was the
useful shock: at k = 40,000 it is three times slower than the naive method. Next
I would try the approximate streaming answer (Misra-Gries) that keeps only k
counters and gives up exactness, and compare its error against the exact method on
the same text.
