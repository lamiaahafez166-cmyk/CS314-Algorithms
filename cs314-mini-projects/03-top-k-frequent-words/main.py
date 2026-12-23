"""Top-K frequent words: demo and benchmark (CS314 Lecture 3 mini project).

Run:  python3 main.py
      python3 main.py --file some_book.txt --k 15
      python3 main.py --benchmark
"""

import argparse
import os
import random
import sys
import time

from top_k import (StreamingTopK, count_words, iter_words, tokenize, top_k_heap,
                   top_k_sort)

HERE = os.path.dirname(os.path.abspath(__file__))
SAMPLE = os.path.join(HERE, "sample.txt")

LECTURE_TEXT = "to be or not to be"
LECTURE_K = 2


def show(title):
    print(title)
    print("=" * len(title))


def print_ranking(rows, indent="  "):
    for rank, (word, count) in enumerate(rows, 1):
        print("%s%2d. %-14s %6d" % (indent, rank, word, count))


def demo_lecture_example():
    show("1. The lecture example (slide 84): '%s', k = %d" % (LECTURE_TEXT, LECTURE_K))
    counts = count_words(tokenize(LECTURE_TEXT))
    print("  counts: %s" % ", ".join("%s %d" % (w, c) for w, c in sorted(counts.items())))
    rows = top_k_heap(counts, LECTURE_K)
    print("  top %d: %s" % (LECTURE_K, ", ".join("%s %d" % (w, c) for w, c in rows)))
    print("  the heap root held the smallest of the k kept counts: %d" % min(c for _, c in rows))
    print("")


def demo_sample(k=10):
    show("2. Top %d words of sample.txt, read as a stream" % k)
    stream = StreamingTopK(k)
    stream.extend(iter_words(SAMPLE))
    stream_rows = stream.result()
    text = open(SAMPLE, encoding="utf-8").read()
    tokens = tokenize(text)
    batch_rows = top_k_heap(count_words(tokens), k)
    print("  %d tokens, %d distinct words" % (len(tokens), len(stream.counts)))
    print_ranking(stream_rows)
    print("  streaming result == batch result: %s" % (stream_rows == batch_rows))
    print("  heap result == full-sort result: %s" % (batch_rows == top_k_sort(count_words(tokens), k)))
    print("")


def zipf_corpus(n_tokens, vocab_size, seed=7):
    """A deterministic corpus with a Zipf-like word distribution."""
    rnd = random.Random(seed)
    words = ["w%05d" % i for i in range(vocab_size)]
    # Zipf: the r-th word has weight 1/r, so a few words dominate.
    weights = [1.0 / (r + 1) for r in range(vocab_size)]
    cumulative = []
    total = 0.0
    for w in weights:
        total += w
        cumulative.append(total)
    tokens = []
    for _ in range(n_tokens):
        pick = rnd.random() * total
        lo, hi = 0, vocab_size - 1
        while lo < hi:
            mid = (lo + hi) // 2
            if cumulative[mid] < pick:
                lo = mid + 1
            else:
                hi = mid
        tokens.append(words[lo])
    return tokens


def benchmark(k=10, sizes=(100000, 500000, 1000000), vocab_size=50000):
    show("3. Benchmark: heap of size k = %d against sorting every word" % k)
    print("  generated corpus, %d distinct words, Zipf distribution, seed 7" % vocab_size)
    print("  counting is shared by both methods; only the selection step differs")
    print("")
    header = "%10s %9s %10s %12s %12s %9s %7s" % (
        "tokens", "distinct", "count_ms", "heap_sel_ms", "sort_sel_ms", "speedup", "equal")
    print(header)
    print("-" * len(header))
    for n in sizes:
        tokens = zipf_corpus(n, vocab_size)
        t0 = time.perf_counter()
        counts = count_words(tokens)
        count_ms = (time.perf_counter() - t0) * 1000.0
        u = len(counts)

        t0 = time.perf_counter()
        heap_rows = top_k_heap(counts, k)
        heap_ms = (time.perf_counter() - t0) * 1000.0

        t0 = time.perf_counter()
        sort_rows = top_k_sort(counts, k)
        sort_ms = (time.perf_counter() - t0) * 1000.0

        print("%10d %9d %10.2f %12.2f %12.2f %8.1fx %7s" % (
            n, u, count_ms, heap_ms, sort_ms,
            (sort_ms / heap_ms if heap_ms else float("inf")),
            "yes" if heap_rows == sort_rows else "NO"))
        del tokens, counts
    print("")


def benchmark_k_sweep(n=500000, vocab_size=50000, ks=(10, 100, 1000, 10000, 40000)):
    show("4. Where the heap stops winning: the same text, growing k")
    tokens = zipf_corpus(n, vocab_size)
    counts = count_words(tokens)
    u = len(counts)
    print("  %d tokens, %d distinct words; counting is not included in these times" % (n, u))
    print("")
    header = "%8s %14s %14s %9s" % ("k", "heap_sel_ms", "sort_sel_ms", "speedup")
    print(header)
    print("-" * len(header))
    for k in ks:
        t0 = time.perf_counter()
        heap_rows = top_k_heap(counts, k)
        heap_ms = (time.perf_counter() - t0) * 1000.0
        t0 = time.perf_counter()
        sort_rows = top_k_sort(counts, k)
        sort_ms = (time.perf_counter() - t0) * 1000.0
        assert heap_rows == sort_rows
        print("%8d %14.2f %14.2f %8.1fx" % (k, heap_ms, sort_ms, sort_ms / heap_ms))
    print("")


def benchmark_streaming(k=10, repeats=5):
    show("5. Streaming over sample.txt %d times, nothing but the counters is kept" % repeats)
    best = None
    for _ in range(repeats):
        t0 = time.perf_counter()
        stream = StreamingTopK(k)
        stream.extend(iter_words(SAMPLE))
        elapsed = time.perf_counter() - t0
        if best is None or elapsed < best:
            best = elapsed
    print("  best of %d runs: %.2f ms for %d tokens" % (repeats, best * 1000.0, len(stream.counts)))
    print("  the heap never held more than %d entries; the token list was never built" % k)
    print("")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Top-K frequent words with a min-heap")
    parser.add_argument("--file", help="a text file to analyse instead of sample.txt")
    parser.add_argument("--k", type=int, default=10, help="how many words to report (default 10)")
    parser.add_argument("--benchmark", action="store_true",
                        help="only run the benchmark, no demo")
    args = parser.parse_args(argv)

    print("Top-K frequent words")
    print("Python %s" % sys.version.split()[0])
    print("")

    if args.file:
        show("Top %d words of %s" % (args.k, args.file))
        stream = StreamingTopK(args.k)
        stream.extend(iter_words(args.file))
        print("  %d distinct words" % len(stream.counts))
        print_ranking(stream.result())
        print("")
        if not args.benchmark:
            return 0

    if not args.benchmark:
        demo_lecture_example()
        demo_sample(args.k)

    benchmark(k=args.k)
    benchmark_k_sweep()
    benchmark_streaming(k=args.k)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
