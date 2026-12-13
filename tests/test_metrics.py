"""Tests for the 5 business metrics formulas, guard clauses, and EDA v1.2.0 snapshot baseline.

Catatan: nilai parity 5 metrik pada test ini adalah baseline regression check untuk
snapshot EDA sintetis kontrak v1.2.0 (pengecualian event `cancelled`), terpisah dari
rumus dashboard live backend terbaru yang memfilter event berstatus `completed`.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent


def _load_validator():
    spec = importlib.util.spec_from_file_location(
        "validate_data_contract", REPO_ROOT / "scripts" / "validate_data_contract.py"
    )
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_metric_formulas_rounding_and_guard_clauses():
    v = _load_validator()

    assert v.compute_fill_rate(11042, 12020) == 0.9186
    assert v.compute_fill_rate(120, 100) == 1.2
    assert v.compute_fill_rate(10, 0) is None

    assert v.compute_attendance_rate(8823, 10911) == 0.8086
    assert v.compute_attendance_rate(0, 0) is None

    assert v.compute_achievement_rate(8823, 12020) == 0.7340
    assert v.compute_achievement_rate(5, 0) is None

    assert v.compute_no_show_rate(8823, 10911) == 0.1914
    assert v.compute_no_show_rate(0, 0) is None

    assert v.compute_positive_feedback_rate(4127, 5162, 180) == 0.8284
    assert v.compute_positive_feedback_rate(0, 10, 10) is None


def test_cancelled_and_unclassified_exclusions_on_synthetic_sample():
    v = _load_validator()
    events = [
        {"event_id": "E1", "status": "completed", "target_participants": "10"},
        {"event_id": "E2", "status": "cancelled", "target_participants": "10"},
    ]
    regs = [
        {"event_id": "E1"},
        {"event_id": "E1"},
        {"event_id": "E2"},
    ]
    atts = [
        {"event_id": "E1", "is_attended": "true"},
        {"event_id": "E1", "is_attended": "false"},
        {"event_id": "E2", "is_attended": "false"},
    ]
    fdbs = [
        {"sentiment": "positive"},
        {"sentiment": "negative"},
        {"sentiment": ""},
    ]
    metrics = v.compute_contract_metrics(events, regs, atts, fdbs)
    assert metrics == {
        "fill_rate": 0.15,
        "attendance_rate": 0.5,
        "achievement_rate": 0.05,
        "no_show_rate": 0.5,
        "positive_feedback_rate": 0.5,
    }


def test_clean_dataset_exact_5_metrics_parity():
    """Verify regression baseline against synthetic EDA v1.2.0 snapshot (excludes cancelled)."""
    v = _load_validator()
    errors, summary = v.validate_all()
    assert errors == []
    assert summary["metrics"] == {
        "fill_rate": 0.9186,
        "attendance_rate": 0.8086,
        "achievement_rate": 0.7340,
        "no_show_rate": 0.1914,
        "positive_feedback_rate": 0.8284,
    }
