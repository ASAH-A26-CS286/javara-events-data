"""Pelatihan perbandingan baseline & tuning hyperparameter model sentimen (WBS 9.1.2-9.1.3)."""

from __future__ import annotations

import argparse
import hashlib
import json
import platform
from pathlib import Path
from typing import Any

import joblib
import pandas as pd
import sklearn
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import GridSearchCV, StratifiedGroupKFold, cross_val_score
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline

from scripts.sentiment.preprocessing import DEFAULT_DATA_DIR, REPO_ROOT, load_datasets

DEFAULT_OUTPUT_DIR = REPO_ROOT / "outputs" / "sentiment"
LABELS = ["negative", "positive"]


def run_experiment(
    data_dir: Path | None = None,
    output_dir: Path | None = None,
    save_models_dir: Path | None = None,
) -> dict[str, Any]:
    """Menjalankan CV perbandingan model, GridSearchCV train-only, evaluasi test, dan ekspor JSON/CSV."""
    resolved_data_dir = Path(data_dir) if data_dir is not None else DEFAULT_DATA_DIR
    resolved_out_dir = Path(output_dir) if output_dir is not None else DEFAULT_OUTPUT_DIR
    resolved_out_dir.mkdir(parents=True, exist_ok=True)

    full, tr, te = load_datasets(resolved_data_dir)
    cv = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42)

    models = {
        "logistic_regression": LogisticRegression(max_iter=2000, random_state=42),
        "multinomial_nb": MultinomialNB(),
    }
    pipes = {
        name: Pipeline([("tfidf", TfidfVectorizer()), ("classifier", clf)])
        for name, clf in models.items()
    }
    scores = {
        name: cross_val_score(
            pipe,
            tr["text"],
            tr["sentiment"],
            groups=tr["cluster_id"],
            cv=cv,
            scoring="f1_macro",
            n_jobs=1,
        ).tolist()
        for name, pipe in pipes.items()
    }

    selected = max(scores, key=lambda name: (sum(scores[name]) / len(scores[name]), name))
    grid: dict[str, list[Any]]
    if selected == "logistic_regression":
        grid = {
            "classifier__C": [0.1, 1, 10],
            "tfidf__ngram_range": [(1, 1), (1, 2)],
            "tfidf__min_df": [1, 2],
        }
    else:
        grid = {
            "classifier__alpha": [0.1, 0.5, 1.0],
            "tfidf__ngram_range": [(1, 1), (1, 2)],
            "tfidf__min_df": [1, 2],
        }

    search = GridSearchCV(
        pipes[selected],
        grid,
        scoring="f1_macro",
        cv=cv,
        n_jobs=1,
        return_train_score=False,
    )
    search.fit(tr["text"], tr["sentiment"], groups=tr["cluster_id"])

    for pipe in pipes.values():
        pipe.fit(tr["text"], tr["sentiment"])

    if save_models_dir is not None:
        models_dir = Path(save_models_dir)
        models_dir.mkdir(parents=True, exist_ok=True)
        for name, pipe in pipes.items():
            joblib.dump(pipe, models_dir / f"{name}.joblib")
        joblib.dump(search.best_estimator_, models_dir / "final.joblib")

    results: dict[str, Any] = {}
    evaluated_models = {**pipes, "final_tuned": search.best_estimator_}
    for name, estimator in evaluated_models.items():
        pred = estimator.predict(te["text"])
        results[name] = {
            "accuracy": float(accuracy_score(te["sentiment"], pred)),
            "report": classification_report(
                te["sentiment"],
                pred,
                labels=LABELS,
                output_dict=True,
                zero_division=0,
            ),
            "confusion_matrix_labels": LABELS,
            "confusion_matrix": confusion_matrix(
                te["sentiment"],
                pred,
                labels=LABELS,
            ).tolist(),
        }

    cv_df = pd.DataFrame(search.cv_results_)[
        ["params", "mean_test_score", "std_test_score", "rank_test_score"]
    ]
    cv_df.to_csv(resolved_out_dir / "tuning_cv.csv", index=False, lineterminator="\n")

    raw = pd.read_csv(resolved_data_dir / "feedback_full.csv")
    csv_files = [
        resolved_data_dir / "feedback_full.csv",
        resolved_data_dir / "feedback_train.csv",
        resolved_data_dir / "feedback_test.csv",
    ]
    info: dict[str, Any] = {
        "python": platform.python_version(),
        "sklearn": sklearn.__version__,
        "pandas": pd.__version__,
        "sha256": {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in csv_files},
        "full_rows": len(full),
        "counts_before": raw["sentiment"].value_counts().to_dict(),
        "counts_after": full["sentiment"].value_counts().to_dict(),
        "missing": {k: int(v) for k, v in raw.isna().sum().to_dict().items()},
        "empty_text": int(raw["text"].fillna("").str.strip().eq("").sum()),
        "duplicate_normalized_text": int(full["text"].duplicated().sum()),
        "conflicting_text": int((full.groupby("text")["sentiment"].nunique() > 1).sum()),
        "cluster_label_conflicts": int(
            (full.groupby("cluster_id")["sentiment"].nunique() > 1).sum()
        ),
        "train_counts": tr["sentiment"].value_counts().to_dict(),
        "test_counts": te["sentiment"].value_counts().to_dict(),
        "train_clusters": int(tr["cluster_id"].nunique()),
        "test_clusters": int(te["cluster_id"].nunique()),
        "cv_baselines": scores,
        "selected_by_train_cv": selected,
        "best_params": search.best_params_,
        "best_cv_macro_f1": float(search.best_score_),
        "results": results,
    }
    (resolved_out_dir / "experiment.json").write_bytes(
        (json.dumps(info, indent=2) + "\n").encode("utf-8")
    )
    return info


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Latih baseline dan tuning model sentimen.")
    parser.add_argument(
        "--data-dir",
        type=Path,
        default=DEFAULT_DATA_DIR,
        help="Direktori dataset feedback_full/train/test.csv.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DEFAULT_OUTPUT_DIR,
        help="Direktori output untuk experiment.json dan tuning_cv.csv.",
    )
    parser.add_argument(
        "--save-models-dir",
        type=Path,
        default=None,
        help="Direktori opsional untuk menulis file .joblib (tidak ditulis secara default).",
    )
    args = parser.parse_args(argv)
    info = run_experiment(
        data_dir=args.data_dir,
        output_dir=args.output_dir,
        save_models_dir=args.save_models_dir,
    )
    print(json.dumps(info, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
