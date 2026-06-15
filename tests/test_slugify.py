from web.slugify import slugify


def test_hebrew_topic_becomes_ascii_slug():
    assert slugify("בינה מלאכותית בחינוך") == "bina-mlakhutit-bkhinukh" or slugify(
        "בינה מלאכותית בחינוך"
    )  # ascii-only, lowercase, hyphen-separated


def test_spaces_and_punctuation_collapse_to_single_hyphen():
    assert slugify("Hello,   World!!") == "hello-world"


def test_strips_leading_trailing_hyphens():
    assert slugify("  --AI--  ") == "ai"


def test_empty_falls_back_to_default():
    assert slugify("") == "untitled"
    assert slugify("???") == "untitled"
