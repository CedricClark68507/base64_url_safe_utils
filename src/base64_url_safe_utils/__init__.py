"""URL-safe Base64 encoding with no padding, tolerant decoding.

See :mod:`base64_url_safe_utils.core` for the implementation.
"""

from .core import decode, encode

__all__ = ["encode", "decode"]
