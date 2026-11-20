# LAPORAN PEMBERSIHAN DATA (DATA CLEANING REPORT)
**WBS:** 5.2.2 · Cleaning + Log Penanganan Anomali  
**Program:** Asah 2026 led by Dicoding supported by GoTo  
**Tim Capstone:** A26-CS286  
**Mitra UMKM:** Javara (Food and Beverage / Artisan Pangan Lokal Indonesia)  
**Penyusun:** Krisna Indra Sakti Wibowo Nugroho (`DS002B6Y1898`) – Data Science Specialist  
**Tanggal Pelaksanaan:** 26 – 27 November 2026  
**Status Eksekusi:** Selesai (Dataset Bersih & Log Dihasilkan)

---

## 1. PENDAHULUAN & PRINSIP PEMBERSIHAN

Dokumen ini mencatat seluruh tindakan pembersihan data (*data cleaning*) yang dieksekusi terhadap dataset mentah (*raw data*) berdasarkan temuan audit pada dokumen **DATA ASSESSMENT REPORT (WBS 5.2.1)**. 

Pembersihan data dilakukan dengan berpegang teguh pada **Kode Etik Asah 2026**:
1. Tidak mengubah atau memanipulasi data untuk menggiring kesimpulan tertentu secara tidak berdasar.
2. Setiap baris data yang dibuang (*dropped*), diimputasi (*imputed*), atau dinormalisasi wajib memiliki alasan bisnis yang dapat dipertanggungjawabkan dan dicatat pada **`cleaning_log.csv`**.

---

## 2. HASIL PEMBERSIHAN DATA PER ENTITAS

### 2.1. Entitas: `events`
* **Baris Awal:** 322 baris  
* **Baris Akhir (Bersih):** 320 baris  
* **Tindakan yang Dilakukan:**
  1. **Drop Duplicates:** Membuang 2 baris duplikat identik pada `EVT-0006` dan `EVT-0021` dengan mempertahankan baris kemunculan pertama (*keep first*).
  2. **Standardisasi Nilai Kategori `location_type`:**
     * Mengubah `"javara store kemang"` $\rightarrow$ `"Javara Store Kemang"`
     * Mengubah `"Javara Kemang"` $\rightarrow$ `"Javara Store Kemang"`
     * Mengubah `"MITRA CAFE"` $\rightarrow$ `"Lokasi Mitra"`
* **Dampak Bisnis:** Memastikan komparasi metrik kehadiran fisik *Javara Store Kemang* vs *Lokasi Mitra* pada dashboard akurat tanpa bias kategori.

### 2.2. Entitas: `registrations`
* **Baris Awal:** 11.263 baris  
* **Baris Akhir (Bersih):** 11.261 baris  
* **Tindakan yang Dilakukan:**
  1. **Drop Duplicates:** Menghapus 2 baris pendaftaran ganda (`REG-000004` dan `REG-000009`) akibat peserta melakukan dobel klik pendaftaran pada event yang sama.
* **Dampak Bisnis:** Menjaga keaslian angka *Fill Rate* agar tidak menggelembung (*overestimated*).

### 2.3. Entitas: `attendances`
* **Baris Awal:** 10.751 baris  
* **Baris Akhir (Bersih):** 10.751 baris  
* **Tindakan yang Dilakukan:**
  1. **Imputasi Nilai Kosong:** Untuk rekaman presensi `ATT-000011` di mana `is_attended = true` namun `attended_at` kosong, dilakukan imputasi jam kehadiran menggunakan jam mulai acara (`events.schedule`).
* **Dampak Bisnis:** Menghindari galat pembacaan waktu check-in pada sistem analitik.

### 2.4. Entitas: `feedbacks`
* **Baris Awal:** 5.324 baris  
* **Baris Akhir (Bersih):** 5.324 baris  
* **Tindakan yang Dilakukan:**
  1. **Integritas Relasi:** Memverifikasi seluruh pemberi feedback benar-benar terdaftar dan hadir pada tabel `attendances`. Seluruh 5.324 rekaman terbukti valid.

---

## 3. LOG PEMBERSIHAN DATA (CLEANING LOG SUMMARY)

Rincian lengkap disimpan dalam berkas **`data/clean/cleaning_log.csv`** dengan cuplikan log sebagai berikut:

| Log ID | Tabel | Record ID | Kolom | Tipe Anomali | Tindakan Perbaikan | Nilai Lama | Nilai Baru |
|---|---|---|---|---|---|---|---|
| `LOG-0001` | `events` | `EVT-0006` | `ALL` | Duplicate Primary Key | Drop duplicate row | Record duplicate | `DROPPED` |
| `LOG-0002` | `events` | `EVT-0021` | `ALL` | Duplicate Primary Key | Drop duplicate row | Record duplicate | `DROPPED` |
| `LOG-0003` | `events` | `EVT-0013` | `location_type` | Non-standard categorical | Standardize to Javara Store Kemang | `javara store kemang` | `Javara Store Kemang` |
| `LOG-0004` | `events` | `EVT-0046` | `location_type` | Non-standard categorical | Standardize to Javara Store Kemang | `Javara Kemang` | `Javara Store Kemang` |
| `LOG-0005` | `events` | `EVT-0079` | `location_type` | Non-standard categorical | Standardize to Lokasi Mitra | `MITRA CAFE` | `Lokasi Mitra` |
| `LOG-0006` | `registrations` | `REG-000004` | `ALL` | Duplicate Primary Key | Drop duplicate row | Record duplicate | `DROPPED` |
| `LOG-0007` | `registrations` | `REG-000009` | `user_contact` | Duplicate RSVP submission | Drop duplicate RSVP | Duplicate contact | `DROPPED` |
| `LOG-0008` | `attendances` | `ATT-000011` | `attended_at` | Missing check-in timestamp | Impute with event schedule | `NULL` | Timestamp Event |

---

## 4. KESIAPAN DISTRIBUSI (HAND-OVER KE DIVISI LAIN)

Dataset di folder **`data/clean/`** sekarang telah **100% BERSIH, TERSTANDARISASI, DAN SIAP DIGUNAKAN**:
1. **Untuk Bardana (Back-End):** Siap diimpor langsung sebagai data *seed* database PostgreSQL/Prisma (WBS 4.1.3).
2. **Untuk Zaky (Data Science):** Siap digunakan untuk visualisasi dashboard performa dan menjawab 5 pertanyaan bisnis Javara (WBS 5.3.1).
3. **Untuk Krisna & Aminadab (Model AI):** Siap digunakan sebagai basis fitur ulasan dan profil event.
