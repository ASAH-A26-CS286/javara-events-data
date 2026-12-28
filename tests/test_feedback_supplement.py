"""Tests for the sentiment training supplement and the evaluation-only challenge set."""

from __future__ import annotations

import csv
import re
from collections import Counter
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
SENTIMENT_DIR = REPO_ROOT / "data" / "sentiment"
MAX_SIMILARITY = 0.6


def _rows(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def _words(text: str) -> tuple[str, ...]:
    return tuple(re.findall(r"\w+", text.lower()))


@pytest.fixture(scope="module")
def data() -> dict[str, list[dict[str, str]]]:
    return {
        name: _rows(SENTIMENT_DIR / f"feedback_{name}.csv")
        for name in ("full", "train", "test", "train_supplement", "challenge")
    }


@pytest.mark.parametrize(("name", "per_class"), [("train_supplement", 270), ("challenge", 50)])
def test_schema_and_class_balance(data, name, per_class):
    rows = data[name]
    assert list(rows[0]) == list(data["full"][0])
    assert Counter(r["sentiment"] for r in rows) == {"positive": per_class, "negative": per_class}
    assert {r["source_type"] for r in rows} == {"synthetic"}
    assert {r["aspect"] for r in rows} <= {r["aspect"] for r in data["full"]}
    assert {r["style"] for r in rows} <= {r["style"] for r in data["full"]}
    assert all(r["text"] == r["text"].strip() and r["text"] for r in rows)


def test_ids_clusters_and_texts_do_not_overlap(data):
    sets = [data["full"], data["train_supplement"], data["challenge"]]
    for column in ("feedback_id", "cluster_id"):
        values = [{r[column] for r in rows} for rows in sets]
        assert sum(map(len, values)) == len(set().union(*values))
    texts = [_words(r["text"]) for rows in sets for r in rows]
    assert len(set(texts)) == len(texts)


def test_supplement_clusters_carry_both_labels(data):
    # A topic seen with one label only would teach the model topic instead of sentiment.
    labels: dict[str, set[str]] = {}
    for row in data["train_supplement"]:
        labels.setdefault(row["cluster_id"], set()).add(row["sentiment"])
    assert all(found == {"positive", "negative"} for found in labels.values())


def test_supplement_is_not_similar_to_evaluation_texts(data):
    seed = _rows(REPO_ROOT / "data" / "clean" / "feedbacks_clean.csv")
    evaluation = {r["text"] for r in data["test"] + data["challenge"]}
    evaluation |= {r["feedback_text"] for r in seed}
    evaluation_words = [frozenset(_words(text)) for text in evaluation]
    for row in data["train_supplement"]:
        words = frozenset(_words(row["text"]))
        closest = max(len(words & other) / len(words | other) for other in evaluation_words)
        assert closest < MAX_SIMILARITY, row["text"]
