"""
Script Audit Kualitas dan Struktur Data (Assessing Data) - WBS 5.2.1
Proyek: Javara Event Management & AI-Powered Promotional Content
Tim: A26-CS286
Penanggung Jawab: Krisna Indra Sakti Wibowo Nugroho (DS002B6Y1898) - Data Science Specialist
Versi Kontrak Acuan: v1.2.0 (Selaras Kontrak API v1.2-draft & Prisma ORM)
"""

import csv
import os
import re
from collections import Counter
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR = os.path.join(BASE_DIR, "data", "raw")

REGEX_PATTERNS = {
    "event_id": re.compile(r"^EVT-\d{8}-\d{3}$"),
    "registration_id": re.compile(r"^REG-\d{8}-\d{4}$"),
    "attendance_id": re.compile(r"^ATT-\d{8}-\d{4}$"),
    "feedback_id": re.compile(r"^FDB-\d{8}-\d{4}$"),
}

VALID_ENUMS = {
    "theme": {"shop", "eat", "learn", "artisan_collab", "workshop_tasting"},
    "location_type": {"javara_store_kemang", "partner_location"},
    "status": {"draft", "published", "ongoing", "completed", "cancelled"},
    "sentiment": {"positive", "negative"},
}


def load_csv(filename):
    filepath = os.path.join(RAW_DIR, filename)
    with open(filepath, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def parse_iso_utc(date_str):
    if not date_str:
        return None
    for fmt in ("%Y-%m-%dT%H:%M:%SZ", "%Y-%m-%dT%H:%M:%S.%fZ"):
        try:
            return datetime.strptime(date_str, fmt)
        except ValueError:
            continue
    return None


def pct(count, total):
    if total == 0:
        return 0.0
    return (count / total) * 100.0


def run_assessment():
    print("=" * 78)
    print("LAPORAN AUDIT PENILAIAN KUALITAS & STRUKTUR DATA (WBS 5.2.1)")
    print("Auditor: Krisna Indra Sakti Wibowo Nugroho (DS002B6Y1898)")
    print("Versi Kontrak Acuan: Kontrak Data v1.2.0 & Kontrak API v1.2-draft")
    print("=" * 78)

    events = load_csv("events_raw.csv")
    regs = load_csv("registrations_raw.csv")
    atts = load_csv("attendances_raw.csv")
    fdbs = load_csv("feedbacks_raw.csv")

    n_ev, n_reg, n_att, n_fdb = len(events), len(regs), len(atts), len(fdbs)
    anomaly_matrix = []

    print("\nRingkasan Volume Berkas Mentah:")
    print(f"1. events_raw.csv        : {n_ev:>6} baris ({len(events[0])} kolom)")
    print(f"2. registrations_raw.csv : {n_reg:>6} baris ({len(regs[0])} kolom)")
    print(f"3. attendances_raw.csv   : {n_att:>6} baris ({len(atts[0])} kolom)")
    print(f"4. feedbacks_raw.csv     : {n_fdb:>6} baris ({len(fdbs[0])} kolom)")
    print(f"Total Seluruh Baris      : {n_ev + n_reg + n_att + n_fdb:>6} baris (28 kolom skema)")

    # -------------------------------------------------------------
    # 1. AUDIT DIMENSI KELENGKAPAN (COMPLETENESS / MISSING VALUES)
    # -------------------------------------------------------------
    print("\n" + "-" * 78)
    print("DIMENSI 1: KELENGKAPAN DATA (COMPLETENESS & MISSING VALUES)")
    print("-" * 78)

    print("[Tabel Events]")
    for col in events[0]:
        missing_count = sum(1 for r in events if not r[col].strip())
        if col == "collaborator":
            print(
                f"  * {col:<22}: {missing_count:>4} ({pct(missing_count, n_ev):5.2f}%) [Expected Nullable: mandiri Javara]"
            )
        elif missing_count > 0:
            print(f"  * {col:<22}: {missing_count:>4} ({pct(missing_count, n_ev):5.2f}%) [ANOMALI]")
            anomaly_matrix.append(("events", col, "Unexpected Missing Value", missing_count, n_ev))
        else:
            print(f"  * {col:<22}:    0 (Lengkap)")

    print("\n[Tabel Registrations]")
    for col in regs[0]:
        missing_count = sum(1 for r in regs if not r[col].strip())
        if col == "telegram_chat_id":
            print(
                f"  * {col:<22}: {missing_count:>4} ({pct(missing_count, n_reg):5.2f}%) [Expected Nullable: opt-in Telegram]"
            )
        elif missing_count > 0:
            print(
                f"  * {col:<22}: {missing_count:>4} ({pct(missing_count, n_reg):5.2f}%) [ANOMALI]"
            )
            anomaly_matrix.append(
                ("registrations", col, "Unexpected Missing Value", missing_count, n_reg)
            )
        else:
            print(f"  * {col:<22}:    0 (Lengkap)")

    print("\n[Tabel Attendances]")
    att_absen_null = sum(
        1 for r in atts if r["is_attended"] == "false" and not r["attended_at"].strip()
    )
    att_hadir_null = sum(
        1 for r in atts if r["is_attended"] == "true" and not r["attended_at"].strip()
    )
    print(
        f"  * attended_at (absen)   : {att_absen_null:>4} ({pct(att_absen_null, n_att):5.2f}%) [Expected Nullable: is_attended=false]"
    )
    if att_hadir_null > 0:
        print(
            f"  * attended_at (hadir)   : {att_hadir_null:>4} ({pct(att_hadir_null, n_att):5.2f}%) [ANOMALI]"
        )
        anomaly_matrix.append(
            (
                "attendances",
                "attended_at",
                "Missing Check-in Timestamp (is_attended=true)",
                att_hadir_null,
                n_att,
            )
        )

    print("\n[Tabel Feedbacks]")
    miss_fdb_text = sum(1 for r in fdbs if not r["feedback_text"].strip())
    both_null = sum(1 for r in fdbs if not r["sentiment"].strip() and not r["confidence"].strip())
    sent_only_null = sum(1 for r in fdbs if not r["sentiment"].strip() and r["confidence"].strip())
    conf_only_null = sum(1 for r in fdbs if r["sentiment"].strip() and not r["confidence"].strip())
    print(
        f"  * feedback_text         : {miss_fdb_text:>4} ({pct(miss_fdb_text, n_fdb):5.2f}%) [ANOMALI]"
    )
    print(
        f"  * unclassified sah      : {both_null:>4} ({pct(both_null, n_fdb):5.2f}%) [Expected Nullable: sentiment & confidence null]"
    )
    print(
        f"  * sentiment null, conf! : {sent_only_null:>4} ({pct(sent_only_null, n_fdb):5.2f}%) [ANOMALI Pasangan Null]"
    )
    print(
        f"  * sentiment!, conf null : {conf_only_null:>4} ({pct(conf_only_null, n_fdb):5.2f}%) [ANOMALI Missing Confidence]"
    )
    if miss_fdb_text > 0:
        anomaly_matrix.append(
            ("feedbacks", "feedback_text", "Unexpected Missing Feedback Text", miss_fdb_text, n_fdb)
        )
    if sent_only_null > 0:
        anomaly_matrix.append(
            (
                "feedbacks",
                "sentiment/confidence",
                "Confidence Populated When Sentiment Null",
                sent_only_null,
                n_fdb,
            )
        )
    if conf_only_null > 0:
        anomaly_matrix.append(
            (
                "feedbacks",
                "confidence",
                "Missing Confidence When Sentiment Populated",
                conf_only_null,
                n_fdb,
            )
        )

    # -------------------------------------------------------------
    # 2. AUDIT DIMENSI KEUNIKAN (UNIQUENESS & DUPLICATES)
    # -------------------------------------------------------------
    print("\n" + "-" * 78)
    print("DIMENSI 2: KEUNIKAN DATA (UNIQUENESS & DUPLICATES)")
    print("-" * 78)

    event_ids = [r["event_id"] for r in events]
    dup_event_rows = sum(v - 1 for v in Counter(event_ids).values() if v > 1)
    print(
        f"  * events PK duplikat (event_id)            : {dup_event_rows:>4} ({pct(dup_event_rows, n_ev):5.2f}%)"
    )
    if dup_event_rows > 0:
        anomaly_matrix.append(("events", "event_id", "Duplicate Primary Key", dup_event_rows, n_ev))

    reg_ids = [r["registration_id"] for r in regs]
    dup_reg_rows = sum(v - 1 for v in Counter(reg_ids).values() if v > 1)
    seen_rids_tmp = set()
    seen_rsvp_tmp = set()
    dup_rsvp_diff_pk = 0
    for r in regs:
        rid = r["registration_id"].strip()
        contact = r["user_contact"].lower().strip()
        if not contact:
            continue
        if rid in seen_rids_tmp:
            continue
        seen_rids_tmp.add(rid)
        k = (r["event_id"], contact)
        if k in seen_rsvp_tmp:
            dup_rsvp_diff_pk += 1
        else:
            seen_rsvp_tmp.add(k)

    print(
        f"  * registrations PK duplikat                : {dup_reg_rows:>4} ({pct(dup_reg_rows, n_reg):5.2f}%)"
    )
    print(
        f"  * registrations Double RSVP (beda PK)      : {dup_rsvp_diff_pk:>4} ({pct(dup_rsvp_diff_pk, n_reg):5.2f}%)"
    )
    if dup_reg_rows > 0:
        anomaly_matrix.append(
            ("registrations", "registration_id", "Duplicate Primary Key", dup_reg_rows, n_reg)
        )
    if dup_rsvp_diff_pk > 0:
        anomaly_matrix.append(
            (
                "registrations",
                "(event_id, user_contact)",
                "Duplicate RSVP (Different PK)",
                dup_rsvp_diff_pk,
                n_reg,
            )
        )

    dup_att_pk = sum(v - 1 for v in Counter(r["attendance_id"] for r in atts).values() if v > 1)
    dup_att_1to1 = sum(v - 1 for v in Counter(r["registration_id"] for r in atts).values() if v > 1)
    print(
        f"  * attendances PK duplikat                  : {dup_att_pk:>4} ({pct(dup_att_pk, n_att):5.2f}%)"
    )
    print(
        f"  * attendances duplikat 1:1 registration_id : {dup_att_1to1:>4} ({pct(dup_att_1to1, n_att):5.2f}%)"
    )
    if dup_att_1to1 > 0:
        anomaly_matrix.append(
            ("attendances", "registration_id", "Duplicate 1:1 Registration ID", dup_att_1to1, n_att)
        )

    dup_fdb_pk = sum(v - 1 for v in Counter(r["feedback_id"] for r in fdbs).values() if v > 1)
    dup_fdb_1to1 = sum(v - 1 for v in Counter(r["registration_id"] for r in fdbs).values() if v > 1)
    print(
        f"  * feedbacks PK duplikat                    : {dup_fdb_pk:>4} ({pct(dup_fdb_pk, n_fdb):5.2f}%)"
    )
    print(
        f"  * feedbacks duplikat 1:1 registration_id   : {dup_fdb_1to1:>4} ({pct(dup_fdb_1to1, n_fdb):5.2f}%)"
    )
    if dup_fdb_1to1 > 0:
        anomaly_matrix.append(
            ("feedbacks", "registration_id", "Duplicate 1:1 Registration ID", dup_fdb_1to1, n_fdb)
        )

    # -------------------------------------------------------------
    # 3. AUDIT DIMENSI INTEGRITAS REFERENSIAL
    # -------------------------------------------------------------
    print("\n" + "-" * 78)
    print("DIMENSI 3: INTEGRITAS REFERENSIAL (FOREIGN KEYS & ELIGIBILITY)")
    print("-" * 78)

    event_id_set = set(event_ids)
    reg_id_set = set(reg_ids)
    reg_event_map = {r["registration_id"]: r["event_id"] for r in regs}
    att_attended_regs = {a["registration_id"] for a in atts if a["is_attended"] == "true"}

    orphan_regs = sum(1 for r in regs if r["event_id"] not in event_id_set)
    orphan_atts = sum(1 for a in atts if a["registration_id"] not in reg_id_set)
    mismatch_atts = sum(
        1
        for a in atts
        if a["registration_id"] in reg_event_map
        and a["event_id"] != reg_event_map[a["registration_id"]]
    )
    unauth_fdbs = sum(1 for f in fdbs if f["registration_id"] not in att_attended_regs)

    print(f"  * registrations orphan (event_id)          : {orphan_regs:>4}")
    print(
        f"  * attendances orphan (registration_id)     : {orphan_atts:>4} ({pct(orphan_atts, n_att):5.2f}%)"
    )
    print(f"  * attendances mismatch event_id            : {mismatch_atts:>4}")
    print(
        f"  * feedbacks unauthorized / orphan          : {unauth_fdbs:>4} ({pct(unauth_fdbs, n_fdb):5.2f}%)"
    )
    if orphan_atts > 0:
        anomaly_matrix.append(
            ("attendances", "registration_id", "Orphan Attendance Record", orphan_atts, n_att)
        )
    if unauth_fdbs > 0:
        anomaly_matrix.append(
            ("feedbacks", "registration_id", "Unauthorized / Orphan Feedback", unauth_fdbs, n_fdb)
        )

    # -------------------------------------------------------------
    # 4. AUDIT DIMENSI VALIDITAS FORMAT, ENUM & KONSISTENSI
    # -------------------------------------------------------------
    print("\n" + "-" * 78)
    print("DIMENSI 4: VALIDITAS FORMAT, ENUM `snake_case`, & KONSISTENSI")
    print("-" * 78)

    invalid_ev_ids = sum(1 for r in events if not REGEX_PATTERNS["event_id"].match(r["event_id"]))
    invalid_reg_ids = sum(
        1 for r in regs if not REGEX_PATTERNS["registration_id"].match(r["registration_id"])
    )
    invalid_att_ids = sum(
        1 for r in atts if not REGEX_PATTERNS["attendance_id"].match(r["attendance_id"])
    )
    invalid_fdb_ids = sum(
        1 for r in fdbs if not REGEX_PATTERNS["feedback_id"].match(r["feedback_id"])
    )
    print(
        f"  * Format regex ID tidak baku (ev/reg/att/fdb): {invalid_ev_ids}/{invalid_reg_ids}/{invalid_att_ids}/{invalid_fdb_ids}"
    )

    invalid_themes = [r["theme"] for r in events if r["theme"] not in VALID_ENUMS["theme"]]
    invalid_locs = [
        r["location_type"] for r in events if r["location_type"] not in VALID_ENUMS["location_type"]
    ]
    invalid_statuses = [r["status"] for r in events if r["status"] not in VALID_ENUMS["status"]]
    unnorm_contacts = sum(
        1
        for r in regs
        if r["user_contact"] and r["user_contact"] != r["user_contact"].lower().strip()
    )
    false_with_att_at = sum(
        1 for a in atts if a["is_attended"] == "false" and a["attended_at"].strip()
    )
    nonstd_sentiments = [
        f["sentiment"]
        for f in fdbs
        if f["sentiment"] and f["sentiment"] not in VALID_ENUMS["sentiment"]
    ]
    cross_loc_bad = sum(
        1
        for r in events
        if (
            r["location_type"] == "javara_store_kemang"
            and r["location_name"]
            and "Kemang" not in r["location_name"]
        )
        or (r["location_type"] == "partner_location" and "Flagship Store" in r["location_name"])
    )

    oob_conf = 0
    for f in fdbs:
        c = f["confidence"].strip()
        if c:
            try:
                val = float(c)
                if not (0.0 <= val <= 1.0):
                    oob_conf += 1
            except ValueError:
                oob_conf += 1

    print(
        f"  * events.theme non-baku                    : {len(invalid_themes):>4} ({pct(len(invalid_themes), n_ev):5.2f}%) -> {dict(Counter(invalid_themes))}"
    )
    print(
        f"  * events.location_type non-baku            : {len(invalid_locs):>4} ({pct(len(invalid_locs), n_ev):5.2f}%) -> {dict(Counter(invalid_locs))}"
    )
    print(f"  * events.status tidak valid                : {len(invalid_statuses):>4}")
    print(f"  * Inkonsistensi silang lokasi vs alamat    : {cross_loc_bad:>4}")
    print(
        f"  * registrations.user_contact unnormalized  : {unnorm_contacts:>4} ({pct(unnorm_contacts, n_reg):5.2f}%)"
    )
    print(
        f"  * attendances false dengan timestamp terisi: {false_with_att_at:>4} ({pct(false_with_att_at, n_att):5.2f}%)"
    )
    print(
        f"  * feedbacks.sentiment non-baku             : {len(nonstd_sentiments):>4} ({pct(len(nonstd_sentiments), n_fdb):5.2f}%) -> {dict(Counter(nonstd_sentiments))}"
    )
    print(
        f"  * feedbacks.confidence di luar [0.0, 1.0]  : {oob_conf:>4} ({pct(oob_conf, n_fdb):5.2f}%)"
    )
    total_conf_anom = sent_only_null + conf_only_null + oob_conf
    print(
        f"  * feedbacks total pasangan/confidence rusak: {total_conf_anom:>4} ({pct(total_conf_anom, n_fdb):5.2f}%)"
    )

    if invalid_themes:
        anomaly_matrix.append(
            ("events", "theme", "Non-Standard Theme Format", len(invalid_themes), n_ev)
        )
    if invalid_locs:
        anomaly_matrix.append(
            ("events", "location_type", "Non-Standard Location Category", len(invalid_locs), n_ev)
        )
    if unnorm_contacts > 0:
        anomaly_matrix.append(
            (
                "registrations",
                "user_contact",
                "Unnormalized Contact (Case/Whitespace)",
                unnorm_contacts,
                n_reg,
            )
        )
    if false_with_att_at > 0:
        anomaly_matrix.append(
            (
                "attendances",
                "attended_at",
                "False Attendance With Timestamp",
                false_with_att_at,
                n_att,
            )
        )
    if nonstd_sentiments:
        anomaly_matrix.append(
            (
                "feedbacks",
                "sentiment",
                "Non-Standard Sentiment Label",
                len(nonstd_sentiments),
                n_fdb,
            )
        )
    if oob_conf > 0:
        anomaly_matrix.append(
            ("feedbacks", "confidence", "Out-of-Range Confidence Value", oob_conf, n_fdb)
        )

    # -------------------------------------------------------------
    # 5. AUDIT BOUNDARY, STATUS LIFECYCLE, & HADIR > PENDAFTAR
    # -------------------------------------------------------------
    print("\n" + "-" * 78)
    print("DIMENSI 5: BATASAN BISNIS, SIKLUS 5 STATUS & KARDINALITAS ULASAN")
    print("-" * 78)

    status_dist = Counter(r["status"] for r in events)
    print(f"  * Distribusi status events                 : {dict(status_dist)}")

    invalid_target = sum(
        1 for r in events if r["target_participants"].strip() and int(r["target_participants"]) < 1
    )
    ev_status_map = {r["event_id"]: r["status"] for r in events}
    ev_sched_map = {r["event_id"]: parse_iso_utc(r["scheduled_at"]) for r in events}
    ev_created_map = {r["event_id"]: parse_iso_utc(r["created_at"]) for r in events}
    regs_on_draft = sum(1 for r in regs if ev_status_map.get(r["event_id"]) == "draft")
    atts_bad_status = sum(
        1 for a in atts if ev_status_map.get(a["event_id"]) in ("draft", "published", "cancelled")
    )
    fdbs_bad_status = sum(1 for f in fdbs if ev_status_map.get(f["event_id"]) != "completed")
    chrono_reg_bad = sum(
        1
        for r in regs
        if parse_iso_utc(r["registered_at"])
        and ev_sched_map.get(r["event_id"])
        and ev_created_map.get(r["event_id"])
        and not (
            ev_created_map[r["event_id"]]
            <= parse_iso_utc(r["registered_at"])
            <= ev_sched_map[r["event_id"]]
        )
    )
    chrono_fdb_bad = sum(
        1
        for f in fdbs
        if parse_iso_utc(f["submitted_at"])
        and ev_sched_map.get(f["event_id"])
        and parse_iso_utc(f["submitted_at"]) < ev_sched_map[f["event_id"]]
    )
    print(f"  * target_participants < 1                  : {invalid_target:>4}")
    print(
        f"  * Pelanggaran aturan status (reg/att/fdb)  : {regs_on_draft}/{atts_bad_status}/{fdbs_bad_status}"
    )
    print(f"  * Pelanggaran kronologi (reg/fdb)          : {chrono_reg_bad}/{chrono_fdb_bad}")

    reg_counts = Counter(r["event_id"] for r in regs)
    att_counts = Counter(a["event_id"] for a in atts if a["is_attended"] == "true")
    over_att_events = []
    for eid, att_c in att_counts.items():
        reg_c = reg_counts.get(eid, 0)
        if att_c > reg_c:
            over_att_events.append((eid, reg_c, att_c))
    print(f"  * Event dengan Hadir > Pendaftar           : {len(over_att_events)} event")
    for eid, rc, ac in over_att_events:
        print(f"      - {eid}: Pendaftar={rc}, Hadir={ac}")
    if over_att_events:
        anomaly_matrix.append(
            ("attendances", "event_id", "Events With Hadir > Pendaftar", len(over_att_events), n_ev)
        )

    unique_fdb_texts = len({f["feedback_text"] for f in fdbs if f["feedback_text"].strip()})
    sent_counter = Counter(f["sentiment"].strip().lower() for f in fdbs)
    pos_c = sent_counter.get("positive", 0) + sent_counter.get("positif", 0)
    neg_c = sent_counter.get("negative", 0) + sent_counter.get("negatif", 0)
    unc_c = sent_counter.get("", 0)
    print("\n[Kardinalitas & Distribusi Sentimen Feedbacks Raw]")
    print(f"  * Total baris ulasan   : {n_fdb}")
    print(f"  * Teks unik (non-null) : {unique_fdb_texts} teks unik (template simulasi)")
    print(
        f"  * Distribusi sentimen  : positive={pos_c} ({pct(pos_c, n_fdb):.2f}%), negative={neg_c} ({pct(neg_c, n_fdb):.2f}%), unclassified={unc_c} ({pct(unc_c, n_fdb):.2f}%)"
    )

    # -------------------------------------------------------------
    # REKAPITULASI MATRIKS ANOMALI (1-3% PER JENIS)
    # -------------------------------------------------------------
    print("\n" + "=" * 78)
    print("MATRIKS ANOMALI TERDETEKSI:")
    print(f"{'Tabel':<15} | {'Kolom':<25} | {'Tipe Anomali':<42} | {'Jml':>5} | {'%':>6}")
    print("-" * 105)
    total_found = 0
    for tbl, col, atype, cnt, base_n in anomaly_matrix:
        print(f"{tbl:<15} | {col:<25} | {atype:<42} | {cnt:>5} | {pct(cnt, base_n):5.2f}%")
        total_found += cnt
    print("-" * 105)
    print(
        f"TOTAL ANOMALI TERDETEKSI: {total_found} kasus lintas {len(anomaly_matrix)} kategori temuan."
    )
    print("=" * 78)


if __name__ == "__main__":
    run_assessment()
