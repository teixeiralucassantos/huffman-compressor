"""Huffman compression and decompression implemented from scratch."""

from .codec import compress, decompress
from .tree import Node, build_codes, build_tree

__version__ = "0.1.0"

__all__ = ["Node", "build_codes", "build_tree", "compress", "decompress"]
