"""Optional FastAPI integration for Kenyan Languages Toolkit."""

from __future__ import annotations

from klt.core.registry import process_text


def create_app():
    try:
        from fastapi import FastAPI
    except ImportError as exc:  # pragma: no cover
        raise RuntimeError(
            "Install API dependencies with `pip install -e '.[api]'`."
        ) from exc

    app = FastAPI(title="Kenyan Languages Toolkit API")

    @app.get("/tokenize")
    def tokenize(lang: str, text: str):
        return process_text(lang, text, "tokenize")

    @app.get("/clean")
    def clean(lang: str, text: str):
        return process_text(lang, text, "clean")

    return app


app = create_app()
