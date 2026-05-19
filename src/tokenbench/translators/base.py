from __future__ import annotations
import time
from abc import ABC, abstractmethod


class BaseTranslator(ABC):
    @property
    @abstractmethod
    def name(self) -> str: ...

    @abstractmethod
    def _translate_one(self, text: str, target_lang: str, source_lang: str) -> str: ...

    def translate(self, text: str, target_lang: str, source_lang: str = "en") -> str:
        if target_lang == source_lang:
            return text
        return self._translate_one(text, target_lang, source_lang)

    def translate_batch(
        self,
        texts: list[str],
        target_lang: str,
        source_lang: str = "en",
        delay: float = 0.0,
    ) -> list[str]:
        results = []
        for i, text in enumerate(texts):
            results.append(self.translate(text, target_lang, source_lang))
            if delay > 0 and i < len(texts) - 1:
                time.sleep(delay)
        return results
