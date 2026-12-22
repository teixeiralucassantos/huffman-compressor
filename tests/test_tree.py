import pytest

from huffman_compressor import build_codes, build_tree


class TestBuildTree:
    def test_empty_frequency_table_raises(self):
        with pytest.raises(ValueError):
            build_tree({})

    def test_single_symbol_produces_a_wrapper_node(self):
        tree = build_tree({65: 5})
        assert not tree.is_leaf()
        assert tree.left.symbol == 65

    def test_more_frequent_symbols_get_shorter_codes(self):
        frequencies = {ord("a"): 100, ord("b"): 10, ord("c"): 1}
        tree = build_tree(frequencies)
        codes = build_codes(tree)
        assert len(codes[ord("a")]) <= len(codes[ord("b")])
        assert len(codes[ord("b")]) <= len(codes[ord("c")])


class TestBuildCodes:
    def test_single_symbol_gets_a_nonempty_code(self):
        tree = build_tree({65: 1})
        codes = build_codes(tree)
        assert codes[65] == "0"

    def test_every_symbol_gets_a_distinct_code(self):
        frequencies = {ord(c): i + 1 for i, c in enumerate("abcdef")}
        tree = build_tree(frequencies)
        codes = build_codes(tree)
        assert len(set(codes.values())) == len(codes)

    def test_no_code_is_a_prefix_of_another(self):
        """The defining property of a prefix code (what makes a
        Huffman-encoded bitstream unambiguously decodable without a
        separator): no code may be a strict prefix of a different
        code."""
        frequencies = {ord(c): i + 1 for i, c in enumerate("abcdefgh")}
        tree = build_tree(frequencies)
        codes = list(build_codes(tree).values())
        for i, code_a in enumerate(codes):
            for j, code_b in enumerate(codes):
                if i != j:
                    assert not code_b.startswith(code_a)
