# Kenyan Languages Toolkit

Kenyan Languages Toolkit (`klt`) is a small, extensible Python NLP library for Kenyan languages. It currently supports Swahili, Kikuyu, Luo, Kamba, Kalenjin, Luhya, Maasai, Meru, and Somali with tokenization, stopword removal, a CLI, and a service-ready registry layer.

## Installation

```bash
pip install -e ".[dev]"
```

## Quickstart

```python
from klt.core.registry import process_text

tokens = process_text("swahili", "Habari yako?", "tokenize")
clean = process_text("swahili", "Habari yako nzuri sana", "clean")

print(tokens)  # {"tokens": ["habari", "yako"]}
print(clean)   # {"tokens": ["habari", "nzuri"]}
```

The language APIs return JSON-serializable Python objects by default and JSON strings when `as_json=True`.

```python
from klt.core.registry import get_language

swahili = get_language("swahili")
swahili.tokenize("Habari yako?", as_json=True)
```

## CLI

```bash
klt --list-languages
klt tokenize swahili "Habari yako?"
klt tokenize swahili "Habari yako?" --json
klt clean swahili "Habari yako nzuri sana"
```

If a command omits the language, `default_language` from configuration is used:

```bash
klt tokenize "Habari yako?"
```

## Configuration

`klt` reads configuration from `klt.toml` or `[tool.klt]` in `pyproject.toml`, searching from the current directory upward.

```toml
[tool.klt]
default_language = "swahili"
data_dir = "./custom-stopwords"
log_level = "DEBUG"
```

Supported settings:

- `default_language`: language used when no language is provided.
- `data_dir`: directory containing `<language>_stopwords.txt` files.
- `log_level`: Python logging level.

## HTTP API Proof

The optional API extras expose a small FastAPI app in `klt.api`.

```bash
pip install -e ".[api]"
uvicorn klt.api:app --host 0.0.0.0 --port 8000
```

Endpoints:

- `GET /tokenize?lang=swahili&text=Habari%20yako`
- `GET /clean?lang=swahili&text=Habari%20yako%20sana`

## Adding Languages

See [CONTRIBUTING.md](CONTRIBUTING.md).
