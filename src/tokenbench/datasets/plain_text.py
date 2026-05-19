from __future__ import annotations
import re
from pathlib import Path
from .base import BaseDataset


def _split_chunks(text: str, chunk_size: int) -> list[str]:
    """Split on sentence boundaries, targeting ~chunk_size chars per chunk."""
    sentences = re.split(r"(?<=[.!?])\s+", text.strip())
    chunks: list[str] = []
    current = ""
    for sent in sentences:
        candidate = (current + " " + sent).strip() if current else sent
        if len(candidate) > chunk_size and current:
            chunks.append(current.strip())
            current = sent
        else:
            current = candidate
    if current:
        chunks.append(current.strip())
    return [c for c in chunks if c]


class PlainTextDataset(BaseDataset):
    def __init__(self, path: str | Path, chunk_size: int = 500, max_samples: int = 200):
        self._path = Path(path)
        self._chunk_size = chunk_size
        self._max_samples = max_samples

    def load(self) -> list[str]:
        text = self._path.read_text(encoding="utf-8")
        chunks = _split_chunks(text, self._chunk_size)
        return chunks[: self._max_samples]
