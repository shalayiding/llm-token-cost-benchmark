from __future__ import annotations
import argparse
from pathlib import Path
from rich.console import Console

from .config import BenchmarkConfig, DatasetConfig, TokenizerConfig
from .pipeline import BenchmarkPipeline
from .datasets import build_dataset
from .reporting import render_table, write_csv, write_json

console = Console()


def _parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="tokenbench",
        description="Benchmark LLM tokenizer costs across languages",
    )
    sub = p.add_subparsers(dest="command")

    # ── run ──────────────────────────────────────────────────────────────────
    run = sub.add_parser("run", help="Run a full benchmark")
    run.add_argument(
        "--config", default="configs/default.yaml",
        help="YAML config file (default: configs/default.yaml)",
    )
    run.add_argument("--text", help="Benchmark a single inline string")
    run.add_argument("--file", help="Benchmark a plain-text file")
    run.add_argument(
        "--langs",
        help="Comma-separated language codes to test, e.g. zh,es,fr,ru",
    )
    run.add_argument(
        "--tokenizers",
        help="Comma-separated tiktoken encoding names, e.g. cl100k_base,o200k_base",
    )
    run.add_argument("--max-samples", type=int, help="Cap number of text chunks")
    run.add_argument(
        "--backend",
        choices=["google_free", "argos"],
        help="Translation backend (overrides config)",
    )

    # ── cache ─────────────────────────────────────────────────────────────────
    cache = sub.add_parser("cache", help="Inspect the translation cache")
    cache.add_argument("--dir", default="cache")

    return p


def cmd_run(args: argparse.Namespace) -> None:
    config_path = Path(args.config)
    if config_path.exists():
        config = BenchmarkConfig.from_yaml(str(config_path))
        console.print(f"[dim]Config: [cyan]{config_path}[/cyan][/dim]")
    else:
        config = BenchmarkConfig()
        console.print(f"[yellow]Config not found ({config_path}), using defaults[/yellow]")

    # CLI overrides
    if args.text:
        config.dataset = DatasetConfig(text=args.text)
    if args.file:
        config.dataset = DatasetConfig(
            type="plain_text",
            path=args.file,
            chunk_size=config.dataset.chunk_size,
            max_samples=config.dataset.max_samples,
        )
    if args.langs:
        config.languages = [l.strip() for l in args.langs.split(",")]
    if args.tokenizers:
        config.tokenizers = [
            TokenizerConfig(name=n.strip(), type="tiktoken", model=n.strip())
            for n in args.tokenizers.split(",")
        ]
    if args.max_samples:
        config.dataset.max_samples = args.max_samples
    if args.backend:
        config.translator.backend = args.backend

    dataset = build_dataset(config.dataset)
    pipeline = BenchmarkPipeline(config)

    console.rule("[bold]Token Cost Benchmark[/bold]")
    stats = pipeline.run(dataset)
    console.rule()
    render_table(stats, config.claimed_ratios)

    if "csv" in config.output.formats:
        path = write_csv(stats, config.output.path)
        console.print(f"[dim]CSV  → {path}[/dim]")
    if "json" in config.output.formats:
        path = write_json(stats, config.output.path)
        console.print(f"[dim]JSON → {path}[/dim]")


def cmd_cache(args: argparse.Namespace) -> None:
    from .cache import TranslationCache
    c = TranslationCache(args.dir)
    console.print(f"Cache entries : [cyan]{c.size()}[/cyan]")
    console.print(f"Cache file    : [cyan]{c._path}[/cyan]")


def main() -> None:
    args = _parser().parse_args()
    if args.command == "run":
        cmd_run(args)
    elif args.command == "cache":
        cmd_cache(args)
    else:
        _parser().print_help()


if __name__ == "__main__":
    main()
