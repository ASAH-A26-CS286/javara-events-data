"""
Script Pembersihan Data (Data Cleaning) dan Pencatatan Log - WBS 5.2.2
Proyek: Javara Event Management & AI-Powered Promotional Content
Tim: A26-CS286
Penanggung Jawab: Krisna Indra Sakti Wibowo Nugroho (DS002B6Y1898) – Data Science Specialist
Versi Kontrak: v1.1.0 (Prisma ORM & PostgreSQL Compliant)
"""

import os
import csv
from datetime import datetime, timezone

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RAW_DIR = os.path.join(BASE_DIR, "data", "raw")
CLEAN_DIR = os.path.join(BASE_DIR, "data", "clean")
os.makedirs(CLEAN_DIR, exist_ok=True)

def load_csv(filename):
    filepath = os.path.join(RAW_DIR, filename)
    with open(filepath, mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return reader.fieldnames, list(reader)

def save_csv(filepath, fieldnames, data):
    with open(filepath, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)
    print(f"   -> Berhasil menyimpan {len(data):>6} baris ke {os.path.basename(filepath)}")

def run_cleaning_pipeline():
    print("=" * 70)
    print("MENJALANKAN PIPELINE PEMBERSIHAN DATA (DATA CLEANING) - WBS 5.2.2")
    print("Penanggung Jawab: Krisna Indra Sakti Wibowo Nugroho (DS002B6Y1898)")
    print("Versi Kontrak: v1.1.0")
    print("=" * 70)

    # Inisialisasi log pembersihan secara lokal (idempotent)
    cleaning_logs = []
    log_counter = 1
    current_timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    def add_log(table_name, record_id, column_name, anomaly_type, action_taken, affected_rows, justification, old_val, new_val):
        nonlocal log_counter
        cleaning_logs.append({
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
            "new_value": str(new_val)
        })
        log_counter += 1

    # ---------------------------------------------------------
    # 1. PEMBERSIHAN TABEL: EVENTS
    # ---------------------------------------------------------
    print("\n1. Membersihkan tabel events...")
    headers_ev, raw_events = load_csv("events_raw.csv")
    clean_events = []
    seen_event_ids = set()

    for ev in raw_events:
        eid = ev["event_id"].strip()
        
        # Guard 1: Deduplikasi Primary Key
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
                new_val="DROPPED"
            )
            continue
        seen_event_ids.add(eid)

        # Guard 2: Normalisasi Lokasi & Verifikasi Silang
        loc_type_raw = ev["location_type"].strip()
        loc_detail_raw = ev["location_detail"].strip()
        
        if loc_type_raw in ["javara store kemang", "Javara Kemang"]:
            ev["location_type"] = "JAVARA_STORE_KEMANG"
            add_log(
                table_name="events",
                record_id=eid,
                column_name="location_type",
                anomaly_type="Inconsistent Location Category",
                action_taken="Standardize to JAVARA_STORE_KEMANG",
                affected_rows=1,
                justification="Menyeragamkan nilai enum sesuai Kontrak Data v1.1.0",
                old_val=loc_type_raw,
                new_val="JAVARA_STORE_KEMANG"
            )
        elif loc_type_raw == "MITRA CAFE":
            ev["location_type"] = "LOKASI_MITRA"
            add_log(
                table_name="events",
                record_id=eid,
                column_name="location_type",
                anomaly_type="Inconsistent Location Category",
                action_taken="Standardize to LOKASI_MITRA",
                affected_rows=1,
                justification="Menyeragamkan nilai enum lokasi mitra sesuai Kontrak Data v1.1.0",
                old_val=loc_type_raw,
                new_val="LOKASI_MITRA"
            )

        # Strip seluruh string field
        for k in ev:
            if isinstance(ev[k], str):
                ev[k] = ev[k].strip()

        clean_events.append(ev)

    # ---------------------------------------------------------
    # 2. PEMBERSIHAN TABEL: REGISTRATIONS
    # ---------------------------------------------------------
    print("2. Membersihkan tabel registrations...")
    headers_reg, raw_regs = load_csv("registrations_raw.csv")
    clean_regs = []
    seen_reg_ids = set()
    seen_event_contacts = set()
    valid_event_id_set = {e["event_id"] for e in clean_events}

    for reg in raw_regs:
        rid = reg["registration_id"].strip()
        eid = reg["event_id"].strip()
        contact = reg["user_contact"].lower().strip()
        reg["user_contact"] = contact
        
        for k in reg:
            if isinstance(reg[k], str):
                reg[k] = reg[k].strip()

        # Guard 1: Referential Integrity (Orphan check)
        if eid not in valid_event_id_set:
            add_log(
                table_name="registrations",
                record_id=rid,
                column_name="event_id",
                anomaly_type="Orphan Record",
                action_taken="Drop registration referencing invalid event_id",
                affected_rows=1,
                justification="Mencegah pendaftaran merujuk ke event yang tidak terdaftar",
                old_val=f"event_id={eid}",
                new_val="DROPPED"
            )
            continue

        # Guard 2: Deduplikasi Primary Key
        if rid in seen_reg_ids:
            add_log(
                table_name="registrations",
                record_id=rid,
                column_name="registration_id",
                anomaly_type="Duplicate Primary Key",
                action_taken="Drop duplicate registration record (keep first)",
                affected_rows=1,
                justification="Menjaga integritas keunikan Primary Key tabel registrations",
                old_val=f"registration_id={rid}, contact={contact}",
                new_val="DROPPED"
            )
            continue
        seen_reg_ids.add(rid)

        # Guard 3: Pencegahan Dobel RSVP (Unique event_id + user_contact)
        rsvp_key = f"{eid}_{contact}"
        if rsvp_key in seen_event_contacts:
            add_log(
                table_name="registrations",
                record_id=rid,
                column_name="user_contact",
                anomaly_type="Duplicate RSVP on Same Event",
                action_taken="Drop duplicate registration for same user_contact on same event",
                affected_rows=1,
                justification="Menjamin 1 kontak peserta hanya terdaftar 1 kali per event",
                old_val=f"contact={contact}, event_id={eid}",
                new_val="DROPPED"
            )
            continue
        seen_event_contacts.add(rsvp_key)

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
    event_sched_map = {e["event_id"]: e["schedule"] for e in clean_events}

    for att in raw_atts:
        aid = att["attendance_id"].strip()
        rid = att["registration_id"].strip()
        eid = att["event_id"].strip()

        for k in att:
            if isinstance(att[k], str):
                att[k] = att[k].strip()

        # Guard 1: Referential Integrity (Orphan Attendance / Anomali Hadir > Pendaftar)
        if rid not in valid_reg_id_set:
            add_log(
                table_name="attendances",
                record_id=aid,
                column_name="registration_id",
                anomaly_type="Orphan Attendance (Hadir > Pendaftar)",
                action_taken="Drop orphan attendance record",
                affected_rows=1,
                justification="Menghilangkan presensi tanpa tiket sah yang memicu anomali hadir > pendaftar",
                old_val=f"attendance_id={aid}, registration_id={rid}",
                new_val="DROPPED"
            )
            continue

        # Guard 2: Kesesuaian event_id dengan tiket pendaftaran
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
                new_val=reg_event_map[rid]
            )
            att["event_id"] = reg_event_map[rid]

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
                new_val="DROPPED"
            )
            continue
        seen_att_ids.add(aid)

        # Guard 4: Unique 1:1 Registration
        if rid in seen_att_reg_ids:
            add_log(
                table_name="attendances",
                record_id=aid,
                column_name="registration_id",
                anomaly_type="Duplicate 1:1 Attendance per Registration",
                action_taken="Drop second attendance record for same registration_id",
                affected_rows=1,
                justification="Menjaga relasi 1:1 antara pendaftaran dan presensi",
                old_val=rid,
                new_val="DROPPED"
            )
            continue
        seen_att_reg_ids.add(rid)

        # Guard 5: Imputasi Missing Check-in Timestamp
        if att["is_attended"] == "true" and not att["attended_at"]:
            imputed_time = event_sched_map.get(att["event_id"])
            if imputed_time:
                add_log(
                    table_name="attendances",
                    record_id=aid,
                    column_name="attended_at",
                    anomaly_type="Missing Check-in Timestamp",
                    action_taken="Impute with event schedule timestamp",
                    affected_rows=1,
                    justification="Mengisi jam kedatangan dengan jadwal kegiatan sesuai Kontrak v1.1.0",
                    old_val="NULL",
                    new_val=imputed_time
                )
                att["attended_at"] = imputed_time

        # Guard 6: Jika is_attended == false, wajib attended_at == ""
        if att["is_attended"] == "false" and att["attended_at"]:
            att["attended_at"] = ""

        clean_atts.append(att)

    # ---------------------------------------------------------
    # 4. PEMBERSIHAN TABEL: FEEDBACKS
    # ---------------------------------------------------------
    print("4. Membersihkan tabel feedbacks...")
    headers_fdb, raw_fdbs = load_csv("feedbacks_raw.csv")
    clean_fdbs = []
    seen_fdb_ids = set()
    seen_fdb_reg_ids = set()
    attended_registration_ids = {a["registration_id"] for a in clean_atts if a["is_attended"] == "true"}

    for fdb in raw_fdbs:
        fid = fdb["feedback_id"].strip()
        rid = fdb["registration_id"].strip()
        eid = fdb["event_id"].strip()

        for k in fdb:
            if isinstance(fdb[k], str):
                fdb[k] = fdb[k].strip()

        # Guard 1: Referential Integrity (Wajib pendaftar sah yang terbukti hadir)
        if rid not in attended_registration_ids:
            add_log(
                table_name="feedbacks",
                record_id=fid,
                column_name="registration_id",
                anomaly_type="Unauthorized Feedback",
                action_taken="Drop feedback from unregistered or non-attending participant",
                affected_rows=1,
                justification="Hanya peserta yang hadir fisik (is_attended=true) yang berhak memberi ulasan",
                old_val=f"feedback_id={fid}, registration_id={rid}",
                new_val="DROPPED"
            )
            continue

        # Guard 2: Kesesuaian event_id dengan tiket pendaftaran
        if reg_event_map.get(rid) and reg_event_map[rid] != eid:
            fdb["event_id"] = reg_event_map[rid]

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
                new_val="DROPPED"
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
                new_val="DROPPED"
            )
            continue
        seen_fdb_reg_ids.add(rid)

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
        "log_id", "timestamp", "table_name", "record_id", "column_name",
        "anomaly_type", "action_taken", "affected_rows", "business_justification",
        "old_value", "new_value"
    ]
    save_csv(os.path.join(CLEAN_DIR, "cleaning_log.csv"), log_headers, cleaning_logs)

    print("\n" + "=" * 70)
    print(f"PEMBERSIHAN SUKSES! Total {len(cleaning_logs)} tindakan pembersihan tercatat di cleaning_log.csv.")
    print(f"- Events Bersih        : {len(clean_events)} baris (dari {len(raw_events)})")
    print(f"- Registrations Bersih : {len(clean_regs)} baris (dari {len(raw_regs)})")
    print(f"- Attendances Bersih   : {len(clean_atts)} baris (dari {len(raw_atts)})")
    print(f"- Feedbacks Bersih     : {len(clean_fdbs)} baris (dari {len(raw_fdbs)})")
    print("=" * 70)

if __name__ == "__main__":
    run_cleaning_pipeline()
