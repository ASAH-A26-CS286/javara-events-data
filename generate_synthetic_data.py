"""
Script Generator Dataset Synthetic - Proyek Capstone Asah 2026
Use Case: Javara Event Management & AI-Powered Promotional Content
Tim: A26-CS286
Penanggung Jawab: Krisna Indra Sakti Wibowo Nugroho (Data Science Specialist)
Dataset Type: Synthetic Data for Academic Capstone Asah 2026 (Fiktif & Simulasi)
"""

import os
import csv
import random
from datetime import datetime, timedelta

# Inisialisasi random seed agar data deterministik dan reproducible
random.seed(42)

# Direktori Output
OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "data", "raw")
os.makedirs(OUTPUT_DIR, exist_ok=True)

# ---------------------------------------------------------
# 1. PARAMETER BISNIS JAVARA CULTURE (BERDASARKAN KONTRAK DATA)
# ---------------------------------------------------------

THEMES = ["Shop", "Eat", "Learn", "Artisan Collab", "Workshop & Tasting"]
LOCATION_TYPES = ["Javara Store Kemang", "Lokasi Mitra"]

COLLABORATORS = [
    "Chef Ragil Imam Wibowo", "Komunitas Slow Food Indonesia",
    "Restoran Nusa Gastronomy", "Barista Artisan Roastery",
    "Komunitas Organik Indonesia", "Chef Fernando Sindu",
    "Kebun Kumara Urban Farming", "Baker Sourdough Heritage",
    "Asosiasi Petani Organik Jawa Barat", "Komunitas Teh Alami Nusantara"
]

EVENT_TITLES_TEMPLATES = [
    ("Artisan Tea Blending & Heritage Food Tasting", "Workshop & Tasting"),
    ("Mengenal Varietas Beras Warisan Nusantara", "Learn"),
    ("Eksplorasi Rempah Lokal Bersama Pakar Kuliner", "Eat"),
    ("Workshop Sourdough Menggunakan Ragi Alami", "Workshop & Tasting"),
    ("Pasar Artisan Javara: Belanja Sehat Akhir Pekan", "Shop"),
    ("Cooking Class: Olahan Singkong Fermentasi", "Eat"),
    ("Kelas Seduh Madu Hutan & Herbal Alami", "Learn"),
    ("Kolaborasi Kuliner Nusantara Ramah Lingkungan", "Artisan Collab"),
    ("Workshop Meracik Garam Kristal Kusamba", "Workshop & Tasting"),
    ("Diskusi Pangan Lokal Berkelanjutan & Kedaulatan Tani", "Learn"),
    ("Tasting Session: Cokelat Artisan Papua & Flores", "Eat"),
    ("Bazar Komunitas Pangan Alami & Organik", "Shop"),
    ("Pelatihan Fermentasi Sayur Tradisional Kimchi Lokal", "Workshop & Tasting"),
    ("Fine Dining Experience: Pangan Liar Nusantara", "Artisan Collab"),
    ("Eksplorasi Gula Lontar & Pemanis Alami Rendah Glikemik", "Learn")
]

FIRST_NAMES = [
    "Aditya", "Budi", "Citra", "Dewi", "Eko", "Fajar", "Gita", "Hendra",
    "Indah", "Joko", "Kartika", "Lestari", "Muhammad", "Nurul", "Oki",
    "Pratama", "Qonita", "Rian", "Siti", "Tri", "Utami", "Vina", "Wahyu",
    "Yoga", "Zahra", "Anisa", "Bambang", "Dimas", "Fitri", "Gilang"
]

LAST_NAMES = [
    "Pratama", "Santoso", "Wijaya", "Kusuma", "Saputra", "Wibowo", "Hidayat",
    "Nugroho", "Setiawan", "Utomo", "Ramadhan", "Siregar", "Nasution",
    "Purnama", "Kurniawan", "Suryono", "Handayani", "Wahyuni", "Hartono"
]

FEEDBACK_POSITIVE_TEMPLATES = [
    "Acaranya sangat seru dan membuka wawasan tentang pangan lokal Javara!",
    "Penjelasan pemateri sangat detail, produk artisan yang dicoba luar biasa lezat.",
    "Senang sekali bisa ikut workshop di Javara Kemang, suasananya nyaman dan ramah.",
    "Bahan-bahan yang dipakai sangat berkualitas dan alami. Sangat menginspirasi!",
    "Event yang edukatif! Jadi lebih menghargai petani lokal dan kuliner warisan nusantara.",
    "Makanannya enak sekali, kolaborasi chef dan Javara benar-benar memuaskan.",
    "Fasilitas lengkap, hands-on workshop terstruktur rapi, staf Javara sangat membantu.",
    "Sangat berkesan! Produk beras warisan dan teh herbalnya langsung saya beli di toko.",
    "Penyampaian materi santai dan mudah dimengerti, waktu acaranya pas dan teratur.",
    "Acara yang luar biasa! Menambah pengalaman baru tentang keanekaragaman hayati pangan kita."
]

FEEDBACK_NEGATIVE_TEMPLATES = [
    "Ruangan workshop di Kemang agak sempit saat peserta penuh, sirkulasi udara kurang.",
    "Waktu mulai acara molor sekitar 25 menit dari jadwal yang tertera di tiket.",
    "Tempat parkir di lokasi mitra sangat terbatas dan menyulitkan peserta yang bawa kendaraan.",
    "Materi presentasi terlalu cepat dijelaskan, bagian praktek langsung terasa terburu-buru.",
    "Sesi tanya jawab kurang lama, masih banyak hal yang belum sempat dibahas tuntas.",
    "Sound system sempat berdengung di tengah acara, agak mengganggu fokus mendengarkan.",
    "Informasi petunjuk masuk ke ruangan acara di lokasi kurang jelas.",
    "Porsi cicipan pangan artisan agak terlalu sedikit untuk ukuran sesi tasting berbayar."
]

# ---------------------------------------------------------
# 2. GENERATE ENTITAS: EVENTS (TARGET: >= 300 EVENT)
# ---------------------------------------------------------
print("Meng-generate data events...")
events_data = []
total_events_target = 320 # Melebihi target minimal 300 event

base_date = datetime(2025, 1, 15, 10, 0, 0)

for i in range(1, total_events_target + 1):
    event_id = f"EVT-{i:04d}"
    
    # Template judul dan tema
    template_title, template_theme = random.choice(EVENT_TITLES_TEMPLATES)
    # Variasi judul agar unik
    variant = f"Vol. {(i % 8) + 1}" if i > 30 else ""
    title = f"{template_title} {variant}".strip()
    theme = template_theme
    
    # Jadwal bertahap dari Jan 2025 s/d Nov 2026
    schedule_dt = base_date + timedelta(days=int((i - 1) * 2.1), hours=random.choice([0, 3, 5]))
    schedule_str = schedule_dt.strftime("%Y-%m-%dT%H:%M:%SZ")
    
    # Tipe dan detail lokasi
    if random.random() < 0.65:
        loc_type = "Javara Store Kemang"
        loc_detail = "Javara Flagship Store, Jl. Kemang Raya No. 55, Jakarta Selatan"
    else:
        loc_type = "Lokasi Mitra"
        loc_detail = random.choice([
            "Nusa Gastronomy Studio, Jl. Kemang Raya No. 81",
            "Kebun Kumara Urban Space, Ciputat",
            "Studio Dapur Komunitas Organik, Senopati",
            "Artisan Roastery Cafe, Gandaria Tengah"
        ])
    
    # Kolaborator
    collaborator = random.choice(COLLABORATORS) if random.random() < 0.75 else ""
    
    # Target peserta antara 20 - 60 orang
    target_participants = random.choice([20, 25, 30, 35, 40, 50, 60])
    
    # Status event berdasarkan tanggal (relatif terhadap timeline program Nov 2026)
    if schedule_dt < datetime(2026, 11, 1):
        status = "Completed" if random.random() > 0.04 else "Cancelled"
    elif schedule_dt <= datetime(2026, 11, 30):
        status = "Published"
    else:
        status = random.choice(["Published", "Draft"])
        
    created_at = (schedule_dt - timedelta(days=random.randint(14, 30))).strftime("%Y-%m-%dT%H:%M:%SZ")
    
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
        "created_at": created_at
    })

# Injeksi Anomali Terencana untuk Uji Cleaning (WBS 5.2.2):
# 1. Anomali penulisan nama lokasi (tidak baku)
events_data[12]["location_type"] = "javara store kemang" # huruf kecil
events_data[45]["location_type"] = "Javara Kemang" # nama tidak baku
events_data[78]["location_type"] = "MITRA CAFE" # nama tidak baku

# 2. Anomali duplikat baris event
duplicate_event_1 = dict(events_data[5])
duplicate_event_2 = dict(events_data[20])
events_data.append(duplicate_event_1)
events_data.append(duplicate_event_2)

# ---------------------------------------------------------
# 3. GENERATE REGISTRATIONS, ATTENDANCES, FEEDBACKS
# ---------------------------------------------------------
print("Meng-generate data pendaftaran, presensi, dan ulasan...")
registrations_data = []
attendances_data = []
feedbacks_data = []

reg_counter = 1
att_counter = 1
fdb_counter = 1

for ev in events_data:
    # Jangan buat pendaftaran untuk event berstatus Cancelled atau Draft awal
    if ev["status"] in ["Cancelled", "Draft"] and random.random() < 0.7:
        continue
        
    target = int(ev["target_participants"])
    # Realitas pendaftar: 70% s/d 120% dari target
    pendaftar_ratio = random.uniform(0.70, 1.25)
    total_reg = int(target * pendaftar_ratio)
    
    # Tanggal event
    try:
        ev_date = datetime.strptime(ev["schedule"], "%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        ev_date = datetime(2026, 6, 1, 10, 0, 0)
        
    used_emails = set()
    
    for r in range(total_reg):
        reg_id = f"REG-{reg_counter:06d}"
        reg_counter += 1
        
        name = f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"
        email_prefix = name.lower().replace(" ", ".") + str(random.randint(10, 99))
        email = f"{email_prefix}@example.com"
        
        # Mencegah dobel kontak dalam event yang sama (sesuai kontrak)
        if email in used_emails:
            email = f"{email_prefix}.alt{r}@example.com"
        used_emails.add(email)
        
        telegram_id = str(random.randint(100000000, 999999999)) if random.random() < 0.45 else ""
        
        reg_date = ev_date - timedelta(days=random.randint(1, 14), hours=random.randint(1, 12))
        reg_date_str = reg_date.strftime("%Y-%m-%dT%H:%M:%SZ")
        
        registrations_data.append({
            "registration_id": reg_id,
            "event_id": ev["event_id"],
            "user_name": name,
            "user_contact": email,
            "telegram_chat_id": telegram_id,
            "registered_at": reg_date_str
        })
        
        # Jika event sudah Completed, catat kehadiran aktual
        if ev["status"] == "Completed":
            att_id = f"ATT-{att_counter:06d}"
            att_counter += 1
            
            # Rasio kehadiran rata-rata 70% - 90%
            is_attended = random.random() < random.uniform(0.72, 0.90)
            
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
            
            # Jika hadir, peserta berpeluang memberikan feedback H+1
            if is_attended and random.random() < 0.60:
                fdb_id = f"FDB-{fdb_counter:06d}"
                fdb_counter += 1
                
                # Sentimen 80% positif, 20% negatif (realistis kepuasan pengunjung Javara)
                sentiment = "positif" if random.random() < 0.82 else "negatif"
                if sentiment == "positif":
                    text = random.choice(FEEDBACK_POSITIVE_TEMPLATES)
                else:
                    text = random.choice(FEEDBACK_NEGATIVE_TEMPLATES)
                    
                sub_date = ev_date + timedelta(days=1, hours=random.randint(2, 8))
                sub_date_str = sub_date.strftime("%Y-%m-%dT%H:%M:%SZ")
                
                feedbacks_data.append({
                    "feedback_id": fdb_id,
                    "registration_id": reg_id,
                    "event_id": ev["event_id"],
                    "feedback_text": text,
                    "sentiment_label": sentiment,
                    "submitted_at": sub_date_str
                })

# Injeksi Anomali Tambahan pada Registrations & Attendances untuk bahan uji cleaning:
# 1. Duplikat pendaftaran (simulasi user double klik tombol daftar)
if len(registrations_data) > 10:
    registrations_data.append(dict(registrations_data[3]))
    registrations_data.append(dict(registrations_data[8]))

# 2. Anomali hadir tanpa attended_at
if len(attendances_data) > 15:
    attendances_data[10]["attended_at"] = "" # Hadir tapi jam kosong

# ---------------------------------------------------------
# 4. SIMPAN KE BERKAS CSV DI FOLDER data/raw
# ---------------------------------------------------------
print("Menyimpan berkas CSV...")

def save_to_csv(filename, fieldnames, data):
    filepath = os.path.join(OUTPUT_DIR, filename)
    with open(filepath, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)
    print(f"-> Berhasil menyimpan {len(data)} baris ke {filepath}")

save_to_csv("events_raw.csv", [
    "event_id", "title", "theme", "schedule", "location_type",
    "location_detail", "collaborator", "target_participants",
    "status", "created_at"
], events_data)

save_to_csv("registrations_raw.csv", [
    "registration_id", "event_id", "user_name", "user_contact",
    "telegram_chat_id", "registered_at"
], registrations_data)

save_to_csv("attendances_raw.csv", [
    "attendance_id", "registration_id", "event_id", "is_attended", "attended_at"
], attendances_data)

save_to_csv("feedbacks_raw.csv", [
    "feedback_id", "registration_id", "event_id", "feedback_text",
    "sentiment_label", "submitted_at"
], feedbacks_data)

print("\n--- RINGKASAN DATASET SYNTHETIC V1 (RAW) ---")
print(f"Total Events: {len(events_data)} (Target: >= 300 terpenuhi!)")
print(f"Total Registrations: {len(registrations_data)}")
print(f"Total Attendances: {len(attendances_data)}")
print(f"Total Feedbacks: {len(feedbacks_data)}")
print("Status: Sukses dan siap untuk tahap Assessing & Cleaning (WBS 5.2.1 & 5.2.2).")
