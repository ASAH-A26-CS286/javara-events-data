# LAPORAN PENILAIAN KUALITAS & STRUKTUR DATA (DATA ASSESSMENT REPORT)
**WBS:** 5.2.1 · Assessing Kualitas dan Struktur Data  
**Proyek:** Javara - Event Management & AI-Powered Promotional Content  
**Kode Tim:** A26-CS286  
**Penanggung Jawab:** Krisna Indra Sakti Wibowo Nugroho (`DS002B6Y1898`) – Data Science Specialist  
**Klasifikasi Dataset:** Data Sintetis Mentah (*Raw Synthetic Dataset v1.2.0*)  
**Tanggal Audit:** 28 November 2026  
**Standar Acuan:** Kontrak Data v1.2.0 & Kontrak API v1.2-draft (Prisma ORM & PostgreSQL Compliant)

---

## 1. RINGKASAN EKSEKUTIF AUDIT DATA

Sebagai bagian dari pembaruan pipeline Data Science agar selaras penuh dengan Kontrak Data v1.2.0 dan Kontrak API v1.2-draft, telah dilakukan audit profiling dan pengujian kualitas komprehensif terhadap seluruh berkas mentah (*raw*) pada direktori `data/raw/` menggunakan skrip `scripts/assess_data.py`.

Audit mengevaluasi dataset berdasarkan **5 (lima) dimensi kualitas data standar**:
1. **Completeness (Kelengkapan):** Identifikasi *missing values* di seluruh 28 kolom skema, memisahkan *expected nullable* vs *unexpected missing*.
2. **Uniqueness (Keunikan):** Pengecekan duplikasi *Primary Key*, pelanggaran relasi 1:1, serta pendaftaran ganda (`event_id`, `user_contact`) baik PK identik maupun PK berbeda.
3. **Referential Integrity (Integritas Relasional):** Pengecekan konsistensi *Foreign Key*, baris *orphan*, dan otorisasi ulasan peserta (`is_attended = true` pada event `completed`).
4. **Validity (Validitas Skema & Format):** Pengecekan pola regex ID, validitas 4 enum `snake_case`, normalisasi `user_contact`, konsistensi pasangan `(sentiment, confidence)`, serta validasi silang `location_type` vs `location_name`.
5. **Accuracy & Boundaries (Akurasi & Batasan Bisnis):** Pengecekan kapasitas `target_participants >= 1`, kepatuhan siklus 5 status (`draft`, `published`, `ongoing`, `completed`, `cancelled`), anomali $\text{Hadir} > \text{Pendaftar}$, dan kronologi waktu (`created_at <= registered_at <= scheduled_at <= submitted_at`).

### Ringkasan Volume Berkas Mentah:
| No | Nama Berkas | Jumlah Baris Mentah | Jumlah Kolom | Keterangan Skema |
|:--:|---|:---:|:---:|---|
| 1 | `events_raw.csv` | 327 | 10 | Memenuhi syarat $\ge 300$ event (320 unik + 7 duplikat PK) |
| 2 | `registrations_raw.csv` | 11.433 | 6 | Relasi ke event `published`, `ongoing`, `completed`, dan historis `cancelled` |
| 3 | `attendances_raw.csv` | 11.028 | 5 | Presensi event `completed` dan `ongoing`, plus injeksi orphan & duplikat |
| 4 | `feedbacks_raw.csv` | 5.400 | 7 | Ulasan peserta pasca-acara beserta kolom `sentiment` & `confidence` |
| **Total** | **Seluruh Entitas** | **28.188** | **28** | **Skema 100% sesuai Kontrak Data v1.2.0** |

---

## 2. TEMUAN AUDIT RINCI PER DIMENSI KUALITAS

### 2.1. Dimensi Kelengkapan Data (Completeness)
* **Tabel `events`:**
  * Kolom `collaborator`: **88 baris kosong (26,91%)**, bersifat *expected nullable* karena merupakan acara mandiri tim Javara.
  * Kolom `location_name`: ditemukan **6 baris kosong (1,83%)** [Anomali] pada event bertipe `javara_store_kemang`.
  * Kolom `target_participants`: ditemukan **6 baris kosong (1,83%)** [Anomali].
* **Tabel `registrations`:**
  * Kolom `telegram_chat_id`: **6.280 baris kosong (54,93%)**, bersifat *expected nullable* karena integrasi Telegram bersifat *opt-in*.
  * Kolom `user_name`: ditemukan **145 baris kosong (1,27%)** [Anomali].
  * Kolom `user_contact`: ditemukan **123 baris kosong (1,08%)** [Anomali] — kolom identitas wajib tidak dapat diimputasi sehingga memicu *cascade cleanup* pada tabel anak.
* **Tabel `attendances`:**
  * Kolom `attended_at` pada status tidak hadir (`is_attended = false`): **1.733 baris kosong (15,71%)**, bersifat *expected nullable*.
  * Kolom `attended_at` pada status hadir (`is_attended = true`): ditemukan **216 baris kosong (1,96%)** [Anomali].
* **Tabel `feedbacks`:**
  * Kolom `feedback_text`: ditemukan **63 baris kosong (1,17%)** [Anomali].
  * Baris `unclassified` sah (`sentiment` dan `confidence` sama-sama kosong): **80 baris (1,48%)**, bersifat *expected nullable* untuk antrean backfill.
  * Pasangan rusak (`sentiment` kosong tetapi `confidence` terisi): **21 baris (0,39%)** [Anomali].
  * Pasangan rusak (`sentiment` terisi tetapi `confidence` kosong): **42 baris (0,78%)** [Anomali].

### 2.2. Dimensi Keunikan Data (Uniqueness)
* **Duplikat Primary Key `events` (`event_id`):** **7 baris (2,14%)**.
* **Duplikat Primary Key `registrations` (`registration_id`):** **145 baris (1,27%)**.
* **Pelanggaran Unik RSVP per Event (`event_id`, `user_contact`) dengan PK berbeda:** **123 kasus (1,08%)**.
* **Duplikat Relasi 1:1 `attendances` (`registration_id`):** **119 baris (1,08%)** (0 duplikat PK `attendance_id`).
* **Duplikat Relasi 1:1 `feedbacks` (`registration_id`):** **58 baris (1,07%)** (0 duplikat PK `feedback_id`).

### 2.3. Dimensi Integritas Relasional (Referential Integrity)
* **Registrations Orphan (`event_id` tidak terdaftar):** 0 baris.
* **Attendances Orphan (`registration_id = REG-ORPHAN-*`):** **128 baris (1,16%)** yang menyusup ke 8 event berstatus `completed`.
* **Attendances Mismatch `event_id`:** 0 baris.
* **Feedbacks Unauthorized / Orphan (`is_attended != true` atau tidak terdaftar):** **58 baris (1,07%)**.

### 2.4. Dimensi Validitas Skema, Format & Konsistensi (Validity)
* **Format Regex ID (`EVT-YYYYMMDD-XXX`, `REG/ATT/FDB-YYYYMMDD-XXXX`):** 0 pelanggaran di seluruh 4 tabel.
* **Nilai `theme` non-baku:** **7 baris (2,14%)** dengan nilai kotor (`Artisan Collab`: 2, `  learn  `: 2, `WORKSHOP_TASTING`: 2, `Eat`: 1).
* **Nilai `location_type` non-baku:** **9 baris (2,75%)** dengan nilai kotor (`javara store kemang`: 2, `Javara Kemang`: 2, `JAVARA_STORE_KEMANG`: 2, `MITRA CAFE`: 1, `Lokasi Mitra`: 1, `LOKASI_MITRA`: 1).
* **Nilai `status` tidak valid & inkonsistensi silang alamat fisik:** 0 pelanggaran.
* **Kontak `registrations.user_contact` belum ternormalisasi (spasi/kapital):** **313 baris (2,74%)** di berkas mentah (190 baris unik + 123 baris kasus double RSVP).
* **Inkonsistensi `is_attended = false` namun `attended_at` terisi:** **129 baris (1,17%)**.
* **Nilai `sentiment` non-baku:** **106 baris (1,96%)** dengan nilai kotor (`Positive`: 33, ` positif `: 31, `POSITIF`: 28, `NEGATIF`: 8, ` negatif `: 4, `Negative`: 2).
* **Nilai `confidence` di luar rentang `[0.0, 1.0]`:** **37 baris (0,69%)** (total keseluruhan pasangan/nilai `confidence` bermasalah: **100 baris = 1,85%**).

### 2.5. Dimensi Akurasi, Siklus 5 Status & Batasan Bisnis (Accuracy & Boundaries)
* **Distribusi 5 Status Event (`events_raw.csv`):** `completed` = 302 (termasuk 7 duplikat PK), `cancelled` = 9, `published` = 7, `draft` = 5, `ongoing` = 4.
* **Target Peserta, Aturan Status, & Kronologi Waktu:** 0 pelanggaran (`target_participants >= 1` untuk seluruh nilai terisi; 0 pendaftar di `draft`; `created_at <= registered_at <= scheduled_at <= submitted_at`).
* **Anomali Hadir > Pendaftar:** Ditemukan **8 event (2,45% dari total event)** di mana kehadiran aktual melampaui jumlah pendaftar sah akibat penyusupan 128 presensi orphan:
  * `EVT-20250128-001` (Pendaftar: 39, Hadir: 55)
  * `EVT-20250130-001` (Pendaftar: 41, Hadir: 57)
  * `EVT-20250201-001` (Pendaftar: 35, Hadir: 51)
  * `EVT-20250204-001` (Pendaftar: 59, Hadir: 75)
  * `EVT-20250206-001` (Pendaftar: 38, Hadir: 54)
  * `EVT-20250208-001` (Pendaftar: 42, Hadir: 58)
  * `EVT-20250210-001` (Pendaftar: 30, Hadir: 46)
  * `EVT-20250213-001` (Pendaftar: 36, Hadir: 52)

---

## 3. ANALISIS KARDINALITAS TEKS ULASAN & DISTRIBUSI SENTIMEN

* **Volume Ulasan Mentah:** 5.400 baris.
* **Kardinalitas Teks Unik (Non-Null):** **18 teks ulasan unik** (berbasis template simulasi UMKM Javara).
* **Distribusi Sentimen Mentah (Setelah Penyamaan Case/Bahasa):**
  * **`positive`:** 4.392 baris (**81,33%**)
  * **`negative`:** 907 baris (**16,80%**)
  * **`unclassified` (null):** 101 baris (**1,87%**)
* **Catatan Metodologi Data Science:**
  > [!IMPORTANT]
  > Kardinalitas teks berulang (18 template) pada `feedbacks_raw.csv` menegaskan bahwa berkas ini **hanya ditujukan untuk simulasi analitik dashboard performa event dan database seeding Back-End**, bukan sebagai korpus pelatihan (*training dataset*) model NLP Machine Learning. Korpus sentimen bervariasi disusun terpisah pada WBS 5.5.2.

---

## 4. MATRIKS ANOMALI DATA & RENCANA AKSI PEMBERSIHAN (WBS 5.2.2)

Audit `scripts/assess_data.py` mengidentifikasi total **1.869 temuan anomali lintas 22 kategori** pada skala **~1–3% per jenis** (beserta dampak turunannya pada saat pembersihan):

| No | Tabel | Kolom | Tipe Anomali | Jumlah | % thd Tabel | Contoh Nilai Kotor | Tindakan Pembersihan Terencana (`clean_data.py`) |
|:--:|---|---|---|---:|---:|---|---|
| 1 | `events` | `location_name` | Unexpected Missing Value | 6 | 1,83% | `""` | Imputasi alamat resmi `javara_store_kemang`. |
| 2 | `events` | `target_participants` | Unexpected Missing Value | 6 | 1,83% | `""` | Imputasi menggunakan median `target_participants` per `theme`. |
| 3 | `events` | `event_id` | Duplicate Primary Key | 7 | 2,14% | `EVT-20250405-001` | Hapus baris duplikat (*keep first*). |
| 4 | `events` | `theme` | Non-Standard Theme Format | 7 | 2,14% | `WORKSHOP_TASTING`, `  learn  `, `Artisan Collab` | Standardisasi ke enum `snake_case` v1.2.0. |
| 5 | `events` | `location_type` | Non-Standard Location Category | 9 | 2,75% | `javara store kemang`, `Javara Kemang`, `JAVARA_STORE_KEMANG`, `MITRA CAFE`, `Lokasi Mitra`, `LOKASI_MITRA` | Standardisasi ke `javara_store_kemang` / `partner_location`. |
| 6 | `registrations` | `user_name` | Unexpected Missing Value | 145 | 1,27% | `""` | Rekonstruksi deterministik dari prefix email pendaftar. |
| 7 | `registrations` | `user_contact` | Unexpected Missing Value | 123 | 1,08% | `""` | Drop pendaftaran wajib tak beridentitas (+ *cascade cleanup* tabel anak). |
| 8 | `registrations` | `registration_id` | Duplicate Primary Key | 145 | 1,27% | `REG-20250424-0006` | Hapus baris duplikat PK (*keep first*). |
| 9 | `registrations` | `(event_id, user_contact)` | Duplicate RSVP (Different PK) | 123 | 1,08% | ` QONITA.SURYONO63@EXAMPLE.COM ` | Hapus duplikat pendaftaran kontak sama pada event sama. |
| 10 | `registrations` | `user_contact` | Unnormalized Contact | 313 | 2,74% | `  Qonita.Suryono54@EXAMPLE.COM  ` | Trim spasi & ubah ke huruf kecil (*lowercase*). |
| 11 | `attendances` | `attended_at` | Missing Check-in Timestamp | 216 | 1,96% | `""` saat `is_attended=true` | Imputasi menggunakan `events.scheduled_at`. |
| 12 | `attendances` | `attended_at` | False Attendance With Timestamp | 129 | 1,17% | timestamp saat `is_attended=false` | Reset `attended_at` ke `""` (`null`). |
| 13 | `attendances` | `registration_id` | Duplicate 1:1 Registration ID | 119 | 1,08% | `REG-20250309-0007` | Hapus presensi duplikat 1:1 (*keep first*). |
| 14 | `attendances` | `registration_id` | Orphan Attendance Record | 128 | 1,16% | `REG-ORPHAN-0001` | Drop presensi orphan tak ber-tiket. |
| 15 | `attendances` | `event_id` | Events With Hadir > Pendaftar | 8 | 2,45% | `EVT-20250128-001` (39 vs 55) | Terselesaikan otomatis setelah presensi orphan dihapus. |
| 16 | `feedbacks` | `feedback_text` | Unexpected Missing Text | 63 | 1,17% | `""` | Drop ulasan tanpa isi teks. |
| 17 | `feedbacks` | `sentiment` | Non-Standard Sentiment Label | 106 | 1,96% | `POSITIF`, `Positive`, ` positif `, `NEGATIF` | Standardisasi ke `positive` / `negative`. |
| 18 | `feedbacks` | `sentiment/confidence` | Confidence Populated When Sentiment Null | 21 | 0,39% | `sentiment="", confidence=0.8500` | Reset pasangan ke `(null, null)` (`unclassified`). |
| 19 | `feedbacks` | `confidence` | Missing Confidence When Sentiment Populated | 42 | 0,78% | `sentiment=positive, confidence=""` | Reset pasangan ke `(null, null)` (`unclassified`) untuk antrean backfill. |
| 20 | `feedbacks` | `confidence` | Out-of-Range Confidence Value | 37 | 0,69% | `1.2500`, `-0.1200`, `1.0800` | Reset pasangan ke `(null, null)` (`unclassified`). |
| 21 | `feedbacks` | `registration_id` | Duplicate 1:1 Registration ID | 58 | 1,07% | `REG-20260624-0017` | Hapus ulasan ganda 1:1 (*keep first*). |
| 22 | `feedbacks` | `registration_id` | Unauthorized / Orphan Feedback | 58 | 1,07% | `REG-UNAUTH-0001` / absen | Drop ulasan dari non-hadir/orphan. |

---

## 5. KESIMPULAN & REKOMENDASI

Dataset mentah v1.2.0 telah diaudit secara menyeluruh dan menyertakan tantangan *data wrangling* realistis berskala **1–3% per jenis anomali** lintas keempat entitas. Seluruh temuan anomali siap dieksekusi pembersihannya secara *idempotent* dan transparan melalui `scripts/clean_data.py` (WBS 5.2.2).
