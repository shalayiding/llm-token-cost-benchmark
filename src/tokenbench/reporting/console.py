from __future__ import annotations
import statistics
from dataclasses import dataclass
from rich.console import Console
from rich.table import Table
from rich import box

LANG_NAMES: dict[str, str] = {
    "en": "English",   "zh": "Chinese",    "ja": "Japanese",  "ko": "Korean",
    "de": "German",    "fr": "French",     "es": "Spanish",   "pt": "Portuguese",
    "it": "Italian",   "nl": "Dutch",      "pl": "Polish",    "tr": "Turkish",
    "ru": "Russian",   "uk": "Ukrainian",  "ar": "Arabic",    "hi": "Hindi",
}


@dataclass
class LangStats:
    lang: str
    tokenizer: str
    n: int
    mean_en_tokens: float
    mean_lang_tokens: float
    mean_ratio: float
    median_ratio: float
    p95_ratio: float
    min_ratio: float
    max_ratio: float


def compute_stats(
    en_counts: list[int],
    lang_counts: list[int],
    lang: str,
    tokenizer_name: str,
) -> LangStats:
    pairs = [(ec, lc) for ec, lc in zip(en_counts, lang_counts) if ec > 0]
    en_vals, lang_vals = [ec for ec, _ in pairs], [lc for _, lc in pairs]
    ratios = [lc / ec for ec, lc in pairs]
    sorted_ratios = sorted(ratios)
    return LangStats(
        lang=lang,
        tokenizer=tokenizer_name,
        n=len(ratios),
        mean_en_tokens=statistics.mean(en_vals),
        mean_lang_tokens=statistics.mean(lang_vals),
        mean_ratio=statistics.mean(ratios),
        median_ratio=statistics.median(ratios),
        p95_ratio=sorted_ratios[int(len(sorted_ratios) * 0.95)],
        min_ratio=min(ratios),
        max_ratio=max(ratios),
    )


def render_table(stats: list[LangStats], claimed_ratios: dict[str, float] | None = None) -> None:
    console = Console()
    claimed = claimed_ratios or {}

    table = Table(
        title="Token Cost by Language  (ratio vs English baseline = 1.00x)",
        box=box.ROUNDED,
        show_lines=True,
        header_style="bold cyan",
    )
    table.add_column("Language", style="bold", min_width=12)
    table.add_column("Tokenizer", style="dim")
    table.add_column("N", justify="right")
    table.add_column("Mean", justify="right")
    table.add_column("Median", justify="right")
    table.add_column("P95", justify="right")
    table.add_column("Claimed", justify="right", style="dim")
    table.add_column("Verdict", min_width=14)

    for s in sorted(stats, key=lambda x: x.mean_ratio):
        lang_label = LANG_NAMES.get(s.lang, s.lang)
        claim = claimed.get(s.lang)

        if claim is not None:
            delta = s.mean_ratio - claim
            if abs(delta) < 0.10:
                verdict = "[green]matches[/green]"
            elif delta < 0:
                verdict = f"[blue]lower {delta:+.2f}[/blue]"
            else:
                verdict = f"[red]WRONG +{delta:.2f}[/red]"
            claim_str = f"{claim:.2f}x"
        else:
            verdict, claim_str = "-", "-"

        mean_color = (
            "green" if s.mean_ratio < 1.0
            else "yellow" if s.mean_ratio < 1.5
            else "red"
        )

        table.add_row(
            lang_label,
            s.tokenizer,
            str(s.n),
            f"[{mean_color}]{s.mean_ratio:.3f}x[/{mean_color}]",
            f"{s.median_ratio:.3f}x",
            f"{s.p95_ratio:.3f}x",
            claim_str,
            verdict,
        )

    console.print(table)