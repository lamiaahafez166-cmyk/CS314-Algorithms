"""Unit tests for top_k.py.  Run: python3 -m unittest -v"""

import os
import random
import tempfile
import unittest

from top_k import (StreamingTopK, count_words, iter_words, tokenize, top_k_heap,
                   top_k_sort)


class TestTokenize(unittest.TestCase):
    def test_lowercases_and_splits_on_punctuation(self):
        self.assertEqual(tokenize("To be, OR not: to be!"),
                         ["to", "be", "or", "not", "to", "be"])

    def test_digits_and_underscores_are_not_words(self):
        self.assertEqual(tokenize("cs314 has 3 labs_2026"),
                         ["cs", "has", "labs"])

    def test_arabic_words_are_words(self):
        self.assertEqual(tokenize("تحليل الخوارزميات 2026"),
                         ["تحليل", "الخوارزميات"])

    def test_empty_text(self):
        self.assertEqual(tokenize(""), [])


class TestCounting(unittest.TestCase):
    def test_lecture_example(self):
        counts = count_words(tokenize("to be or not to be"))
        self.assertEqual(counts, {"to": 2, "be": 2, "or": 1, "not": 1})

    def test_counts_sum_to_token_count(self):
        rnd = random.Random(1)
        tokens = [rnd.choice("abcde") for _ in range(500)]
        self.assertEqual(sum(count_words(tokens).values()), len(tokens))


class TestTopK(unittest.TestCase):
    def test_lecture_example_top_2(self):
        counts = count_words(tokenize("to be or not to be"))
        self.assertEqual(top_k_heap(counts, 2), [("be", 2), ("to", 2)])

    def test_agrees_with_full_sort(self):
        rnd = random.Random(99)
        for _ in range(50):
            vocab = ["w%d" % i for i in range(rnd.randrange(1, 60))]
            tokens = [rnd.choice(vocab) for _ in range(rnd.randrange(0, 400))]
            counts = count_words(tokens)
            for k in (1, 2, 5, 10, len(counts), len(counts) + 3):
                self.assertEqual(top_k_heap(counts, k), top_k_sort(counts, k),
                                 "k=%d counts=%s" % (k, counts))

    def test_ties_go_to_the_alphabetically_first_word(self):
        counts = {"pear": 3, "apple": 3, "fig": 3, "kiwi": 1}
        self.assertEqual(top_k_heap(counts, 2), [("apple", 3), ("fig", 3)])
        self.assertEqual(top_k_heap(counts, 4)[:3],
                         [("apple", 3), ("fig", 3), ("pear", 3)])

    def test_k_zero_and_negative(self):
        self.assertEqual(top_k_heap({"a": 1}, 0), [])
        self.assertEqual(top_k_heap({"a": 1}, -2), [])

    def test_k_larger_than_vocabulary(self):
        counts = {"a": 2, "b": 1}
        self.assertEqual(top_k_heap(counts, 10), [("a", 2), ("b", 1)])

    def test_heap_holds_at_most_k_entries(self):
        # 5000 distinct words, k = 5: the result must still be exact.
        counts = {"w%04d" % i: i for i in range(5000)}
        rows = top_k_heap(counts, 5)
        self.assertEqual([c for _, c in rows], [4999, 4998, 4997, 4996, 4995])

    def test_result_is_sorted_by_count_then_word(self):
        counts = {"b": 5, "a": 5, "c": 9, "d": 1}
        self.assertEqual(top_k_heap(counts, 4),
                         [("c", 9), ("a", 5), ("b", 5), ("d", 1)])


class TestStreaming(unittest.TestCase):
    def test_stream_matches_batch(self):
        text = "the cat and the dog and the bird saw the cat"
        stream = StreamingTopK(3)
        stream.extend(tokenize(text))
        self.assertEqual(stream.result(), top_k_heap(count_words(tokenize(text)), 3))

    def test_iter_words_handles_chunk_boundaries(self):
        text = "alpha beta gamma delta epsilon zeta eta theta"
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False,
                                         encoding="utf-8") as fh:
            fh.write(text)
            path = fh.name
        try:
            whole = tokenize(text)
            for chunk in (1, 2, 3, 5, 7, 64):
                self.assertEqual(list(iter_words(path, chunk_size=chunk)), whole,
                                 "chunk_size=%d" % chunk)
        finally:
            os.unlink(path)

    def test_stream_over_the_sample_file(self):
        here = os.path.dirname(os.path.abspath(__file__))
        path = os.path.join(here, "sample.txt")
        stream = StreamingTopK(5)
        stream.extend(iter_words(path))
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        batch = top_k_heap(count_words(tokenize(text)), 5)
        self.assertEqual(stream.result(), batch)
        self.assertEqual(len(stream.result()), 5)


if __name__ == "__main__":
    unittest.main(verbosity=2)
