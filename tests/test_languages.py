import json

import pytest

from klt.core.registry import get_language, process_text


@pytest.mark.parametrize(
    ("language", "text", "expected"),
    [
        ("swahili", "Habari, yako?", ["habari", "yako"]),
        ("kikuyu", "Ũhoro-wa-rũciinĩ!", ["ũhoro-wa-rũciinĩ"]),
        ("luo", "Chieng' maber, kod piny.", ["chieng'", "maber", "kod", "piny"]),
        ("kamba", "Mũndũ-wa Kitui.", ["mũndũ-wa", "kitui"]),
    ],
)
def test_tokenize_language_text(language, text, expected):
    assert get_language(language).tokenize(text) == expected


@pytest.mark.parametrize(
    ("language", "tokens", "expected"),
    [
        ("swahili", ["habari", "yako", "sana"], ["habari"]),
        ("kikuyu", ["ũhoro", "na", "mwega"], ["ũhoro", "mwega"]),
        ("luo", ["chieng'", "maber", "kod"], ["maber"]),
        ("kamba", ["mũndũ", "mwega", "na"], ["mwega"]),
    ],
)
def test_remove_stopwords(language, tokens, expected):
    assert get_language(language).remove_stopwords(tokens) == expected


@pytest.mark.parametrize(
    ("language", "text", "expected"),
    [
        ("swahili", "Habari yako nzuri sana", ["habari", "nzuri"]),
        ("kikuyu", "Ũhoro na mwega", ["ũhoro", "mwega"]),
        ("luo", "Chieng' maber kod piny", ["maber"]),
        ("kamba", "Mũndũ mwega na Kitui", ["mwega", "kitui"]),
    ],
)
def test_tokenize_and_remove_stopwords(language, text, expected):
    assert get_language(language).tokenize_and_remove_stopwords(text) == expected


def test_json_output_from_language_methods():
    swahili = get_language("swahili")

    assert json.loads(swahili.tokenize("Habari yako", as_json=True)) == {
        "tokens": ["habari", "yako"]
    }
    assert json.loads(swahili.remove_stopwords(["habari", "sana"], as_json=True)) == {
        "tokens": ["habari"]
    }
    assert json.loads(
        swahili.tokenize_and_remove_stopwords("Habari sana", as_json=True)
    ) == {"tokens": ["habari"]}


def test_process_text_service_layer():
    assert process_text("swahili", "Habari yako?", "tokenize") == {
        "tokens": ["habari", "yako"]
    }
    assert process_text("swahili", "Habari yako nzuri sana", "clean") == {
        "tokens": ["habari", "nzuri"]
    }


def test_language_names_include_data_versions():
    assert get_language("swahili").name == "Swahili (data v1.0.0)"


def test_unknown_language_error_lists_supported_languages():
    with pytest.raises(ValueError, match="Unsupported language"):
        get_language("unknown")


def test_unknown_action_error():
    with pytest.raises(ValueError, match="action must be"):
        process_text("swahili", "Habari", "stem")
