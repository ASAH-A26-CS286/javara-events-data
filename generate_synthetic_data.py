"""
Script Generator Dataset Synthetic - Proyek Capstone Asah 2026
Use Case: Javara Event Management & AI-Powered Promotional Content
Tim: A26-CS286
Penanggung Jawab: Krisna Indra Sakti Wibowo Nugroho (DS002B6Y1898) – Data Science Specialist
Klasifikasi Dataset: Synthetic Data for Academic Capstone Asah 2026 (Fiktif & Simulasi)
Versi Kontrak: v1.1.0 (Prisma ORM & PostgreSQL Compliant)

Catatan Teknis:
- Berkas feedbacks_raw.csv di sini khusus untuk simulasi metrik bisnis dashboard dan database seeder.
- Dataset pelatihan model klasifikasi NLP sentimen disediakan secara khusus dan independen pada WBS 5.5.2.
"""

import os
import csv
import random
from datetime import datetime, timedelta

# Inisialisasi random seed agar data deterministik dan reproducible
random.seed(42)

# Direktori Output
OUTPUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "raw")
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ---------------------------------------------------------
# 1. PARAMETER BISNIS JAVARA CULTURE (KONTRAK DATA v1.1.0)
# ---------------------------------------------------------

THEMES = ["SHOP", "EAT", "LEARN", "ARTISAN_COLLAB", "WORKSHOP_TASTING"]
LOCATION_TYPES = ["JAVARA_STORE_KEMANG", "LOKASI_MITRA"]
STATUSES = ["DRAFT", "PUBLISHED", "COMPLETED", "CANCELLED"]
SENTIMENT_LABELS = ["POSITIF", "NEGATIF"]

COLLABORATORS = [
    "Chef Ragil Imam Wibowo", "Komunitas Slow Food Indonesia",
    "Restoran Nusa Gastronomy", "Barista Artisan Roastery",
    "Komunitas Organik Indonesia", "Chef Fernando Sindu",
    "Kebun Kumara Urban Farming", "Baker Sourdough Heritage",
    "Asosiasi Petani Organik Jawa Barat", "Komunitas Teh Alami Nusantara"
]

EVENT_TITLES_TEMPLATES = [
    ("Artisan Tea Blending & Heritage Food Tasting", "WORKSHOP_TASTING"),
    ("Mengenal Varietas Beras Warisan Nusantara", "LEARN"),
    ("Eksplorasi Rempah Lokal Bersama Pakar Kuliner", "EAT"),
    ("Workshop Sourdough Menggunakan Ragi Alami", "WORKSHOP_TASTING"),
    ("Pasar Artisan Javara: Belanja Sehat Akhir Pekan", "SHOP"),
    ("Cooking Class: Olahan Singkong Fermentasi", "EAT"),
    ("Kelas Seduh Madu Hutan & Herbal Alami", "LEARN"),
    ("Kolaborasi Kuliner Nusantara Ramah Lingkungan", "ARTISAN_COLLAB"),
    ("Workshop Meracik Garam Kristal Kusamba", "WORKSHOP_TASTING"),
    ("Diskusi Pangan Lokal Berkelanjutan & Kedaulatan Tani", "LEARN"),
    ("Tasting Session: Cokelat Artisan Papua & Flores", "EAT"),
    ("Bazar Komunitas Pangan Alami & Organik", "SHOP"),
    ("Pelatihan Fermentasi Sayur Tradisional Kimchi Lokal", "WORKSHOP_TASTING"),
    ("Fine Dining Experience: Pangan Liar Nusantara", "ARTISAN_COLLAB"),
    ("Eksplorasi Gula Lontar & Pemanis Alami Rendah Glikemik", "LEARN")
]

FIRST_NAMES = [
    "Aditya", "Budi", "Citra", "Dewi", "Eko", "Fajar", "Gita", "Hendra",
    "Indah", "Joko", "Kartika", "Lestari", "Muhammad", "Nurul", "Oki",
    "Pratama", "Qonita", "Rian", "Siti", "Tri", "Utami", "Vina", "Wahyu",
    "Yoga", "Zahra", "Anisa", "Bambang", "Dimas", "Fitri", "Gilang", "Hana"
]

LAST_NAMES = [
    "Pratama", "Santoso", "Wijaya", "Kusuma", "Saputra", "Wibowo", "Hidayat",
    "Nugroho", "Setiawan", "Utomo", "Ramadhan", "Siregar", "Nasution",
    "Purnama", "Kurniawan", "Suryono", "Handayani", "Wahyuni", "Hartono", "Lestari"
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
    "Acara yang luar biasa! Menambah pengalaman baru tentang keanekaragaman pangan lokal kita."
]

FEEDBACK_NEGATIVE_TEMPLATES = [
    "Ruangan workshop di Kemang agak sempit saat peserta penuh, sirkulasi udara kurang.",
    "Waktu mulai acara molor sekitar 25 menit dari jadwal yang tertera di tiket.",
    "Tempat parkir di lokasi mitra sangat terbatas dan menyulitkan peserta pembawa kendaraan.",
    "Materi presentasi terlalu cepat dijelaskan, bagian praktek langsung terasa terburu-buru.",
    "Sesi tanya jawab kurang lama, masih banyak hal yang belum sempat dibahas tuntas.",
    "Sound system sempat berdengung di tengah acara, agak mengganggu fokus mendengarkan.",
    "Informasi petunjuk masuk ke ruangan acara di lokasi kurang jelas.",
    "Porsi cicipan pangan artisan agak terlalu sedikit untuk ukuran sesi tasting berbayar."
]

# ---------------------------------------------------------
# 2. GENERATE ENTITAS: EVENTS (TARGET: >= 300 EVENT)
# ---------------------------------------------------------
print("1. Meng-generate master data events...")
events_data = []
total_events_target = 320 # Menghasilkan 320 event unik

base_date = datetime(2025, 1, 15, 3, 0, 0) # 10:00 WIB = 03:00 UTC
daily_event_counter = {}

for i in range(1, total_events_target + 1):
    # Template judul dan tema
    template_title, template_theme = random.choice(EVENT_TITLES_TEMPLATES)
    variant = f"Vol. {(i % 8) + 1}" if i > 30 else ""
    title = f"{template_title} {variant}".strip()
    theme = template_theme
    
    # Rentang jadwal: Jan 2025 s/d Des 2026 (~705 hari)
    # Jam UTC: 02:00 s/d 11:00 UTC (09:00 s/d 18:00 WIB)
    days_offset = int((i - 1) * 2.18)
    event_hour_utc = random.choice([2, 3, 6, 7, 9])
    schedule_dt = base_date + timedelta(days=days_offset)
    schedule_dt = schedule_dt.replace(hour=event_hour_utc, minute=0, second=0)
    
    date_str_key = schedule_dt.strftime("%Y%m%d")
    daily_event_counter[date_str_key] = daily_event_counter.get(date_str_key, 0) + 1
    event_seq = daily_event_counter[date_str_key]
    
    # Format ID Kontrak v1.1.0: EVT-YYYYMMDD-XXX (tepat 16 karakter)
    event_id = f"EVT-{date_str_key}-{event_seq:03d}"
    schedule_str = schedule_dt.strftime("%Y-%m-%dT%H:%M:%SZ")
    
    # Klasifikasi dan detail lokasi
    if random.random() < 0.65:
        loc_type = "JAVARA_STORE_KEMANG"
        loc_detail = "Javara Flagship Store, Jl. Kemang Raya No. 55, Jakarta Selatan"
    else:
        loc_type = "LOKASI_MITRA"
        loc_detail = random.choice([
            "Nusa Gastronomy Studio, Jl. Kemang Raya No. 81, Jakarta Selatan",
            "Kebun Kumara Urban Space, Situ Gintung, Tangerang Selatan",
            "Studio Dapur Komunitas Organik, Jl. Senopati No. 24, Jakarta Selatan",
            "Artisan Roastery Cafe, Jl. Gandaria Tengah III No. 12, Jakarta Selatan"
        ])
    
    # Kolaborator (nullable)
    collaborator = random.choice(COLLABORATORS) if random.random() < 0.75 else ""
    
    # Target peserta sintetis: 15 s/d 100
    target_participants = random.choice([20, 25, 30, 35, 40, 50, 60])
    
    # Status event berdasarkan timeline proyek (21 November 2026)
    if schedule_dt < datetime(2026, 11, 1):
        status = "COMPLETED" if random.random() > 0.04 else "CANCELLED"
    elif schedule_dt <= datetime(2026, 11, 30):
        status = "PUBLISHED"
    else:
        # Jadwal Desember 2026 memiliki DRAFT dan PUBLISHED
        status = random.choice(["PUBLISHED", "DRAFT"])
        
    created_at_dt = schedule_dt - timedelta(days=random.randint(14, 30), hours=random.randint(1, 5))
    created_at_str = created_at_dt.strftime("%Y-%m-%dT%H:%M:%SZ")
    
    events_data.append({
        "event_id": event_id,
        "title": title,
        "theme": theme,
        "schedule": schedule_str,
        "location_type": loc_type,
        "location_detail": loc_detail,
        "collaborator": collaborator,
        "target_participants": target_participants,
        "status": status,
        "created_at": created_at_str
    })

# Injeksi Anomali Penulisan Lokasi Terencana (WBS 5.2.1):
# 1. Non-standard casing Kemang (pastikan pada baris JAVARA_STORE_KEMANG beralamat Flagship Store Kemang)
for ev in events_data[10:30]:
    if ev["location_type"] == "JAVARA_STORE_KEMANG" and "Flagship Store" in ev["location_detail"]:
        ev["location_type"] = "javara store kemang"
        break

# 2. Non-standard name Kemang (pastikan pada baris JAVARA_STORE_KEMANG beralamat Flagship Store Kemang)
for ev in events_data[40:60]:
    if ev["location_type"] == "JAVARA_STORE_KEMANG" and "Flagship Store" in ev["location_detail"]:
        ev["location_type"] = "Javara Kemang"
        break

# 3. Non-standard name Mitra (pastikan baris ini adalah LOKASI_MITRA dengan alamat mitra asli)
for ev in events_data[70:120]:
    if ev["location_type"] == "LOKASI_MITRA" and "Nusa Gastronomy" in ev["location_detail"]:
        ev["location_type"] = "MITRA CAFE"
        break

# ---------------------------------------------------------
# 3. GENERATE REGISTRATIONS, ATTENDANCES, FEEDBACKS
# ---------------------------------------------------------
print("2. Meng-generate pendaftaran, presensi, dan ulasan...")
registrations_data = []
attendances_data = []
feedbacks_data = []

reg_daily_counter = {}
att_daily_counter = {}
fdb_daily_counter = {}

for ev in events_data:
    # Aturan Kontrak: Event DRAFT tidak boleh memiliki pendaftaran
    if ev["status"] == "DRAFT":
        continue
        
    # Event CANCELLED sebagian besar tidak memiliki pendaftar
    if ev["status"] == "CANCELLED" and random.random() < 0.70:
        continue
        
    target = int(ev["target_participants"])
    # Realitas pendaftar: 70% s/d 125% dari target kuota
    pendaftar_ratio = random.uniform(0.70, 1.25)
    total_reg = int(target * pendaftar_ratio)
    
    ev_date = datetime.strptime(ev["schedule"], "%Y-%m-%dT%H:%M:%SZ")
    used_contacts = set()
    
    for r in range(total_reg):
        reg_date = ev_date - timedelta(days=random.randint(1, 14), hours=random.randint(1, 8))
        reg_date_str = reg_date.strftime("%Y-%m-%dT%H:%M:%SZ")
        reg_day_key = reg_date.strftime("%Y%m%d")
        
        reg_daily_counter[reg_day_key] = reg_daily_counter.get(reg_day_key, 0) + 1
        reg_seq = reg_daily_counter[reg_day_key]
        
        # Format ID: REG-YYYYMMDD-XXXX (tepat 17 karakter)
        reg_id = f"REG-{reg_day_key}-{reg_seq:04d}"
        
        name = f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"
        contact_user = name.lower().replace(" ", ".") + str(random.randint(10, 99))
        email = f"{contact_user}@example.com"
        
        if email in used_contacts:
            email = f"{contact_user}.alt{r}@example.com"
        used_contacts.add(email)
        
        telegram_id = str(random.randint(100000000, 999999999)) if random.random() < 0.45 else ""
        
        registrations_data.append({
            "registration_id": reg_id,
            "event_id": ev["event_id"],
            "user_name": name,
            "user_contact": email,
            "telegram_chat_id": telegram_id,
            "registered_at": reg_date_str
        })
        
        # Presensi Kehadiran hanya untuk event COMPLETED
        if ev["status"] == "COMPLETED":
            att_day_key = ev_date.strftime("%Y%m%d")
            att_daily_counter[att_day_key] = att_daily_counter.get(att_day_key, 0) + 1
            att_seq = att_daily_counter[att_day_key]
            att_id = f"ATT-{att_day_key}-{att_seq:04d}"
            
            # Tingkat kehadiran rata-rata 75% s/d 90%
            is_attended = random.random() < random.uniform(0.75, 0.90)
            
            if is_attended:
                att_time = ev_date - timedelta(minutes=random.randint(-15, 30))
                att_time_str = att_time.strftime("%Y-%m-%dT%H:%M:%SZ")
            else:
                att_time_str = ""
                
            attendances_data.append({
                "attendance_id": att_id,
                "registration_id": reg_id,
                "event_id": ev["event_id"],
                "is_attended": "true" if is_attended else "false",
                "attended_at": att_time_str
            })
            
            # Feedback peserta (hanya jika is_attended == true)
            if is_attended and random.random() < 0.60:
                fdb_date = ev_date + timedelta(days=1, hours=random.randint(2, 6))
                fdb_day_key = fdb_date.strftime("%Y%m%d")
                fdb_daily_counter[fdb_day_key] = fdb_daily_counter.get(fdb_day_key, 0) + 1
                fdb_seq = fdb_daily_counter[fdb_day_key]
                fdb_id = f"FDB-{fdb_day_key}-{fdb_seq:04d}"
                
                # Sentimen realistis pengunjung Javara: ~83% positif, ~17% negatif
                is_pos = random.random() < 0.83
                sentiment = "POSITIF" if is_pos else "NEGATIF"
                feedback_text = random.choice(FEEDBACK_POSITIVE_TEMPLATES if is_pos else FEEDBACK_NEGATIVE_TEMPLATES)
                
                feedbacks_data.append({
                    "feedback_id": fdb_id,
                    "registration_id": reg_id,
                    "event_id": ev["event_id"],
                    "feedback_text": feedback_text,
                    "sentiment_label": sentiment,
                    "submitted_at": fdb_date.strftime("%Y-%m-%dT%H:%M:%SZ")
                })

# ---------------------------------------------------------
# 4. INJEKSI ANOMALI TERENCANA UNTUK DATA ASSESSING & CLEANING
# ---------------------------------------------------------
print("3. Menyuntikkan anomali data terencana sesuai skenario capstone...")

# A. Anomali Duplikasi Pendaftaran (simulasi user double klik tombol RSVP)
if len(registrations_data) > 10:
    dup_reg_1 = dict(registrations_data[3])
    dup_reg_2 = dict(registrations_data[8])
    registrations_data.append(dup_reg_1)
    registrations_data.append(dup_reg_2)

# B. Anomali Missing Check-in Timestamp (is_attended = true tapi attended_at kosong)
for a in attendances_data:
    if a["is_attended"] == "true" and a["attended_at"]:
        a["attended_at"] = ""
        break

# C. Anomali Wajib Project Plan: Hadir > Pendaftar pada satu event tertentu
# Cari event completed yang memiliki pendaftar, lalu suntikkan 1 attendance record duplikat / ekstra
# sehingga total hadir pada event tersebut melebihi total pendaftar
target_event_for_over_attendance = None
for ev in events_data:
    if ev["status"] == "COMPLETED":
        ev_regs = [r for r in registrations_data if r["event_id"] == ev["event_id"]]
        ev_atts = [a for a in attendances_data if a["event_id"] == ev["event_id"] and a["is_attended"] == "true"]
        if len(ev_regs) > 0 and len(ev_atts) == len(ev_regs):
            target_event_for_over_attendance = ev
            break

if target_event_for_over_attendance is None:
    # Jika belum ada yang 100% hadir, ambil satu event completed dan buat semua hadir + suntik ekstra
    for ev in events_data:
        if ev["status"] == "COMPLETED":
            target_event_for_over_attendance = ev
            for a in attendances_data:
                if a["event_id"] == ev["event_id"]:
                    a["is_attended"] = "true"
                    if not a["attended_at"]:
                        a["attended_at"] = ev["schedule"]
            break

if target_event_for_over_attendance:
    ev_id = target_event_for_over_attendance["event_id"]
    over_att_id = f"ATT-20250999-9999"
    # Menggunakan registration_id dummy/orphan pada event tersebut untuk memicu hadir > pendaftar
    attendances_data.append({
        "attendance_id": over_att_id,
        "registration_id": f"REG-ORPHAN-EXTRA",
        "event_id": ev_id,
        "is_attended": "true",
        "attended_at": target_event_for_over_attendance["schedule"]
    })

# D. Injeksi Duplikat Baris Event (DILAKUKAN DI AKHIR agar tabel relasi anak tidak ikut terduplikasi)
duplicate_event_1 = dict(events_data[5])
duplicate_event_2 = dict(events_data[20])
events_data.append(duplicate_event_1)
events_data.append(duplicate_event_2)

# ---------------------------------------------------------
# 5. MENYIMPAN KE BERKAS CSV (data/raw/) TANPA KOMENTAR HEADER
# ---------------------------------------------------------
print("4. Menyimpan dataset mentah ke direktori data/raw/...")

def save_raw_csv(filename, fieldnames, data):
    filepath = os.path.join(OUTPUT_DIR, filename)
    with open(filepath, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)
    print(f"   -> {filename:<22} : {len(data):>6} baris")

save_raw_csv("events_raw.csv", [
    "event_id", "title", "theme", "schedule", "location_type",
    "location_detail", "collaborator", "target_participants",
    "status", "created_at"
], events_data)

save_raw_csv("registrations_raw.csv", [
    "registration_id", "event_id", "user_name", "user_contact",
    "telegram_chat_id", "registered_at"
], registrations_data)

save_raw_csv("attendances_raw.csv", [
    "attendance_id", "registration_id", "event_id", "is_attended", "attended_at"
], attendances_data)

save_raw_csv("feedbacks_raw.csv", [
    "feedback_id", "registration_id", "event_id", "feedback_text",
    "sentiment_label", "submitted_at"
], feedbacks_data)

print("\n" + "=" * 60)
print("HASIL GENERASI DATASET SYNTHETIC V1 (RAW):")
print(f"Total Events         : {len(events_data)} (320 unik + 2 duplikat terencana)")
print(f"Total Registrations  : {len(registrations_data)}")
print(f"Total Attendances    : {len(attendances_data)}")
print(f"Total Feedbacks      : {len(feedbacks_data)}")
print("Status: Berhasil digenerate ulang 100% deterministik & sesuai Kontrak v1.1.0.")
print("=" * 60)
