"""Dynamic language registry and service-ready processing entry point."""

from __future__ import annotations

import importlib
import inspect
import pkgutil
from typing import Dict, List, Optional

from klt.config import get_config
from klt.core.base import LanguageBase
import klt.languages

_LANGUAGE_CACHE: Optional[Dict[str, LanguageBase]] = None


def _discover_languages() -> Dict[str, LanguageBase]:
    languages: Dict[str, LanguageBase] = {}
    for module_info in pkgutil.iter_modules(klt.languages.__path__):
        if module_info.name.startswith("_"):
            continue
        module = importlib.import_module(f"{klt.languages.__name__}.{module_info.name}")
        for _, value in inspect.getmembers(module):
            if isinstance(value, LanguageBase):
                languages[value.language_key.lower()] = value
                languages[value.display_name.lower()] = value
    return languages


def _languages() -> Dict[str, LanguageBase]:
    global _LANGUAGE_CACHE
    if _LANGUAGE_CACHE is None:
        _LANGUAGE_CACHE = _discover_languages()
    return _LANGUAGE_CACHE


def clear_language_cache() -> None:
    global _LANGUAGE_CACHE
    _LANGUAGE_CACHE = None


def get_language(name: Optional[str] = None) -> LanguageBase:
    language_name = name or get_config().default_language
    key = language_name.lower()
    languages = _languages()
    if key not in languages:
        supported = ", ".join(list_languages())
        raise ValueError(
            f"Unsupported language '{language_name}'. Supported languages: {supported}"
        )
    return languages[key]


def list_languages() -> List[str]:
    seen = set()
    names: List[str] = []
    for language in _languages().values():
        if language.language_key in seen:
            continue
        seen.add(language.language_key)
        names.append(language.name)
    return sorted(names)


def process_text(
    language: Optional[str], text: str, action: str
) -> Dict[str, List[str]]:
    lang = get_language(language)
    normalized_action = action.lower()
    if normalized_action == "tokenize":
        tokens = lang.tokenize(text)
    elif normalized_action == "clean":
        tokens = lang.tokenize_and_remove_stopwords(text)
    else:
        raise ValueError("action must be 'tokenize' or 'clean'")
    return {"tokens": tokens}  # type: ignore[dict-item]
