"""Tests for WBS 5.5.1 intent dataset schema, class balance, and zero cluster leakage."""

from __future__ import annotations

import csv
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
INTENT_DIR = REPO_ROOT / "data" / "intent"
EXPECTED_INTENTS = {
    "tanya_event",
    "cara_daftar",
    "info_javara",
    "hubungi_admin",
    "di_luar_konteks",
}
EXPECTED_HEADERS = ["id", "text", "intent", "style", "cluster_id"]


def _read_rows(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        return list(reader.fieldnames or []), list(reader)


def test_intent_dataset_full_balance_and_integrity():
    headers, full_rows = _read_rows(INTENT_DIR / "intent_dataset_full.csv")
    assert headers == EXPECTED_HEADERS
    assert len(full_rows) == 600

    ids = [r["id"] for r in full_rows]
    texts = [r["text"].strip() for r in full_rows]
    assert len(set(ids)) == 600
    assert all(texts)
    assert len(set(texts)) == 600

    counts: dict[str, int] = {}
    for r in full_rows:
        counts[r["intent"]] = counts.get(r["intent"], 0) + 1
    assert set(counts) == EXPECTED_INTENTS
    assert set(counts.values()) == {120}


def test_intent_train_test_split_zero_cluster_leakage():
    h_tr, train_rows = _read_rows(INTENT_DIR / "intent_train.csv")
    h_te, test_rows = _read_rows(INTENT_DIR / "intent_test.csv")
    _, full_rows = _read_rows(INTENT_DIR / "intent_dataset_full.csv")

    assert h_tr == EXPECTED_HEADERS
    assert h_te == EXPECTED_HEADERS
    assert len(train_rows) == 450
    assert len(test_rows) == 150

    train_ids = {r["id"] for r in train_rows}
    test_ids = {r["id"] for r in test_rows}
    full_ids = {r["id"] for r in full_rows}
    assert train_ids.isdisjoint(test_ids)
    assert train_ids | test_ids == full_ids

    train_clusters = {r["cluster_id"] for r in train_rows}
    test_clusters = {r["cluster_id"] for r in test_rows}
    assert train_clusters.isdisjoint(test_clusters)

    for rows, exp_per_intent, exp_clusters_per_intent in (
        (train_rows, 90, 30),
        (test_rows, 30, 10),
    ):
        cnt: dict[str, int] = {}
        cls_map: dict[str, set[str]] = {}
        for r in rows:
            cnt[r["intent"]] = cnt.get(r["intent"], 0) + 1
            cls_map.setdefault(r["intent"], set()).add(r["cluster_id"])
        assert set(cnt) == EXPECTED_INTENTS
        assert set(cnt.values()) == {exp_per_intent}
        assert all(len(v) == exp_clusters_per_intent for v in cls_map.values())
