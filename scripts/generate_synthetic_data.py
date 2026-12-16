"""
Script Generator Dataset Synthetic - Proyek Capstone Asah 2026
Use Case: Javara Event Management & AI-Powered Promotional Content
Tim: A26-CS286
Penanggung Jawab: Krisna Indra Sakti Wibowo Nugroho (DS002B6Y1898) - Data Science Specialist
Klasifikasi Dataset: Synthetic Data for Academic Capstone Asah 2026 (Fiktif & Simulasi)
Versi Kontrak: v1.2.0 (Selaras Kontrak API v1.2-draft & Prisma ORM)

Catatan Teknis:
- Berkas feedbacks_raw.csv di sini khusus untuk simulasi metrik bisnis dashboard dan database seeder.
- Dataset pelatihan model klasifikasi NLP sentimen disediakan secara khusus dan independen oleh scripts/generate_feedback_dataset.py (data/sentiment/).
"""

import csv
import os
import random
from collections import Counter
from datetime import datetime, timedelta

# Inisialisasi random seed agar data deterministik dan reproducible
random.seed(42)

# Resolusi direktori root repositori (2 tingkat dari scripts/)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT_DIR = os.path.join(BASE_DIR, "data", "raw")
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ---------------------------------------------------------
# 1. PARAMETER BISNIS JAVARA CULTURE (KONTRAK DATA v1.2.0)
# ---------------------------------------------------------

THEMES = ["shop", "eat", "learn", "artisan_collab", "workshop_tasting"]
LOCATION_TYPES = ["javara_store_kemang", "partner_location"]
STATUSES = ["draft", "published", "ongoing", "completed", "cancelled"]
SENTIMENTS = ["positive", "negative"]

KEMANG_ADDRESS = "Javara Flagship Store, Jl. Kemang Raya No. 55, Jakarta Selatan"
PARTNER_ADDRESSES = [
    "Nusa Gastronomy Studio, Jl. Kemang Raya No. 81, Jakarta Selatan",
    "Kebun Kumara Urban Space, Situ Gintung, Tangerang Selatan",
    "Studio Dapur Komunitas Organik, Jl. Senopati No. 24, Jakarta Selatan",
    "Artisan Roastery Cafe, Jl. Gandaria Tengah III No. 12, Jakarta Selatan",
]

COLLABORATORS = [
    "Chef Ragil Imam Wibowo",
    "Komunitas Slow Food Indonesia",
    "Restoran Nusa Gastronomy",
    "Barista Artisan Roastery",
    "Komunitas Organik Indonesia",
    "Chef Fernando Sindu",
    "Kebun Kumara Urban Farming",
    "Baker Sourdough Heritage",
    "Asosiasi Petani Organik Jawa Barat",
    "Komunitas Teh Alami Nusantara",
]

EVENT_TITLES_TEMPLATES = [
    ("Artisan Tea Blending & Heritage Food Tasting", "workshop_tasting"),
    ("Mengenal Varietas Beras Warisan Nusantara", "learn"),
    ("Eksplorasi Rempah Lokal Bersama Pakar Kuliner", "eat"),
    ("Workshop Sourdough Menggunakan Ragi Alami", "workshop_tasting"),
    ("Pasar Artisan Javara: Belanja Sehat Akhir Pekan", "shop"),
    ("Cooking Class: Olahan Singkong Fermentasi", "eat"),
    ("Kelas Seduh Madu Hutan & Herbal Alami", "learn"),
    ("Kolaborasi Kuliner Nusantara Ramah Lingkungan", "artisan_collab"),
    ("Workshop Meracik Garam Kristal Kusamba", "workshop_tasting"),
    ("Diskusi Pangan Lokal Berkelanjutan & Kedaulatan Tani", "learn"),
    ("Tasting Session: Cokelat Artisan Papua & Flores", "eat"),
    ("Bazar Komunitas Pangan Alami & Organik", "shop"),
    ("Pelatihan Fermentasi Sayur Tradisional Kimchi Lokal", "workshop_tasting"),
    ("Fine Dining Experience: Pangan Liar Nusantara", "artisan_collab"),
    ("Eksplorasi Gula Lontar & Pemanis Alami Rendah Glikemik", "learn"),
]

FIRST_NAMES = [
    "Aditya",
    "Budi",
    "Citra",
    "Dewi",
    "Eko",
    "Fajar",
    "Gita",
    "Hendra",
    "Indah",
    "Joko",
    "Kartika",
    "Lestari",
    "Muhammad",
    "Nurul",
    "Oki",
    "Pratama",
    "Qonita",
    "Rian",
    "Siti",
    "Tri",
    "Utami",
    "Vina",
    "Wahyu",
    "Yoga",
    "Zahra",
    "Anisa",
    "Bambang",
    "Dimas",
    "Fitri",
    "Gilang",
    "Hana",
]

LAST_NAMES = [
    "Pratama",
    "Santoso",
    "Wijaya",
    "Kusuma",
    "Saputra",
    "Wibowo",
    "Hidayat",
    "Nugroho",
    "Setiawan",
    "Utomo",
    "Ramadhan",
    "Siregar",
    "Nasution",
    "Purnama",
    "Kurniawan",
    "Suryono",
    "Handayani",
    "Wahyuni",
    "Hartono",
    "Lestari",
]

FEEDBACK_POSITIVE_TEMPLATES = [
    "Acaranya sangat seru dan membuka wawasan tentang mutu pangan lokal Javara!",
    "Penjelasan pemateri sangat detail, produk artisan yang dicicipi luar biasa lezat.",
    "Senang sekali bisa ikut workshop di Javara Kemang, suasananya nyaman dan ramah.",
    "Bahan pangan yang dipakai sangat berkualitas dan alami. Sangat menginspirasi!",
    "Event yang edukatif! Jadi lebih menghargai petani lokal dan kuliner warisan nusantara.",
    "Makanannya enak sekali, kolaborasi chef dan Javara benar-benar memuaskan.",
    "Fasilitas lengkap, hands-on workshop terstruktur rapi, staf Javara sangat membantu.",
    "Sangat berkesan! Produk beras warisan dan teh herbalnya langsung saya beli di toko.",
    "Penyampaian materi santai dan mudah dimengerti, waktu acaranya pas dan teratur.",
    "Acara yang luar biasa! Menambah pengalaman baru tentang keanekaragaman pangan lokal kita.",
]

FEEDBACK_NEGATIVE_TEMPLATES = [
    "Ruangan workshop di Kemang agak sempit saat peserta penuh, sirkulasi udara kurang.",
    "Waktu mulai acara molor sekitar 25 menit dari jadwal yang tertera di tiket.",
    "Tempat parkir di lokasi mitra sangat terbatas dan menyulitkan peserta pembawa kendaraan.",
    "Materi presentasi terlalu cepat dijelaskan, bagian praktek langsung terasa terburu-buru.",
    "Sesi tanya jawab kurang lama, masih banyak hal yang belum sempat dibahas tuntas.",
    "Sound system sempat berdengung di tengah acara, agak mengganggu fokus mendengarkan.",
    "Informasi petunjuk masuk ke ruangan acara di lokasi kurang jelas.",
    "Porsi cicipan pangan artisan agak terlalu sedikit untuk ukuran sesi tasting bersama.",
]


def main():
    # ---------------------------------------------------------
    # 2. GENERATE MASTER DATA EVENTS (320 UNIK)
    # ---------------------------------------------------------
    print("1. Meng-generate master data events (v1.2.0)...")
    events_data = []
    total_events_target = 320

    base_date = datetime(2025, 1, 15, 3, 0, 0)
    daily_event_counter = {}

    for i in range(1, total_events_target + 1):
        template_title, template_theme = random.choice(EVENT_TITLES_TEMPLATES)
        variant = f"Vol. {(i % 8) + 1}" if i > 30 else ""
        title = f"{template_title} {variant}".strip()
        theme = template_theme

        event_hour_utc = random.choice([2, 3, 6, 7, 9])

        # Penentuan tanggal & status mengacu pada tanggal referensi 28 Nov 2026:
        # - i <= 304: < 28 Nov 2026 (completed ~96%, cancelled ~4%)
        # - i 305..308: tepat 28 Nov 2026 (4 event ongoing)
        # - i 309..320: 29 Nov - 26 Des 2026 (published & draft >= 5 di Des 2026)
        if i <= 304:
            days_offset = int((i - 1) * (681.0 / 303.0))
            schedule_dt = (base_date + timedelta(days=days_offset)).replace(
                hour=event_hour_utc, minute=0, second=0
            )
            status = "completed" if random.random() > 0.04 else "cancelled"
        elif i <= 308:
            schedule_dt = datetime(2026, 11, 28, event_hour_utc, 0, 0)
            status = "ongoing"
        else:
            future_offset = (i - 309) * 2 + 1  # 29 Nov - 21 Des 2026
            schedule_dt = datetime(2026, 11, 28, event_hour_utc, 0, 0) + timedelta(
                days=future_offset
            )
            status = "draft" if schedule_dt.month == 12 and i >= 316 else "published"

        date_str_key = schedule_dt.strftime("%Y%m%d")
        daily_event_counter[date_str_key] = daily_event_counter.get(date_str_key, 0) + 1
        event_seq = daily_event_counter[date_str_key]

        event_id = f"EVT-{date_str_key}-{event_seq:03d}"
        scheduled_at_str = schedule_dt.strftime("%Y-%m-%dT%H:%M:%SZ")

        if random.random() < 0.65:
            loc_type = "javara_store_kemang"
            loc_name = KEMANG_ADDRESS
        else:
            loc_type = "partner_location"
            loc_name = random.choice(PARTNER_ADDRESSES)

        collaborator = random.choice(COLLABORATORS) if random.random() < 0.75 else ""
        target_participants = random.choice([20, 25, 30, 35, 40, 50, 60])

        # created_at wajib <= registered_at (registered_at max 14 hari + 8 jam sebelum event)
        created_at_dt = schedule_dt - timedelta(
            days=random.randint(16, 30), hours=random.randint(1, 5)
        )
        created_at_str = created_at_dt.strftime("%Y-%m-%dT%H:%M:%SZ")

        events_data.append(
            {
                "event_id": event_id,
                "title": title,
                "theme": theme,
                "scheduled_at": scheduled_at_str,
                "location_type": loc_type,
                "location_name": loc_name,
                "collaborator": collaborator,
                "target_participants": str(target_participants),
                "status": status,
                "created_at": created_at_str,
            }
        )

    # ---------------------------------------------------------
    # 3. GENERATE REGISTRATIONS, ATTENDANCES, FEEDBACKS (BERSIH)
    # ---------------------------------------------------------
    print("2. Meng-generate pendaftaran, presensi, dan ulasan (v1.2.0)...")
    registrations_data = []
    attendances_data = []
    feedbacks_data = []

    reg_daily_counter = {}
    att_daily_counter = {}
    fdb_daily_counter = {}
    reserved_unclassified_idx = set()

    for ev in events_data:
        status = ev["status"]
        if status == "draft":
            continue

        if status == "cancelled" and random.random() < 0.70:
            continue

        target = int(ev["target_participants"])
        pendaftar_ratio = random.uniform(0.70, 1.25)
        total_reg = max(1, int(target * pendaftar_ratio))

        ev_date = datetime.strptime(ev["scheduled_at"], "%Y-%m-%dT%H:%M:%SZ")
        used_contacts = set()

        for r in range(total_reg):
            reg_date = ev_date - timedelta(days=random.randint(1, 14), hours=random.randint(1, 8))
            reg_date_str = reg_date.strftime("%Y-%m-%dT%H:%M:%SZ")
            reg_day_key = reg_date.strftime("%Y%m%d")

            reg_daily_counter[reg_day_key] = reg_daily_counter.get(reg_day_key, 0) + 1
            reg_seq = reg_daily_counter[reg_day_key]
            reg_id = f"REG-{reg_day_key}-{reg_seq:04d}"

            name = f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"
            contact_user = name.lower().replace(" ", ".") + str(random.randint(10, 99))
            email = f"{contact_user}@example.com"
            if email in used_contacts:
                email = f"{contact_user}.alt{r}@example.com"
            used_contacts.add(email)

            telegram_id = (
                str(random.randint(100000000, 999999999)) if random.random() < 0.45 else ""
            )

            registrations_data.append(
                {
                    "registration_id": reg_id,
                    "event_id": ev["event_id"],
                    "user_name": name,
                    "user_contact": email,
                    "telegram_chat_id": telegram_id,
                    "registered_at": reg_date_str,
                }
            )

            # Presensi hanya untuk event completed dan ongoing
            if status in ("completed", "ongoing"):
                att_day_key = ev_date.strftime("%Y%m%d")
                att_daily_counter[att_day_key] = att_daily_counter.get(att_day_key, 0) + 1
                att_seq = att_daily_counter[att_day_key]
                att_id = f"ATT-{att_day_key}-{att_seq:04d}"

                if status == "completed":
                    is_attended = random.random() < random.uniform(0.75, 0.90)
                else:
                    is_attended = random.random() < 0.65

                if is_attended:
                    att_time = ev_date + timedelta(minutes=random.randint(-15, 30))
                    att_time_str = att_time.strftime("%Y-%m-%dT%H:%M:%SZ")
                else:
                    att_time_str = ""

                attendances_data.append(
                    {
                        "attendance_id": att_id,
                        "registration_id": reg_id,
                        "event_id": ev["event_id"],
                        "is_attended": "true" if is_attended else "false",
                        "attended_at": att_time_str,
                    }
                )

                # Feedback H+1 hanya untuk event completed & peserta is_attended == true
                if status == "completed" and is_attended and random.random() < 0.60:
                    fdb_date = ev_date + timedelta(days=1, hours=random.randint(2, 6))
                    fdb_day_key = fdb_date.strftime("%Y%m%d")
                    fdb_daily_counter[fdb_day_key] = fdb_daily_counter.get(fdb_day_key, 0) + 1
                    fdb_seq = fdb_daily_counter[fdb_day_key]
                    fdb_id = f"FDB-{fdb_day_key}-{fdb_seq:04d}"

                    is_pos = random.random() < 0.83
                    feedback_text = random.choice(
                        FEEDBACK_POSITIVE_TEMPLATES if is_pos else FEEDBACK_NEGATIVE_TEMPLATES
                    )

                    # ~1.5% baris expected nullable unclassified sah
                    if random.random() < 0.015:
                        sentiment = ""
                        confidence = ""
                        reserved_unclassified_idx.add(len(feedbacks_data))
                    else:
                        sentiment = "positive" if is_pos else "negative"
                        confidence = f"{random.uniform(0.72, 0.99):.4f}"

                    feedbacks_data.append(
                        {
                            "feedback_id": fdb_id,
                            "registration_id": reg_id,
                            "event_id": ev["event_id"],
                            "feedback_text": feedback_text,
                            "sentiment": sentiment,
                            "confidence": confidence,
                            "submitted_at": fdb_date.strftime("%Y-%m-%dT%H:%M:%SZ"),
                        }
                    )

    # ---------------------------------------------------------
    # 4. INJEKSI ANOMALI TERENCANA SKALA 1-3% PER JENIS (DISJOINT)
    # ---------------------------------------------------------
    print("3. Menyuntikkan anomali data terencana skala 1-3% per jenis...")

    # --- 4A. ANOMALI EVENTS (basis 320 baris) ---
    used_ev_idx = set()

    # Pilih 8 event completed untuk skenario over_attendance lebih dulu agar aman dari mutasi lain
    completed_ev_indices = [
        idx for idx, ev in enumerate(events_data) if ev["status"] == "completed"
    ]
    over_att_ev_indices = completed_ev_indices[5:13]  # 8 event
    over_att_ev_ids = {events_data[idx]["event_id"] for idx in over_att_ev_indices}
    used_ev_idx.update(over_att_ev_indices)

    # 1) non_std_location_type (~2.8%, 9 baris: 6 Kemang, 3 Mitra)
    kemang_candidates = [
        idx
        for idx, ev in enumerate(events_data)
        if idx not in used_ev_idx
        and ev["location_type"] == "javara_store_kemang"
        and "Flagship Store" in ev["location_name"]
    ]
    kemang_loc_variants = ["javara store kemang", "Javara Kemang", "JAVARA_STORE_KEMANG"]
    for j, idx in enumerate(kemang_candidates[:6]):
        events_data[idx]["location_type"] = kemang_loc_variants[j % 3]
        used_ev_idx.add(idx)

    mitra_candidates = [
        idx
        for idx, ev in enumerate(events_data)
        if idx not in used_ev_idx
        and ev["location_type"] == "partner_location"
        and "Flagship Store" not in ev["location_name"]
    ]
    mitra_loc_variants = ["MITRA CAFE", "Lokasi Mitra", "LOKASI_MITRA"]
    for j, idx in enumerate(mitra_candidates[:3]):
        events_data[idx]["location_type"] = mitra_loc_variants[j % 3]
        used_ev_idx.add(idx)

    # 2) non_std_theme (~2.2%, 7 baris)
    theme_candidates = [idx for idx in range(len(events_data)) if idx not in used_ev_idx]
    theme_variants_map = {
        "workshop_tasting": "WORKSHOP_TASTING",
        "learn": "  learn  ",
        "artisan_collab": "Artisan Collab",
        "eat": "Eat",
        "shop": "  SHOP  ",
    }
    for idx in theme_candidates[:7]:
        cur_t = events_data[idx]["theme"]
        events_data[idx]["theme"] = theme_variants_map.get(cur_t, cur_t.upper())
        used_ev_idx.add(idx)

    # 3) missing_location_name (~1.9%, 6 baris khusus javara_store_kemang)
    miss_loc_candidates = [
        idx
        for idx, ev in enumerate(events_data)
        if idx not in used_ev_idx and ev["location_type"] == "javara_store_kemang"
    ]
    for idx in miss_loc_candidates[:6]:
        events_data[idx]["location_name"] = ""
        used_ev_idx.add(idx)

    # 4) missing_target_participants (~1.9%, 6 baris)
    miss_target_candidates = [idx for idx in range(len(events_data)) if idx not in used_ev_idx]
    for idx in miss_target_candidates[:6]:
        events_data[idx]["target_participants"] = ""
        used_ev_idx.add(idx)

    # --- 4B. ANOMALI REGISTRATIONS (~1-3% dari base N_reg) ---
    n_reg_base = len(registrations_data)
    safe_reg_indices = [
        idx for idx, r in enumerate(registrations_data) if r["event_id"] not in over_att_ev_ids
    ]
    random.shuffle(safe_reg_indices)

    n_miss_name = max(1, round(n_reg_base * 0.013))
    n_miss_contact = max(1, round(n_reg_base * 0.011))
    n_unnorm_contact = max(1, round(n_reg_base * 0.017))
    n_dup_reg_pk = max(1, round(n_reg_base * 0.013))
    n_dup_rsvp = max(1, round(n_reg_base * 0.011))

    cursor = 0
    miss_name_idx = safe_reg_indices[cursor : cursor + n_miss_name]
    cursor += n_miss_name
    miss_contact_idx = safe_reg_indices[cursor : cursor + n_miss_contact]
    cursor += n_miss_contact
    unnorm_contact_idx = safe_reg_indices[cursor : cursor + n_unnorm_contact]
    cursor += n_unnorm_contact
    dup_reg_pk_idx = safe_reg_indices[cursor : cursor + n_dup_reg_pk]
    cursor += n_dup_reg_pk
    dup_rsvp_idx = safe_reg_indices[cursor : cursor + n_dup_rsvp]
    cursor += n_dup_rsvp

    miss_contact_reg_ids = {registrations_data[idx]["registration_id"] for idx in miss_contact_idx}

    for idx in miss_name_idx:
        registrations_data[idx]["user_name"] = ""

    for idx in miss_contact_idx:
        registrations_data[idx]["user_contact"] = ""

    for idx in unnorm_contact_idx:
        c = registrations_data[idx]["user_contact"]
        parts = c.split("@")
        registrations_data[idx]["user_contact"] = f"  {parts[0].title()}@{parts[1].upper()}  "

    for idx in dup_reg_pk_idx:
        registrations_data.append(dict(registrations_data[idx]))

    for idx in dup_rsvp_idx:
        src = registrations_data[idx]
        reg_day_key = src["registered_at"][:10].replace("-", "")
        reg_daily_counter[reg_day_key] = reg_daily_counter.get(reg_day_key, 0) + 1
        new_rid = f"REG-{reg_day_key}-{reg_daily_counter[reg_day_key]:04d}"
        c = src["user_contact"]
        registrations_data.append(
            {
                "registration_id": new_rid,
                "event_id": src["event_id"],
                "user_name": src["user_name"],
                "user_contact": f" {c.upper()} ",
                "telegram_chat_id": src["telegram_chat_id"],
                "registered_at": src["registered_at"],
            }
        )

    # --- 4C. ANOMALI ATTENDANCES (~1-3% dari base N_att) ---
    n_att_base = len(attendances_data)
    false_counts = Counter(a["event_id"] for a in attendances_data if a["is_attended"] == "false")
    safe_true_att_idx = [
        idx
        for idx, a in enumerate(attendances_data)
        if a["is_attended"] == "true"
        and a["attended_at"]
        and a["event_id"] not in over_att_ev_ids
        and a["registration_id"] not in miss_contact_reg_ids
        and false_counts.get(a["event_id"], 0) >= 3
    ]
    safe_false_att_idx = [
        idx
        for idx, a in enumerate(attendances_data)
        if a["is_attended"] == "false"
        and a["event_id"] not in over_att_ev_ids
        and a["registration_id"] not in miss_contact_reg_ids
    ]
    random.shuffle(safe_true_att_idx)
    random.shuffle(safe_false_att_idx)

    n_miss_att_at = max(1, round(n_att_base * 0.020))
    n_false_att_at = max(1, round(n_att_base * 0.012))
    n_dup_att_1to1 = max(1, round(n_att_base * 0.011))

    miss_att_idx = safe_true_att_idx[:n_miss_att_at]
    # Batasi duplikat 1:1 maksimal 1 per event agar tidak memicu hadir > pendaftar di luar 8 event target
    dup_att_idx = []
    seen_dup_att_ev = set()
    for idx in safe_true_att_idx[n_miss_att_at:]:
        eid = attendances_data[idx]["event_id"]
        if eid not in seen_dup_att_ev:
            dup_att_idx.append(idx)
            seen_dup_att_ev.add(eid)
        if len(dup_att_idx) >= n_dup_att_1to1:
            break
    if len(dup_att_idx) < n_dup_att_1to1:
        for idx in safe_true_att_idx[n_miss_att_at:]:
            if idx not in dup_att_idx:
                dup_att_idx.append(idx)
            if len(dup_att_idx) >= n_dup_att_1to1:
                break
    false_att_idx = safe_false_att_idx[:n_false_att_at]

    ev_sched_lookup = {ev["event_id"]: ev["scheduled_at"] for ev in events_data}

    for idx in miss_att_idx:
        attendances_data[idx]["attended_at"] = ""

    for idx in false_att_idx:
        eid = attendances_data[idx]["event_id"]
        attendances_data[idx]["attended_at"] = ev_sched_lookup[eid]

    for idx in dup_att_idx:
        src = attendances_data[idx]
        att_day_key = src["event_id"][4:12]
        att_daily_counter[att_day_key] = att_daily_counter.get(att_day_key, 0) + 1
        new_aid = f"ATT-{att_day_key}-{att_daily_counter[att_day_key]:04d}"
        attendances_data.append(
            {
                "attendance_id": new_aid,
                "registration_id": src["registration_id"],
                "event_id": src["event_id"],
                "is_attended": src["is_attended"],
                "attended_at": src["attended_at"],
            }
        )

    # Suntikkan ~1.2% orphan attendance pada 8 event completed penuh hadir (memicu >= 5 event hadir > pendaftar)
    n_orphan_att = max(16, round(n_att_base * 0.012))
    orphan_per_ev = max(2, n_orphan_att // len(over_att_ev_indices))
    orphan_seq = 1
    for ev_idx in over_att_ev_indices:
        ev = events_data[ev_idx]
        eid = ev["event_id"]
        # Pastikan seluruh peserta valid pada event ini hadir agar orphan langsung memicu hadir > pendaftar
        for a in attendances_data:
            if a["event_id"] == eid and a["is_attended"] == "false":
                a["is_attended"] = "true"
                a["attended_at"] = ev["scheduled_at"]
        for _ in range(orphan_per_ev):
            attendances_data.append(
                {
                    "attendance_id": f"ATT-20250999-{orphan_seq:04d}",
                    "registration_id": f"REG-ORPHAN-{orphan_seq:04d}",
                    "event_id": eid,
                    "is_attended": "true",
                    "attended_at": ev["scheduled_at"],
                }
            )
            orphan_seq += 1

    # --- 4D. ANOMALI FEEDBACKS (~1-3% dari base N_fdb) ---
    n_fdb_base = len(feedbacks_data)
    safe_fdb_idx = [
        idx
        for idx, fdb in enumerate(feedbacks_data)
        if idx not in reserved_unclassified_idx
        and fdb["registration_id"] not in miss_contact_reg_ids
        and fdb["event_id"] not in over_att_ev_ids
    ]
    random.shuffle(safe_fdb_idx)

    n_miss_fdb_text = max(1, round(n_fdb_base * 0.012))
    n_nonstd_sent = max(1, round(n_fdb_base * 0.020))
    n_miss_conf = max(1, round(n_fdb_base * 0.008))
    n_oob_conf = max(1, round(n_fdb_base * 0.007))
    n_wild_conf = max(1, round(n_fdb_base * 0.004))
    n_dup_fdb_1to1 = max(1, round(n_fdb_base * 0.011))
    n_unauth_fdb = max(1, round(n_fdb_base * 0.011))

    fc = 0
    miss_fdb_text_idx = safe_fdb_idx[fc : fc + n_miss_fdb_text]
    fc += n_miss_fdb_text
    nonstd_sent_idx = safe_fdb_idx[fc : fc + n_nonstd_sent]
    fc += n_nonstd_sent
    miss_conf_idx = safe_fdb_idx[fc : fc + n_miss_conf]
    fc += n_miss_conf
    oob_conf_idx = safe_fdb_idx[fc : fc + n_oob_conf]
    fc += n_oob_conf
    wild_conf_idx = safe_fdb_idx[fc : fc + n_wild_conf]
    fc += n_wild_conf
    dup_fdb_idx = safe_fdb_idx[fc : fc + n_dup_fdb_1to1]
    fc += n_dup_fdb_1to1

    for idx in miss_fdb_text_idx:
        feedbacks_data[idx]["feedback_text"] = ""

    pos_variants = ["POSITIF", "Positive", " positif "]
    neg_variants = ["NEGATIF", "Negative", " negatif "]
    for j, idx in enumerate(nonstd_sent_idx):
        cur_s = feedbacks_data[idx]["sentiment"]
        if cur_s == "positive":
            feedbacks_data[idx]["sentiment"] = pos_variants[j % 3]
        else:
            feedbacks_data[idx]["sentiment"] = neg_variants[j % 3]

    for idx in miss_conf_idx:
        feedbacks_data[idx]["confidence"] = ""

    oob_vals = ["1.2500", "-0.1200", "1.0800", "-0.0500"]
    for j, idx in enumerate(oob_conf_idx):
        feedbacks_data[idx]["confidence"] = oob_vals[j % len(oob_vals)]

    for idx in wild_conf_idx:
        feedbacks_data[idx]["sentiment"] = ""
        feedbacks_data[idx]["confidence"] = "0.8500"

    for idx in dup_fdb_idx:
        src = feedbacks_data[idx]
        fdb_day_key = src["submitted_at"][:10].replace("-", "")
        fdb_daily_counter[fdb_day_key] = fdb_daily_counter.get(fdb_day_key, 0) + 1
        new_fid = f"FDB-{fdb_day_key}-{fdb_daily_counter[fdb_day_key]:04d}"
        feedbacks_data.append(
            {
                "feedback_id": new_fid,
                "registration_id": src["registration_id"],
                "event_id": src["event_id"],
                "feedback_text": src["feedback_text"],
                "sentiment": src["sentiment"],
                "confidence": src["confidence"],
                "submitted_at": src["submitted_at"],
            }
        )

    # Unauthorized feedback dari peserta is_attended == false pada event completed (dan orphan)
    unauth_candidates = [
        a
        for a in attendances_data
        if a["is_attended"] == "false"
        and a["event_id"] not in over_att_ev_ids
        and a["registration_id"] not in miss_contact_reg_ids
    ]
    n_from_false = min(len(unauth_candidates), int(n_unauth_fdb * 0.75))
    for k in range(n_from_false):
        a = unauth_candidates[k]
        ev_dt = datetime.strptime(ev_sched_lookup[a["event_id"]], "%Y-%m-%dT%H:%M:%SZ")
        sub_dt = ev_dt + timedelta(days=1, hours=3)
        sub_day = sub_dt.strftime("%Y%m%d")
        fdb_daily_counter[sub_day] = fdb_daily_counter.get(sub_day, 0) + 1
        feedbacks_data.append(
            {
                "feedback_id": f"FDB-{sub_day}-{fdb_daily_counter[sub_day]:04d}",
                "registration_id": a["registration_id"],
                "event_id": a["event_id"],
                "feedback_text": FEEDBACK_POSITIVE_TEMPLATES[0],
                "sentiment": "positive",
                "confidence": "0.8800",
                "submitted_at": sub_dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
            }
        )

    n_from_orphan = n_unauth_fdb - n_from_false
    completed_ev_ref = events_data[completed_ev_indices[0]]
    for m in range(1, n_from_orphan + 1):
        ev_dt = datetime.strptime(completed_ev_ref["scheduled_at"], "%Y-%m-%dT%H:%M:%SZ")
        sub_dt = ev_dt + timedelta(days=1, hours=4)
        sub_day = sub_dt.strftime("%Y%m%d")
        fdb_daily_counter[sub_day] = fdb_daily_counter.get(sub_day, 0) + 1
        feedbacks_data.append(
            {
                "feedback_id": f"FDB-{sub_day}-{fdb_daily_counter[sub_day]:04d}",
                "registration_id": f"REG-UNAUTH-{m:04d}",
                "event_id": completed_ev_ref["event_id"],
                "feedback_text": FEEDBACK_NEGATIVE_TEMPLATES[0],
                "sentiment": "negative",
                "confidence": "0.8100",
                "submitted_at": sub_dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
            }
        )

    # --- 4E. INJEKSI DUPLIKAT PK EVENTS DI AKHIR (7 BARIS = ~2.2%) ---
    clean_ev_for_dup = [idx for idx in range(total_events_target) if idx not in used_ev_idx]
    for idx in clean_ev_for_dup[:7]:
        events_data.append(dict(events_data[idx]))

    # ---------------------------------------------------------
    # 5. MENYIMPAN KE BERKAS CSV (data/raw/) TANPA KOMENTAR HEADER
    # ---------------------------------------------------------
    print("4. Menyimpan dataset mentah ke direktori data/raw/...")

    def save_raw_csv(filename, fieldnames, data):
        filepath = os.path.join(OUTPUT_DIR, filename)
        with open(filepath, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames, lineterminator="\n")
            writer.writeheader()
            writer.writerows(data)
        print(f"   -> {filename:<22} : {len(data):>6} baris")

    save_raw_csv(
        "events_raw.csv",
        [
            "event_id",
            "title",
            "theme",
            "scheduled_at",
            "location_type",
            "location_name",
            "collaborator",
            "target_participants",
            "status",
            "created_at",
        ],
        events_data,
    )

    save_raw_csv(
        "registrations_raw.csv",
        [
            "registration_id",
            "event_id",
            "user_name",
            "user_contact",
            "telegram_chat_id",
            "registered_at",
        ],
        registrations_data,
    )

    save_raw_csv(
        "attendances_raw.csv",
        ["attendance_id", "registration_id", "event_id", "is_attended", "attended_at"],
        attendances_data,
    )

    save_raw_csv(
        "feedbacks_raw.csv",
        [
            "feedback_id",
            "registration_id",
            "event_id",
            "feedback_text",
            "sentiment",
            "confidence",
            "submitted_at",
        ],
        feedbacks_data,
    )

    print("\n" + "=" * 68)
    print("HASIL GENERASI DATASET SYNTHETIC v1.2.0 (RAW):")
    print(f"Total Events         : {len(events_data)} (320 unik + 7 duplikat PK)")
    print(f"Total Registrations  : {len(registrations_data)}")
    print(f"Total Attendances    : {len(attendances_data)}")
    print(f"Total Feedbacks      : {len(feedbacks_data)}")
    print("Status: Berhasil digenerate ulang 100% deterministik & sesuai Kontrak v1.2.0.")
    print("=" * 68)


if __name__ == "__main__":
    main()
