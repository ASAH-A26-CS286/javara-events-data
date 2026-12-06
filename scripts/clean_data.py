"""
Script Pembersihan Data (Data Cleaning) dan Pencatatan Log - WBS 5.2.2
Proyek: Javara Event Management & AI-Powered Promotional Content
Tim: A26-CS286
Penanggung Jawab: Krisna Indra Sakti Wibowo Nugroho (DS002B6Y1898) - Data Science Specialist
Versi Kontrak: v1.2.0 (Selaras Kontrak API v1.2-draft & Prisma ORM)
"""

import argparse
import csv
import os
import re
import statistics
from datetime import UTC, datetime

DEFAULT_LOG_TIMESTAMP = "2026-11-28T02:11:12Z"

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR = os.path.join(BASE_DIR, "data", "raw")
CLEAN_DIR = os.path.join(BASE_DIR, "data", "clean")
os.makedirs(CLEAN_DIR, exist_ok=True)

KEMANG_DEFAULT_NAME = "Javara Flagship Store, Jl. Kemang Raya No. 55, Jakarta Selatan"

THEME_CANONICAL_MAP = {
    "shop": "shop",
    "eat": "eat",
    "learn": "learn",
    "artisan_collab": "artisan_collab",
    "artisan collab": "artisan_collab",
    "workshop_tasting": "workshop_tasting",
    "workshop tasting": "workshop_tasting",
}


def load_csv(filename):
    filepath = os.path.join(RAW_DIR, filename)
    with open(filepath, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return reader.fieldnames, list(reader)


def save_csv(filepath, fieldnames, data):
    with open(filepath, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        writer.writerows(data)
    print(f"   -> Berhasil menyimpan {len(data):>6} baris ke {os.path.basename(filepath)}")


def reconstruct_name_from_email(email_str):
    local_part = email_str.split("@")[0]
    cleaned = re.sub(r"(\.alt\d+|\d+)$", "", local_part)
    parts = [p.capitalize() for p in re.split(r"[._]+", cleaned) if p]
    candidate = " ".join(parts).strip()
    return candidate if len(candidate) >= 3 else "Peserta Javara"


def normalize_location_type(loc_raw, loc_name):
    low = loc_raw.strip().lower()
    if low in ("javara_store_kemang", "javara store kemang", "javara kemang") or "kemang" in low:
        return "javara_store_kemang"
    if (
        low in ("partner_location", "lokasi_mitra", "lokasi mitra", "mitra cafe")
        or "mitra" in low
        or "partner" in low
    ):
        return "partner_location"
    if "flagship store" in loc_name.lower() or "kemang raya no. 55" in loc_name.lower():
        return "javara_store_kemang"
    return "partner_location"


def normalize_sentiment(sent_raw):
    low = sent_raw.strip().lower()
    if low in ("positive", "positif"):
        return "positive"
    if low in ("negative", "negatif"):
        return "negative"
    if low == "":
        return ""
    return None


def resolve_log_timestamp(timestamp_arg: str) -> str:
    """Resolve deterministic log timestamp by default, or live UTC time if 'now' is requested."""
    if timestamp_arg == "now":
        return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    return timestamp_arg


def run_cleaning_pipeline(log_timestamp: str = DEFAULT_LOG_TIMESTAMP):
    print("=" * 78)
    print("MENJALANKAN PIPELINE PEMBERSIHAN DATA (DATA CLEANING) - WBS 5.2.2")
    print("Penanggung Jawab: Krisna Indra Sakti Wibowo Nugroho (DS002B6Y1898)")
    print("Versi Kontrak: v1.2.0")
    print("=" * 78)

    cleaning_logs = []
    log_counter = 1
    current_timestamp = resolve_log_timestamp(log_timestamp)

    def add_log(
        table_name,
        record_id,
        column_name,
        anomaly_type,
        action_taken,
        affected_rows,
        justification,
        old_val,
        new_val,
    ):
        nonlocal log_counter
        cleaning_logs.append(
            {
                "log_id": f"LOG-{log_counter:04d}",
                "timestamp": current_timestamp,
                "table_name": table_name,
                "record_id": record_id,
                "column_name": column_name,
                "anomaly_type": anomaly_type,
                "action_taken": action_taken,
                "affected_rows": str(affected_rows),
                "business_justification": justification,
                "old_value": str(old_val),
                "new_value": str(new_val),
            }
        )
        log_counter += 1

    # ---------------------------------------------------------
    # 1. PEMBERSIHAN TABEL: EVENTS
    # ---------------------------------------------------------
    print("\n1. Membersihkan tabel events...")
    headers_ev, raw_events = load_csv("events_raw.csv")
    clean_events = []
    seen_event_ids = set()

    # Hitung median target_participants per theme (dari baris valid) secara deterministik
    theme_targets = {}
    for ev in raw_events:
        raw_t = THEME_CANONICAL_MAP.get(
            ev["theme"].strip().lower().replace("_", " "), ev["theme"].strip().lower()
        )
        raw_tp = ev["target_participants"].strip()
        if raw_tp.isdigit() and int(raw_tp) >= 1 and raw_t in THEME_CANONICAL_MAP.values():
            theme_targets.setdefault(raw_t, []).append(int(raw_tp))
    theme_medians = {t: max(1, round(statistics.median(vals))) for t, vals in theme_targets.items()}
    global_median = 30

    for ev in raw_events:
        raw_loc_orig = ev["location_type"]
        raw_theme_orig = ev["theme"]
        ev = {k: (v.strip() if isinstance(v, str) else v) for k, v in ev.items()}
        eid = ev["event_id"]

        # Guard 1: Deduplikasi PK
        if eid in seen_event_ids:
            add_log(
                table_name="events",
                record_id=eid,
                column_name="event_id",
                anomaly_type="Duplicate Primary Key",
                action_taken="Drop duplicate event record (keep first)",
                affected_rows=1,
                justification="Menjaga integritas keunikan Primary Key tabel events",
                old_val=f"event_id={eid}, title={ev['title'][:30]}",
                new_val="DROPPED",
            )
            continue
        seen_event_ids.add(eid)

        # Guard 2: Standardisasi location_type
        norm_loc = normalize_location_type(raw_loc_orig, ev["location_name"])
        if raw_loc_orig != norm_loc:
            add_log(
                table_name="events",
                record_id=eid,
                column_name="location_type",
                anomaly_type="Inconsistent Location Category",
                action_taken=f"Standardize to {norm_loc}",
                affected_rows=1,
                justification="Menyeragamkan nilai enum snake_case sesuai Kontrak Data v1.2.0",
                old_val=raw_loc_orig,
                new_val=norm_loc,
            )
            ev["location_type"] = norm_loc

        # Guard 3: Standardisasi theme
        theme_key = raw_theme_orig.strip().lower()
        norm_theme = THEME_CANONICAL_MAP.get(
            theme_key, THEME_CANONICAL_MAP.get(theme_key.replace("_", " "), theme_key)
        )
        if raw_theme_orig != norm_theme:
            add_log(
                table_name="events",
                record_id=eid,
                column_name="theme",
                anomaly_type="Non-Standard Theme Format",
                action_taken=f"Standardize to {norm_theme}",
                affected_rows=1,
                justification="Menyeragamkan enum theme ke format snake_case Kontrak Data v1.2.0",
                old_val=raw_theme_orig,
                new_val=norm_theme,
            )
            ev["theme"] = norm_theme

        # Guard 4: Imputasi location_name kosong
        if not ev["location_name"]:
            imputed_name = (
                KEMANG_DEFAULT_NAME
                if ev["location_type"] == "javara_store_kemang"
                else "Lokasi Mitra Terverifikasi Javara"
            )
            add_log(
                table_name="events",
                record_id=eid,
                column_name="location_name",
                anomaly_type="Missing Location Name",
                action_taken="Impute location_name from canonical location_type",
                affected_rows=1,
                justification="Kolom wajib location_name diisi alamat resmi lokasi terkait",
                old_val="NULL",
                new_val=imputed_name,
            )
            ev["location_name"] = imputed_name

        # Guard 5: Imputasi target_participants kosong/tidak valid dengan median per theme
        tp_raw = ev["target_participants"]
        if not tp_raw or not tp_raw.isdigit() or int(tp_raw) < 1:
            imputed_tp = str(theme_medians.get(ev["theme"], global_median))
            add_log(
                table_name="events",
                record_id=eid,
                column_name="target_participants",
                anomaly_type="Missing Target Participants",
                action_taken="Impute with median target_participants per theme",
                affected_rows=1,
                justification="Menjaga target kapasitas >= 1 tanpa menghilangkan event historis",
                old_val=tp_raw or "NULL",
                new_val=imputed_tp,
            )
            ev["target_participants"] = imputed_tp

        clean_events.append(ev)

    # ---------------------------------------------------------
    # 2. PEMBERSIHAN TABEL: REGISTRATIONS
    # ---------------------------------------------------------
    print("2. Membersihkan tabel registrations...")
    headers_reg, raw_regs = load_csv("registrations_raw.csv")
    clean_regs = []
    seen_reg_ids = set()
    seen_event_contacts = set()
    dropped_reg_ids = set()
    valid_event_id_set = {e["event_id"] for e in clean_events}
    event_status_map = {e["event_id"]: e["status"] for e in clean_events}
    event_sched_map = {e["event_id"]: e["scheduled_at"] for e in clean_events}

    for reg in raw_regs:
        raw_contact_orig = reg["user_contact"]
        reg = {k: (v.strip() if isinstance(v, str) else v) for k, v in reg.items()}
        rid = reg["registration_id"]
        eid = reg["event_id"]
        norm_contact = reg["user_contact"].lower().strip()

        # Guard 1: Drop missing required user_contact
        if not norm_contact:
            dropped_reg_ids.add(rid)
            add_log(
                table_name="registrations",
                record_id=rid,
                column_name="user_contact",
                anomaly_type="Missing Required Contact",
                action_taken="Drop registration with empty user_contact",
                affected_rows=1,
                justification="Kontak pendaftar wajib ada dan unik per event, tidak dapat diimputasi",
                old_val="NULL",
                new_val="DROPPED",
            )
            continue

        # Guard 2: Referential integrity & aturan draft
        if eid not in valid_event_id_set or event_status_map.get(eid) == "draft":
            dropped_reg_ids.add(rid)
            add_log(
                table_name="registrations",
                record_id=rid,
                column_name="event_id",
                anomaly_type="Orphan or Draft Registration",
                action_taken="Drop registration referencing missing or draft event",
                affected_rows=1,
                justification="Event tidak ditemukan atau berstatus draft dilarang memiliki pendaftar",
                old_val=f"event_id={eid}",
                new_val="DROPPED",
            )
            continue

        # Guard 3: Deduplikasi Primary Key
        if rid in seen_reg_ids:
            add_log(
                table_name="registrations",
                record_id=rid,
                column_name="registration_id",
                anomaly_type="Duplicate Primary Key",
                action_taken="Drop duplicate registration record (keep first)",
                affected_rows=1,
                justification="Menjaga integritas keunikan Primary Key tabel registrations",
                old_val=f"registration_id={rid}, contact={norm_contact}",
                new_val="DROPPED",
            )
            continue
        seen_reg_ids.add(rid)

        # Guard 4: Pencegahan Dobel RSVP (event_id + user_contact)
        rsvp_key = (eid, norm_contact)
        if rsvp_key in seen_event_contacts:
            dropped_reg_ids.add(rid)
            add_log(
                table_name="registrations",
                record_id=rid,
                column_name="user_contact",
                anomaly_type="Duplicate RSVP on Same Event",
                action_taken="Drop duplicate registration for same user_contact on same event",
                affected_rows=1,
                justification="Menjamin 1 kontak peserta hanya terdaftar 1 kali per event",
                old_val=f"contact={raw_contact_orig}, event_id={eid}",
                new_val="DROPPED",
            )
            continue
        seen_event_contacts.add(rsvp_key)

        # Guard 5: Normalisasi format user_contact pada baris lolos
        if raw_contact_orig != norm_contact:
            add_log(
                table_name="registrations",
                record_id=rid,
                column_name="user_contact",
                anomaly_type="Unnormalized Contact",
                action_taken="Trim whitespace and lowercase user_contact",
                affected_rows=1,
                justification="Standardisasi format kontak untuk integritas pencocokan RSVP",
                old_val=raw_contact_orig,
                new_val=norm_contact,
            )
            reg["user_contact"] = norm_contact

        # Guard 6: Imputasi user_name kosong dari prefix email
        if not reg["user_name"]:
            reconstructed = reconstruct_name_from_email(norm_contact)
            add_log(
                table_name="registrations",
                record_id=rid,
                column_name="user_name",
                anomaly_type="Missing User Name",
                action_taken="Reconstruct user_name from email prefix",
                affected_rows=1,
                justification="Memulihkan kolom wajib user_name secara deterministik dari email pendaftar",
                old_val="NULL",
                new_val=reconstructed,
            )
            reg["user_name"] = reconstructed

        clean_regs.append(reg)

    # ---------------------------------------------------------
    # 3. PEMBERSIHAN TABEL: ATTENDANCES
    # ---------------------------------------------------------
    print("3. Membersihkan tabel attendances...")
    headers_att, raw_atts = load_csv("attendances_raw.csv")
    clean_atts = []
    seen_att_ids = set()
    seen_att_reg_ids = set()
    valid_reg_id_set = {r["registration_id"] for r in clean_regs}
    reg_event_map = {r["registration_id"]: r["event_id"] for r in clean_regs}

    for att in raw_atts:
        att = {k: (v.strip() if isinstance(v, str) else v) for k, v in att.items()}
        aid = att["attendance_id"]
        rid = att["registration_id"]
        eid = att["event_id"]

        # Guard 1: Referential integrity (Orphan & Cascade Orphan)
        if rid not in valid_reg_id_set:
            if rid in dropped_reg_ids:
                atype = "Cascade Orphan Attendance (Parent Registration Dropped)"
                justif = "Menghapus presensi yang tiket pendaftarannya tereliminasi saat cleaning"
            else:
                atype = "Orphan Attendance (Hadir > Pendaftar)"
                justif = (
                    "Menghilangkan presensi tanpa tiket sah yang memicu anomali hadir > pendaftar"
                )
            add_log(
                table_name="attendances",
                record_id=aid,
                column_name="registration_id",
                anomaly_type=atype,
                action_taken="Drop orphan attendance record",
                affected_rows=1,
                justification=justif,
                old_val=f"attendance_id={aid}, registration_id={rid}",
                new_val="DROPPED",
            )
            continue

        # Guard 2: Status event wajib completed atau ongoing
        if event_status_map.get(eid) in ("draft", "published", "cancelled"):
            add_log(
                table_name="attendances",
                record_id=aid,
                column_name="event_id",
                anomaly_type="Invalid Event Status for Attendance",
                action_taken="Drop attendance on draft/published/cancelled event",
                affected_rows=1,
                justification="Event belum berjalan atau dibatalkan tidak boleh memiliki presensi",
                old_val=f"event_id={eid}, status={event_status_map.get(eid)}",
                new_val="DROPPED",
            )
            continue

        # Guard 3: Deduplikasi PK
        if aid in seen_att_ids:
            add_log(
                table_name="attendances",
                record_id=aid,
                column_name="attendance_id",
                anomaly_type="Duplicate Primary Key",
                action_taken="Drop duplicate attendance record",
                affected_rows=1,
                justification="Menjaga keunikan Primary Key tabel attendances",
                old_val=aid,
                new_val="DROPPED",
            )
            continue
        seen_att_ids.add(aid)

        # Guard 4: Unique 1:1 registration_id
        if rid in seen_att_reg_ids:
            add_log(
                table_name="attendances",
                record_id=aid,
                column_name="registration_id",
                anomaly_type="Duplicate 1:1 Attendance per Registration",
                action_taken="Drop duplicate attendance for same registration_id",
                affected_rows=1,
                justification="Menjaga relasi 1:1 antara pendaftaran dan presensi",
                old_val=rid,
                new_val="DROPPED",
            )
            continue
        seen_att_reg_ids.add(rid)

        # Guard 5: Sinkronisasi event_id
        if reg_event_map.get(rid) != eid:
            add_log(
                table_name="attendances",
                record_id=aid,
                column_name="event_id",
                anomaly_type="Mismatched Event ID",
                action_taken="Align event_id with registrations.event_id",
                affected_rows=1,
                justification="Sinkronisasi relasi foreign key event_id",
                old_val=eid,
                new_val=reg_event_map[rid],
            )
            att["event_id"] = reg_event_map[rid]

        # Guard 6: Imputasi missing attended_at saat is_attended == true
        if att["is_attended"] == "true" and not att["attended_at"]:
            imputed_time = event_sched_map.get(att["event_id"])
            if imputed_time:
                add_log(
                    table_name="attendances",
                    record_id=aid,
                    column_name="attended_at",
                    anomaly_type="Missing Check-in Timestamp",
                    action_taken="Impute with event scheduled_at timestamp",
                    affected_rows=1,
                    justification="Mengisi jam kedatangan dengan jadwal acara sesuai Kontrak v1.2.0",
                    old_val="NULL",
                    new_val=imputed_time,
                )
                att["attended_at"] = imputed_time

        # Guard 7: Reset attended_at jika is_attended == false
        if att["is_attended"] == "false" and att["attended_at"]:
            old_ts = att["attended_at"]
            att["attended_at"] = ""
            add_log(
                table_name="attendances",
                record_id=aid,
                column_name="attended_at",
                anomaly_type="Timestamp Present on Absent Record",
                action_taken="Reset attended_at to NULL for is_attended=false",
                affected_rows=1,
                justification="Peserta tidak hadir wajib memiliki attended_at kosong sesuai Kontrak v1.2.0",
                old_val=old_ts,
                new_val="NULL",
            )

        clean_atts.append(att)

    # ---------------------------------------------------------
    # 4. PEMBERSIHAN TABEL: FEEDBACKS
    # ---------------------------------------------------------
    print("4. Membersihkan tabel feedbacks...")
    headers_fdb, raw_fdbs = load_csv("feedbacks_raw.csv")
    clean_fdbs = []
    seen_fdb_ids = set()
    seen_fdb_reg_ids = set()
    attended_registration_ids = {
        a["registration_id"] for a in clean_atts if a["is_attended"] == "true"
    }

    for fdb in raw_fdbs:
        raw_sent_orig = fdb["sentiment"]
        fdb = {k: (v.strip() if isinstance(v, str) else v) for k, v in fdb.items()}
        fid = fdb["feedback_id"]
        rid = fdb["registration_id"]
        eid = fdb["event_id"]

        # Guard 1: Wajib feedback_text 1-1000 karakter setelah trim
        if not fdb["feedback_text"] or not (1 <= len(fdb["feedback_text"]) <= 1000):
            add_log(
                table_name="feedbacks",
                record_id=fid,
                column_name="feedback_text",
                anomaly_type="Missing or Invalid Feedback Text",
                action_taken="Drop feedback with empty or out-of-bounds text",
                affected_rows=1,
                justification="Teks ulasan wajib berisi 1-1000 karakter setelah trim",
                old_val="NULL" if not fdb["feedback_text"] else f"len={len(fdb['feedback_text'])}",
                new_val="DROPPED",
            )
            continue

        # Guard 2: Hanya peserta hadir pada event completed
        if (
            rid not in attended_registration_ids
            or event_status_map.get(reg_event_map.get(rid, eid)) != "completed"
        ):
            if rid in dropped_reg_ids:
                atype = "Cascade Orphan Feedback (Parent Registration Dropped)"
                justif = "Menghapus ulasan dari pendaftaran yang tereliminasi saat cleaning"
            else:
                atype = "Unauthorized Feedback"
                justif = "Hanya peserta hadir (is_attended=true) pada event completed yang boleh mengirim feedback"
            add_log(
                table_name="feedbacks",
                record_id=fid,
                column_name="registration_id",
                anomaly_type=atype,
                action_taken="Drop unauthorized or orphan feedback record",
                affected_rows=1,
                justification=justif,
                old_val=f"feedback_id={fid}, registration_id={rid}",
                new_val="DROPPED",
            )
            continue

        # Guard 3: Deduplikasi PK
        if fid in seen_fdb_ids:
            add_log(
                table_name="feedbacks",
                record_id=fid,
                column_name="feedback_id",
                anomaly_type="Duplicate Primary Key",
                action_taken="Drop duplicate feedback record",
                affected_rows=1,
                justification="Menjaga keunikan Primary Key tabel feedbacks",
                old_val=fid,
                new_val="DROPPED",
            )
            continue
        seen_fdb_ids.add(fid)

        # Guard 4: Unique 1:1 Feedback per Registration
        if rid in seen_fdb_reg_ids:
            add_log(
                table_name="feedbacks",
                record_id=fid,
                column_name="registration_id",
                anomaly_type="Duplicate 1:1 Feedback per Registration",
                action_taken="Drop duplicate feedback for same registration_id",
                affected_rows=1,
                justification="Menjamin 1 pendaftar hanya dapat mengisi 1 ulasan evaluasi",
                old_val=rid,
                new_val="DROPPED",
            )
            continue
        seen_fdb_reg_ids.add(rid)

        # Guard 5: Sinkronisasi event_id
        if reg_event_map.get(rid) and reg_event_map[rid] != eid:
            fdb["event_id"] = reg_event_map[rid]

        # Guard 6: Normalisasi sentiment & validasi pasangan (sentiment, confidence)
        norm_sent = normalize_sentiment(raw_sent_orig)
        if norm_sent is None:
            norm_sent = ""
        elif norm_sent != "" and raw_sent_orig != norm_sent:
            add_log(
                table_name="feedbacks",
                record_id=fid,
                column_name="sentiment",
                anomaly_type="Non-Standard Sentiment Label",
                action_taken=f"Standardize to {norm_sent}",
                affected_rows=1,
                justification="Menyeragamkan enum sentiment ke format Kontrak Data v1.2.0",
                old_val=raw_sent_orig,
                new_val=norm_sent,
            )
        fdb["sentiment"] = norm_sent

        conf_raw = fdb["confidence"]
        conf_valid = False
        conf_float = None
        if conf_raw:
            try:
                conf_float = float(conf_raw)
                if 0.0 <= conf_float <= 1.0:
                    conf_valid = True
            except ValueError:
                conf_valid = False

        if fdb["sentiment"] and conf_valid:
            fdb["confidence"] = f"{conf_float:.4f}"
        elif not fdb["sentiment"] and not conf_raw:
            # Expected nullable unclassified sah -> pertahankan
            pass
        else:
            # Pasangan rusak (sentiment ada tapi confidence kosong/di luar [0,1], atau sebaliknya)
            old_pair = f"sentiment={fdb['sentiment'] or 'NULL'}, confidence={conf_raw or 'NULL'}"
            fdb["sentiment"] = ""
            fdb["confidence"] = ""
            add_log(
                table_name="feedbacks",
                record_id=fid,
                column_name="sentiment/confidence",
                anomaly_type="Invalid or Mismatched Sentiment-Confidence Pair",
                action_taken="Reset pair to unclassified (NULL, NULL) for backfill queue",
                affected_rows=1,
                justification="Kontrak Data v1.2.0 mewajibkan pasangan konsisten untuk backfill /predict-sentiment/batch",
                old_val=old_pair,
                new_val="sentiment=NULL, confidence=NULL",
            )

        clean_fdbs.append(fdb)

    # ---------------------------------------------------------
    # 5. MENYIMPAN DATASET BERSIH & LOG AUDIT
    # ---------------------------------------------------------
    print("\n5. Menyimpan dataset bersih ke data/clean/...")
    save_csv(os.path.join(CLEAN_DIR, "events_clean.csv"), headers_ev, clean_events)
    save_csv(os.path.join(CLEAN_DIR, "registrations_clean.csv"), headers_reg, clean_regs)
    save_csv(os.path.join(CLEAN_DIR, "attendances_clean.csv"), headers_att, clean_atts)
    save_csv(os.path.join(CLEAN_DIR, "feedbacks_clean.csv"), headers_fdb, clean_fdbs)

    log_headers = [
        "log_id",
        "timestamp",
        "table_name",
        "record_id",
        "column_name",
        "anomaly_type",
        "action_taken",
        "affected_rows",
        "business_justification",
        "old_value",
        "new_value",
    ]
    save_csv(os.path.join(CLEAN_DIR, "cleaning_log.csv"), log_headers, cleaning_logs)

    # ---------------------------------------------------------
    # 6. REKAPITULASI METRIK BISNIS PASCA-CLEANING (RASIO 0-1, 4 DESIMAL)
    # ---------------------------------------------------------
    cancelled_eids = {e["event_id"] for e in clean_events if e["status"] == "cancelled"}
    total_target = sum(int(e["target_participants"]) for e in clean_events)
    total_reg_clean = len(clean_regs)
    total_att_clean = sum(1 for a in clean_atts if a["is_attended"] == "true")

    non_cancelled_reg = sum(1 for r in clean_regs if r["event_id"] not in cancelled_eids)
    non_cancelled_att = sum(
        1 for a in clean_atts if a["event_id"] not in cancelled_eids and a["is_attended"] == "true"
    )

    total_fdb_clean = len(clean_fdbs)
    pos_fdb = sum(1 for f in clean_fdbs if f["sentiment"] == "positive")
    neg_fdb = sum(1 for f in clean_fdbs if f["sentiment"] == "negative")
    unc_fdb = sum(1 for f in clean_fdbs if not f["sentiment"])
    classified_denom = total_fdb_clean - unc_fdb

    fill_rate = round(total_reg_clean / total_target, 4) if total_target > 0 else None
    att_rate = round(non_cancelled_att / non_cancelled_reg, 4) if non_cancelled_reg > 0 else None
    ach_rate = round(total_att_clean / total_target, 4) if total_target > 0 else None
    no_show = round(1.0 - att_rate, 4) if att_rate is not None else None
    pos_rate = round(pos_fdb / classified_denom, 4) if classified_denom > 0 else None

    print("\n" + "=" * 78)
    print(f"PEMBERSIHAN SUKSES! Total {len(cleaning_logs)} tindakan tercatat di cleaning_log.csv.")
    print(f"- Events Bersih        : {len(clean_events)} baris (dari {len(raw_events)})")
    print(f"- Registrations Bersih : {len(clean_regs)} baris (dari {len(raw_regs)})")
    print(f"- Attendances Bersih   : {len(clean_atts)} baris (dari {len(raw_atts)})")
    print(
        f"- Feedbacks Bersih     : {len(clean_fdbs)} baris (dari {len(raw_fdbs)}) [pos={pos_fdb}, neg={neg_fdb}, unclassified={unc_fdb}]"
    )
    print("\nRingkasan 5 Metrik Bisnis (Rasio 0-1, 4 Desimal):")
    print(f"  * fill_rate              : {fill_rate:.4f}")
    print(f"  * attendance_rate        : {att_rate:.4f}")
    print(f"  * achievement_rate       : {ach_rate:.4f}")
    print(f"  * no_show_rate           : {no_show:.4f}")
    print(f"  * positive_feedback_rate : {pos_rate:.4f}")
    print("=" * 78)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Clean raw Javara events CSVs deterministically.")
    parser.add_argument(
        "--timestamp",
        default=DEFAULT_LOG_TIMESTAMP,
        help="ISO 8601 UTC timestamp for cleaning_log.csv, or 'now' for runtime UTC clock.",
    )
    args = parser.parse_args()
    run_cleaning_pipeline(log_timestamp=args.timestamp)
