from __future__ import annotations
import csv
import json
from datetime import datetime
from pathlib import Path
from .console import LangStats


def _timestamp() -> str:
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def _rows(stats: list[LangStats]) -> list[dict]:
    return [
        {
            "lang": s.lang,
            "tokenizer": s.tokenizer,
            "n": s.n,
            "mean_ratio": round(s.mean_ratio, 4),
            "median_ratio": round(s.median_ratio, 4),
            "p95_ratio": round(s.p95_ratio, 4),
            "min_ratio": round(s.min_ratio, 4),
            "max_ratio": round(s.max_ratio, 4),
        }
        for s in stats
    ]


def write_csv(stats: list[LangStats], output_dir: str) -> Path:
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    path = out / f"benchmark_{_timestamp()}.csv"
    rows = _rows(stats)
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    return path


def write_json(stats: list[LangStats], output_dir: str) -> Path:
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    path = out / f"benchmark_{_timestamp()}.json"
    path.write_text(json.dumps(_rows(stats), indent=2), encoding="utf-8")
    return path