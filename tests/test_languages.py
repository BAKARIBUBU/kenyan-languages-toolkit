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
        ("kalenjin", "Chamgei, lakwet-ab emet!", ["chamgei", "lakwet-ab", "emet"]),
        ("luhya", "Mulembe, omwana-wa ingo.", ["mulembe", "omwana-wa", "ingo"]),
        ("maasai", "Supa, enkaji-ino!", ["supa", "enkaji-ino"]),
        ("meru", "Muuga, muntu-wa Meru.", ["muuga", "muntu-wa", "meru"]),
        (
            "somali",
            "Nabad, iyo waad mahadsan tahay.",
            ["nabad", "iyo", "waad", "mahadsan", "tahay"],
        ),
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
        ("kalenjin", ["chamgei", "ak", "mising"], ["chamgei"]),
        ("luhya", ["mulembe", "na", "kandi"], ["mulembe"]),
        ("maasai", ["supa", "naa", "oleng"], ["supa"]),
        ("meru", ["muuga", "na", "mono"], ["muuga"]),
        ("somali", ["nabad", "iyo", "hadda"], ["nabad"]),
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
        ("kalenjin", "Chamgei ak missing", ["chamgei"]),
        ("luhya", "Mulembe na kandi", ["mulembe"]),
        ("maasai", "Supa naa oleng", ["supa"]),
        ("meru", "Muuga na mono", ["muuga"]),
        ("somali", "Nabad iyo hadda", ["nabad"]),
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


def test_new_languages_are_discovered_with_versions():
    assert get_language("kalenjin").name == "Kalenjin (data v1.0.0)"
    assert get_language("luhya").name == "Luhya (data v1.0.0)"
    assert get_language("maasai").name == "Maasai (data v1.0.0)"
    assert get_language("meru").name == "Meru (data v1.0.0)"
    assert get_language("somali").name == "Somali (data v1.0.0)"


def test_unknown_language_error_lists_supported_languages():
    with pytest.raises(ValueError, match="Unsupported language"):
        get_language("unknown")


def test_unknown_action_error():
    with pytest.raises(ValueError, match="action must be"):
        process_text("swahili", "Habari", "stem")
