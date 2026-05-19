from __future__ import annotations
from .base import BaseDataset
from .plain_text import PlainTextDataset
from .hf_dataset import HFDataset
from ..config import DatasetConfig


class MultiDataset(BaseDataset):
    """Combine multiple dataset sources into one list of texts."""

    def __init__(self, datasets: list[BaseDataset]):
        self._datasets = datasets

    def load(self) -> list[str]:
        texts: list[str] = []
        for ds in self._datasets:
            texts.extend(ds.load())
        return texts


def build_dataset(cfg: DatasetConfig) -> BaseDataset:
    # Multi-source: sources list takes priority
    if cfg.sources:
        return MultiDataset([build_dataset(s) for s in cfg.sources])

    if cfg.text:
        import tempfile
        tmp = tempfile.NamedTemporaryFile(
            mode="w", suffix=".txt", delete=False, encoding="utf-8"
        )
        tmp.write(cfg.text)
        tmp.close()
        return PlainTextDataset(tmp.name, chunk_size=len(cfg.text) + 1, max_samples=1)

    if cfg.type == "plain_text":
        if not cfg.path:
            raise ValueError("plain_text dataset requires 'path'")
        return PlainTextDataset(cfg.path, chunk_size=cfg.chunk_size, max_samples=cfg.max_samples)

    if cfg.type == "hf":
        if not cfg.hf_name:
            raise ValueError("hf dataset requires 'hf_name'")
        return HFDataset(
            dataset_name=cfg.hf_name,
            config_name=cfg.hf_config,
            split=cfg.hf_split,
            column=cfg.hf_column,
            max_samples=cfg.max_samples,
        )

    raise ValueError(f"Unknown dataset type: {cfg.type!r}. Available: plain_text, hf")