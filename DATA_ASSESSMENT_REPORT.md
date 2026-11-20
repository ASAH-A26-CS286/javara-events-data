# LAPORAN PENILAIAN DATA (DATA ASSESSMENT REPORT)
**WBS:** 5.2.1 · Assessing Kualitas dan Struktur Data  
**Program:** Asah 2026 led by Dicoding supported by GoTo  
**Tim Capstone:** A26-CS286  
**Mitra UMKM:** Javara (Food and Beverage / Artisan Pangan Lokal)  
**Penyusun:** Krisna Indra Sakti Wibowo Nugroho (`DS002B6Y1898`) – Data Science Specialist  
**Tanggal Pelaksanaan:** 24 November 2026  
**Status Evaluasi:** Selesai (Temuan Terdokumentasi)

---

## 1. PENDAHULUAN & TUJUAN AUDIT

Tahap penilaian data (*Assessing Data*) dilakukan untuk menginspeksi struktur, kelengkapan, validitas, dan konsistensi logis dari seluruh dataset mentah (*raw data v1*) yang dihasilkan pada WBS 5.1.1 sebelum dimigrasikan ke database produksi maupun dianalisis lebih lanjut.

Audit ini mencakup 4 berkas relasional yang berada di folder `data/raw/`:
1. `events_raw.csv`
2. `registrations_raw.csv`
3. `attendances_raw.csv`
4. `feedbacks_raw.csv`

---

## 2. RINGKASAN METRIK AUDIT DATASET

| Nama Berkas | Jumlah Baris Mentah | Jumlah Kolom | Status Missing Values | Status Duplikat Baris | Status Inkonsistensi Kategori / Logika |
|---|:---:|:---:|:---:|:---:|:---:|
| `events_raw.csv` | 322 | 10 | Ditemukan (Kolaborator) | Ditemukan (2 baris) | Ditemukan (3 variasi lokasi tidak baku) |
| `registrations_raw.csv` | 11.263 | 6 | Bersih (0 missing) | Ditemukan (2 baris) | Ditemukan (2 pendaftaran dobel kontak) |
| `attendances_raw.csv` | 10.751 | 5 | Ditemukan (1 timestamp kosong) | Bersih (0 duplikat) | Ditemukan (1 baris hadir tanpa timestamp) |
| `feedbacks_raw.csv` | 5.324 | 6 | Bersih (0 missing) | Bersih (0 duplikat) | Bersih (Distribusi sentimen seimbang) |

---

## 3. RINCIAN TEMUAN ANOMALI (ASSESSMENT FINDINGS)

### 3.1. Temuan pada `events_raw.csv`
1. **Duplikasi Data Primer (*Duplicate Rows*):**
   * Ditemukan 2 rekaman event duplikat dengan `event_id` yang sama, yaitu pada baris salinan `EVT-0006` dan `EVT-0021`.
   * **Dampak:** Akan menyebabkan kegagalan *Unique Constraint* saat proses *database seeding* di PostgreSQL oleh Back-End.
2. **Inkonsistensi Nilai Kategori `location_type`:**
   * Ditemukan nilai yang tidak sesuai dengan kamus data:
     * `"javara store kemang"` (penulisan menggunakan huruf kecil semua).
     * `"Javara Kemang"` (tidak mencantumkan kata *"Store"*).
     * `"MITRA CAFE"` (menggunakan huruf kapital semua dan nama di luar kategori baku).
   * **Dampak:** Analisis perbandingan performa *Javara Store Kemang* vs *Lokasi Mitra* pada dashboard akan terpecah menjadi beberapa kelompok yang keliru.
3. **Nilai Kosong pada Kolom `collaborator`:**
   * Terdeteksi 92 baris bernilai kosong (`null`).
   * **Analisis:** Hal ini dinyatakan **valid/wajar**, karena sesuai proses bisnis Javara Culture, beberapa kegiatan merupakan acara mandiri tanpa kolaborator luar.

### 3.2. Temuan pada `registrations_raw.csv`
1. **Duplikasi Pendaftaran Identik:**
   * Ditemukan 2 kasus di mana pendaftar menekan tombol submit berkali-kali pada event yang sama dengan kontak identik (`REG-000004` dan `REG-000009`).
   * **Dampak:** Menggelembungkan angka pendaftar (*Fill Rate*) palsu.

### 3.3. Temuan pada `attendances_raw.csv`
1. **Inkonsistensi Logika Kehadiran (*Logical Inconsistency*):**
   * Ditemukan 1 baris catatan presensi (`ATT-000011`) dengan status `is_attended = true`, namun kolom jam kehadiran (`attended_at`) bernilai kosong.
   * **Dampak:** Data tidak lengkap untuk audit pencatatan waktu kehadiran fisik.

### 3.4. Evaluasi Distribusi pada `feedbacks_raw.csv`
* Total ulasan: **5.324 ulasan**.
* Sebaran sentimen:
  * **Positif:** 4.417 baris (82,9%)
  * **Negatif:** 907 baris (17,1%)
* **Analisis:** Rasio sentimen sangat realistis mencerminkan kepuasan pengunjung terhadap mutu pangan artisan Javara, dengan proporsi ulasan kritis yang cukup untuk melatih model klasifikasi sentimen NLP.

---

## 4. REKOMENDASI TINDAKAN PEMBERSIHAN DATA (CLEANING ACTION PLAN)

Berdasarkan temuan di atas, tindakan koreksi wajib dieksekusi pada tahap **WBS 5.2.2 (Data Cleaning)**:

1. **Penghapusan Duplikat:** Lakukan *drop duplicates* pada `event_id` dan `registration_id` dengan mempertahankan rekaman pertama (*keep first*).
2. **Standardisasi Kategori Lokasi:**
   * Konversi seluruh variasi `"javara store kemang"` dan `"Javara Kemang"` menjadi nilai baku: `"Javara Store Kemang"`.
   * Konversi nilai `"MITRA CAFE"` menjadi nilai baku: `"Lokasi Mitra"`.
3. **Imputasi / Penanganan Waktu Kehadiran:** Untuk rekaman `is_attended = true` dengan `attended_at` kosong, lakukan imputasi dengan default jam pelaksanaan event (`schedule`).
4. **Pencatatan Log Pembersihan:** Seluruh tindakan wajib dicatat ke dalam berkas `cleaning_log.csv` sebagai bukti penanganan transparansi data.

---
*Dokumen ini disusun sebagai bagian dari pemenuhan indikator penilaian data wrangling Asah 2026.*
