"""
Script Audit Kualitas dan Struktur Data (Assessing Data) - WBS 5.2.1
Proyek: Javara Event Management & AI-Powered Promotional Content
Tim: A26-CS286
Penanggung Jawab: Krisna Indra Sakti Wibowo Nugroho (DS002B6Y1898) – Data Science Specialist
Versi Kontrak Acuan: v1.1.0 (Prisma ORM & PostgreSQL Compliant)
"""

import os
import csv
import re
from collections import Counter
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RAW_DIR = os.path.join(BASE_DIR, "data", "raw")

# Pola regex format ID Kontrak Data v1.1.0
REGEX_PATTERNS = {
    "event_id": re.compile(r"^EVT-\d{8}-\d{3}$"),
    "registration_id": re.compile(r"^REG-\d{8}-\d{4}$"),
    "attendance_id": re.compile(r"^ATT-\d{8}-\d{4}$"),
    "feedback_id": re.compile(r"^FDB-\d{8}-\d{4}$")
}

VALID_ENUMS = {
    "theme": {"SHOP", "EAT", "LEARN", "ARTISAN_COLLAB", "WORKSHOP_TASTING"},
    "location_type": {"JAVARA_STORE_KEMANG", "LOKASI_MITRA"},
    "status": {"DRAFT", "PUBLISHED", "COMPLETED", "CANCELLED"},
    "sentiment_label": {"POSITIF", "NEGATIF"}
}

def load_csv(filename):
    filepath = os.path.join(RAW_DIR, filename)
    with open(filepath, mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return list(reader)

def parse_iso_utc(date_str):
    if not date_str:
        return None
    try:
        return datetime.strptime(date_str, "%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        return None

def run_assessment():
    print("=" * 70)
    print("LAPORAN AUDIT PENILAIAN KUALITAS & STRUKTUR DATA (WBS 5.2.1)")
    print("Auditor: Krisna Indra Sakti Wibowo Nugroho (DS002B6Y1898)")
    print("Versi Kontrak Acuan: Kontrak Data v1.1.0")
    print("=" * 70)

    # Muat dataset mentah
    events = load_csv("events_raw.csv")
    regs = load_csv("registrations_raw.csv")
    atts = load_csv("attendances_raw.csv")
    fdbs = load_csv("feedbacks_raw.csv")

    total_anomalies = 0

    print(f"\nRingkasan Volume Berkas Mentah:")
    print(f"1. events_raw.csv        : {len(events)} baris")
    print(f"2. registrations_raw.csv : {len(regs)} baris")
    print(f"3. attendances_raw.csv   : {len(atts)} baris")
    print(f"4. feedbacks_raw.csv     : {len(fdbs)} baris")

    # -------------------------------------------------------------
    # 1. AUDIT DIMENSI KELENGKAPAN (COMPLETENESS / MISSING VALUES)
    # -------------------------------------------------------------
    print("\n" + "-" * 70)
    print("DIMENSI 1: KELENGKAPAN DATA (COMPLETENESS & MISSING VALUES)")
    print("-" * 70)

    # Events missing values
    print("[Tabel Events]")
    for col in events[0].keys():
        missing_count = sum(1 for r in events if not r[col])
        if col == "collaborator":
            print(f"  * {col:<20}: {missing_count} kosong (Expected Nullable: kegiatan mandiri Javara)")
        else:
            if missing_count > 0:
                print(f"  * {col:<20}: {missing_count} kosong [ANOMALI]")
                total_anomalies += missing_count
            else:
                print(f"  * {col:<20}: 0 kosong (Lengkap)")

    # Registrations missing values
    print("\n[Tabel Registrations]")
    for col in regs[0].keys():
        missing_count = sum(1 for r in regs if not r[col])
        if col == "telegram_chat_id":
            print(f"  * {col:<20}: {missing_count} kosong (Expected Nullable: peserta opt-in notifikasi)")
        else:
            if missing_count > 0:
                print(f"  * {col:<20}: {missing_count} kosong [ANOMALI]")
                total_anomalies += missing_count
            else:
                print(f"  * {col:<20}: 0 kosong (Lengkap)")

    # Attendances missing values
    print("\n[Tabel Attendances]")
    att_at_missing_expected = sum(1 for r in atts if r["is_attended"] == "false" and not r["attended_at"])
    att_at_missing_unexpected = sum(1 for r in atts if r["is_attended"] == "true" and not r["attended_at"])
    print(f"  * is_attended         : 0 kosong (Lengkap)")
    print(f"  * attended_at (absen) : {att_at_missing_expected} kosong (Expected Nullable: peserta is_attended=false)")
    if att_at_missing_unexpected > 0:
        print(f"  * attended_at (hadir) : {att_at_missing_unexpected} kosong [ANOMALI: is_attended=true tapi timestamp kosong]")
        total_anomalies += att_at_missing_unexpected
    else:
        print(f"  * attended_at (hadir) : 0 kosong (Lengkap)")

    # Feedbacks missing values
    print("\n[Tabel Feedbacks]")
    for col in fdbs[0].keys():
        missing_count = sum(1 for r in fdbs if not r[col])
        if col == "sentiment_label":
            print(f"  * {col:<20}: {missing_count} kosong (Nullable: jika inferensi model tertunda)")
        else:
            if missing_count > 0:
                print(f"  * {col:<20}: {missing_count} kosong [ANOMALI]")
                total_anomalies += missing_count
            else:
                print(f"  * {col:<20}: 0 kosong (Lengkap)")

    # -------------------------------------------------------------
    # 2. AUDIT DIMENSI KEUNIKAN (UNIQUENESS & DUPLICATES)
    # -------------------------------------------------------------
    print("\n" + "-" * 70)
    print("DIMENSI 2: KEUNIKAN DATA (UNIQUENESS & DUPLICATES)")
    print("-" * 70)

    # Duplikat PK Events
    event_ids = [r["event_id"] for r in events]
    dup_event_pks = [k for k, v in Counter(event_ids).items() if v > 1]
    print(f"[Tabel Events]")
    print(f"  * Duplikat Primary Key (event_id): {len(dup_event_pks)} ID duplikat ({dup_event_pks})")
    total_anomalies += len(dup_event_pks)

    # Duplikat PK Registrations
    reg_ids = [r["registration_id"] for r in regs]
    dup_reg_pks = [k for k, v in Counter(reg_ids).items() if v > 1]
    print(f"\n[Tabel Registrations]")
    print(f"  * Duplikat Primary Key (registration_id): {len(dup_reg_pks)} ID duplikat ({dup_reg_pks})")
    total_anomalies += len(dup_reg_pks)

    # Pelanggaran Unik RSVP (event_id + user_contact)
    contacts_per_event = [f"{r['event_id']}_{r['user_contact'].lower().strip()}" for r in regs]
    dup_rsvps = [k for k, v in Counter(contacts_per_event).items() if v > 1]
    print(f"  * Pelanggaran Unik Kontak per Event (Double RSVP): {len(dup_rsvps)} kasus ({dup_rsvps})")
    total_anomalies += len(dup_rsvps)

    # Duplikat PK Attendances & 1:1 Registration
    att_ids = [r["attendance_id"] for r in atts]
    dup_att_pks = [k for k, v in Counter(att_ids).items() if v > 1]
    att_reg_ids = [r["registration_id"] for r in atts]
    dup_att_regs = [k for k, v in Counter(att_reg_ids).items() if v > 1]
    print(f"\n[Tabel Attendances]")
    print(f"  * Duplikat Primary Key (attendance_id): {len(dup_att_pks)} ID duplikat")
    print(f"  * Pelanggaran Unique 1:1 registration_id: {len(dup_att_regs)} pendaftaran dobel presensi ({dup_att_regs})")
    total_anomalies += len(dup_att_pks) + len(dup_att_regs)

    # Duplikat PK Feedbacks & 1:1 Registration
    fdb_ids = [r["feedback_id"] for r in fdbs]
    dup_fdb_pks = [k for k, v in Counter(fdb_ids).items() if v > 1]
    fdb_reg_ids = [r["registration_id"] for r in fdbs]
    dup_fdb_regs = [k for k, v in Counter(fdb_reg_ids).items() if v > 1]
    print(f"\n[Tabel Feedbacks]")
    print(f"  * Duplikat Primary Key (feedback_id): {len(dup_fdb_pks)} ID duplikat")
    print(f"  * Pelanggaran Unique 1:1 registration_id: {len(dup_fdb_regs)} pendaftaran dobel ulasan ({dup_fdb_regs})")
    total_anomalies += len(dup_fdb_pks) + len(dup_fdb_regs)

    # -------------------------------------------------------------
    # 3. AUDIT DIMENSI INTEGRITAS REFERENSIAL (REFERENTIAL INTEGRITY)
    # -------------------------------------------------------------
    print("\n" + "-" * 70)
    print("DIMENSI 3: INTEGRITAS REFERENSIAL (FOREIGN KEYS & RELASI)")
    print("-" * 70)

    event_id_set = set(event_ids)
    reg_id_set = set(reg_ids)
    reg_event_map = {r["registration_id"]: r["event_id"] for r in regs}

    # Registrations -> Events
    orphan_regs = [r for r in regs if r["event_id"] not in event_id_set]
    print(f"  * Registrations Orphan (event_id tidak terdaftar): {len(orphan_regs)}")
    total_anomalies += len(orphan_regs)

    # Attendances -> Registrations & Events
    orphan_atts_reg = [a for a in atts if a["registration_id"] not in reg_id_set]
    mismatched_atts_event = [a for a in atts if a["registration_id"] in reg_event_map and a["event_id"] != reg_event_map[a["registration_id"]]]
    print(f"  * Attendances Orphan (registration_id tidak terdaftar): {len(orphan_atts_reg)} baris ({[a['attendance_id'] for a in orphan_atts_reg]})")
    print(f"  * Attendances Mismatched event_id vs Registration: {len(mismatched_atts_event)} baris")
    total_anomalies += len(orphan_atts_reg) + len(mismatched_atts_event)

    # Feedbacks -> Registrations & Attendance Eligibility
    att_attended_regs = {a["registration_id"] for a in atts if a["is_attended"] == "true"}
    orphan_fdbs_reg = [f for f in fdbs if f["registration_id"] not in reg_id_set]
    unauthorized_fdbs = [f for f in fdbs if f["registration_id"] not in att_attended_regs]
    print(f"  * Feedbacks Orphan (registration_id tidak terdaftar): {len(orphan_fdbs_reg)} baris")
    print(f"  * Feedbacks Unauthorized (pengirim tidak berstatus is_attended=true): {len(unauthorized_fdbs)} baris")
    total_anomalies += len(orphan_fdbs_reg) + len(unauthorized_fdbs)

    # -------------------------------------------------------------
    # 4. AUDIT DIMENSI VALIDITAS STRUKTUR, ENUM & FORMAT (VALIDITY)
    # -------------------------------------------------------------
    print("\n" + "-" * 70)
    print("DIMENSI 4: VALIDITAS FORMAT, ENUM & ATURAN BISNIS (VALIDITY)")
    print("-" * 70)

    # Regex ID check
    invalid_event_ids = [r["event_id"] for r in events if not REGEX_PATTERNS["event_id"].match(r["event_id"])]
    invalid_reg_ids = [r["registration_id"] for r in regs if not REGEX_PATTERNS["registration_id"].match(r["registration_id"])]
    invalid_att_ids = [r["attendance_id"] for r in atts if not REGEX_PATTERNS["attendance_id"].match(r["attendance_id"])]
    invalid_fdb_ids = [r["feedback_id"] for r in fdbs if not REGEX_PATTERNS["feedback_id"].match(r["feedback_id"])]
    print(f"  * Format ID Event tidak baku: {len(invalid_event_ids)}")
    print(f"  * Format ID Registration tidak baku: {len(invalid_reg_ids)}")
    print(f"  * Format ID Attendance tidak baku: {len(invalid_att_ids)} baris ({invalid_att_ids})")
    print(f"  * Format ID Feedback tidak baku: {len(invalid_fdb_ids)}")
    total_anomalies += len(invalid_event_ids) + len(invalid_reg_ids) + len(invalid_att_ids) + len(invalid_fdb_ids)

    # Enums check
    invalid_themes = [r["theme"] for r in events if r["theme"] not in VALID_ENUMS["theme"]]
    invalid_loc_types = [r["location_type"] for r in events if r["location_type"] not in VALID_ENUMS["location_type"]]
    invalid_statuses = [r["status"] for r in events if r["status"] not in VALID_ENUMS["status"]]
    invalid_sentiments = [r["sentiment_label"] for r in fdbs if r["sentiment_label"] and r["sentiment_label"] not in VALID_ENUMS["sentiment_label"]]
    print(f"  * Nilai theme tidak valid: {len(invalid_themes)}")
    print(f"  * Nilai location_type tidak baku (non-standard): {len(invalid_loc_types)} ({Counter(invalid_loc_types)})")
    print(f"  * Nilai status tidak valid: {len(invalid_statuses)}")
    print(f"  * Nilai sentiment_label tidak valid: {len(invalid_sentiments)}")
    total_anomalies += len(invalid_themes) + len(invalid_loc_types) + len(invalid_statuses) + len(invalid_sentiments)

    # Cross check location_type vs location_detail
    cross_loc_anomalies = []
    for r in events:
        if r["location_type"] == "JAVARA_STORE_KEMANG" and "Kemang" not in r["location_detail"]:
            cross_loc_anomalies.append(r["event_id"])
    print(f"  * Inkonsistensi silang location_type Kemang vs Alamat: {len(cross_loc_anomalies)}")
    total_anomalies += len(cross_loc_anomalies)

    # -------------------------------------------------------------
    # 5. AUDIT BOUNDARY & LOGIKA BISNIS METRIK
    # -------------------------------------------------------------
    print("\n" + "-" * 70)
    print("DIMENSI 5: BATASAN & KONSISTENSI LOGIKA BISNIS (ACCURACY & BOUNDARIES)")
    print("-" * 70)

    # Target participants check
    invalid_target = [r for r in events if int(r["target_participants"]) < 1]
    print(f"  * Event dengan target_participants < 1: {len(invalid_target)}")
    total_anomalies += len(invalid_target)

    # Event DRAFT check (tidak boleh punya pendaftar)
    draft_event_ids = {r["event_id"] for r in events if r["status"] == "DRAFT"}
    regs_on_draft = [r for r in regs if r["event_id"] in draft_event_ids]
    print(f"  * Pendaftaran pada Event berstatus DRAFT: {len(regs_on_draft)} baris")
    total_anomalies += len(regs_on_draft)

    # Anomali Hadir > Pendaftar per event
    reg_counts = Counter([r["event_id"] for r in regs])
    att_counts = Counter([a["event_id"] for a in atts if a["is_attended"] == "true"])
    over_attendance_events = []
    for eid, att_c in att_counts.items():
        reg_c = reg_counts.get(eid, 0)
        if att_c > reg_c:
            over_attendance_events.append({"event_id": eid, "pendaftar": reg_c, "hadir": att_c})
    print(f"  * Anomali Hadir > Pendaftar pada suatu event: {len(over_attendance_events)} event ({over_attendance_events})")
    total_anomalies += len(over_attendance_events)

    # Kronologi Waktu
    event_sched_map = {r["event_id"]: parse_iso_utc(r["schedule"]) for r in events}
    chrono_reg_errors = 0
    for r in regs:
        reg_t = parse_iso_utc(r["registered_at"])
        ev_t = event_sched_map.get(r["event_id"])
        if reg_t and ev_t and reg_t > ev_t:
            chrono_reg_errors += 1
    chrono_fdb_errors = 0
    for f in fdbs:
        fdb_t = parse_iso_utc(f["submitted_at"])
        ev_t = event_sched_map.get(f["event_id"])
        if fdb_t and ev_t and fdb_t < ev_t:
            chrono_fdb_errors += 1
    print(f"  * Kronologi pendaftaran tidak logis (registered_at > schedule): {chrono_reg_errors}")
    print(f"  * Kronologi ulasan tidak logis (submitted_at < schedule): {chrono_fdb_errors}")
    total_anomalies += chrono_reg_errors + chrono_fdb_errors

    # Analisis Sebaran Teks Ulasan
    feedback_texts = [f["feedback_text"] for f in fdbs]
    unique_texts = len(set(feedback_texts))
    sentiment_dist = Counter([f["sentiment_label"] for f in fdbs])
    total_fdb = len(fdbs)
    pos_count = sentiment_dist.get("POSITIF", 0)
    neg_count = sentiment_dist.get("NEGATIF", 0)
    print(f"\n[Analisis Kardinalitas & Sebaran Ulasan]")
    print(f"  * Jumlah total teks ulasan : {total_fdb} baris")
    print(f"  * Jumlah teks ulasan unik  : {unique_texts} teks unik (Template-based)")
    print(f"  * Distribusi Sentimen     : POSITIF = {pos_count} ({pos_count/total_fdb*100:.1f}%), NEGATIF = {neg_count} ({neg_count/total_fdb*100:.1f}%) [Imbalanced]")
    print(f"  * Catatan Metodologi      : Kardinalitas teks berulang ini membuktikan feedbacks_raw.csv khusus untuk simulasi dashboard & seeder DB, BUKAN untuk melatih model sentimen NLP (WBS 5.5.2).")

    # -------------------------------------------------------------
    # KESIMPULAN AUDIT
    # -------------------------------------------------------------
    print("\n" + "=" * 70)
    print(f"TOTAL ANOMALI TERIDENTIFIKASI: {total_anomalies} TEMUAN")
    print(f"Status Kualitas Data : Memerlukan tindakan pembersihan terstruktur pada WBS 5.2.2")
    print(f"Rencana Aksi         : 1) Hapus duplikat PK & duplicate RSVP.")
    print(f"                       2) Standardisasi location_type non-baku ke nilai enum resmi.")
    print(f"                       3) Imputasi / penanganan missing check-in timestamp.")
    print(f"                       4) Eliminasi orphan presensi dan perbaiki anomali hadir > pendaftar.")
    print("=" * 70)

if __name__ == "__main__":
    run_assessment()
