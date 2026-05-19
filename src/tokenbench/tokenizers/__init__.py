from .base import BaseTokenizer
from .tiktoken_enc import TiktokenTokenizer
from .hf_enc import HFTokenizer
from ..config import TokenizerConfig


def build_tokenizer(cfg: TokenizerConfig) -> BaseTokenizer:
    if cfg.type == "tiktoken":
        return TiktokenTokenizer(cfg.model or cfg.name)
    if cfg.type == "hf":
        if not cfg.model:
            raise ValueError(
                "HF tokenizer requires 'model' field "
                "(e.g. meta-llama/Meta-Llama-3-8B)"
            )
        return HFTokenizer(cfg.model, name=cfg.name)
    raise ValueError(
        f"Unknown tokenizer type: {cfg.type!r}. "
        "Available: tiktoken, hf"
    )