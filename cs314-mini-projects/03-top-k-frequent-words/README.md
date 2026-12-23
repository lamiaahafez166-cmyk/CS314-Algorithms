# Top-K Frequent Words

The k most frequent words of a text, found with a min-heap of size k instead of
sorting every word.

Mini project from CS314 Lecture 3 (heaps and priority queues): *"Report the k most
frequent words of a large text without sorting every word."* The lecture's
milestones: count with a dictionary, keep a min-heap of the k best (count, word)
pairs, push a word only if the heap is not full or its count beats the root, print
the heap contents sorted by count and time it. The extension is to process a
stream so memory stays O(k).

## Run it

```
python3 main.py                          # demo + benchmarks on the bundled sample
python3 main.py --file book.txt --k 15   # your own file
python3 main.py --benchmark              # benchmarks only
python3 -m unittest -v                   # unit tests
```

Python 3.8 or newer. Standard library only: nothing to install.

## What the program does

| file | what it is |
| --- | --- |
| `top_k.py` | tokenizer, word counter, `top_k_heap(counts, k)`, `top_k_sort` baseline, `StreamingTopK`, `iter_words` |
| `main.py` | the lecture example, the top 10 of `sample.txt`, three benchmarks |
| `sample.txt` | a 472-word text about the course, used for the demo |
| `test_top_k.py` | unit tests, including the lecture example and heap-versus-sort agreement |
| `sample_output.txt` | the full console output of one run |

## Results (one run, Python 3.10)

Top 10 of `sample.txt` (472 tokens, 225 distinct words):

| rank | word | count |
| --- | --- | --- |
| 1 | the | 51 |
| 2 | a | 23 |
| 3 | and | 18 |
| 4 | is | 18 |
| 5 | of | 15 |
| 6 | that | 11 |
| 7 | on | 7 |
| 8 | it | 6 |
| 9 | course | 5 |
| 10 | in | 5 |

Heap selection against sorting every word, k = 10, counting excluded from both
times so only the selection step is compared:

| tokens | distinct | count | heap select | sort all | speedup |
| --- | --- | --- | --- | --- | --- |
| 100,000 | 19,580 | 9.56 ms | 4.23 ms | 13.95 ms | 3.3x |
| 500,000 | 41,148 | 44.77 ms | 8.64 ms | 37.65 ms | 4.4x |
| 1,000,000 | 47,398 | 101.07 ms | 11.31 ms | 48.05 ms | 4.2x |

The heap wins while k is much smaller than the number of distinct words. Grow k
on a fixed text (41,148 distinct words) and the win disappears:

| k | heap select | sort all | speedup |
| --- | --- | --- | --- |
| 10 | 9.12 ms | 34.99 ms | 3.8x |
| 100 | 8.44 ms | 31.23 ms | 3.7x |
| 1,000 | 11.49 ms | 32.57 ms | 2.8x |
| 10,000 | 43.82 ms | 33.98 ms | 0.8x |
| 40,000 | 99.83 ms | 32.98 ms | 0.3x |

Ties are defined: equal counts rank the alphabetically first word first, in both
methods, so the heap result and the full-sort result are identical on every input
tested (the `equal` column in the benchmark).

Full discussion in [REPORT.md](REPORT.md).
