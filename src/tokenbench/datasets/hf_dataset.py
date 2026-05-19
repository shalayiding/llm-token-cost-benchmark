from __future__ import annotations
from .base import BaseDataset


class HFDataset(BaseDataset):
    """Load text from any HuggingFace dataset via streaming.

    Usage in config (single source):
        dataset:
          type: hf
          hf_name: ag_news
          hf_split: test
          hf_column: text
          max_samples: 10

    For datasets that need a config name (e.g. wikipedia):
        dataset:
          type: hf
          hf_name: wikipedia
          hf_config: 20220301.en
          hf_split: train
          hf_column: text
          max_samples: 10
    """

    def __init__(
        self,
        dataset_name: str,
        config_name: str | None = None,
        split: str = "test",
        column: str = "text",
        max_samples: int = 200,
    ):
        try:
            from datasets import load_dataset as _load
            self._load = _load
        except ImportError:
            raise ImportError(
                "datasets is not installed. Run: uv pip install 'tokenbench[hf]'"
            )
        self._name = dataset_name
        self._config_name = config_name
        self._split = split
        self._column = column
        self._max_samples = max_samples

    def load(self) -> list[str]:
        args = [self._name] + ([self._config_name] if self._config_name else [])
        ds = self._load(*args, split=self._split, streaming=True, trust_remote_code=True)
        texts: list[str] = []
        for row in ds:
            text = row.get(self._column, "")
            if text and isinstance(text, str) and text.strip():
                texts.append(text.strip())
            if len(texts) >= self._max_samples:
                break
        return texts
