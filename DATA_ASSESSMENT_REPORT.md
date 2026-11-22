# LAPORAN PENILAIAN KUALITAS & STRUKTUR DATA (DATA ASSESSMENT REPORT)
**WBS:** 5.2.1 · Assessing Kualitas dan Struktur Data  
**Proyek:** Javara - Event Management & AI-Powered Promotional Content  
**Kode Tim:** A26-CS286  
**Penanggung Jawab:** Krisna Indra Sakti Wibowo Nugroho (`DS002B6Y1898`) – Data Science Specialist  
**Klasifikasi Dataset:** Data Sintetis Mentah (*Raw Synthetic Dataset v1.0.0*)  
**Tanggal Audit:** 21 November 2026  
**Standar Acuan:** Kontrak Data v1.1.0 (Prisma ORM & PostgreSQL Compliant)

---

## 1. RINGKASAN EKSEKUTIF AUDIT DATA

Sebagai bagian dari tahapan Data Science pada Sprint 1 (Minggu 1), telah dilakukan audit profiling dan pengujian kualitas komprehensif terhadap seluruh berkas mentah (*raw*) yang dihasilkan oleh generator data sintetis di direktori `data/raw/`.

Audit ini mengevaluasi dataset berdasarkan **5 (lima) dimensi kualitas data standar internasional**:
1. **Completeness (Kelengkapan):** Identifikasi *missing values*, pemilahan antara *expected nullable* vs *unexpected missing*.
2. **Uniqueness (Keunikan):** Pengecekan duplikasi *Primary Key*, relasi 1:1, dan batasan pendaftaran ganda (*double RSVP*).
3. **Referential Integrity (Integritas Relasional):** Pengecekan konsistensi *Foreign Key*, *orphan records*, dan kepatuhan alur bisnis antar-tabel.
4. **Validity (Validitas Skema & Format):** Pengecekan pola regex format ID, validitas nilai enum (`UPPER_SNAKE_CASE`), dan konsistensi alamat fisik.
5. **Accuracy & Boundaries (Akurasi & Batasan Bisnis):** Pengecekan batasan numerik, aturan status `DRAFT`, perbandingan $\text{Hadir} \le \text{Pendaftar}$, dan kronologi waktu.

### Ringkasan Volume Berkas Mentah:
| No | Nama Berkas | Jumlah Baris Mentah | Jumlah Kolom | Status Skema |
|:--:|---|:---:|:---:|---|
| 1 | `events_raw.csv` | 322 | 10 | Memenuhi syarat $\ge 300$ event (320 unik + 2 duplikat terencana) |
| 2 | `registrations_raw.csv` | 11.421 | 6 | Relasi terhubung ke event aktif |
| 3 | `attendances_raw.csv` | 10.809 | 5 | Berisi presensi event berstatus `COMPLETED` |
| 4 | `feedbacks_raw.csv` | 5.318 | 6 | Ulasan peserta terverifikasi hadir pasca-acara |

---

## 2. TEMUAN AUDIT RINCI PER DIMENSI KUALITAS

### 2.1. Dimensi Kelengkapan Data (Completeness)
* **Tabel `events`:** Seluruh kolom wajib (10 kolom) terisi 100% lengkap tanpa *unexpected missing*. Kolom `collaborator` memiliki **89 baris kosong (27,6%)**, yang merupakan *expected nullable* karena kegiatan tersebut diselenggarakan secara mandiri oleh tim Javara.
* **Tabel `registrations`:** Kolom `telegram_chat_id` memiliki **6.320 baris kosong (55,3%)**. Hal ini bersifat *expected nullable* karena fitur notifikasi Telegram bersifat *opt-in* sukarela bagi pengguna.
* **Tabel `attendances`:** 
  * Kolom `attended_at` kosong pada **1.959 baris** peserta yang tidak hadir (`is_attended = false`), hal ini *expected nullable* dan benar secara logika bisnis.
  * Ditemukan **1 baris anomali tak terduga** di mana peserta berstatus `is_attended = true` namun kolom `attended_at` bernilai kosong (missing check-in timestamp).
* **Tabel `feedbacks`:** Seluruh 6 kolom terisi lengkap (100%).

### 2.2. Dimensi Keunikan Data (Uniqueness)
* **Duplikat Primary Key `events`:** Ditemukan **2 kasus duplikasi baris/ID** (`EVT-20250125-001` dan `EVT-20250227-001`) yang disuntikkan di akhir berkas mentah.
* **Duplikat Primary Key `registrations`:** Ditemukan **2 kasus duplikasi Primary Key** (`REG-20250105-0002` dan `REG-20250106-0001`).
* **Pelanggaran Unik RSVP per Event:** Ditemukan **2 kasus pendaftaran ganda** di mana kombinasi (`event_id`, `user_contact`) muncul lebih dari satu kali (`indah.wahyuni56@example.com` dan `siti.setiawan90@example.com` pada event `EVT-20250115-001`), merepresentasikan simulasi pengguna menekan tombol RSVP berkali-kali.
* **Relasi 1:1 Presensi & Ulasan:** Tidak ditemukan duplikasi pada ID presensi maupun ulasan.

### 2.3. Dimensi Integritas Relasional (Referential Integrity)
* **Presensi Tanpa Pendaftar (*Orphan Attendance*):** Ditemukan **1 baris presensi liar** (`ATT-20250999-9999`) yang merujuk pada `registration_id = "REG-ORPHAN-EXTRA"` yang tidak terdaftar pada tabel `registrations`.
* **Kecocokan Lintas Tabel:** Seluruh `event_id` pada `registrations` dan `feedbacks` valid dan cocok dengan tiket pendaftarannya.
* **Otorisasi Ulasan:** Seluruh 5.318 baris pada `feedbacks_raw.csv` terbukti berasal dari peserta yang memiliki status `is_attended = true`.

### 2.4. Dimensi Validitas Skema & Format (Validity)
* **Format Regex ID:** Seluruh baris mematuhi pola regex Kontrak v1.1.0 (`EVT-YYYYMMDD-XXX`, `REG-YYYYMMDD-XXXX`, `ATT-YYYYMMDD-XXXX`, `FDB-YYYYMMDD-XXXX`).
* **Inkonsistensi Nilai Enum `location_type`:** Ditemukan **3 baris non-baku** pada tabel `events`:
  1. `javara store kemang` (1 baris): kesalahan *case-sensitivity* (huruf kecil).
  2. `Javara Kemang` (1 baris): penulisan nama tidak standar.
  3. `MITRA CAFE` (1 baris): penulisan kategori tidak baku pada event berlokasi di resto mitra.
* **Verifikasi Silang Alamat Fisik:** Seluruh event berlokasi Kemang telah diverifikasi beralamat fisik di Flagship Store Kemang, dan lokasi mitra beralamat di studio/kafe kolaborator terkait.

### 2.5. Dimensi Akurasi & Batasan Bisnis (Accuracy & Boundaries)
* **Target Peserta:** Seluruh event memiliki target kapasitas peserta $\ge 15$ jiwa (rentang 20 s/d 60 jiwa).
* **Integritas Status `DRAFT`:** Seluruh event berstatus `DRAFT` terbukti memiliki 0 pendaftar (patuh terhadap aturan kontrak).
* **Anomali Hadir > Pendaftar:** Ditemukan **1 event** (`EVT-20260114-001`) di mana jumlah kehadiran aktual (**23 orang**) melebihi total pendaftar yang sah (**22 orang**). Anomali ini disebabkan oleh adanya baris presensi *orphan* (`ATT-20250999-9999`) yang menyusup ke event tersebut.
* **Kronologi Waktu:** Seluruh tanggal `registered_at` terbukti $\le$ `schedule`, dan `submitted_at` ulasan terbukti $\ge$ `schedule`.

---

## 3. ANALISIS KARDINALITAS TEKS ULASAN & DISTRIBUSI SENTIMEN

* **Volume Ulasan Mentah:** 5.318 baris.
* **Kardinalitas Teks Unik:** Hanya terdapat **18 teks ulasan unik** (berbasis variasi template representatif UMKM Javara).
* **Distribusi Sentimen:** Bersifat *imbalanced* (tidak seimbang alami), yaitu:
  * **POSITIF:** 4.368 baris (**82,1%**)
  * **NEGATIF:** 950 baris (**17,9%**)
* **Catatan Metodologi Data Science:**
  > [!IMPORTANT]
  > Rendahnya kardinalitas teks unik (18 template) pada `feedbacks_raw.csv` menegaskan bahwa berkas ini **hanya ditujukan untuk simulasi dashboard analitik performa event dan database seeding Back-End**, bukan sebagai dataset pelatihan (*training corpus*) model Machine Learning NLP. Dataset korpus sentimen ulasan yang kaya variasi dan seimbang secara metodologi akan disediakan secara terpisah pada WBS 5.5.2.

---

## 4. MATRIKS ANOMALI DATA & RENCANA AKSI PEMBERSIHAN (WBS 5.2.2)

Secara total, audit ini mengidentifikasi **12 temuan anomali data**:

| No | Tipe Anomali | Tabel | Kolom | Jumlah Kasus | Nilai Mentah (Contoh) | Tindakan Pembersihan Terencana (WBS 5.2.2) |
|:--:|---|---|---|:---:|---|---|
| 1 | Duplikat Primary Key | `events` | `event_id` | 2 baris | `EVT-20250125-001`, `EVT-20250227-001` | *Deduplikasi:* Hapus baris duplikat yang muncul belakangan (*keep first*). |
| 2 | Kategori Lokasi Non-Baku | `events` | `location_type` | 2 baris | `javara store kemang`, `Javara Kemang` | *Standardisasi:* Konversi menjadi enum baku `JAVARA_STORE_KEMANG`. |
| 3 | Kategori Lokasi Non-Baku | `events` | `location_type` | 1 baris | `MITRA CAFE` | *Standardisasi:* Konversi menjadi enum baku `LOKASI_MITRA` (didukung alamat mitra). |
| 4 | Duplikat Primary Key | `registrations` | `registration_id` | 2 baris | `REG-20250105-0002`, `REG-20250106-0001` | *Deduplikasi:* Hapus baris duplikat tiket pendaftaran. |
| 5 | Pendaftaran Dobel Kontak | `registrations` | `user_contact` | 2 baris | `indah.wahyuni56@example.com` pada event sama | *Deduplikasi:* Hapus pendaftaran kedua pada event yang sama (*prevent double RSVP*). |
| 6 | Presensi Liar (*Orphan Record*) | `attendances` | `registration_id` | 1 baris | `REG-ORPHAN-EXTRA` (`ATT-20250999-9999`) | *Eliminasi:* Hapus baris presensi orphan yang tidak terdaftar di tabel `registrations`. |
| 7 | Anomali Hadir > Pendaftar | `attendances` | `event_id` | 1 event | `EVT-20260114-001` (Hadir: 23, Pendaftar: 22) | *Otomatis Terselesaikan:* Dieliminasinya presensi orphan di atas mengembalikan hadir menjadi 22 (= pendaftar). |
| 8 | Missing Check-in Timestamp | `attendances` | `attended_at` | 1 baris | `attended_at = ""` saat `is_attended = true` | *Imputasi:* Isi dengan timestamp jadwal acara terkait (`events.schedule`). |

---

## 5. KESIMPULAN & REKOMENDASI

Dataset mentah v1.0.0 telah dinilai secara menyeluruh dan terbukti merepresentasikan skenario data nyata UMKM secara realistis. Seluruh anomali yang ditemukan bersifat terpetakan, terisolasi, dan aman untuk dieksekusi pembersihannya pada pipeline otomatis `clean_data.py` (WBS 5.2.2).
