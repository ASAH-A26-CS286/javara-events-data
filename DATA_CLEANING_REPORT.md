# LAPORAN HASIL PEMBERSIHAN DATA (DATA CLEANING REPORT)
**WBS:** 5.2.2 · Pembersihan Data dan Pencatatan Log Penanganan  
**Proyek:** Javara - Event Management & AI-Powered Promotional Content  
**Kode Tim:** A26-CS286  
**Penanggung Jawab:** Krisna Indra Sakti Wibowo Nugroho (`DS002B6Y1898`) – Data Science Specialist  
**Klasifikasi Dataset:** Data Bersih (*Clean Dataset v1.1.0*)  
**Tanggal Eksekusi:** 21 November 2026  
**Status Audit:** 100% Lolos Validasi Integritas Relasional & Skema Prisma

---

## 1. RINGKASAN EKSEKUTIF PEMBERSIHAN DATA

Sesuai dengan rekomendasi pada Laporan Penilaian Kualitas Data (WBS 5.2.1), pipeline pembersihan data otomatis `clean_data.py` telah dieksekusi untuk menangani seluruh anomali data mentah.

Pipeline bekerja secara **idempotent**, **non-destructive** (tidak menimpa data mentah di `data/raw/`), dan menerapkan prinsip tata kelola data modern dengan mencatat setiap mutasi data ke dalam log audit transparan (`data/clean/cleaning_log.csv`).

### Tabel Perbandingan Volume Data: Sebelum (Raw) vs Sesudah (Clean)
| No | Nama Entitas / Berkas | Jumlah Baris Mentah (Before) | Jumlah Baris Bersih (After) | Selisih (Eliminasi) | Keterangan Tindakan |
|:--:|---|:---:|:---:|:---:|---|
| 1 | `events_clean.csv` | 322 | **320** | -2 | 2 baris duplikat Primary Key dihapus; 3 nilai lokasi distandardisasi. |
| 2 | `registrations_clean.csv` | 11.421 | **11.419** | -2 | 2 baris tiket duplikat dihapus; kontak dinormalisasi lowercase. |
| 3 | `attendances_clean.csv` | 10.809 | **10.808** | -1 | 1 baris presensi orphan (`ATT-20250999-9999`) dihapus; 1 missing check-in diimputasi. |
| 4 | `feedbacks_clean.csv` | 5.318 | **5.318** | 0 | 100% valid berasal dari peserta hadir terverifikasi. |
| **Total** | **Seluruh Entitas** | **27.870** | **27.865** | **-5** | **Seluruh data memenuhi kriteria Data Quality Guard** |

---

## 2. METODOLOGI & DATA INTEGRITY GUARDS

Pipeline pembersihan pada `clean_data.py` mengimplementasikan 5 lapisan pengamanan data (*data integrity guards*):

1. **Primary Key & 1:1 Unique Guard:**
   * Mencegah adanya ID ganda pada setiap tabel.
   * Menjamin relasi 1:1 antara pendaftaran (`registrations`), presensi (`attendances`), dan ulasan (`feedbacks`).
2. **Double RSVP Prevention Guard:**
   * Memastikan kombinasi (`event_id`, `user_contact`) unik. Kontak dinormalisasi (*trim* dan *lowercase*) sebelum validasi.
3. **Enum & Schema Standardization Guard:**
   * Menyeragamkan nilai kategori lokasi non-baku (`javara store kemang`, `Javara Kemang`, `MITRA CAFE`) menjadi nilai enum resmi Prisma: `JAVARA_STORE_KEMANG` dan `LOKASI_MITRA`.
4. **Referential Integrity & Anomaly Hadir > Pendaftar Guard:**
   * Memverifikasi bahwa setiap baris pada tabel anak (`registrations`, `attendances`, `feedbacks`) memiliki pasangan sah di tabel induknya.
   * Menghapus presensi liar tanpa pendaftaran valid yang memicu anomali hadir > pendaftar.
5. **Timestamp Imputation & Consistency Guard:**
   * Mengimputasi nilai `attended_at` yang kosong pada peserta yang hadir fisik (`is_attended = true`) menggunakan timestamp jadwal resmi acara (`events.schedule`), bukan fallback statis.
   * Menjamin bahwa peserta tidak hadir (`is_attended = false`) wajib memiliki `attended_at` kosong (`null`).

---

## 3. LOG AUDIT TINDAKAN PEMBERSIHAN DATA (CLEANING AUDIT LOG)

Seluruh 9 (sembilan) tindakan perbaikan yang dilakukan oleh skrip tercatat secara rinci pada `cleaning_log.csv`:

| ID Log | Tabel | Kolom | Tipe Anomali | Tindakan Pembersihan (Action Taken) | Baris | Justifikasi Bisnis | Nilai Lama (Old Value) | Nilai Baru (New Value) |
|---|---|---|---|---|:---:|---|---|---|
| `LOG-0001` | `events` | `location_type` | Inconsistent Location Category | Standardize to JAVARA_STORE_KEMANG | 1 | Menyeragamkan nilai enum sesuai Kontrak Data v1.1.0 | `javara store kemang` | `JAVARA_STORE_KEMANG` |
| `LOG-0002` | `events` | `location_type` | Inconsistent Location Category | Standardize to JAVARA_STORE_KEMANG | 1 | Menyeragamkan nilai enum sesuai Kontrak Data v1.1.0 | `Javara Kemang` | `JAVARA_STORE_KEMANG` |
| `LOG-0003` | `events` | `location_type` | Inconsistent Location Category | Standardize to LOKASI_MITRA | 1 | Menyeragamkan nilai enum lokasi mitra sesuai Kontrak Data v1.1.0 | `MITRA CAFE` | `LOKASI_MITRA` |
| `LOG-0004` | `events` | `event_id` | Duplicate Primary Key | Drop duplicate event record (keep first) | 1 | Menjaga integritas keunikan Primary Key tabel events | `event_id=EVT-20250125-001, title=...` | `DROPPED` |
| `LOG-0005` | `events` | `event_id` | Duplicate Primary Key | Drop duplicate event record (keep first) | 1 | Menjaga integritas keunikan Primary Key tabel events | `event_id=EVT-20250227-001, title=...` | `DROPPED` |
| `LOG-0006` | `registrations` | `registration_id` | Duplicate Primary Key | Drop duplicate registration record (keep first) | 1 | Menjaga integritas keunikan Primary Key tabel registrations | `registration_id=REG-20250105-0002...` | `DROPPED` |
| `LOG-0007` | `registrations` | `registration_id` | Duplicate Primary Key | Drop duplicate registration record (keep first) | 1 | Menjaga integritas keunikan Primary Key tabel registrations | `registration_id=REG-20250106-0001...` | `DROPPED` |
| `LOG-0008` | `attendances` | `attended_at` | Missing Check-in Timestamp | Impute with event schedule timestamp | 1 | Mengisi jam kedatangan dengan jadwal kegiatan sesuai Kontrak v1.1.0 | `NULL` | `2025-01-15T02:00:00Z` |
| `LOG-0009` | `attendances` | `registration_id` | Orphan Attendance (Hadir > Pendaftar) | Drop orphan attendance record | 1 | Menghilangkan presensi tanpa tiket sah yang memicu anomali hadir > pendaftar | `attendance_id=ATT-20250999-9999...` | `DROPPED` |

---

## 4. HASIL VERIFIKASI AKHIR DATA BERSIH (POST-CLEANING VALIDATION)

Uji verifikasi pasca-pembersihan memastikan kondisi berikut pada `data/clean/`:
* **Duplikat Primary Key:** 0 kasus di seluruh 4 tabel.
* **Duplikat RSVP (`event_id`, `user_contact`):** 0 kasus.
* **Orphan Foreign Key:** 0 kasus (seluruh relasi anak-ke-induk 100% valid).
* **Anomali Hadir > Pendaftar:** 0 event (pada seluruh 320 event, $\text{Total Hadir} \le \text{Total Pendaftar}$).
* **Kepatuhan Nilai Enum:** 100% mematuhi nilai baku Kontrak Data v1.1.0 (`UPPER_SNAKE_CASE`).
* **Volume Event Bersih:** 320 event (memenuhi syarat kelulusan $\ge 300$ event).

Dataset bersih pada direktori `data/clean/` kini dalam status **Production-Ready** untuk digunakan oleh tim Back-End (`prisma db seed`), tim Front-End (tampilan kalender kegiatan), dan modul Data Science berikutnya (perhitungan metrik dan dashboard).
