# base64_url_safe_utils

Encode bytes as unpadded URL-safe Base64 and decode both padded and unpadded input.

```python
from base64_url_safe_utils import encode, decode

encoded = encode(b"hello")
assert encoded == "aGVsbG8"

assert decode(encoded) == b"hello"
assert decode("aGVsbG8=") == b"hello"
assert decode("aGVsbG8") == b"hello"
```

## Why this exists

The standard library gives you `base64.urlsafe_b64encode`, which still emits
`=` padding, and `base64.urlsafe_b64decode`, which is picky about the padding
it receives. Applications that put encoded bytes in URLs, filenames, or JSON
keys usually want neither: padding is legal but noisy, and it has to be
percent-encoded in some query strings. This library wraps the stdlib codec so
that encoding always produces the unpadded form, while decoding accepts either
form. The trade-off is that `encode` and `decode` are not symmetric in what
they accept: the encoder's output is a strict subset of the decoder's input.

## The awkward edge

Decoding deliberately rejects interior whitespace and the standard Base64
alphabet (`+` and `/`). Trimming whitespace anywhere would silently repair
damaged input, and accepting the standard alphabet would let data encoded for
a different context slip through. Leading and trailing whitespace is still
trimmed, because encoded values often arrive with a trailing newline. Invalid
input raises `Base64UrlSafeError`, a subclass of `ValueError`.

## API

- `encode(data: bytes) -> str` — unpadded URL-safe Base64. Accepts `bytes`,
  `bytearray`, and `memoryview`; raises `TypeError` for anything else.
- `decode(text: str) -> bytes` — accepts padded or unpadded URL-safe Base64;
  raises `TypeError` for non-`str` and `Base64UrlSafeError` for malformed input.
- `Base64UrlSafeError` — exported from `base64_url_safe_utils.core`.
