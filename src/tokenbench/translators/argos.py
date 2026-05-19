from __future__ import annotations
from .base import BaseTranslator


class ArgosTranslator(BaseTranslator):
    def __init__(self):
        try:
            import argostranslate.translate as _at
            self._at = _at
        except ImportError:
            raise ImportError(
                "argostranslate is not installed. Run: uv pip install 'tokenbench[argos]'"
            )

    @property
    def name(self) -> str:
        return "argos"

    def _translate_one(self, text: str, target_lang: str, source_lang: str) -> str:
        langs = self._at.get_installed_languages()
        src = next((l for l in langs if l.code == source_lang), None)
        if src is None:
            raise ValueError(
                f"Language '{source_lang}' not installed. "
                "Run: python -m tokenbench.install_argos_models"
            )
        translation = src.get_translation(target_lang)
        if translation is None:
            raise ValueError(f"No argos model for {source_lang}→{target_lang}")
        return translation.translate(text)
