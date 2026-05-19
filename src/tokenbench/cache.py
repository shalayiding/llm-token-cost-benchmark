from __future__ import annotations
import hashlib
import json
from pathlib import Path


def _key(text: str, target_lang: str, backend: str) -> str:
    digest = hashlib.sha256(text.encode()).hexdigest()[:16]
    return f"{digest}_{target_lang}_{backend}"


class TranslationCache:
    """Persist translations to disk so re-runs skip API calls."""

    def __init__(self, cache_dir: str):
        self._path = Path(cache_dir) / "translations.json"
        self._path.parent.mkdir(parents=True, exist_ok=True)
        self._data: dict[str, str] = (
            json.loads(self._path.read_text(encoding="utf-8"))
            if self._path.exists()
            else {}
        )

    def get(self, text: str, target_lang: str, backend: str) -> str | None:
        return self._data.get(_key(text, target_lang, backend))

    def set(self, text: str, target_lang: str, backend: str, translated: str) -> None:
        self._data[_key(text, target_lang, backend)] = translated
        self._path.write_text(
            json.dumps(self._data, ensure_ascii=False, indent=2), encoding="utf-8"
        )

    def size(self) -> int:
        return len(self._data)
