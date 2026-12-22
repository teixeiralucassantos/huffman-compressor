import random

import pytest

from huffman_compressor import compress, decompress


class TestRoundTrip:
    def test_empty_bytes(self):
        assert decompress(compress(b"")) == b""

    def test_single_byte(self):
        assert decompress(compress(b"x")) == b"x"

    def test_single_symbol_repeated_many_times(self):
        data = b"a" * 50
        assert decompress(compress(data)) == data

    def test_two_distinct_symbols(self):
        data = b"ababababab"
        assert decompress(compress(data)) == data

    def test_realistic_text(self):
        data = b"the quick brown fox jumps over the lazy dog " * 20
        assert decompress(compress(data)) == data

    def test_all_256_byte_values_present(self):
        data = bytes(range(256)) * 3
        assert decompress(compress(data)) == data

    @pytest.mark.parametrize("seed", range(10))
    def test_random_binary_data_of_varying_length(self, seed):
        rng = random.Random(seed)
        length = rng.randrange(0, 300)
        data = bytes(rng.randrange(256) for _ in range(length))
        assert decompress(compress(data)) == data


class TestCompressionActuallyCompresses:
    def test_skewed_frequency_data_gets_smaller(self):
        """Highly repetitive text with a skewed byte-frequency
        distribution is exactly the case Huffman coding is meant to
        help with - the compressed output should end up noticeably
        smaller than the original."""
        data = b"aaaaaaaaaabbbbbbbbccccccddddeeff" * 50
        compressed = compress(data)
        assert len(compressed) < len(data)

    def test_single_symbol_data_compresses_dramatically(self):
        """A single repeated symbol gets a 1-bit code, so 1000 bytes
        (8000 bits) of input packs down to ~125 bytes of payload
        plus a small fixed header - nowhere near the roughly 1000
        bytes an uncompressed copy would take."""
        data = b"a" * 1000
        compressed = compress(data)
        assert len(compressed) < len(data) // 5
