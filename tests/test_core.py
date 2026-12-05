import unittest

from base64_url_safe_utils import decode, encode
from base64_url_safe_utils.core import Base64UrlSafeError


class EncodeTests(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(encode(b""), "")

    def test_known_vector(self):
        # RFC 4648 test vector: "foobar" -> "Zm9vYmFy" (no padding needed).
        self.assertEqual(encode(b"foobar"), "Zm9vYmFy")

    def test_padding_is_removed(self):
        # "f" is one byte, which would normally encode as "Zg==".
        self.assertEqual(encode(b"f"), "Zg")
        self.assertEqual(encode(b"fo"), "Zm8")

    def test_uses_url_safe_alphabet(self):
        # 0xFB 0xFF would be "+/8=" in standard Base64.
        encoded = encode(b"\xfb\xff")
        self.assertEqual(encoded, "-_8")
        self.assertNotIn("+", encoded)
        self.assertNotIn("/", encoded)
        self.assertNotIn("=", encoded)

    def test_accepts_bytearray_and_memoryview(self):
        self.assertEqual(encode(bytearray(b"hello")), "aGVsbG8")
        self.assertEqual(encode(memoryview(b"hello")), "aGVsbG8")

    def test_rejects_non_bytes(self):
        with self.assertRaises(TypeError):
            encode("hello")
        with self.assertRaises(TypeError):
            encode(123)


class DecodeTests(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(decode(""), b"")

    def test_unpadded(self):
        self.assertEqual(decode("Zg"), b"f")
        self.assertEqual(decode("Zm8"), b"fo")
        self.assertEqual(decode("Zm9vYmFy"), b"foobar")

    def test_padded(self):
        self.assertEqual(decode("Zg=="), b"f")
        self.assertEqual(decode("Zm8="), b"fo")
        self.assertEqual(decode("Zm9vYmFy"), b"foobar")

    def test_whitespace_is_trimmed(self):
        self.assertEqual(decode("  Zg  \n"), b"f")
        self.assertEqual(decode("\tZm8=\r\n"), b"fo")

    def test_interior_whitespace_is_rejected(self):
        with self.assertRaises(Base64UrlSafeError):
            decode("Z g")

    def test_standard_alphabet_is_rejected(self):
        with self.assertRaises(Base64UrlSafeError):
            decode("+/8")

    def test_bad_length_is_rejected(self):
        # One leftover character after removing padding can never decode.
        with self.assertRaises(Base64UrlSafeError):
            decode("Z")

    def test_non_base64_characters_are_rejected(self):
        with self.assertRaises(Base64UrlSafeError):
            decode("Zm9v!")

    def test_rejects_non_str(self):
        with self.assertRaises(TypeError):
            decode(b"Zg")


class RoundTripTests(unittest.TestCase):
    def test_round_trip_all_byte_values(self):
        data = bytes(range(256))
        self.assertEqual(decode(encode(data)), data)

    def test_round_trip_lengths_around_group_boundaries(self):
        for length in range(0, 9):
            data = bytes(range(length))
            self.assertEqual(decode(encode(data)), data)


if __name__ == "__main__":
    unittest.main()
