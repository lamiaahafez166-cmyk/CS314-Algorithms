# Mini ZIP Compressor

A small lossless file compressor built on Huffman coding, written in Python 3 with the
standard library only. Project 1 from slide 49 of the Greedy Algorithms lecture.

It counts how often each byte appears, builds a Huffman tree with a min-heap, gives
frequent bytes short codes, and writes the bits out as packed bytes. Decompressing gives
back a file that is byte-identical to the original.

## Contents

| file | what it is |
| --- | --- |
| `huffman_zip.py` | the whole program (compressor, decompressor, demo, self test) |
| `samples/english.txt` | plain English prose |
| `samples/mixed_ar_en.txt` | Arabic and English mixed, UTF-8 |
| `samples/log_lines.txt` | 300 identical log lines (repetition across symbols) |
| `samples/repetitive.txt` | long runs of the same bytes |
| `Mini_ZIP_Compressor_Report.pdf` | the submission report |
| `README.md` | this file |

## Requirements

Python 3.8 or newer. Nothing to install: only `heapq`, `struct`, `math`, `os`, `sys`
and `hashlib` are imported.

## Commands

Run everything from inside this folder.

```
python3 huffman_zip.py compress   samples/english.txt -o english.hz
python3 huffman_zip.py decompress english.hz -o english.out
cmp samples/english.txt english.out && echo "byte-identical"

python3 huffman_zip.py demo              # results table for every sample file
python3 huffman_zip.py lecture-example   # the five-symbol example from slides 40-47
python3 huffman_zip.py selftest          # round-trip edge cases
python3 huffman_zip.py --help
```

`compress` writes `<input>.hz` when no `-o` is given, and `decompress` drops the `.hz`.

## Results

```
file                orig B    comp B    ratio   saving  H bit/s  bound B    hdr B  symbols  round trip
english.txt           2316      1406    1.65x    39.3%    4.376     1267      129       55  OK
log_lines.txt        24673     14239    1.73x    42.3%    4.546    14020      117       36  OK
mixed_ar_en.txt       2209      1490    1.48x    32.5%    4.677     1292      184       84  OK
repetitive.txt       14580      4059    3.59x    72.2%    2.102     3831       31        6  OK
```

`H` is the entropy in bits per symbol; `bound` is ceil(H x n / 8), the smallest size any
code on those frequencies could reach. `hdr` is the stored code table, already counted
inside `comp`.

## The .hz format

```
magic           3 bytes    "HZ1"
original size   8 bytes    unsigned big-endian
table size k    2 bytes    unsigned big-endian, 0 to 256
table           k times    1 byte symbol + frequency as a variable-length integer
payload         rest       code bits, most significant bit first, last byte zero padded
```

The decoder rebuilds the same tree from the stored frequencies, so the code table itself
is never written to the file. Ties in frequency are broken by insertion order, and leaves
are inserted in sorted symbol order, which is what makes the tree identical on both sides.

## Known limits

- It cannot beat the entropy of the symbol frequencies; every file lands a few percent above it.
- Small or already-compressed files grow, because the header costs more than the payload saves.
- One tree per file, no blocks, no LZ77: repetition that spans many symbols is not exploited.
