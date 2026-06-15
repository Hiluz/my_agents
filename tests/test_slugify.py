from web.slugify import slugify


def test_hebrew_topic_with_no_ascii_falls_back_to_untitled():
    # Hebrew has no ASCII transliteration via NFKD, so it collapses to the fallback.
    assert slugify("בינה מלאכותית בחינוך") == "untitled"


def test_spaces_and_punctuation_collapse_to_single_hyphen():
    assert slugify("Hello,   World!!") == "hello-world"


def test_strips_leading_trailing_hyphens():
    assert slugify("  --AI--  ") == "ai"


def test_empty_falls_back_to_default():
    assert slugify("") == "untitled"
    assert slugify("???") == "untitled"
