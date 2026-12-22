"""Building a Huffman tree from byte frequencies and deriving a
prefix code for each byte from it."""

from __future__ import annotations

import heapq

__all__ = ["Node", "build_codes", "build_tree"]


class Node:
    __slots__ = ("symbol", "freq", "left", "right")

    def __init__(self, symbol: int | None, freq: int, left=None, right=None) -> None:
        self.symbol = symbol
        self.freq = freq
        self.left = left
        self.right = right

    def is_leaf(self) -> bool:
        return self.left is None and self.right is None


def build_tree(frequencies: dict[int, int]) -> Node:
    if not frequencies:
        raise ValueError("cannot build a tree from an empty frequency table")

    # A strictly increasing tie-breaking counter is pushed into every
    # heap entry alongside the frequency, so the heap never needs to
    # compare two Node objects directly on a frequency tie (Node has
    # no ordering defined, which would raise TypeError).
    counter = 0
    heap: list[tuple[int, int, Node]] = []
    for symbol, freq in frequencies.items():
        heapq.heappush(heap, (freq, counter, Node(symbol, freq)))
        counter += 1

    if len(heap) == 1:
        # A single distinct symbol has no real binary choice to
        # encode - it is wrapped in one parent node so build_codes
        # still assigns it a genuine, non-empty code ("0") rather
        # than a zero-length one that couldn't be unambiguously
        # read back out of a bitstream.
        only_freq, _, only_node = heap[0]
        return Node(None, only_freq, only_node, None)

    while len(heap) > 1:
        freq_a, _, node_a = heapq.heappop(heap)
        freq_b, _, node_b = heapq.heappop(heap)
        merged = Node(None, freq_a + freq_b, node_a, node_b)
        heapq.heappush(heap, (merged.freq, counter, merged))
        counter += 1

    return heap[0][2]


def build_codes(root: Node) -> dict[int, str]:
    codes: dict[int, str] = {}

    def walk(node: Node, prefix: str) -> None:
        if node.is_leaf():
            # A tree built from more than one distinct symbol always
            # has at least one bit of prefix by the time a leaf is
            # reached; the single-symbol case's extra wrapper node
            # guarantees the same here, so no leaf ever gets the
            # empty string as its code.
            codes[node.symbol] = prefix or "0"
            return
        walk(node.left, prefix + "0")
        if node.right is not None:
            walk(node.right, prefix + "1")

    walk(root, "")
    return codes
