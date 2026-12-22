"""A self-contained compressed format: a small header recording the
frequency table (so decompress() can rebuild the exact same Huffman
tree without the tree itself ever being stored) and the bit padding
count, followed by the packed code bits."""

from __future__ import annotations

from .tree import Node, build_codes, build_tree

__all__ = ["compress", "decompress"]


def _build_frequency_table(data: bytes) -> dict[int, int]:
    frequencies: dict[int, int] = {}
    for byte in data:
        frequencies[byte] = frequencies.get(byte, 0) + 1
    return frequencies


def _pack_bits(bits: str) -> tuple[bytes, int]:
    padding = (8 - len(bits) % 8) % 8
    padded_bits = bits + "0" * padding
    packed = bytearray()
    for i in range(0, len(padded_bits), 8):
        packed.append(int(padded_bits[i : i + 8], 2))
    return bytes(packed), padding


def _serialize_header(frequencies: dict[int, int], padding: int) -> bytes:
    header = bytearray()
    header.append(padding)
    header.extend(len(frequencies).to_bytes(2, "big"))
    for symbol, freq in frequencies.items():
        header.append(symbol)
        header.extend(freq.to_bytes(4, "big"))
    return bytes(header)


def compress(data: bytes) -> bytes:
    if not data:
        return _serialize_header({}, 0)

    frequencies = _build_frequency_table(data)
    tree = build_tree(frequencies)
    codes = build_codes(tree)

    bits = "".join(codes[byte] for byte in data)
    packed, padding = _pack_bits(bits)

    return _serialize_header(frequencies, padding) + packed


def _deserialize_header(data: bytes) -> tuple[dict[int, int], int, bytes]:
    padding = data[0]
    symbol_count = int.from_bytes(data[1:3], "big")
    frequencies: dict[int, int] = {}
    offset = 3
    for _ in range(symbol_count):
        symbol = data[offset]
        freq = int.from_bytes(data[offset + 1 : offset + 5], "big")
        frequencies[symbol] = freq
        offset += 5
    return frequencies, padding, data[offset:]


def decompress(data: bytes) -> bytes:
    frequencies, padding, payload = _deserialize_header(data)
    if not frequencies:
        return b""

    total_symbols = sum(frequencies.values())
    tree = build_tree(frequencies)

    bits = "".join(f"{byte:08b}" for byte in payload)
    if padding:
        bits = bits[:-padding]

    output = bytearray()
    node: Node = tree
    for bit in bits:
        node = node.left if bit == "0" else node.right
        if node.is_leaf():
            output.append(node.symbol)
            if len(output) == total_symbols:
                # The single-symbol case pads its code to a whole
                # byte with trailing zero bits that are NOT real
                # codes - without stopping exactly at the original
                # symbol count, those padding zero-bits would be
                # misread as more "0" codes and decode extra,
                # spurious copies of the one symbol.
                break
            node = tree
    return bytes(output)
