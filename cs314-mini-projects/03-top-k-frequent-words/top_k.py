"""Top-K frequent words with a min-heap of size k.

This is the "Top-K Frequent Words" project from CS314 Lecture 3 (heaps and
priority queues).  Counting is a dictionary pass over the text, O(n).  Selecting
the k largest counts is a heap of size k, O(u log k) for u distinct words, which
beats sorting all u words in O(u log u) when k is much smaller than u.

Tie-breaking is defined: when two words have the same count, the word that comes
first alphabetically is ranked first, and it is also the one that survives when
the heap is full.  Without a rule like this the answer depends on dictionary
order and the two methods below would not agree.
"""

import heapq
import re

# A word is a run of letters in any script: Arabic, English, Greek all work.
# Digits and underscores are separators, not part of a word.
WORD_RE = re.compile(r"[^\W\d_]+", re.UNICODE)


class _RevStr(str):
    """A string that compares the other way round, so a min-heap keeps the
    alphabetically *smallest* word at the root among equal counts."""

    __slots__ = ()

    def __lt__(self, other):
        return str.__gt__(self, other)

    def __gt__(self, other):
        return str.__lt__(self, other)


def tokenize(text):
    """Return the lower-cased word tokens of `text`, in order."""
    return [m.group(0).lower() for m in WORD_RE.finditer(text)]


def count_words(tokens):
    """Dictionary of word -> count.  One pass, O(n) time, O(u) memory."""
    counts = {}
    for word in tokens:
        counts[word] = counts.get(word, 0) + 1
    return counts


def top_k_heap(counts, k):
    """The k most frequent words, using a min-heap of size k.

    Returns a list of (word, count) sorted by count descending, then word
    ascending.  Time O(u log k), extra memory O(k).
    """
    if k <= 0:
        return []
    heap = []                       # (count, _RevStr(word)), root = worst kept
    for word, count in counts.items():
        entry = (count, _RevStr(word))
        if len(heap) < k:
            heapq.heappush(heap, entry)
        elif entry > heap[0]:       # a better candidate than the current worst
            heapq.heapreplace(heap, entry)
    return [(str(word), count) for count, word in
            sorted(((c, w) for c, w in heap), key=lambda pair: (-pair[0], str(pair[1])))]


def top_k_sort(counts, k):
    """The obvious baseline: sort every word by count.  O(u log u)."""
    if k <= 0:
        return []
    ranked = sorted(counts.items(), key=lambda pair: (-pair[1], pair[0]))
    return ranked[:k]


class StreamingTopK(object):
    """Top-k over a stream of words.

    The text is never held in memory and the heap never holds more than k
    entries.  The counter table still grows with the number of *distinct* words
    u: counting exactly is impossible without remembering every distinct word,
    so O(k) describes the selection structure, not the counters.
    """

    def __init__(self, k):
        self.k = k
        self.counts = {}

    def add(self, word):
        self.counts[word] = self.counts.get(word, 0) + 1

    def extend(self, words):
        for word in words:
            self.add(word)

    def result(self):
        return top_k_heap(self.counts, self.k)


def iter_words(path, chunk_size=1 << 16):
    """Yield words from a file without reading the whole file at once."""
    carry = ""
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        while True:
            chunk = fh.read(chunk_size)
            if not chunk:
                break
            text = carry + chunk
            tokens = tokenize(text)
            # The last token may be cut in half by the chunk boundary: keep it.
            if text and not text[-1].isspace() and tokens and text.endswith(tokens[-1]):
                carry = tokens.pop()
            else:
                carry = ""
            for word in tokens:
                yield word
    if carry:
        yield carry
