import re
import unicodedata


def slugify(text: str) -> str:
    """Convert a topic string into a filesystem-safe slug.

    Transliterates to ASCII where possible, lowercases, and collapses
    any run of non-alphanumeric characters into a single hyphen.
    Falls back to "untitled" when nothing usable remains.
    """
    normalized = unicodedata.normalize("NFKD", text)
    ascii_text = normalized.encode("ascii", "ignore").decode("ascii")
    ascii_text = ascii_text.lower()
    slug = re.sub(r"[^a-z0-9]+", "-", ascii_text)
    slug = slug.strip("-")
    return slug or "untitled"
