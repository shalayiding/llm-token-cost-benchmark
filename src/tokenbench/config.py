from __future__ import annotations
from dataclasses import dataclass, field
from typing import Optional
import yaml


@dataclass
class TranslatorConfig:
    backend: str = "google_free"
    api_key: Optional[str] = None
    rate_limit_delay: float = 0.6
    max_retries: int = 3


@dataclass
class TokenizerConfig:
    name: str = "cl100k_base"
    type: str = "tiktoken"
    model: Optional[str] = "cl100k_base"


@dataclass
class DatasetConfig:
    type: str = "plain_text"
    path: Optional[str] = "data/raw/sample.txt"
    hf_name: Optional[str] = None
    hf_config: Optional[str] = None   # e.g. "20220301.en" for wikipedia
    hf_split: str = "test"
    hf_column: str = "text"
    max_samples: int = 200
    chunk_size: int = 500
    text: Optional[str] = None        # inline text from CLI
    sources: list = field(default_factory=list)  # list[DatasetConfig]


@dataclass
class OutputConfig:
    formats: list[str] = field(default_factory=lambda: ["console", "csv"])
    path: str = "data/results"


@dataclass
class BenchmarkConfig:
    languages: list[str] = field(default_factory=lambda: ["zh", "es", "fr", "de", "ru"])
    baseline_lang: str = "en"
    translator: TranslatorConfig = field(default_factory=TranslatorConfig)
    tokenizers: list[TokenizerConfig] = field(default_factory=lambda: [
        TokenizerConfig(name="cl100k_base", type="tiktoken", model="cl100k_base"),
    ])
    dataset: DatasetConfig = field(default_factory=DatasetConfig)
    output: OutputConfig = field(default_factory=OutputConfig)
    cache_dir: str = "cache"
    claimed_ratios: dict[str, float] = field(default_factory=dict)

    @classmethod
    def from_yaml(cls, path: str) -> BenchmarkConfig:
        with open(path, encoding="utf-8") as f:
            raw = yaml.safe_load(f)

        translator_raw = raw.get("translator", {})
        tokenizers_raw = raw.get("tokenizers", [{"name": "cl100k_base", "type": "tiktoken", "model": "cl100k_base"}])
        dataset_raw = raw.get("dataset", {})
        output_raw = raw.get("output", {})

        # Parse dataset — support optional top-level `sources` list
        sources_raw = dataset_raw.pop("sources", [])
        dataset_cfg = DatasetConfig(**dataset_raw)
        dataset_cfg.sources = [DatasetConfig(**s) for s in sources_raw]

        return cls(
            languages=raw.get("languages", ["zh", "es"]),
            baseline_lang=raw.get("baseline_lang", "en"),
            translator=TranslatorConfig(**translator_raw),
            tokenizers=[TokenizerConfig(**t) for t in tokenizers_raw],
            dataset=dataset_cfg,
            output=OutputConfig(
                formats=output_raw.get("formats", ["console"]),
                path=output_raw.get("path", "data/results"),
            ),
            cache_dir=raw.get("cache_dir", "cache"),
            claimed_ratios=raw.get("claimed_ratios", {}),
        )
