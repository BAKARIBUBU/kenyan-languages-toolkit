# Contributing

## Development

```bash
pip install -e ".[dev]"
pytest
```

## Adding A Language

Adding a language should require only two project files plus tests:

1. Create `klt/languages/<language>.py`.
2. Create `klt/data/<language>_stopwords.txt`.
3. Add focused tests for tokenization and stopword removal.

Language modules should export one singleton instance:

```python
from klt.core.base import LanguageBase


class Example(LanguageBase):
    language_key = "example"
    display_name = "Example"


example = Example()
```

The registry discovers this automatically. Do not modify registry or CLI code for a new language.

## API-First Rules

All language methods must accept and return simple Python types such as dictionaries, lists, strings, integers, and booleans. They must be JSON-serializable by default.

Language utilities must never print directly. The CLI is the only layer that writes to stdout or stderr.

Keep text processing decoupled from I/O. Library imports should not read user input, start servers, print, or mutate external systems. This keeps `klt` safe to import from Flask, FastAPI, Django, background jobs, and data pipelines.

Use `logging` for diagnostics instead of printing. Respect configuration loaded by `klt.config`.

## Stopword Data

Every stopword data file must start with a version header:

```text
# version: 1.0.0
```

The version is surfaced in language names and CLI language listings.
