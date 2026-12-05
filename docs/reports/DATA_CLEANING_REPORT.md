# LAPORAN HASIL PEMBERSIHAN DATA (DATA CLEANING REPORT)
**WBS:** 5.2.2 · Pembersihan Data dan Pencatatan Log Penanganan  
**Proyek:** Javara - Event Management & AI-Powered Promotional Content  
**Kode Tim:** A26-CS286  
**Penanggung Jawab:** Krisna Indra Sakti Wibowo Nugroho (`DS002B6Y1898`) – Data Science Specialist  
**Klasifikasi Dataset:** Data Bersih (*Clean Dataset v1.2.0*)  
**Tanggal Eksekusi:** 28 November 2026  
**Standar Acuan:** Kontrak Data v1.2.0 & Kontrak API v1.2-draft (Prisma ORM & PostgreSQL Compliant)  
**Status Audit:** 100% Lolos Validasi Integritas Relasional, Skema 28 Kolom, & Metrik Rasio 0–1

---

## 1. RINGKASAN EKSEKUTIF PEMBERSIHAN DATA

Sesuai dengan temuan pada Laporan Penilaian Kualitas Data (WBS 5.2.1), pipeline pembersihan data otomatis `scripts/clean_data.py` telah dieksekusi untuk membersihkan seluruh anomali berskala 1–3% per jenis pada data mentah.

Pipeline bekerja secara **idempotent**, **non-destructive** (membiarkan `data/raw/` utuh sebagai arsip mentah), melakukan pembersihan bertingkat induk ke anak (*cascade referential cleanup*), serta mencatat seluruh **1.914 tindakan pembersihan** secara transparan ke `data/clean/cleaning_log.csv`.

### Tabel Perbandingan Volume Data: Sebelum (Raw) vs Sesudah (Clean)
| No | Nama Berkas Bersih | Mentah (Before) | Bersih (After) | Selisih | Ringkasan Tindakan Pembersihan |
|:--:|---|:---:|:---:|:---:|---|
| 1 | `events_clean.csv` | 327 | **320** | -7 | 7 duplikat PK dihapus; 9 `location_type` & 7 `theme` distandardisasi; 6 `location_name` & 6 `target_participants` diimputasi. |
| 2 | `registrations_clean.csv` | 11.433 | **11.042** | -391 | 123 kontak kosong, 145 duplikat PK, dan 123 double RSVP dihapus; 190 `user_contact` dinormalisasi; 145 `user_name` direkonstruksi. |
| 3 | `attendances_clean.csv` | 11.028 | **10.664** | -364 | 128 orphan (`hadir > pendaftar`), 117 *cascade orphan*, dan 119 duplikat 1:1 dihapus; 216 `attended_at` hadir diimputasi; 129 `attended_at` absen direset. |
| 4 | `feedbacks_clean.csv` | 5.400 | **5.162** | -238 | 63 teks kosong, 59 *cascade orphan*, 58 unauthorized, dan 58 duplikat 1:1 dihapus; 106 `sentiment` distandardisasi; 100 pasangan `sentiment`/`confidence` rusak direset menjadi `unclassified`. |
| **Total** | **Seluruh Entitas** | **28.188** | **27.188** | **-1.000** | **Seluruh data bersih lolos 100% Data Integrity Guards v1.2.0** |

---

## 2. METODOLOGI & DATA INTEGRITY GUARDS

Pipeline pada `scripts/clean_data.py` mengimplementasikan lapisan pengamanan data secara berurutan (`events` $\rightarrow$ `registrations` $\rightarrow$ `attendances` $\rightarrow$ `feedbacks`):

1. **Primary Key & 1:1 Unique Guard:**
   * Menghapus duplikasi PK di seluruh tabel dan menjaga relasi unik 1:1 `registration_id` pada `attendances` maupun `feedbacks`.
2. **Double RSVP & Required Contact Guard:**
   * Menghapus registrasi dengan `user_contact` kosong serta menduplikasi (*keep first*) kombinasi (`event_id`, `user_contact`) setelah trim & lowercase.
   * Merekonstruksi `user_name` yang kosong secara deterministik dari prefix email pendaftar.
3. **Enum & Schema Standardization Guard (`snake_case` v1.2.0):**
   * Menyeragamkan variasi `location_type`, `theme`, dan `sentiment` non-baku menjadi nilai enum `snake_case` resmi.
   * Mengimputasi `location_name` Kemang yang kosong dan mengimputasi `target_participants` kosong menggunakan median per `theme`.
4. **Cascade Referential Integrity & Hadir > Pendaftar Guard:**
   * Memastikan setiap baris anak merujuk ke pendaftaran sah dan event dengan status valid (`completed`/`ongoing` untuk presensi; `completed` dengan `is_attended = true` untuk ulasan).
   * Menghapus seluruh presensi orphan dan *cascade orphan* akibat penghapusan pendaftaran tanpa kontak, sehingga meniadakan anomali $\text{Hadir} > \text{Pendaftar}$.
5. **Timestamp & Sentiment-Confidence Pair Consistency Guard:**
   * Mengimputasi `attended_at` yang kosong pada `is_attended = true` memakai `events.scheduled_at`, dan mereset `attended_at` menjadi `null` apabila `is_attended = false`.
   * Mereset pasangan `(sentiment, confidence)` yang tidak konsisten menjadi `unclassified` (`null`, `null`) agar siap diproses ulang melalui backfill `/predict-sentiment/batch`, sambil mempertahankan 80 baris `unclassified` bawaan yang sah (total 180 baris `unclassified` di data bersih).

---

## 3. REKAPITULASI AGREGAT & SAMPEL `cleaning_log.csv`

Seluruh **1.914 baris** pada `data/clean/cleaning_log.csv` terbagi ke dalam 26 kelompok tindakan perbaikan berikut (penjumlahan seluruh `affected_rows` tepat **1.914**):

### 3.1. Tabel Rekapitulasi Agregat Tindakan Pembersihan
| No | Tabel | Kolom | Tipe Anomali (`anomaly_type`) | Tindakan (`action_taken`) | Jumlah Baris (`affected_rows`) | % thd Total Log |
|:--:|---|---|---|---|---:|---:|
| 1 | `events` | `location_type` | Inconsistent Location Category | Standardize to javara_store_kemang | 6 | 0,31% |
| 2 | `events` | `location_type` | Inconsistent Location Category | Standardize to partner_location | 3 | 0,16% |
| 3 | `events` | `theme` | Non-Standard Theme Format | Standardize to artisan_collab | 2 | 0,10% |
| 4 | `events` | `theme` | Non-Standard Theme Format | Standardize to learn | 2 | 0,10% |
| 5 | `events` | `theme` | Non-Standard Theme Format | Standardize to workshop_tasting | 2 | 0,10% |
| 6 | `events` | `theme` | Non-Standard Theme Format | Standardize to eat | 1 | 0,05% |
| 7 | `events` | `location_name` | Missing Location Name | Impute location_name from canonical location_type | 6 | 0,31% |
| 8 | `events` | `target_participants` | Missing Target Participants | Impute with median target_participants per theme | 6 | 0,31% |
| 9 | `events` | `event_id` | Duplicate Primary Key | Drop duplicate event record (keep first) | 7 | 0,37% |
| 10 | `registrations` | `user_contact` | Unnormalized Contact | Trim whitespace and lowercase user_contact | 190 | 9,93% |
| 11 | `registrations` | `user_name` | Missing User Name | Reconstruct user_name from email prefix | 145 | 7,58% |
| 12 | `registrations` | `user_contact` | Missing Required Contact | Drop registration with empty user_contact | 123 | 6,43% |
| 13 | `registrations` | `registration_id` | Duplicate Primary Key | Drop duplicate registration record (keep first) | 145 | 7,58% |
| 14 | `registrations` | `user_contact` | Duplicate RSVP on Same Event | Drop duplicate registration for same user_contact on same event | 123 | 6,43% |
| 15 | `attendances` | `registration_id` | Cascade Orphan Attendance (Parent Registration Dropped) | Drop orphan attendance record | 117 | 6,11% |
| 16 | `attendances` | `attended_at` | Missing Check-in Timestamp | Impute with event scheduled_at timestamp | 216 | 11,29% |
| 17 | `attendances` | `attended_at` | Timestamp Present on Absent Record | Reset attended_at to NULL for is_attended=false | 129 | 6,74% |
| 18 | `attendances` | `registration_id` | Duplicate 1:1 Attendance per Registration | Drop duplicate attendance for same registration_id | 119 | 6,22% |
| 19 | `attendances` | `registration_id` | Orphan Attendance (Hadir > Pendaftar) | Drop orphan attendance record | 128 | 6,69% |
| 20 | `feedbacks` | `registration_id` | Cascade Orphan Feedback (Parent Registration Dropped) | Drop unauthorized or orphan feedback record | 59 | 3,08% |
| 21 | `feedbacks` | `sentiment/confidence` | Invalid or Mismatched Sentiment-Confidence Pair | Reset pair to unclassified (NULL, NULL) for backfill queue | 100 | 5,22% |
| 22 | `feedbacks` | `sentiment` | Non-Standard Sentiment Label | Standardize to negative | 14 | 0,73% |
| 23 | `feedbacks` | `sentiment` | Non-Standard Sentiment Label | Standardize to positive | 92 | 4,81% |
| 24 | `feedbacks` | `feedback_text` | Missing or Invalid Feedback Text | Drop feedback with empty or out-of-bounds text | 63 | 3,29% |
| 25 | `feedbacks` | `registration_id` | Duplicate 1:1 Feedback per Registration | Drop duplicate feedback for same registration_id | 58 | 3,03% |
| 26 | `feedbacks` | `registration_id` | Unauthorized Feedback | Drop unauthorized or orphan feedback record | 58 | 3,03% |
| **Total** | **Seluruh Entitas** | **-** | **26 Kategori Tindakan** | **Total Baris Log Tercatat** | **1.914** | **100,00%** |

### 3.2. Cuplikan Sampel Representatif `cleaning_log.csv`
| `log_id` | `table_name` | `record_id` | `column_name` | `anomaly_type` | `old_value` | `new_value` |
|---|---|---|---|---|---|---|
| `LOG-0001` | `events` | `EVT-20250115-001` | `location_type` | Inconsistent Location Category | `javara store kemang` | `javara_store_kemang` |
| `LOG-0007` | `events` | `EVT-20250215-001` | `theme` | Non-Standard Theme Format | `Artisan Collab` | `artisan_collab` |
| `LOG-0010` | `events` | `EVT-20250222-001` | `location_type` | Inconsistent Location Category | `MITRA CAFE` | `partner_location` |
| `LOG-0015` | `events` | `EVT-20250305-001` | `location_name` | Missing Location Name | `NULL` | `Javara Flagship Store, Jl. Kemang Raya No. 55, Jakarta Selatan` |
| `LOG-0022` | `events` | `EVT-20250321-001` | `target_participants` | Missing Target Participants | `NULL` | `30` |
| `LOG-0029` | `events` | `EVT-20250405-001` | `event_id` | Duplicate Primary Key | `event_id=EVT-20250405-001, title=Eksplorasi Rempah Lokal Bersam` | `DROPPED` |
| `LOG-0036` | `registrations` | `REG-20250101-0003` | `user_contact` | Unnormalized Contact | `  Qonita.Suryono54@EXAMPLE.COM  ` | `qonita.suryono54@example.com` |
| `LOG-0037` | `registrations` | `REG-20250113-0002` | `user_name` | Missing User Name | `NULL` | `Dimas Ramadhan` |
| `LOG-0040` | `registrations` | `REG-20250104-0005` | `user_contact` | Missing Required Contact | `NULL` | `DROPPED` |
| `LOG-0494` | `registrations` | `REG-20250424-0006` | `registration_id` | Duplicate Primary Key | `registration_id=REG-20250424-0006, contact=dewi.saputra44@example.com` | `DROPPED` |
| `LOG-0639` | `registrations` | `REG-20260923-0021` | `user_contact` | Duplicate RSVP on Same Event | `contact= QONITA.SURYONO63@EXAMPLE.COM , event_id=EVT-20260929-001` | `DROPPED` |
| `LOG-0762` | `attendances` | `ATT-20250117-0015` | `registration_id` | Cascade Orphan Attendance (Parent Registration Dropped) | `attendance_id=ATT-20250117-0015, registration_id=REG-20250104-0005` | `DROPPED` |
| `LOG-0763` | `attendances` | `ATT-20250117-0028` | `attended_at` | Missing Check-in Timestamp | `NULL` | `2025-01-17T09:00:00Z` |
| `LOG-0768` | `attendances` | `ATT-20250126-0020` | `attended_at` | Timestamp Present on Absent Record | `2025-01-26T07:00:00Z` | `NULL` |
| `LOG-1224` | `attendances` | `ATT-20250321-0039` | `registration_id` | Duplicate 1:1 Attendance per Registration | `REG-20250309-0007` | `DROPPED` |
| `LOG-1343` | `attendances` | `ATT-20250999-0001` | `registration_id` | Orphan Attendance (Hadir > Pendaftar) | `attendance_id=ATT-20250999-0001, registration_id=REG-ORPHAN-0001` | `DROPPED` |
| `LOG-1471` | `feedbacks` | `FDB-20250118-0006` | `registration_id` | Cascade Orphan Feedback (Parent Registration Dropped) | `feedback_id=FDB-20250118-0006, registration_id=REG-20250104-0005` | `DROPPED` |
| `LOG-1472` | `feedbacks` | `FDB-20250118-0012` | `sentiment/confidence` | Invalid or Mismatched Sentiment-Confidence Pair | `sentiment=positive, confidence=1.0800` | `sentiment=NULL, confidence=NULL` |
| `LOG-1473` | `feedbacks` | `FDB-20250120-0005` | `sentiment` | Non-Standard Sentiment Label | ` negatif ` | `negative` |
| `LOG-1474` | `feedbacks` | `FDB-20250120-0027` | `sentiment` | Non-Standard Sentiment Label | `POSITIF` | `positive` |
| `LOG-1476` | `feedbacks` | `FDB-20250124-0013` | `feedback_text` | Missing or Invalid Feedback Text | `NULL` | `DROPPED` |
| `LOG-1799` | `feedbacks` | `FDB-20260704-0031` | `registration_id` | Duplicate 1:1 Feedback per Registration | `REG-20260624-0017` | `DROPPED` |
| `LOG-1857` | `feedbacks` | `FDB-20250118-0021` | `registration_id` | Unauthorized Feedback | `feedback_id=FDB-20250118-0021, registration_id=REG-20250104-0003` | `DROPPED` |

---

## 4. RINGKASAN 5 METRIK BISNIS PASCA-CLEANING (RASIO 0–1, 4 DESIMAL)

Selaras dengan `api-contract.md` §3.1, `wbs.md` 5.3.1, dan Kontrak Data v1.2.0 §3.3, berikut ringkasan metrik performa agregat dari `data/clean/*.csv` dalam skala **rasio `0–1` (4 desimal)** *(konversi persentase hanya dilakukan pada tampilan UI Front-End)*:

| No | Nama Metrik | Kalkulasi Aktual (`data/clean/`) | Nilai Rasio (4 Desimal) | Tampilan UI (%) | Keterangan Aturan Kontrak v1.2.0 |
|:--:|---|---|:---:|:---:|---|
| 1 | `fill_rate` | `11042 / 12020` | **`0.9186`** | 91,86% | `total_registrations / total_target` |
| 2 | `attendance_rate` | `8823 / 10911` | **`0.8086`** | 80,86% | Mengecualikan 9 event `cancelled` (131 registrasi) |
| 3 | `achievement_rate` | `8823 / 12020` | **`0.7340`** | 73,40% | `total_attendances / total_target` |
| 4 | `no_show_rate` | `1.0 - 0.8086` | **`0.1914`** | 19,14% | Komplemen `attendance_rate` (non-`cancelled`) |
| 5 | `positive_feedback_rate` | `4127 / (5162 - 180)` | **`0.8284`** | 82,84% | `4127 / 4982`; mengecualikan 180 `unclassified` dari penyebut |

---

## 5. HASIL VERIFIKASI AKHIR DATA BERSIH (POST-CLEANING VALIDATION)

* **Volume & Status Events (`320` baris unik):** `completed` = 295, `cancelled` = 9, `published` = 7, `draft` = 5, `ongoing` = 4 (`javara_store_kemang` = 214, `partner_location` = 106; `learn` = 89, `workshop_tasting` = 85, `eat` = 65, `artisan_collab` = 41, `shop` = 40).
* **Duplikat Primary Key & Double RSVP:** 0 kasus di seluruh 4 tabel.
* **Orphan Foreign Key & Unauthorized Feedback:** 0 kasus.
* **Anomali Hadir > Pendaftar:** 0 event di seluruh 320 event.
* **Distribusi Sentimen & `confidence` (`5.162` baris):** `positive` = 4.127, `negative` = 855, `unclassified` (`null`, `null`) = 180; 0 mismatch pasangan `sentiment`/`confidence`; seluruh nilai `confidence` berada di `[0.0, 1.0]`.
* **Kepatuhan Skema & Idempotency:** 100% sesuai Kontrak Data v1.2.0 (`snake_case` enums, 28 kolom, UTF-8 tanpa baris `#`). Dataset bersih pada `data/clean/` siap digunakan untuk `prisma db seed`, eksplorasi analisis dashboard (WBS 5.3–5.4), serta antrean backfill sentimen.
