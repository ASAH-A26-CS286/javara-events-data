"""Validator Kontrak Data Sintetis v1.2.0 terhadap berkas bersih di data/clean/.

Memvalidasi header, jumlah kolom (28), tipe/format, nilai enum, keunikan Primary Key,
konsistensi relasi Foreign Key (0 orphan, 0 event hadir > pendaftar), dan akurasi
5 metrik bisnis rasio 0-1 (4 desimal) berdasarkan contracts/data_contract.json.

Catatan baseline metrik: `EXPECTED_METRICS` adalah baseline regression check untuk
snapshot EDA sintetis kontrak v1.2.0 (mengecualikan event berstatus `cancelled` pada
attendance/no-show rate), terpisah dari rumus dashboard live backend yang memfilter
event berstatus `completed`.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
from datetime import datetime
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CONTRACT_PATH = REPO_ROOT / "contracts" / "data_contract.json"
DEFAULT_DATA_DIR = REPO_ROOT / "data" / "clean"

REGEX_PATTERNS = {
    "EVT-YYYYMMDD-XXX": re.compile(r"^EVT-\d{8}-\d{3}$"),
    "REG-YYYYMMDD-XXXX": re.compile(r"^REG-\d{8}-\d{4}$"),
    "ATT-YYYYMMDD-XXXX": re.compile(r"^ATT-\d{8}-\d{4}$"),
    "FDB-YYYYMMDD-XXXX": re.compile(r"^FDB-\d{8}-\d{4}$"),
}

# Baseline regression check untuk snapshot EDA sintetis kontrak v1.2.0
# (attendance/no-show rate mengecualikan event `cancelled`).
# Berbeda dari rumus dashboard live backend terbaru yang memfilter `status == completed`.
EXPECTED_METRICS = {
    "fill_rate": 0.9186,
    "attendance_rate": 0.8086,
    "achievement_rate": 0.7340,
    "no_show_rate": 0.1914,
    "positive_feedback_rate": 0.8284,
}


def parse_iso_utc(value: str) -> datetime | None:
    """Parse ISO 8601 UTC string with optional milliseconds."""
    for fmt in ("%Y-%m-%dT%H:%M:%SZ", "%Y-%m-%dT%H:%M:%S.%fZ"):
        try:
            return datetime.strptime(value, fmt)
        except ValueError:
            continue
    return None


def compute_fill_rate(total_registrations: int, target_participants: int) -> float | None:
    """Compute fill_rate rounded to 4 decimals, or None if target <= 0."""
    if target_participants <= 0:
        return None
    return round(total_registrations / target_participants, 4)


def compute_attendance_rate(
    non_cancelled_attended: int, non_cancelled_registrations: int
) -> float | None:
    """Compute attendance_rate rounded to 4 decimals, or None if registrations <= 0."""
    if non_cancelled_registrations <= 0:
        return None
    return round(non_cancelled_attended / non_cancelled_registrations, 4)


def compute_achievement_rate(total_attended: int, target_participants: int) -> float | None:
    """Compute achievement_rate rounded to 4 decimals, or None if target <= 0."""
    if target_participants <= 0:
        return None
    return round(total_attended / target_participants, 4)


def compute_no_show_rate(
    non_cancelled_attended: int, non_cancelled_registrations: int
) -> float | None:
    """Compute no_show_rate = 1 - attendance_rate rounded to 4 decimals."""
    att_rate = compute_attendance_rate(non_cancelled_attended, non_cancelled_registrations)
    if att_rate is None:
        return None
    return round(1.0 - att_rate, 4)


def compute_positive_feedback_rate(
    positive_feedbacks: int, total_feedbacks: int, unclassified_feedbacks: int
) -> float | None:
    """Compute positive_feedback_rate excluding unclassified rows from denominator."""
    classified = total_feedbacks - unclassified_feedbacks
    if classified <= 0:
        return None
    return round(positive_feedbacks / classified, 4)


def compute_contract_metrics(
    events: list[dict[str, str]],
    regs: list[dict[str, str]],
    atts: list[dict[str, str]],
    fdbs: list[dict[str, str]],
) -> dict[str, float | None]:
    """Compute pooled 5 business metrics from clean CSV row lists."""
    cancelled_eids = {ev["event_id"] for ev in events if ev["status"] == "cancelled"}
    total_target = sum(int(ev["target_participants"]) for ev in events)
    total_regs = len(regs)
    non_cancelled_regs = sum(1 for r in regs if r["event_id"] not in cancelled_eids)
    total_attended = sum(1 for a in atts if a["is_attended"] == "true")
    non_cancelled_attended = sum(
        1 for a in atts if a["is_attended"] == "true" and a["event_id"] not in cancelled_eids
    )
    pos_fdb = sum(1 for f in fdbs if f["sentiment"] == "positive")
    unc_fdb = sum(1 for f in fdbs if not f["sentiment"])

    return {
        "fill_rate": compute_fill_rate(total_regs, total_target),
        "attendance_rate": compute_attendance_rate(non_cancelled_attended, non_cancelled_regs),
        "achievement_rate": compute_achievement_rate(total_attended, total_target),
        "no_show_rate": compute_no_show_rate(non_cancelled_attended, non_cancelled_regs),
        "positive_feedback_rate": compute_positive_feedback_rate(pos_fdb, len(fdbs), unc_fdb),
    }


def _load_clean_csv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        return list(reader.fieldnames or []), list(reader)


def _validate_entity_schema(
    entity_name: str,
    spec: dict[str, object],
    headers: list[str],
    rows: list[dict[str, str]],
    errors: list[str],
) -> bool:
    cols: list[dict[str, object]] = spec["columns"]  # type: ignore[assignment]
    expected_headers = [str(c["name"]) for c in cols]
    if headers != expected_headers:
        errors.append(f"{entity_name}: header mismatch: {headers} != {expected_headers}")
        return False

    pk_col = str(spec["primary_key"])
    seen_pk: set[str] = set()
    has_row_shape_error = False

    for idx, row in enumerate(rows, start=1):
        if None in row and row.get(None) is not None:  # type: ignore[call-overload]
            errors.append(
                f"{entity_name} row {idx}: extra column(s) exceeding header ({row.get(None)!r})"  # type: ignore[call-overload]
            )
            has_row_shape_error = True

        pk_val = row.get(pk_col)
        if pk_val is not None:
            if pk_val in seen_pk:
                errors.append(f"{entity_name}: duplicate PK {pk_val!r} at row {idx}")
            seen_pk.add(pk_val)

        for col_spec in cols:
            cname = str(col_spec["name"])
            val = row.get(cname)
            if val is None:
                errors.append(f"{entity_name} row {idx}: missing column {cname}")
                has_row_shape_error = True
                continue
            nullable = bool(col_spec.get("nullable", False))
            if val == "":
                if not nullable:
                    errors.append(f"{entity_name} row {idx}: required column {cname} is empty")
                continue

            ctype = str(col_spec["type"])
            if ctype == "enum":
                allowed = set(col_spec["values"])  # type: ignore[arg-type]
                if val not in allowed:
                    errors.append(
                        f"{entity_name} row {idx}: invalid enum {cname}={val!r} (expected {sorted(allowed)})"
                    )
            elif ctype == "timestamp":
                if parse_iso_utc(val) is None:
                    errors.append(f"{entity_name} row {idx}: invalid timestamp {cname}={val!r}")
            elif ctype == "integer":
                try:
                    ival = int(val)
                except ValueError:
                    errors.append(f"{entity_name} row {idx}: non-integer {cname}={val!r}")
                    continue
                if "min" in col_spec and ival < int(col_spec["min"]):  # type: ignore[arg-type]
                    errors.append(f"{entity_name} row {idx}: {cname}={ival} < min")
            elif ctype == "float":
                try:
                    fval = float(val)
                except ValueError:
                    errors.append(f"{entity_name} row {idx}: non-float {cname}={val!r}")
                    continue
                min_v = float(col_spec.get("min", float("-inf")))  # type: ignore[arg-type]
                max_v = float(col_spec.get("max", float("inf")))  # type: ignore[arg-type]
                if not (min_v <= fval <= max_v):
                    errors.append(
                        f"{entity_name} row {idx}: {cname}={fval} out of [{min_v}, {max_v}]"
                    )
            elif ctype == "boolean":
                if val not in {"true", "false"}:
                    errors.append(f"{entity_name} row {idx}: invalid boolean {cname}={val!r}")
            elif ctype == "string":
                fmt = col_spec.get("format")
                if (
                    isinstance(fmt, str)
                    and fmt in REGEX_PATTERNS
                    and not REGEX_PATTERNS[fmt].match(val)
                ):
                    errors.append(f"{entity_name} row {idx}: {cname}={val!r} fails pattern {fmt}")
                if "min_length" in col_spec and len(val.strip()) < int(col_spec["min_length"]):  # type: ignore[arg-type]
                    errors.append(f"{entity_name} row {idx}: {cname} shorter than min_length")
                if "max_length" in col_spec and len(val) > int(col_spec["max_length"]):  # type: ignore[arg-type]
                    errors.append(f"{entity_name} row {idx}: {cname} exceeds max_length")

    return not has_row_shape_error


def _validate_relational_integrity(
    events: list[dict[str, str]],
    regs: list[dict[str, str]],
    atts: list[dict[str, str]],
    fdbs: list[dict[str, str]],
    errors: list[str],
) -> None:
    event_map = {ev["event_id"]: ev for ev in events}
    reg_map = {r["registration_id"]: r for r in regs}
    att_by_reg = {a["registration_id"]: a for a in atts}

    seen_rsvp: set[tuple[str, str]] = set()
    reg_counts: dict[str, int] = {}
    for idx, r in enumerate(regs, start=1):
        eid = r["event_id"]
        if eid not in event_map:
            errors.append(f"registrations row {idx}: orphan event_id {eid!r}")
            continue
        ev = event_map[eid]
        if ev["status"] == "draft":
            errors.append(f"registrations row {idx}: registration on draft event {eid!r}")
        r_dt = parse_iso_utc(r["registered_at"])
        e_dt = parse_iso_utc(ev["scheduled_at"])
        if r_dt and e_dt and r_dt > e_dt:
            errors.append(f"registrations row {idx}: registered_at > scheduled_at for {eid}")
        pair = (eid, r["user_contact"])
        if pair in seen_rsvp:
            errors.append(f"registrations row {idx}: duplicate RSVP {pair}")
        seen_rsvp.add(pair)
        reg_counts[eid] = reg_counts.get(eid, 0) + 1

    att_counts: dict[str, int] = {}
    seen_att_reg: set[str] = set()
    for idx, a in enumerate(atts, start=1):
        rid = a["registration_id"]
        eid = a["event_id"]
        if rid in seen_att_reg:
            errors.append(f"attendances row {idx}: duplicate 1:1 registration_id {rid!r}")
        seen_att_reg.add(rid)
        if rid not in reg_map:
            errors.append(f"attendances row {idx}: orphan registration_id {rid!r}")
            continue
        if reg_map[rid]["event_id"] != eid:
            errors.append(f"attendances row {idx}: event_id mismatch for {rid!r}")
        if eid in event_map and event_map[eid]["status"] not in {"ongoing", "completed"}:
            errors.append(f"attendances row {idx}: invalid event status for {eid!r}")
        if a["is_attended"] == "true" and not a["attended_at"]:
            errors.append(f"attendances row {idx}: missing attended_at while is_attended=true")
        if a["is_attended"] == "false" and a["attended_at"] != "":
            errors.append(f"attendances row {idx}: non-empty attended_at while is_attended=false")
        att_counts[eid] = att_counts.get(eid, 0) + 1

    for eid, n_att in att_counts.items():
        if n_att > reg_counts.get(eid, 0):
            errors.append(
                f"attendances: hadir > pendaftar on {eid} ({n_att} > {reg_counts.get(eid, 0)})"
            )

    seen_fdb_reg: set[str] = set()
    for idx, fdb in enumerate(fdbs, start=1):
        rid = fdb["registration_id"]
        eid = fdb["event_id"]
        if rid in seen_fdb_reg:
            errors.append(f"feedbacks row {idx}: duplicate 1:1 registration_id {rid!r}")
        seen_fdb_reg.add(rid)
        att = att_by_reg.get(rid)
        if att is None or att["is_attended"] != "true":
            errors.append(f"feedbacks row {idx}: unauthorized feedback for {rid!r}")
        if rid in reg_map and reg_map[rid]["event_id"] != eid:
            errors.append(f"feedbacks row {idx}: event_id mismatch for {rid!r}")
        if eid in event_map and event_map[eid]["status"] != "completed":
            errors.append(f"feedbacks row {idx}: feedback on non-completed event {eid!r}")
        has_sent = fdb["sentiment"] != ""
        has_conf = fdb["confidence"] != ""
        if has_sent != has_conf:
            errors.append(f"feedbacks row {idx}: inconsistent sentiment/confidence pair")


def validate_all(
    data_dir: Path | None = None,
    contract_path: Path | None = None,
    *,
    check_expected_metrics: bool = True,
) -> tuple[list[str], dict[str, object]]:
    """Run full data contract validation and return (errors, summary)."""
    c_path = contract_path or DEFAULT_CONTRACT_PATH
    d_dir = data_dir or DEFAULT_DATA_DIR
    contract = json.loads(c_path.read_text(encoding="utf-8"))
    entities: dict[str, dict[str, object]] = contract["entities"]

    total_cols = sum(len(spec["columns"]) for spec in entities.values())  # type: ignore[arg-type]
    errors: list[str] = []
    if total_cols != 28:
        errors.append(f"contract total columns must be 28, found {total_cols}")

    loaded: dict[str, list[dict[str, str]]] = {}
    schema_ready: set[str] = set()
    for entity_name, filename in (
        ("events", "events_clean.csv"),
        ("registrations", "registrations_clean.csv"),
        ("attendances", "attendances_clean.csv"),
        ("feedbacks", "feedbacks_clean.csv"),
    ):
        csv_path = d_dir / filename
        if not csv_path.is_file():
            errors.append(f"Missing clean CSV: {csv_path}")
            loaded[entity_name] = []
            continue
        headers, rows = _load_clean_csv(csv_path)
        loaded[entity_name] = rows
        if _validate_entity_schema(entity_name, entities[entity_name], headers, rows, errors):
            schema_ready.add(entity_name)
            if len(rows) == 0:
                errors.append(f"{filename}: dataset is empty (0 rows)")

    events = loaded["events"]
    regs = loaded["registrations"]
    atts = loaded["attendances"]
    fdbs = loaded["feedbacks"]

    if len(schema_ready) == 4:
        _validate_relational_integrity(events, regs, atts, fdbs, errors)

    if len(schema_ready) == 4 and not errors and all((events, regs, atts, fdbs)):
        metrics = compute_contract_metrics(events, regs, atts, fdbs)
        if check_expected_metrics:
            for k, expected_val in EXPECTED_METRICS.items():
                if metrics[k] != expected_val:
                    errors.append(f"metric {k} mismatch: got {metrics[k]}, expected {expected_val}")
    else:
        metrics = {}

    summary: dict[str, object] = {
        "contract_version": contract.get("version"),
        "row_counts": {k: len(v) for k, v in loaded.items()},
        "metrics": metrics,
        "error_count": len(errors),
    }
    return errors, summary


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint returning exit code 0 on clean pass, 1 on violations."""
    parser = argparse.ArgumentParser(description="Validate clean CSVs against data_contract.json")
    parser.add_argument("--data-dir", type=Path, default=DEFAULT_DATA_DIR)
    parser.add_argument("--contract", type=Path, default=DEFAULT_CONTRACT_PATH)
    args = parser.parse_args(argv)

    errors, summary = validate_all(data_dir=args.data_dir, contract_path=args.contract)
    print(f"Contract Version : v{summary['contract_version']}")
    print(f"Row Counts       : {summary['row_counts']}")
    print(f"Metrics (0-1)    : {summary['metrics']}")
    if errors:
        print(f"VALIDATION FAILED ({len(errors)} error(s)):")
        for err in errors[:20]:
            print(f"  - {err}")
        return 1
    print("VALIDATION PASSED: 0 contract violations.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
