"""Tests for WBS 5.5.2 synthetic sentiment feedback dataset and stratified cluster split."""

from __future__ import annotations

import csv
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SENTIMENT_DIR = REPO_ROOT / "data" / "sentiment"
EXPECTED_HEADERS = [
    "feedback_id",
    "text",
    "sentiment",
    "source_type",
    "aspect",
    "style",
    "cluster_id",
]
EXPECTED_ASPECTS = {
    "event_experience",
    "material_content",
    "speaker_collaborator",
    "event_execution",
    "venue_facilities",
    "registration_attendance",
    "overall_experience",
}
EXPECTED_STYLES = {"formal", "informal", "typo_slang", "implicit"}


def _read_rows(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        return list(reader.fieldnames or []), list(reader)


def test_feedback_dataset_full_schema_balance_and_diversity():
    headers, full_rows = _read_rows(SENTIMENT_DIR / "feedback_full.csv")
    assert headers == EXPECTED_HEADERS
    assert len(full_rows) == 400

    assert all(r["source_type"] == "synthetic" for r in full_rows)
    assert all(r["text"].strip() for r in full_rows)
    assert len({r["feedback_id"] for r in full_rows}) == 400
    assert len({r["text"].strip() for r in full_rows}) == 400

    sent_counts = {
        s: sum(1 for r in full_rows if r["sentiment"] == s) for s in ("positive", "negative")
    }
    assert sent_counts == {"positive": 200, "negative": 200}
    assert {r["aspect"] for r in full_rows} == EXPECTED_ASPECTS
    assert {r["style"] for r in full_rows} == EXPECTED_STYLES


def test_feedback_train_test_split_zero_cluster_leakage():
    h_tr, train_rows = _read_rows(SENTIMENT_DIR / "feedback_train.csv")
    h_te, test_rows = _read_rows(SENTIMENT_DIR / "feedback_test.csv")
    _, full_rows = _read_rows(SENTIMENT_DIR / "feedback_full.csv")

    assert h_tr == EXPECTED_HEADERS
    assert h_te == EXPECTED_HEADERS
    assert len(train_rows) == 320
    assert len(test_rows) == 80

    train_ids = {r["feedback_id"] for r in train_rows}
    test_ids = {r["feedback_id"] for r in test_rows}
    full_ids = {r["feedback_id"] for r in full_rows}
    assert train_ids.isdisjoint(test_ids)
    assert train_ids | test_ids == full_ids

    train_clusters = {r["cluster_id"] for r in train_rows}
    test_clusters = {r["cluster_id"] for r in test_rows}
    assert train_clusters.isdisjoint(test_clusters)

    for rows, exp_per_class in ((train_rows, 160), (test_rows, 40)):
        assert sum(1 for r in rows if r["sentiment"] == "positive") == exp_per_class
        assert sum(1 for r in rows if r["sentiment"] == "negative") == exp_per_class
        assert {r["aspect"] for r in rows} == EXPECTED_ASPECTS
        assert {r["style"] for r in rows} == EXPECTED_STYLES
