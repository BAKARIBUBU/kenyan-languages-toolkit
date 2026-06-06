from pathlib import Path

from klt.config import reload_config
from klt.core.base import clear_stopword_cache
from klt.core.registry import process_text


def test_pyproject_tool_klt_config_default_language(tmp_path, monkeypatch):
    pyproject = tmp_path / "pyproject.toml"
    pyproject.write_text(
        """
[tool.klt]
default_language = "swahili"
log_level = "DEBUG"
""".strip(),
        encoding="utf-8",
    )
    monkeypatch.chdir(tmp_path)
    config = reload_config()

    assert config.default_language == "swahili"
    assert config.log_level == "DEBUG"
    assert process_text(None, "Habari yako?", "tokenize") == {
        "tokens": ["habari", "yako"]
    }


def test_klt_toml_data_dir_override(tmp_path, monkeypatch):
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    (data_dir / "swahili_stopwords.txt").write_text(
        "# version: 2.0.0\nhabari\n", encoding="utf-8"
    )
    (tmp_path / "klt.toml").write_text(
        f'default_language = "swahili"\ndata_dir = "{data_dir}"\n',
        encoding="utf-8",
    )

    monkeypatch.chdir(tmp_path)
    clear_stopword_cache()
    config = reload_config()

    assert config.data_dir == Path(data_dir).resolve()
    assert process_text("swahili", "Habari yako", "clean") == {"tokens": ["yako"]}


def test_reload_config_without_file_uses_defaults(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    config = reload_config()

    assert config.default_language == "swahili"
