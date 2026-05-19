from __future__ import annotations
import tiktoken
from .base import BaseTokenizer


class TiktokenTokenizer(BaseTokenizer):
    def __init__(self, encoding_name: str):
        self._enc = tiktoken.get_encoding(encoding_name)
        self._name = encoding_name

    @property
    def name(self) -> str:
        return self._name

    def encode(self, text: str) -> list[int]:
        return self._enc.encode(text)

    def count_batch(self, texts: list[str]) -> list[int]:
        return [len(t) for t in self._enc.encode_batch(texts)]
