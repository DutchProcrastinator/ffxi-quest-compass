"""The hex the add-on writes. A file it was cut off while writing can leave it short."""


def unhex(text):
    """The bytes, without a half one at the end. b"" for what is not hex."""
    try:
        return bytes.fromhex(text[:len(text) // 2 * 2])
    except (TypeError, ValueError):
        return b""
