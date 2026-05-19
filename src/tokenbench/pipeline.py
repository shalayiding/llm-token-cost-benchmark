from __future__ import annotations
import statistics
import time
from rich.console import Console
from rich.progress import (
    Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn, TimeElapsedColumn,
)

from .config import BenchmarkConfig
from .cache import TranslationCache
from .translators import build_translator
from .tokenizers import build_tokenizer
from .datasets.base import BaseDataset
from .reporting import LangStats, compute_stats

console = Console()


class BenchmarkPipeline:
    def __init__(self, config: BenchmarkConfig):
        self.config = config
        self.translator = build_translator(
            config.translator.backend,
            max_retries=config.translator.max_retries,
        )
        self.tokenizers = [build_tokenizer(tc) for tc in config.tokenizers]
        self.cache = TranslationCache(config.cache_dir)

    def run(self, dataset: BaseDataset) -> list[LangStats]:
        texts = dataset.load()
        console.print(
            f"[bold]Dataset:[/bold] [cyan]{len(texts)}[/cyan] chunks  |  "
            f"[bold]Languages:[/bold] [cyan]{len(self.config.languages)}[/cyan]  |  "
            f"[bold]Tokenizers:[/bold] [cyan]{len(self.tokenizers)}[/cyan]"
        )

        en_counts: dict[str, list[int]] = {
            tok.name: tok.count_batch(texts) for tok in self.tokenizers
        }

        all_stats: list[LangStats] = []

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TaskProgressColumn(),
            TimeElapsedColumn(),
            console=console,
        ) as progress:
            lang_task = progress.add_task(
                "Overall", total=len(self.config.languages)
            )

            for lang in self.config.languages:
                progress.update(lang_task, description=f"[cyan]{lang}[/cyan] translating")
                translated = self._translate_with_cache(texts, lang, progress)

                progress.update(lang_task, description=f"[cyan]{lang}[/cyan] tokenizing")
                for tok in self.tokenizers:
                    lang_counts = tok.count_batch(translated)
                    all_stats.append(
                        compute_stats(en_counts[tok.name], lang_counts, lang, tok.name)
                    )

                progress.advance(lang_task)

        # Append English baseline rows (one per tokenizer)
        for tok in self.tokenizers:
            counts  = en_counts[tok.name]
            mean_en = statistics.mean(counts)
            all_stats.append(LangStats(
                lang="en",
                tokenizer=tok.name,
                n=len(counts),
                mean_en_tokens=mean_en,
                mean_lang_tokens=mean_en,
                mean_ratio=1.0,
                median_ratio=1.0,
                p95_ratio=1.0,
                min_ratio=1.0,
                max_ratio=1.0,
            ))

        console.print(
            f"[dim]Cache entries after run: {self.cache.size()}[/dim]"
        )
        return all_stats

    def _translate_with_cache(
        self, texts: list[str], lang: str, progress: Progress
    ) -> list[str]:
        results: list[str | None] = []
        uncached: list[int] = []

        for i, text in enumerate(texts):
            hit = self.cache.get(text, lang, self.translator.name)
            results.append(hit)
            if hit is None:
                uncached.append(i)

        if uncached:
            sub = progress.add_task(
                f"  fetching {len(uncached)} new translations [{lang}]",
                total=len(uncached),
            )
            for idx in uncached:
                text = texts[idx]
                translated = self.translator.translate(
                    text, lang, self.config.baseline_lang
                )
                self.cache.set(text, lang, self.translator.name, translated)
                results[idx] = translated
                progress.advance(sub)
                if self.config.translator.rate_limit_delay > 0:
                    time.sleep(self.config.translator.rate_limit_delay)
            progress.remove_task(sub)

        return results  # type: ignore[return-value]
