"""Pengujian unit dan integrasi untuk pipeline sentimen WBS 9.1.1-9.1.3."""

from __future__ import annotations

import ast
import json
import sys
from pathlib import Path

import joblib
import pandas as pd
import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.sentiment.evaluate import summarize_results  # noqa: E402
from scripts.sentiment.features import VALID_KINDS, build_pipeline, norm  # noqa: E402
from scripts.sentiment.preprocessing import load_datasets, normalize  # noqa: E402
from scripts.sentiment.train import run_experiment  # noqa: E402

SENTIMENT_OUTPUT_DIR = REPO_ROOT / "outputs" / "sentiment"


def test_normalize_and_load_datasets_no_leakage():
    assert normalize("  BAGUS  Sekali \n\t Mantap ") == "bagus sekali mantap"

    full, train, test = load_datasets()
    assert len(full) == 400
    assert len(train) == 320
    assert len(test) == 80
    assert full["sentiment"].value_counts().to_dict() == {"positive": 200, "negative": 200}
    assert train["sentiment"].value_counts().to_dict() == {"positive": 160, "negative": 160}
    assert test["sentiment"].value_counts().to_dict() == {"positive": 40, "negative": 40}

    assert not (set(train["cluster_id"]) & set(test["cluster_id"]))
    assert not (set(train["text"]) & set(test["text"]))
    assert not (set(train["feedback_id"]) & set(test["feedback_id"]))
    assert set(full["feedback_id"]) == (set(train["feedback_id"]) | set(test["feedback_id"]))


def test_features_norm_informal_and_negation_scope():
    assert norm("  GAK  PAHIT ", informal=True) == "tidak pahit"
    assert norm("nggak gk ga jelas", informal=True) == "tidak tidak tidak jelas"

    negated = norm("tidak jelas, seru sekali", negation=True)
    assert "NEG_jelas" in negated
    assert "NEG_seru" not in negated


def test_build_pipeline_variants():
    sample_texts = [
        "acara sangat seru dan informatif",
        "tidak jelas dan mengecewakan",
        "materi bermanfaat serta lokasi nyaman",
        "jadwal molor dan kurang teratur",
    ]
    sample_labels = ["positive", "negative", "positive", "negative"]

    for kind in sorted(VALID_KINDS):
        pipe = build_pipeline(kind=kind, strength=1.0, min_df=1)
        pipe.fit(sample_texts, sample_labels)
        pred = pipe.predict(["acara sangat seru"])[0]
        assert pred in {"positive", "negative"}

    with pytest.raises(ValueError):
        build_pipeline(kind="unknown_variant")


def test_train_determinism_and_optional_joblib_save(tmp_path: Path):
    run1_dir = tmp_path / "run1"
    run2_dir = tmp_path / "run2"
    models_dir = tmp_path / "models"

    info1 = run_experiment(output_dir=run1_dir)
    info2 = run_experiment(output_dir=run2_dir, save_models_dir=models_dir)

    assert info1 == info2
    assert (run1_dir / "experiment.json").read_bytes() == (
        run2_dir / "experiment.json"
    ).read_bytes()
    assert (run1_dir / "tuning_cv.csv").read_bytes() == (run2_dir / "tuning_cv.csv").read_bytes()
    assert list(run1_dir.glob("*.joblib")) == []

    for fname in ("logistic_regression.joblib", "multinomial_nb.joblib", "final.joblib"):
        assert (models_dir / fname).is_file()

    final_model = joblib.load(models_dir / "final.joblib")
    cleaned = [normalize("Acara sangat menyenangkan dan rapi")]
    pred = final_model.predict(cleaned)[0]
    proba = final_model.predict_proba(cleaned)[0]
    assert pred in {"positive", "negative"}
    assert abs(float(proba.sum()) - 1.0) < 1e-6


def test_saved_outputs_consistency_and_evaluate():
    exp_path = SENTIMENT_OUTPUT_DIR / "experiment.json"
    cv_path = SENTIMENT_OUTPUT_DIR / "tuning_cv.csv"

    assert exp_path.is_file()
    assert cv_path.is_file()

    exp = json.loads(exp_path.read_text(encoding="utf-8"))
    cv_df = pd.read_csv(cv_path)
    assert len(cv_df) == 12

    top_row = cv_df.sort_values("rank_test_score").iloc[0]
    assert pytest.approx(float(top_row["mean_test_score"]), rel=1e-9) == exp["best_cv_macro_f1"]

    parsed_params = ast.literal_eval(str(top_row["params"]))
    assert list(parsed_params["tfidf__ngram_range"]) == exp["best_params"]["tfidf__ngram_range"]
    assert parsed_params["tfidf__min_df"] == exp["best_params"]["tfidf__min_df"]

    summary = summarize_results(exp_path)
    assert summary["selected_by_train_cv"] == "logistic_regression"
    assert set(summary["models"]) == {"logistic_regression", "multinomial_nb", "final_tuned"}
