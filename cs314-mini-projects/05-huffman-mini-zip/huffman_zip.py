#!/usr/bin/env python3
"""
Mini ZIP Compressor - a lossless Huffman file compressor.

Project 1 on slide 49 of the Greedy Algorithms lecture
("Project ideas: compression with Huffman coding").
Python 3 standard library only.

How it works, in one line:
    count the bytes, build a Huffman tree with a min-heap, give frequent
    bytes short codes, write the bits out as packed bytes.

Compressed file layout (.hz)
    magic          3 bytes    b"HZ1"
    original size  8 bytes    unsigned big-endian
    table size k   2 bytes    unsigned big-endian
    table          k times:   1 byte symbol + LEB128 frequency
    payload        packed bits, most significant bit first, last byte padded

The decoder rebuilds the same tree from the stored frequencies, so the code
table itself is never written to the file (the frequencies are enough).
"""

import argparse
import hashlib
import heapq
import math
import os
import struct
import sys

MAGIC = b"HZ1"
HEADER_FIXED = 13          # 3 magic + 8 original size + 2 table size


# --------------------------------------------------------------------------
# 1. Frequencies
# --------------------------------------------------------------------------
def count_frequencies(data):
    """Return {byte value: how many times it appears}."""
    freqs = {}
    for byte in data:
        freqs[byte] = freqs.get(byte, 0) + 1
    return freqs


# --------------------------------------------------------------------------
# 2. The tree (this is the greedy part)
# --------------------------------------------------------------------------
class Node:
    """One node of the Huffman tree: a leaf has a symbol, an inner node has children."""

    __slots__ = ("freq", "symbol", "left", "right")

    def __init__(self, freq, symbol=None, left=None, right=None):
        self.freq = freq
        self.symbol = symbol
        self.left = left
        self.right = right

    def is_leaf(self):
        return self.left is None and self.right is None


def build_tree(freqs):
    """Build the Huffman tree with a min-heap.

    Repeatedly pull the two rarest nodes, join them under a new node whose
    frequency is their sum, and push it back. That is the greedy step.
    """
    if not freqs:
        return None

    heap = []
    order = 0
    for symbol in sorted(freqs):
        heapq.heappush(heap, (freqs[symbol], order, Node(freqs[symbol], symbol)))
        order += 1

    while len(heap) > 1:
        f1, _, left = heapq.heappop(heap)      # smallest
        f2, _, right = heapq.heappop(heap)     # second smallest
        order += 1
        heapq.heappush(heap, (f1 + f2, order, Node(f1 + f2, None, left, right)))

    return heap[0][2]


def build_code_table(root):
    """Walk from the root: left edge = 0, right edge = 1."""
    table = {}
    if root is None:
        return table
    if root.is_leaf():                 # a file with only one distinct byte
        table[root.symbol] = "0"
        return table
    stack = [(root, "")]
    while stack:
        node, prefix = stack.pop()
        if node.is_leaf():
            table[node.symbol] = prefix
        else:
            stack.append((node.left, prefix + "0"))
            stack.append((node.right, prefix + "1"))
    return table


# --------------------------------------------------------------------------
# 3. Encoding: bit string, then packed bytes
# --------------------------------------------------------------------------
def encode_to_bitstring(data, table):
    """The whole file as one string of '0' and '1' characters."""
    return "".join(table[byte] for byte in data)


def pack_bits(bits):
    """Turn the bit string into real bytes (8 bits per byte, zero padded)."""
    padding = (-len(bits)) % 8
    bits = bits + "0" * padding
    out = bytearray()
    for i in range(0, len(bits), 8):
        out.append(int(bits[i:i + 8], 2))
    return bytes(out)


def decode_payload(payload, root, n_symbols):
    """Walk the tree bit by bit until n_symbols bytes are produced."""
    if root is None:
        return b""
    if root.is_leaf():
        return bytes([root.symbol]) * n_symbols

    out = bytearray()
    node = root
    for byte in payload:
        for shift in range(7, -1, -1):
            node = node.left if (byte >> shift) & 1 == 0 else node.right
            if node.is_leaf():
                out.append(node.symbol)
                if len(out) == n_symbols:
                    return bytes(out)
                node = root
    raise ValueError("compressed data ended before all symbols were decoded")


# --------------------------------------------------------------------------
# 4. The compressed file: header + payload
# --------------------------------------------------------------------------
def _write_varint(value):
    """Variable-length integer: 7 bits per byte, high bit = 'more follows'."""
    out = bytearray()
    while True:
        byte = value & 0x7F
        value >>= 7
        if value:
            out.append(byte | 0x80)
        else:
            out.append(byte)
            return bytes(out)


def _read_varint(buf, pos):
    value = 0
    shift = 0
    while True:
        if pos >= len(buf):
            raise ValueError("truncated header")
        byte = buf[pos]
        pos += 1
        value |= (byte & 0x7F) << shift
        if not byte & 0x80:
            return value, pos
        shift += 7


def _build_header(data, freqs):
    header = bytearray()
    header += MAGIC
    header += struct.pack(">Q", len(data))
    header += struct.pack(">H", len(freqs))
    for symbol in sorted(freqs):
        header.append(symbol)
        header += _write_varint(freqs[symbol])
    return bytes(header)


def _encode_all(data):
    freqs = count_frequencies(data)
    root = build_tree(freqs)
    table = build_code_table(root)
    bits = encode_to_bitstring(data, table)
    payload = pack_bits(bits)
    header = _build_header(data, freqs)
    return freqs, table, bits, payload, header


def compress_bytes(data):
    """data -> one complete .hz blob (header + payload)."""
    _, _, _, payload, header = _encode_all(data)
    return header + payload


def decompress_bytes(blob):
    """one .hz blob -> the original data."""
    if len(blob) < HEADER_FIXED or blob[:3] != MAGIC:
        raise ValueError("not a .hz file (bad magic)")
    n_symbols = struct.unpack(">Q", blob[3:11])[0]
    k = struct.unpack(">H", blob[11:13])[0]
    pos = HEADER_FIXED
    freqs = {}
    for _ in range(k):
        if pos >= len(blob):
            raise ValueError("truncated table")
        symbol = blob[pos]
        pos += 1
        freq, pos = _read_varint(blob, pos)
        freqs[symbol] = freq
    return decode_payload(blob[pos:], build_tree(freqs), n_symbols)


# --------------------------------------------------------------------------
# 5. Measurements
# --------------------------------------------------------------------------
def entropy_bits_per_symbol(freqs, total):
    """H = -sum p * log2(p). The theoretical floor for any code on these symbols."""
    if total == 0:
        return 0.0
    return -sum((c / total) * math.log2(c / total) for c in freqs.values())


def analyse(data):
    """Everything the report needs about one file."""
    freqs, table, bits, payload, header = _encode_all(data)
    blob = header + payload
    n = len(data)
    h = entropy_bits_per_symbol(freqs, n)
    return {
        "original_bytes": n,
        "compressed_bytes": len(blob),
        "header_bytes": len(header),
        "payload_bytes": len(payload),
        "bits": len(bits),
        "distinct_symbols": len(freqs),
        "entropy_bits": h,
        "entropy_bound_bytes": math.ceil(h * n / 8),
        "ratio": (n / len(blob)) if blob else 0.0,
        "saving_percent": (100.0 * (1 - len(blob) / n)) if n else 0.0,
        "codes": table,
        "freqs": freqs,
        "blob": blob,
    }


def _sha256(data):
    return hashlib.sha256(data).hexdigest()[:16]


# --------------------------------------------------------------------------
# 6. Commands
# --------------------------------------------------------------------------
def cmd_compress(args):
    with open(args.input, "rb") as fh:
        data = fh.read()
    output = args.output or (args.input + ".hz")
    info = analyse(data)
    with open(output, "wb") as fh:
        fh.write(info["blob"])

    back = decompress_bytes(info["blob"])
    ok = back == data
    print("compressed   %s -> %s" % (args.input, output))
    print("  original      %8d bytes" % info["original_bytes"])
    print("  compressed    %8d bytes  (header %d + payload %d)"
          % (info["compressed_bytes"], info["header_bytes"], info["payload_bytes"]))
    print("  ratio         %8.2fx     saving %.1f%%"
          % (info["ratio"], info["saving_percent"]))
    print("  entropy       %8.3f bits/symbol, bound %d bytes"
          % (info["entropy_bits"], info["entropy_bound_bytes"]))
    print("  distinct      %8d symbols" % info["distinct_symbols"])
    print("  round trip    %s (sha256 %s)" % ("OK, identical" if ok else "FAILED", _sha256(back)))
    return 0 if ok else 1


def cmd_decompress(args):
    with open(args.input, "rb") as fh:
        blob = fh.read()
    data = decompress_bytes(blob)
    output = args.output or (args.input[:-3] if args.input.endswith(".hz") else args.input + ".out")
    with open(output, "wb") as fh:
        fh.write(data)
    print("decompressed %s -> %s" % (args.input, output))
    print("  %d bytes out, sha256 %s" % (len(data), _sha256(data)))
    return 0


def cmd_demo(args):
    folder = args.samples_dir
    files = sorted(f for f in os.listdir(folder) if f.endswith(".txt"))
    print("Mini ZIP Compressor - results")
    print("=" * 96)
    print("%-16s %9s %9s %8s %8s %8s %8s %8s %8s  %s"
          % ("file", "orig B", "comp B", "ratio", "saving", "H bit/s", "bound B", "hdr B", "symbols", "round trip"))
    print("-" * 96)
    for name in files:
        path = os.path.join(folder, name)
        with open(path, "rb") as fh:
            data = fh.read()
        info = analyse(data)
        back = decompress_bytes(info["blob"])
        print("%-16s %9d %9d %7.2fx %7.1f%% %8.3f %8d %8d %8d  %s"
              % (name, info["original_bytes"], info["compressed_bytes"], info["ratio"],
                 info["saving_percent"], info["entropy_bits"], info["entropy_bound_bytes"],
                 info["header_bytes"], info["distinct_symbols"],
                 "OK" if back == data else "FAILED"))
    print("-" * 96)
    print("bound B = ceil(entropy x length / 8), the smallest any code on these")
    print("frequencies could reach; header B is the code table stored in the file.")
    return 0


LECTURE_FREQS = [(ord("L"), 40), (ord("B"), 25), (ord("S"), 15), (ord("Q"), 12), (ord("X"), 8)]
LECTURE_CODES = {"L": "0", "B": "10", "S": "110", "Q": "1111", "X": "1110"}


def cmd_lecture(args):
    freqs = dict(LECTURE_FREQS)
    root = build_tree(freqs)
    table = build_code_table(root)
    total = sum(freqs.values())
    print("Lecture worked example (slides 40-47): 5 symbols, 100 slots")
    print("-" * 62)
    print("%-6s %6s %8s %10s %10s" % ("symbol", "freq", "bits", "lecture", "this program"))
    huffman_bits = 0
    all_ok = True
    for symbol in "LBSQX":
        code = table[ord(symbol)]
        expected = LECTURE_CODES[symbol]
        ok = code == expected
        all_ok = all_ok and ok
        huffman_bits += freqs[ord(symbol)] * len(code)
        print("%-6s %6d %8d %10s %10s  %s"
              % (symbol, freqs[ord(symbol)], len(code), expected, code, "ok" if ok else "MISMATCH"))
    fixed_bits = total * 3
    print("-" * 62)
    print("total bits  fixed 3-bit: %d   Huffman: %d   saved: %d (%.1f%%)"
          % (fixed_bits, huffman_bits, fixed_bits - huffman_bits,
             100.0 * (fixed_bits - huffman_bits) / fixed_bits))
    print("entropy of these frequencies: %.3f bits/symbol" % entropy_bits_per_symbol(freqs, total))
    print("codes match the lecture table: %s" % ("yes" if all_ok else "no"))
    return 0 if all_ok else 1


def cmd_selftest(args):
    cases = {
        "empty file": b"",
        "one repeated byte": b"A" * 5000,
        "all 256 byte values": bytes(range(256)),
        "two symbols": b"ab" * 1000,
        "text with a newline": b"hello huffman\n",
        "high entropy": bytes((i * 37 + 11) % 256 for i in range(4096)),
    }
    failures = 0
    print("self test - round trip on edge cases")
    print("-" * 62)
    for name, data in cases.items():
        blob = compress_bytes(data)
        back = decompress_bytes(blob)
        ok = back == data
        failures += 0 if ok else 1
        print("%-22s %6d B -> %6d B   %s" % (name, len(data), len(blob), "PASS" if ok else "FAIL"))
    print("-" * 62)
    print("%d case(s) failed" % failures)
    return 0 if failures == 0 else 1


def build_parser():
    parser = argparse.ArgumentParser(
        prog="huffman_zip.py",
        description="Mini ZIP Compressor - lossless Huffman coding (standard library only).",
        epilog="usage:\n"
               "  python3 huffman_zip.py compress   samples/english.txt -o english.hz\n"
               "  python3 huffman_zip.py decompress english.hz -o english.out\n"
               "  python3 huffman_zip.py demo\n"
               "  python3 huffman_zip.py lecture-example\n"
               "  python3 huffman_zip.py selftest",
        formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command")

    p = sub.add_parser("compress", help="compress a file")
    p.add_argument("input")
    p.add_argument("-o", "--output", help="output file (default: <input>.hz)")
    p.set_defaults(func=cmd_compress)

    p = sub.add_parser("decompress", help="restore a .hz file")
    p.add_argument("input")
    p.add_argument("-o", "--output", help="output file (default: <input> without .hz)")
    p.set_defaults(func=cmd_decompress)

    p = sub.add_parser("demo", help="compress every sample file and print the results table")
    p.add_argument("--samples-dir", default="samples")
    p.set_defaults(func=cmd_demo)

    p = sub.add_parser("lecture-example", help="check the worked example from the lecture")
    p.set_defaults(func=cmd_lecture)

    p = sub.add_parser("selftest", help="round-trip edge cases")
    p.set_defaults(func=cmd_selftest)

    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    if not getattr(args, "func", None):
        parser.print_help()
        return 0
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
