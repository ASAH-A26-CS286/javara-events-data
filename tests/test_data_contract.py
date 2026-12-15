"""Tests validating clean datasets against contracts/data_contract.json."""

from __future__ import annotations

import csv
import importlib.util
import json
import shutil
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CONTRACT_PATH = REPO_ROOT / "contracts" / "data_contract.json"
CLEAN_DIR = REPO_ROOT / "data" / "clean"


def _load_validator():
    spec = importlib.util.spec_from_file_location(
        "validate_data_contract", REPO_ROOT / "scripts" / "validate_data_contract.py"
    )
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_contract_manifest_has_28_columns():
    contract = json.loads(CONTRACT_PATH.read_text(encoding="utf-8"))
    assert contract["version"] == "1.2.0"
    entities = contract["entities"]
    assert set(entities) == {"events", "registrations", "attendances", "feedbacks"}
    assert sum(len(spec["columns"]) for spec in entities.values()) == 28


def test_clean_csv_row_counts_and_headers():
    expected_counts = {
        "events_clean.csv": ("events", 320),
        "registrations_clean.csv": ("registrations", 11042),
        "attendances_clean.csv": ("attendances", 10664),
        "feedbacks_clean.csv": ("feedbacks", 5162),
    }
    contract = json.loads(CONTRACT_PATH.read_text(encoding="utf-8"))
    for fname, (entity, exp_rows) in expected_counts.items():
        with (CLEAN_DIR / fname).open("r", encoding="utf-8", newline="") as f:
            reader = csv.reader(f)
            headers = next(reader)
            rows = list(reader)
        exp_headers = [c["name"] for c in contract["entities"][entity]["columns"]]
        assert headers == exp_headers
        assert len(rows) == exp_rows


def test_validator_passes_clean_data():
    v = _load_validator()
    errors, summary = v.validate_all()
    assert errors == []
    assert summary["error_count"] == 0
    assert v.main([]) == 0


def test_validator_rejects_orphan_and_invalid_enum(tmp_path: Path):
    v = _load_validator()
    tmp_clean = tmp_path / "clean"
    shutil.copytree(CLEAN_DIR, tmp_clean)

    # Corrupt one enum in events_clean.csv
    ev_path = tmp_clean / "events_clean.csv"
    txt = ev_path.read_text(encoding="utf-8").replace(",shop,", ",invalid_theme,", 1)
    ev_path.write_text(txt, encoding="utf-8")

    # Inject one orphan foreign key in registrations_clean.csv
    reg_path = tmp_clean / "registrations_clean.csv"
    with reg_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        fieldnames = list(reader.fieldnames or [])
        reg_rows = list(reader)
    reg_rows[0]["event_id"] = "EVT-99999999-999"
    with reg_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        writer.writerows(reg_rows)

    errors, _ = v.validate_all(data_dir=tmp_clean, check_expected_metrics=False)
    assert any("invalid enum theme='invalid_theme'" in e for e in errors)
    assert any("orphan event_id 'EVT-99999999-999'" in e for e in errors)
    assert v.main(["--data-dir", str(tmp_clean)]) == 1


def test_validator_rejects_empty_csv_and_still_checks_relations(tmp_path: Path):
    v = _load_validator()
    tmp_clean = tmp_path / "clean"
    shutil.copytree(CLEAN_DIR, tmp_clean)

    # Keep valid header on events_clean.csv but drop all data rows (0 rows)
    ev_path = tmp_clean / "events_clean.csv"
    header_line = ev_path.read_text(encoding="utf-8").splitlines()[0]
    ev_path.write_text(header_line + "\n", encoding="utf-8")

    errors, _ = v.validate_all(data_dir=tmp_clean, check_expected_metrics=False)
    assert errors
    assert any("events_clean.csv: dataset is empty (0 rows)" in e for e in errors)
    assert any("orphan event_id" in e for e in errors)
    assert v.main(["--data-dir", str(tmp_clean)]) == 1


def test_validator_handles_header_mismatch_with_rows_without_crash(tmp_path: Path):
    v = _load_validator()
    tmp_clean = tmp_path / "clean"
    shutil.copytree(CLEAN_DIR, tmp_clean)

    # Header mismatch with >= 1 data row must not raise KeyError during metric computation
    (tmp_clean / "events_clean.csv").write_text("bad_col1,bad_col2\n1,2\n", encoding="utf-8")

    errors, _ = v.validate_all(data_dir=tmp_clean)
    assert any("header mismatch" in e for e in errors)
    assert v.main(["--data-dir", str(tmp_clean)]) == 1


def test_validator_handles_non_integer_target_participants_without_crash(tmp_path: Path):
    v = _load_validator()
    tmp_clean = tmp_path / "clean"
    shutil.copytree(CLEAN_DIR, tmp_clean)

    ev_path = tmp_clean / "events_clean.csv"
    with ev_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        fieldnames = list(reader.fieldnames or [])
        rows = list(reader)
    rows[0]["target_participants"] = "bukan_angka"
    with ev_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

    errors, _ = v.validate_all(data_dir=tmp_clean)
    assert any("non-integer target_participants='bukan_angka'" in e for e in errors)
    assert v.main(["--data-dir", str(tmp_clean)]) == 1


def test_validator_rejects_missing_trailing_column_without_crash(tmp_path: Path):
    v = _load_validator()
    tmp_clean = tmp_path / "clean"
    shutil.copytree(CLEAN_DIR, tmp_clean)

    ev_path = tmp_clean / "events_clean.csv"
    lines = ev_path.read_text(encoding="utf-8").splitlines()
    # Drop trailing created_at value on data row 1 so DictReader yields row["created_at"] = None
    lines[1] = lines[1].rsplit(",", 1)[0]
    ev_path.write_bytes(("\n".join(lines) + "\n").encode("utf-8"))

    contract = json.loads(CONTRACT_PATH.read_text(encoding="utf-8"))
    headers, rows = v._load_clean_csv(ev_path)
    direct_errors: list[str] = []
    assert (
        v._validate_entity_schema(
            "events", contract["entities"]["events"], headers, rows, direct_errors
        )
        is False
    )
    assert any("row 1: missing column created_at" in e for e in direct_errors)

    errors, _ = v.validate_all(data_dir=tmp_clean)
    assert any("row 1: missing column created_at" in e for e in errors)
    assert v.main(["--data-dir", str(tmp_clean)]) == 1


def test_validator_rejects_extra_columns_without_crash(tmp_path: Path):
    v = _load_validator()
    tmp_clean = tmp_path / "clean"
    shutil.copytree(CLEAN_DIR, tmp_clean)

    ev_path = tmp_clean / "events_clean.csv"
    lines = ev_path.read_text(encoding="utf-8").splitlines()
    lines[1] = lines[1] + ",unexpected_extra"
    ev_path.write_bytes(("\n".join(lines) + "\n").encode("utf-8"))

    contract = json.loads(CONTRACT_PATH.read_text(encoding="utf-8"))
    headers, rows = v._load_clean_csv(ev_path)
    direct_errors: list[str] = []
    assert (
        v._validate_entity_schema(
            "events", contract["entities"]["events"], headers, rows, direct_errors
        )
        is False
    )
    assert any("row 1: extra column(s) exceeding header" in e for e in direct_errors)

    errors, _ = v.validate_all(data_dir=tmp_clean)
    assert any("row 1: extra column(s) exceeding header" in e for e in errors)
    assert v.main(["--data-dir", str(tmp_clean)]) == 1


def test_validator_rejects_multiple_missing_columns_without_crash(tmp_path: Path):
    v = _load_validator()
    tmp_clean = tmp_path / "clean"
    shutil.copytree(CLEAN_DIR, tmp_clean)

    ev_path = tmp_clean / "events_clean.csv"
    lines = ev_path.read_text(encoding="utf-8").splitlines()
    lines[1] = ",".join(lines[1].split(",")[:3])
    ev_path.write_bytes(("\n".join(lines) + "\n").encode("utf-8"))

    errors, _ = v.validate_all(data_dir=tmp_clean)
    for missing_col in ("scheduled_at", "target_participants", "status", "created_at"):
        assert any(f"row 1: missing column {missing_col}" in e for e in errors)
    assert v.main(["--data-dir", str(tmp_clean)]) == 1
