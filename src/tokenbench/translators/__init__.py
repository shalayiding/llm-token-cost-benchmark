from .base import BaseTranslator
from .google_free import GoogleFreeTranslator
from .argos import ArgosTranslator


def build_translator(backend: str, **kwargs) -> BaseTranslator:
    if backend == "google_free":
        return GoogleFreeTranslator(max_retries=kwargs.get("max_retries", 3))
    if backend == "argos":
        return ArgosTranslator()
    raise ValueError(
        f"Unknown translator backend: {backend!r}. "
        "Available: google_free, argos"
    )