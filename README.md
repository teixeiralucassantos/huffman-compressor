# huffman-compressor

Huffman compression and decompression implemented entirely from
scratch - a self-contained binary format carrying its own frequency
table, so `decompress()` never needs anything beyond the compressed
bytes themselves.

## Decisions worth knowing

- **A strictly increasing tie-breaking counter rides along with
  every heap entry during tree construction**, so the heap never
  needs to compare two `Node` objects directly on a frequency tie -
  `Node` has no ordering defined, which would raise `TypeError`.
- **A single distinct symbol is wrapped in an extra parent node**
  rather than being handed the empty string as its "code." A
  tree with only one leaf would otherwise have zero bits of real
  choice to encode, and a zero-length code could never be
  unambiguously read back out of a bitstream - the wrapper node
  guarantees every leaf, even the only one, gets a genuine code
  (`"0"`).
- **Decoding tracks how many symbols it has emitted and stops
  exactly there, rather than consuming every bit in the payload.**
  Packing bits into whole bytes always leaves 0-7 trailing padding
  bits; for ordinary multi-symbol data those are stripped using the
  stored padding count before decoding even starts, but the
  single-symbol case's `"0"` code repeated to fill a byte makes
  those padding bits *look* like more valid codes for the same
  symbol. Stopping once the original symbol count is reached - also
  stored in the header - avoids decoding spurious extra copies.

## Usage

```python
from huffman_compressor import compress, decompress

compressed = compress(open("file.txt", "rb").read())
original = decompress(compressed)
```

## Tests

`pytest` (24 tests) plus an end-to-end demo: compressing a realistic
chunk of English prose (compresses to ~63% of its original size),
round-tripping arbitrary binary data and data using all 256 possible
byte values, and the two structurally special cases - empty input
and a single repeated byte - both of which exercise the Huffman-tree
edge cases described above.

- A test-construction mistake was caught and fixed, not a library
  bug: `test_single_symbol_data_compresses_dramatically` originally
  expected compression to under 1/10th of the original size, but a
  1-bit-per-symbol code on 1000 bytes (8000 bits) only ever reaches
  ~125 bytes of payload plus a small fixed header - correctly much
  smaller than the original, just not under that overly strict
  threshold. Loosened to 1/5th, which the real numbers comfortably
  clear.
- `test_no_code_is_a_prefix_of_another` is the direct regression
  coverage for the prefix-code property that makes a Huffman
  bitstream unambiguously decodable without separators in the first
  place.

## Known limitations

- The compressed format is custom to this library - it is not
  compatible with any standard Huffman-based format (gzip, DEFLATE,
  etc.).
- The frequency table in the header costs up to 5 bytes per distinct
  byte value, so on very small or already near-random inputs the
  header overhead can exceed any savings from the encoding itself.
