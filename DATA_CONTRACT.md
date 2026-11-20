# KONTRAK DATA DATASET SYNTHETIC (WBS 1.1.4)
**Program:** Asah 2026 led by Dicoding supported by GoTo  
**Tim Capstone:** A26-CS286  
**Mitra UMKM:** Javara (Food and Beverage / Artisan Pangan Indonesia)  
**Judul Proyek:** Javara - Event Management & AI-Powered Promotional Content  
**Penyusun:** Krisna Indra Sakti Wibowo Nugroho (`DS002B6Y1898`) – Data Science Specialist  
**Peninjau / Kolaborator:** Bardana Eka Nugraha (`FS009B6Y1854` - Back-End), Aminadab Yunus (`AE355B6Y0166` - Next-Gen AI)  
**Tanggal Efektif:** 21 November 2026  
**Status Dokumen:** Disepakati (Final)

---

## 1. TUJUAN & RUANG LINGKUP KONTRAK

Dokumen ini menetapkan spesifikasi baku, skema, format, dan aturan integritas untuk **dataset synthetic** yang akan digunakan secara bersama oleh tiga divisi teknis:
1. **Back-End (BE - Bardana):** Sebagai acuan skema Prisma ORM/PostgreSQL, validasi skema Joi, dan data *database seeding*.
2. **Data Science (DS - Krisna & Zaky):** Sebagai data mentah untuk pengolahan (*gathering, assessing, cleaning*), perhitungan metrik bisnis performa event, dan dashboard.
3. **Next-Gen AI (AE - Naufal & Aminadab):** Sebagai sumber parameter teks pembuatan poster/caption promosi, serta penyedia korpus ulasan untuk evaluasi model klasifikasi sentimen.

Semua dataset yang dibuat bertaraf **synthetic** (fiktif realistis) dan wajib diberi label `"synthetic"` guna mematuhi etika perlindungan data UMKM tanpa mempublikasikan informasi pribadi nyata.

---

## 2. SPESIFIKASI SKEMA ENTITAS DATA

Dataset synthetic terdiri dari 4 (empat) tabel/entitas relasional utama:

### 2.1. Entitas `events` (Tabel Acara Javara)
Menyimpan informasi seluruh kegiatan promosi, lokakarya (*workshop*), dan kolaborasi Javara Culture.

| No | Nama Kolom | Tipe Data | Nullable | Format / Satuan | Aturan Validasi & Nilai | Keterangan Pemakai |
|:--:|---|---|:---:|---|---|---|
| 1 | `event_id` | String | NO | `EVT-YYYYMMDD-XXX` | Primary Key, Unik, contoh: `EVT-20260315-001` | BE, DS |
| 2 | `title` | String | NO | Maks. 150 karakter | Judul kegiatan yang representatif dan menarik | FE, BE, AE (Teks Poster/Caption) |
| 3 | `theme` | Enum / String | NO | Kategori Baku | Pilihan: `Shop`, `Eat`, `Learn`, `Artisan Collab`, `Workshop & Tasting` | DS (Analisis performa per tema) |
| 4 | `schedule` | Timestamp | NO | ISO 8601 (`YYYY-MM-DDTHH:mm:ssZ`) | Rentang tanggal: Januari 2025 – Desember 2026 | FE, BE, Scheduler H-1 |
| 5 | `location_type` | Enum / String | NO | Kategori Baku | Pilihan: `Javara Store Kemang` atau `Lokasi Mitra` | DS (Metrik komparasi Kemang vs Mitra) |
| 6 | `location_detail` | String | NO | Maks. 255 karakter | Alamat spesifik, misal: *Javara Flagship Store, Jl. Kemang Raya No. 55* | FE, AE (Teks lokasi pada gambar) |
| 7 | `collaborator` | String | YES | Maks. 100 karakter | Nama mitra kolaborator (Chef, Restoran, Komunitas). Isi `null` bila mandiri | AE (Teks kolaborator), DS |
| 8 | `target_participants` | Integer | NO | Jiwa (Orang) | Bilangan bulat positif: $15 \le \text{target} \le 100$ | DS (Dasar *Fill Rate* & *Achievement*) |
| 9 | `status` | Enum / String | NO | Status Siklus Hidup | Pilihan: `Draft`, `Published`, `Completed`, `Cancelled` | FE, BE |
| 10 | `created_at` | Timestamp | NO | ISO 8601 | Waktu pembuatan data event | BE (Audit trail) |

---

### 2.2. Entitas `registrations` (Tabel Pendaftaran / RSVP)
Menyimpan data calon pengunjung yang mendaftar pada suatu event.

| No | Nama Kolom | Tipe Data | Nullable | Format / Satuan | Aturan Validasi & Nilai | Keterangan Pemakai |
|:--:|---|---|:---:|---|---|---|
| 1 | `registration_id` | String | NO | `REG-YYYYMMDD-XXXX` | Primary Key, Unik | BE, DS |
| 2 | `event_id` | String | NO | Foreign Key | Merujuk ke `events.event_id` | BE, DS |
| 3 | `user_name` | String | NO | Maks. 100 karakter | Nama fiktif realistis Indonesia (Synthetic) | FE, BE |
| 4 | `user_contact` | String | NO | Email / No. Ponsel | Format email valid (mis. `userXXX@example.com`) / `08xxxxxxxxxx`. Bersifat unik per `event_id` | BE (Pencegahan dobel RSVP) |
| 5 | `telegram_chat_id` | String | YES | Numerik (String) | ID obrolan Telegram pengguna jika memilih opt-in notifikasi; `null` jika tidak | BE (Webhook Bot Telegram) |
| 6 | `registered_at` | Timestamp | NO | ISO 8601 | Waktu pendaftaran. Wajib $\le$ `events.schedule` | DS (Analisis kecepatan registrasi) |

---

### 2.3. Entitas `attendances` (Tabel Kehadiran Aktual)
Menyimpan catatan verifikasi kehadiran peserta di lokasi oleh admin Javara secara manual.

| No | Nama Kolom | Tipe Data | Nullable | Format / Satuan | Aturan Validasi & Nilai | Keterangan Pemakai |
|:--:|---|---|:---:|---|---|---|
| 1 | `attendance_id` | String | NO | `ATT-YYYYMMDD-XXXX` | Primary Key, Unik | BE, DS |
| 2 | `registration_id` | String | NO | Foreign Key | Merujuk ke `registrations.registration_id` (Relasi 1:1) | BE, DS |
| 3 | `event_id` | String | NO | Foreign Key | Merujuk ke `events.event_id` | BE, DS |
| 4 | `is_attended` | Boolean | NO | `true` / `false` | Status aktual kehadiran peserta di tempat | DS (Dasar *Attendance Rate* & *No-Show*) |
| 5 | `attended_at` | Timestamp | YES | ISO 8601 | Waktu check-in; hanya terisi jika `is_attended = true` | BE, DS |

---

### 2.4. Entitas `feedbacks` (Tabel Ulasan Peserta H+1)
Menyimpan teks umpan balik dari peserta yang terbukti hadir, dikumpulkan H+1 pasca-acara melalui link survei/Telegram.

| No | Nama Kolom | Tipe Data | Nullable | Format / Satuan | Aturan Validasi & Nilai | Keterangan Pemakai |
|:--:|---|---|:---:|---|---|---|
| 1 | `feedback_id` | String | NO | `FDB-YYYYMMDD-XXXX` | Primary Key, Unik | BE, DS |
| 2 | `registration_id` | String | NO | Foreign Key | Merujuk ke `registrations.registration_id` | BE, DS |
| 3 | `event_id` | String | NO | Foreign Key | Merujuk ke `events.event_id` | BE, DS |
| 4 | `feedback_text` | Text | NO | Bahasa Indonesia | Kesan peserta mengenai kualitas produk artisan, pemateri, tempat, atau suasana acara | AE & DS (Model NLP Sentimen) |
| 5 | `sentiment_label` | Enum / String | YES | `positif` / `negatif` | Prediksi inferensi model Machine Learning / anotasi awal | DS (Metrik *Positive Feedback Rate*) |
| 6 | `submitted_at` | Timestamp | NO | ISO 8601 | Waktu pengiriman feedback (H+1 dari `events.schedule`) | BE, DS |

---

## 3. ATURAN INTEGRITAS & LOGIKA BISNIS (DATA INTEGRITY RULES)

1. **Aturan Logika Kehadiran (Attendance Logic):**
   $$\text{Total Hadir} \le \text{Total Pendaftar}$$
   Jumlah peserta yang ditandai `is_attended = true` pada sebuah event tidak boleh melebihi jumlah pendaftar di event tersebut. *(Catatan: Anomali hadir > pendaftar akan sengaja disisipkan pada dataset mentah v1 untuk simulasi data cleaning, namun harus bersih di dataset final).*
2. **Aturan Hak Memberikan Feedback:**
   Hanya peserta yang hadir (`is_attended = true`) yang diizinkan memiliki data pada tabel `feedbacks`.
3. **Pencegahan Pendaftaran Ganda:**
   Kombinasi (`event_id`, `user_contact`) harus bersifat unik. Satu kontak hanya boleh mendaftar satu kali per event.
4. **Definisi 5 Metrik Bisnis Utama (Wajib Konsisten di BE, FE, dan Dashboard DS):**
   * **Fill Rate:** $\frac{\text{Jumlah Pendaftar}}{\text{Target Peserta}} \times 100\%$
   * **Attendance Rate:** $\frac{\text{Jumlah Hadir Aktual}}{\text{Jumlah Pendaftar}} \times 100\%$
   * **Achievement Rate:** $\frac{\text{Jumlah Hadir Aktual}}{\text{Target Peserta}} \times 100\%$
   * **No-Show Rate:** $100\% - \text{Attendance Rate}$ (atau $\frac{\text{Jumlah Tidak Hadir}}{\text{Jumlah Pendaftar}} \times 100\%$)
   * **Positive Feedback Rate:** $\frac{\text{Feedback Positif}}{\text{Total Feedback Masuk}} \times 100\%$

---

## 4. STANDAR FORMAT DAN PENYIMPANAN
* **Format Berkas:** CSV (Comma-Separated Values, UTF-8) dan JSON.
* **Format Nilai Null:** Ditulis kosong `""` pada CSV, atau `null` pada JSON.
* **Label Data:** Seluruh berkas dataset menyertakan header/metadata penanda bahwa data adalah sintetis: `# Dataset Type: Synthetic Data for Academic Capstone Asah 2026`.
