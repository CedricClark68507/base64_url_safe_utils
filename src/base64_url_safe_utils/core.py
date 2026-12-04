"""URL-safe Base64 without padding.

RFC 4648 section 5 defines the URL-safe alphabet (``-`` and ``_`` instead of
``+`` and ``/``). That RFC also allows omitting the trailing ``=`` padding.
This module always emits the unpadded form because the primary consumer is
URLs and filenames, where ``=`` is legal but noisy and needs escaping in query
strings. Decoding accepts both padded and unpadded input so that data produced
by other encoders round-trips through this one.
"""

from __future__ import annotations

import base64
import binascii

__all__ = ["encode", "decode"]


class Base64UrlSafeError(ValueError):
    """Raised when a string cannot be decoded as URL-safe Base64."""


_ALPHABET = frozenset(
    "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_"
)


def encode(data: bytes) -> str:
    """Encode *data* as unpadded URL-safe Base64.

    The result uses ``-`` and ``_`` and never contains ``=`` or whitespace.
    Empty input yields the empty string, which is the natural unpadded
    encoding of zero bytes.
    """
    if not isinstance(data, (bytes, bytearray, memoryview)):
        raise TypeError("encode() requires a bytes-like object")
    return base64.urlsafe_b64encode(bytes(data)).rstrip(b"=").decode("ascii")


def decode(text: str) -> bytes:
    """Decode a URL-safe Base64 string, with or without padding.

    Leading and trailing ASCII whitespace is ignored, because encoded values
    frequently arrive from HTTP headers or files where a newline is appended.
    Interior whitespace is rejected: silently stripping it would hide corrupt
    data rather than report it.

    Raises :class:`Base64UrlSafeError` for any input that is not valid
    URL-safe Base64, including strings whose length is impossible once padding
    is restored.
    """
    if not isinstance(text, str):
        raise TypeError("decode() requires a str")

    stripped = text.strip()
    if stripped == "":
        return b""

    # Reject the standard alphabet so that callers do not silently accept
    # data encoded for a different context.
    for ch in stripped:
        if ch not in _ALPHABET and ch != "=":
            raise Base64UrlSafeError(
                f"invalid character {ch!r} in URL-safe Base64 input"
            )

    unpadded = stripped.rstrip("=")
    remainder = len(unpadded) % 4
    if remainder == 1:
        # A single leftover character can never be a valid final group.
        raise Base64UrlSafeError(
            "invalid URL-safe Base64 length: trailing group of 1 character"
        )
    if remainder:
        unpadded += "=" * (4 - remainder)

    try:
        return base64.urlsafe_b64decode(unpadded.encode("ascii"))
    except (binascii.Error, ValueError) as exc:
        raise Base64UrlSafeError(f"invalid URL-safe Base64 input: {exc}") from exc
