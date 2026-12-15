"""Tests verifying scripts/clean_data.py determinism, timestamp preservation, and anomaly handling."""

from __future__ import annotations

import csv
import hashlib
import importlib.util
import re
import shutil
from datetime import datetime
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
RAW_SRC_DIR = REPO_ROOT / "data" / "raw"
EXPECTED_CLEAN_FILES = {
    "events_clean.csv",
    "registrations_clean.csv",
    "attendances_clean.csv",
    "feedbacks_clean.csv",
    "cleaning_log.csv",
}


def _load_clean_module():
    spec = importlib.util.spec_from_file_location(
        "clean_data", REPO_ROOT / "scripts" / "clean_data.py"
    )
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _copy_raw_dir(tmp_path: Path, name: str = "raw") -> Path:
    dst = tmp_path / name
    shutil.copytree(RAW_SRC_DIR, dst)
    return dst


def _read_csv_rows(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def _append_csv_rows(path: Path, new_rows: list[dict[str, str]]) -> None:
    with path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        fieldnames = list(reader.fieldnames or [])
        rows = list(reader)
    rows.extend(new_rows)
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def test_clean_data_two_runs_are_byte_identical(tmp_path: Path, monkeypatch) -> None:
    cd = _load_clean_module()
    raw_dir = _copy_raw_dir(tmp_path)
    run_1 = tmp_path / "run_1"
    run_2 = tmp_path / "run_2"
    run_1.mkdir()
    run_2.mkdir()

    monkeypatch.setattr(cd, "RAW_DIR", str(raw_dir))

    monkeypatch.setattr(cd, "CLEAN_DIR", str(run_1))
    cd.run_cleaning_pipeline()

    monkeypatch.setattr(cd, "CLEAN_DIR", str(run_2))
    cd.run_cleaning_pipeline()

    files_1 = {p.name for p in run_1.iterdir()}
    files_2 = {p.name for p in run_2.iterdir()}
    assert files_1 == EXPECTED_CLEAN_FILES
    assert files_2 == EXPECTED_CLEAN_FILES

    for fname in sorted(EXPECTED_CLEAN_FILES):
        b1 = (run_1 / fname).read_bytes()
        b2 = (run_2 / fname).read_bytes()
        assert b"\r\n" not in b1, f"CRLF found in {fname}"
        assert b1 == b2, f"Byte mismatch across runs for {fname}"
        assert hashlib.sha256(b1).hexdigest() == hashlib.sha256(b2).hexdigest()


def test_clean_data_preserves_original_source_timestamps_and_fallback_is_explicit(
    tmp_path: Path, monkeypatch
) -> None:
    cd = _load_clean_module()

    # Fallback and explicit timestamp resolution
    assert cd.resolve_log_timestamp(cd.DEFAULT_LOG_TIMESTAMP) == "2026-11-28T02:11:12Z"
    assert cd.resolve_log_timestamp("2026-12-01T00:00:00Z") == "2026-12-01T00:00:00Z"
    now_ts = cd.resolve_log_timestamp("now")
    assert re.fullmatch(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z", now_ts)
    datetime.strptime(now_ts, "%Y-%m-%dT%H:%M:%SZ")

    raw_dir = _copy_raw_dir(tmp_path)
    out_default = tmp_path / "out_default"
    out_custom = tmp_path / "out_custom"
    out_default.mkdir()
    out_custom.mkdir()
    custom_ts = "2026-12-31T23:59:59Z"

    monkeypatch.setattr(cd, "RAW_DIR", str(raw_dir))

    monkeypatch.setattr(cd, "CLEAN_DIR", str(out_default))
    cd.run_cleaning_pipeline()

    monkeypatch.setattr(cd, "CLEAN_DIR", str(out_custom))
    cd.run_cleaning_pipeline(log_timestamp=custom_ts)

    raw_events = {r["event_id"]: r for r in _read_csv_rows(raw_dir / "events_raw.csv")}
    raw_regs = {r["registration_id"]: r for r in _read_csv_rows(raw_dir / "registrations_raw.csv")}
    raw_atts = {r["attendance_id"]: r for r in _read_csv_rows(raw_dir / "attendances_raw.csv")}
    raw_fdbs = {r["feedback_id"]: r for r in _read_csv_rows(raw_dir / "feedbacks_raw.csv")}

    # Source timestamps remain untouched by DEFAULT_LOG_TIMESTAMP or custom log_timestamp
    for out_dir in (out_default, out_custom):
        for ev in _read_csv_rows(out_dir / "events_clean.csv"):
            src = raw_events[ev["event_id"]]
            assert ev["scheduled_at"] == src["scheduled_at"].strip()
            assert ev["created_at"] == src["created_at"].strip()
            assert ev["created_at"] not in {cd.DEFAULT_LOG_TIMESTAMP, custom_ts}

        for reg in _read_csv_rows(out_dir / "registrations_clean.csv"):
            src = raw_regs[reg["registration_id"]]
            assert reg["registered_at"] == src["registered_at"].strip()
            assert reg["registered_at"] not in {cd.DEFAULT_LOG_TIMESTAMP, custom_ts}

        for att in _read_csv_rows(out_dir / "attendances_clean.csv"):
            src = raw_atts[att["attendance_id"]]
            if att["is_attended"] == "true" and src["attended_at"].strip():
                assert att["attended_at"] == src["attended_at"].strip()

        for fdb in _read_csv_rows(out_dir / "feedbacks_clean.csv"):
            src = raw_fdbs[fdb["feedback_id"]]
            assert fdb["submitted_at"] == src["submitted_at"].strip()
            assert fdb["submitted_at"] not in {cd.DEFAULT_LOG_TIMESTAMP, custom_ts}

    default_logs = _read_csv_rows(out_default / "cleaning_log.csv")
    custom_logs = _read_csv_rows(out_custom / "cleaning_log.csv")
    assert default_logs and custom_logs
    assert {r["timestamp"] for r in default_logs} == {cd.DEFAULT_LOG_TIMESTAMP}
    assert {r["timestamp"] for r in custom_logs} == {custom_ts}


def test_clean_data_handles_duplicates_and_missing_values(tmp_path: Path, monkeypatch) -> None:
    cd = _load_clean_module()
    raw_dir = _copy_raw_dir(tmp_path)
    out_dir = tmp_path / "out_anomalies"
    out_dir.mkdir()

    # 1. Duplicate primary key + event with missing location_name and target_participants
    base_event = _read_csv_rows(raw_dir / "events_raw.csv")[0]
    dup_event = dict(base_event)
    dup_event["title"] = "Duplicate Title Should Be Dropped"
    imputed_event = {
        "event_id": "EVT-20990101-999",
        "title": "Workshop Pengolahan Rempah",
        "theme": "eat",
        "scheduled_at": "2025-12-01T09:00:00Z",
        "location_type": "javara_store_kemang",
        "location_name": "",
        "collaborator": "Mandiri (Javara)",
        "target_participants": "",
        "status": "completed",
        "created_at": "2025-11-15T08:00:00Z",
    }
    _append_csv_rows(raw_dir / "events_raw.csv", [dup_event, imputed_event])

    # 2. Missing user_contact (must be dropped) + missing user_name (must be reconstructed)
    _append_csv_rows(
        raw_dir / "registrations_raw.csv",
        [
            {
                "registration_id": "REG-20990101-9991",
                "event_id": "EVT-20990101-999",
                "user_name": "Tanpa Kontak",
                "user_contact": "   ",
                "telegram_chat_id": "",
                "registered_at": "2025-11-20T10:00:00Z",
            },
            {
                "registration_id": "REG-20990101-9992",
                "event_id": "EVT-20990101-999",
                "user_name": "",
                "user_contact": "siti.rahma99@example.com",
                "telegram_chat_id": "",
                "registered_at": "2025-11-21T10:00:00Z",
            },
        ],
    )

    # 3. Attendance + feedback with missing feedback_text (must be dropped)
    _append_csv_rows(
        raw_dir / "attendances_raw.csv",
        [
            {
                "attendance_id": "ATT-20990101-9991",
                "registration_id": "REG-20990101-9992",
                "event_id": "EVT-20990101-999",
                "is_attended": "true",
                "attended_at": "2025-12-01T09:10:00Z",
            }
        ],
    )
    _append_csv_rows(
        raw_dir / "feedbacks_raw.csv",
        [
            {
                "feedback_id": "FDB-20990101-9991",
                "registration_id": "REG-20990101-9992",
                "event_id": "EVT-20990101-999",
                "feedback_text": "   ",
                "sentiment": "positive",
                "confidence": "0.9000",
                "submitted_at": "2025-12-01T14:00:00Z",
            }
        ],
    )

    monkeypatch.setattr(cd, "RAW_DIR", str(raw_dir))
    monkeypatch.setattr(cd, "CLEAN_DIR", str(out_dir))
    cd.run_cleaning_pipeline()

    events_clean = _read_csv_rows(out_dir / "events_clean.csv")
    events_by_id = {r["event_id"]: r for r in events_clean}
    assert sum(1 for r in events_clean if r["event_id"] == base_event["event_id"]) == 1
    assert events_by_id[base_event["event_id"]]["title"] == base_event["title"].strip()
    assert events_by_id["EVT-20990101-999"]["location_name"] == cd.KEMANG_DEFAULT_NAME
    assert int(events_by_id["EVT-20990101-999"]["target_participants"]) >= 1

    regs_by_id = {
        r["registration_id"]: r for r in _read_csv_rows(out_dir / "registrations_clean.csv")
    }
    assert "REG-20990101-9991" not in regs_by_id
    assert regs_by_id["REG-20990101-9992"]["user_name"] == "Siti Rahma"

    fdbs_by_id = {r["feedback_id"]: r for r in _read_csv_rows(out_dir / "feedbacks_clean.csv")}
    assert "FDB-20990101-9991" not in fdbs_by_id

    logs = _read_csv_rows(out_dir / "cleaning_log.csv")
    recorded = {(r["record_id"], r["anomaly_type"]) for r in logs}
    assert (base_event["event_id"], "Duplicate Primary Key") in recorded
    assert ("EVT-20990101-999", "Missing Location Name") in recorded
    assert ("EVT-20990101-999", "Missing Target Participants") in recorded
    assert ("REG-20990101-9991", "Missing Required Contact") in recorded
    assert ("REG-20990101-9992", "Missing User Name") in recorded
    assert ("FDB-20990101-9991", "Missing or Invalid Feedback Text") in recorded


def test_clean_data_normalizes_nonstandard_location_names(tmp_path: Path, monkeypatch) -> None:
    cd = _load_clean_module()

    # Unit checks for location_type canonicalization rules
    assert cd.normalize_location_type("kemang", "Store") == "javara_store_kemang"
    assert cd.normalize_location_type("  Javara Store Kemang ", "Flagship") == "javara_store_kemang"
    assert cd.normalize_location_type("Lokasi Mitra", "Kafe Partner") == "partner_location"
    assert cd.normalize_location_type("  Partner_Location  ", "Studio") == "partner_location"
    assert cd.normalize_location_type("", "Javara Flagship Store Kemang") == "javara_store_kemang"

    raw_dir = _copy_raw_dir(tmp_path)
    out_dir = tmp_path / "out_locations"
    out_dir.mkdir()

    _append_csv_rows(
        raw_dir / "events_raw.csv",
        [
            {
                "event_id": "EVT-20990201-001",
                "title": "Kelas Pangan Lokal",
                "theme": "learn",
                "scheduled_at": "2025-12-05T09:00:00Z",
                "location_type": "  kemang  ",
                "location_name": "",
                "collaborator": "Mandiri (Javara)",
                "target_participants": "30",
                "status": "completed",
                "created_at": "2025-11-20T08:00:00Z",
            },
            {
                "event_id": "EVT-20990201-002",
                "title": "Workshop Fermentasi",
                "theme": "workshop_tasting",
                "scheduled_at": "2025-12-06T09:00:00Z",
                "location_type": "Javara Kemang",
                "location_name": "Javara Flagship Store, Jl. Kemang Raya No. 55, Jakarta Selatan",
                "collaborator": "Mandiri (Javara)",
                "target_participants": "25",
                "status": "completed",
                "created_at": "2025-11-21T08:00:00Z",
            },
            {
                "event_id": "EVT-20990201-003",
                "title": "Kolaborasi Artisan",
                "theme": "artisan_collab",
                "scheduled_at": "2025-12-07T09:00:00Z",
                "location_type": "Lokasi Mitra",
                "location_name": "",
                "collaborator": "Mitra Pangan Nusantara",
                "target_participants": "35",
                "status": "completed",
                "created_at": "2025-11-22T08:00:00Z",
            },
        ],
    )

    monkeypatch.setattr(cd, "RAW_DIR", str(raw_dir))
    monkeypatch.setattr(cd, "CLEAN_DIR", str(out_dir))
    cd.run_cleaning_pipeline()

    events_clean = _read_csv_rows(out_dir / "events_clean.csv")
    events_by_id = {r["event_id"]: r for r in events_clean}
    assert all(
        r["location_type"] in {"javara_store_kemang", "partner_location"} for r in events_clean
    )
    assert all(bool(r["location_name"]) for r in events_clean)

    assert events_by_id["EVT-20990201-001"]["location_type"] == "javara_store_kemang"
    assert events_by_id["EVT-20990201-001"]["location_name"] == cd.KEMANG_DEFAULT_NAME
    assert events_by_id["EVT-20990201-002"]["location_type"] == "javara_store_kemang"
    assert events_by_id["EVT-20990201-003"]["location_type"] == "partner_location"
    assert events_by_id["EVT-20990201-003"]["location_name"] == "Lokasi Mitra Terverifikasi Javara"

    logs = _read_csv_rows(out_dir / "cleaning_log.csv")
    recorded = {(r["record_id"], r["anomaly_type"]) for r in logs}
    assert ("EVT-20990201-001", "Inconsistent Location Category") in recorded
    assert ("EVT-20990201-002", "Inconsistent Location Category") in recorded
    assert ("EVT-20990201-003", "Inconsistent Location Category") in recorded
