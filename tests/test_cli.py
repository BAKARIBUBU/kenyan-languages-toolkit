import json

from klt.cli import main


def test_cli_tokenize(capsys):
    assert main(["tokenize", "swahili", "Habari yako?"]) == 0

    captured = capsys.readouterr()
    assert captured.out.strip() == "habari yako"


def test_cli_clean(capsys):
    assert main(["clean", "swahili", "Habari yako nzuri sana"]) == 0

    captured = capsys.readouterr()
    assert captured.out.strip() == "habari nzuri"


def test_cli_json_output(capsys):
    assert main(["tokenize", "swahili", "Habari yako?", "--json"]) == 0

    captured = capsys.readouterr()
    assert json.loads(captured.out) == {"tokens": ["habari", "yako"]}


def test_cli_lists_language_versions(capsys):
    assert main(["--list-languages"]) == 0

    captured = capsys.readouterr()
    assert "Swahili (data v1.0.0)" in captured.out


def test_cli_lists_language_versions_as_json(capsys):
    assert main(["--list-languages", "--json"]) == 0

    captured = capsys.readouterr()
    assert "Swahili (data v1.0.0)" in json.loads(captured.out)["languages"]
