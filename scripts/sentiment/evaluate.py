"""Utilitas pembacaan dan ringkasan hasil evaluasi model sentimen (WBS 9.1.2-9.1.3)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from scripts.sentiment.preprocessing import REPO_ROOT

DEFAULT_REPORT_PATH = REPO_ROOT / "outputs" / "sentiment" / "experiment.json"


def summarize_results(report_path: Path | None = None) -> dict[str, Any]:
    """Membaca berkas experiment.json dan mengembalikan ringkasan evaluasi."""
    target = Path(report_path) if report_path is not None else DEFAULT_REPORT_PATH
    if not target.is_file():
        raise FileNotFoundError(f"Experiment report not found: {target}")
    data = json.loads(target.read_text(encoding="utf-8"))
    summary: dict[str, Any] = {
        "python": data.get("python"),
        "sklearn": data.get("sklearn"),
        "selected_by_train_cv": data.get("selected_by_train_cv"),
        "best_params": data.get("best_params"),
        "best_cv_macro_f1": data.get("best_cv_macro_f1"),
        "models": {},
    }
    for model_name, metrics in data["results"].items():
        report = metrics["report"]
        summary["models"][model_name] = {
            "accuracy": metrics["accuracy"],
            "macro_f1": report["macro avg"]["f1-score"],
            "negative": report["negative"],
            "positive": report["positive"],
            "confusion_matrix": metrics["confusion_matrix"],
        }
    return summary


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Tampilkan ringkasan hasil evaluasi sentimen.")
    parser.add_argument(
        "--report",
        type=Path,
        default=DEFAULT_REPORT_PATH,
        help="Path menuju file experiment.json hasil scripts.sentiment.train.",
    )
    args = parser.parse_args(argv)
    summary = summarize_results(args.report)
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
