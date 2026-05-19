from __future__ import annotations
import time
from deep_translator import GoogleTranslator as _GT
from .base import BaseTranslator

# deep-translator uses slightly different codes for a few languages
_LANG_MAP = {
    "zh": "zh-CN",
    "he": "iw",
}


class GoogleFreeTranslator(BaseTranslator):
    def __init__(self, max_retries: int = 3):
        self._max_retries = max_retries

    @property
    def name(self) -> str:
        return "google_free"

    def _translate_one(self, text: str, target_lang: str, source_lang: str) -> str:
        tgt = _LANG_MAP.get(target_lang, target_lang)
        src = _LANG_MAP.get(source_lang, source_lang)
        last_exc: Exception | None = None
        for attempt in range(self._max_retries):
            try:
                result = _GT(source=src, target=tgt).translate(text)
                return result or text
            except Exception as exc:
                last_exc = exc
                time.sleep(2**attempt)
        raise RuntimeError(
            f"Translation {source_lang}→{target_lang} failed after {self._max_retries} retries: {last_exc}"
        )