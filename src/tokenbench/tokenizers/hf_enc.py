from __future__ import annotations
from .base import BaseTokenizer


class HFTokenizer(BaseTokenizer):
    """Wrap any HuggingFace AutoTokenizer for benchmarking.

    Usage in config:
        tokenizers:
          - name: llama3
            type: hf
            model: meta-llama/Meta-Llama-3-8B
    """

    def __init__(self, model_name: str, name: str | None = None):
        try:
            from transformers import AutoTokenizer
            self._tok = AutoTokenizer.from_pretrained(model_name)
            self._name = name or model_name.split("/")[-1]
        except ImportError:
            raise ImportError(
                "transformers is not installed. Run: uv pip install 'tokenbench[hf]'"
            )

    @property
    def name(self) -> str:
        return self._name

    def encode(self, text: str) -> list[int]:
        return self._tok.encode(text, add_special_tokens=False)
