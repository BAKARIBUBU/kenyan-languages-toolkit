"""Base classes and shared text-processing behavior."""

from __future__ import annotations

from dataclasses import dataclass
import json
import logging
from pathlib import Path
import re
from typing import Callable, Dict, List, Optional, Protocol, Set, Tuple, Union

from klt.config import get_config

logger = logging.getLogger("klt.core.base")


class TokenizerBackend(Protocol):
    def tokenize(self, text: str) -> List[str]:
        """Tokenize text into normalized string tokens."""


class RegexTokenizer:
    """Default Unicode-aware regex tokenizer."""

    token_pattern = re.compile(r"[^\W_]+(?:[-'][^\W_]+)*(?:')?", re.UNICODE)

    def tokenize(self, text: str) -> List[str]:
        return [token for token in self.token_pattern.findall(text.lower()) if token]


@dataclass(frozen=True)
class StopwordData:
    words: Set[str]
    version: str


_STOPWORD_CACHE: Dict[Tuple[str, Optional[str]], StopwordData] = {}


def clear_stopword_cache() -> None:
    _STOPWORD_CACHE.clear()


def _packaged_data_dir() -> Path:
    return Path(__file__).resolve().parents[1] / "data"


def _stopword_file(language_key: str) -> Path:
    config = get_config()
    data_dir = config.data_dir or _packaged_data_dir()
    return data_dir / f"{language_key}_stopwords.txt"


def _load_stopword_data(language_key: str) -> StopwordData:
    config = get_config()
    cache_key = (language_key, str(config.data_dir) if config.data_dir else None)
    if cache_key in _STOPWORD_CACHE:
        return _STOPWORD_CACHE[cache_key]

    path = _stopword_file(language_key)
    if not path.exists():
        raise FileNotFoundError(f"Stopword file not found for '{language_key}': {path}")

    words: Set[str] = set()
    version = "unknown"
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if line.startswith("#"):
            marker, _, value = line[1:].partition(":")
            if marker.strip().lower() == "version" and value.strip():
                version = value.strip()
            continue
        words.add(line.lower())

    data = StopwordData(words=words, version=version)
    _STOPWORD_CACHE[cache_key] = data
    logger.debug("Loaded %s stopwords for %s from %s", len(words), language_key, path)
    return data


class LanguageBase:
    """Base class for language utilities."""

    language_key = ""
    display_name = ""

    def __init__(
        self,
        tokenizer: Optional[Union[TokenizerBackend, Callable[[str], List[str]]]] = None,
    ) -> None:
        self._tokenizer = tokenizer or RegexTokenizer()

    @property
    def name(self) -> str:
        return f"{self.display_name} (data v{self.data_version})"

    @property
    def data_version(self) -> str:
        return _load_stopword_data(self.language_key).version

    @property
    def stopwords(self) -> Set[str]:
        return _load_stopword_data(self.language_key).words

    def _tokenize_with_backend(self, text: str) -> List[str]:
        if callable(self._tokenizer) and not hasattr(self._tokenizer, "tokenize"):
            tokens = self._tokenizer(text)
        else:
            tokens = self._tokenizer.tokenize(text)  # type: ignore[union-attr]
        return [str(token) for token in tokens if str(token)]

    def tokenize(self, text: str, as_json: bool = False) -> Union[List[str], str]:
        tokens = self._tokenize_with_backend(text)
        logger.debug("Tokenized %s text into %s tokens", self.language_key, len(tokens))
        if as_json:
            return json.dumps({"tokens": tokens}, ensure_ascii=False)
        return tokens

    def remove_stopwords(
        self, tokens: List[str], as_json: bool = False
    ) -> Union[List[str], str]:
        cleaned = [token for token in tokens if token.lower() not in self.stopwords]
        logger.debug(
            "Removed %s stopwords for %s",
            len(tokens) - len(cleaned),
            self.language_key,
        )
        if as_json:
            return json.dumps({"tokens": cleaned}, ensure_ascii=False)
        return cleaned

    def tokenize_and_remove_stopwords(
        self, text: str, as_json: bool = False
    ) -> Union[List[str], str]:
        tokens = self.tokenize(text)
        cleaned = self.remove_stopwords(tokens)  # type: ignore[arg-type]
        if as_json:
            return json.dumps({"tokens": cleaned}, ensure_ascii=False)
        return cleaned
