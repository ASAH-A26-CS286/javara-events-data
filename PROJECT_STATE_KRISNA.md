# REKAM JEJAK & STATUS PROYEK CAPSTONE (STATE LEDGER)
**Program:** Asah 2026 led by Dicoding supported by GoTo  
**Tim Capstone:** A26-CS286  
**Mitra UMKM:** Javara (Food and Beverage / Artisan Pangan Lokal Indonesia)  
**Pengguna Aktif:** Krisna Indra Sakti Wibowo Nugroho (`DS002B6Y1898`) – Data Science Specialist  
**Versi Deliverable:** v1.1.0 (Prisma ORM & PostgreSQL Compliant)  
**Terakhir Diperbarui:** 21 November 2026  

---

## 1. INTEGRITAS DAN PEDOMAN UTAMA
* **Kebersihan Kode & Dokumen:** DILARANG KERAS menyertakan kata/watermark `Gemini`, `DeepMind`, `ChatGPT`, `AI Assistant`, dsb. Seluruh kode dan karya dibuat secara profesional seolah-olah murni ditulis tangan oleh Krisna Indra.
* **Protokol Eksekusi:** Wajib berjalan *step-by-step*. Jangan melangkah ke step berikutnya sebelum Krisna memberikan instruksi kata kunci `"next"`.
* **Protokol Penjelasan:** Penjelasan submit ke GitHub/Notion disampaikan secara bertahap (1 micro-step per turn), menunggu kata `"paham"` dari Krisna.

---

## 2. REKAPITULASI STATUS PEKERJAAN (KRISNA - DATA SCIENCE)

| Step | ID WBS | Nama Pekerjaan | Status | Lokasi Berkas di Komputer |
|---|---|---|:---:|---|
| **Step 1** | **1.1.4** | Kontrak data dataset synthetic v1.1.0 | **SELESAI (Revisi Final v1.1.0)** | `DATA_CONTRACT.md`<br>`data_contract.json` (Enum Prisma UPPER_SNAKE_CASE, 5 guard clause metrik, 1:1 constraints) |
| **Step 2** | **5.1.2** | Kamus data (Data Dictionary) v1.1.0 | **SELESAI (Revisi Final v1.1.0)** | `DATA_DICTIONARY.md`<br>`data_dictionary.csv` (27 atribut, 11 kolom pandas bersih, ERD sinkron) |
| **Step 3** | **5.1.1** | Data synthetic $\ge$ 300 event | **SELESAI (Revisi Final v1.1.0)** | Script: `generate_synthetic_data.py`<br>Data CSV: `data\raw\` (`events_raw.csv` [322 baris], `registrations_raw.csv` [11.421 baris], `attendances_raw.csv` [10.809 baris], `feedbacks_raw.csv` [5.318 baris]) |
| **Step 4** | **5.2.1** | Assessing kualitas & struktur data | **SELESAI (Revisi Final v1.1.0)** | Script: `assess_data.py`<br>Laporan: `DATA_ASSESSMENT_REPORT.md` (Profiling 5 dimensi, 12 anomali terpetakan) |
| **Step 5** | **5.2.2** | Cleaning + log penanganan | **SELESAI (Revisi Final v1.1.0)** | Script: `clean_data.py`<br>Laporan: `DATA_CLEANING_REPORT.md`<br>Data Bersih: `data\clean\` (`events_clean.csv` [320 baris], `registrations_clean.csv` [11.419 baris], `attendances_clean.csv` [10.808 baris], `feedbacks_clean.csv` [5.318 baris])<br>Log: `data\clean\cleaning_log.csv` [9 tindakan terverifikasi] |
| **Step 6** | **5.5.1** | Dataset intent berlabel ($\ge$ 500 sampel) | **SELESAI (Revisi Final v1.1.0)** | Script: `generate_intent_dataset.py`<br>Kamus Data: `data\intent\INTENT_DATA_DICTIONARY.md`<br>Data CSV: `data\intent\` (`intent_dataset_full.csv` [600 baris], `intent_train.csv` [450 baris], `intent_test.csv` [150 baris], Zero Leakage, 10 cluster unik per kelas pada test set) |
| **Step 7** | Krisna M2 | Dataset sentimen berlabel ($\ge$ 300 sampel) | Antrean | *Menunggu instruksi "next" dari Krisna* |
| **Step 8** | Krisna M3 | Model ML Klasifikasi Sentimen (Scikit-Learn) | Antrean | *Menunggu Step 7 selesai* |
| **Step 9** | WBS M4 | README komprehensif `javara-events-data` | Antrean | *Menunggu Step 8 selesai* |
| **Step 10**| WBS M4 | Panduan pengoperasian admin Javara | Antrean | *Menunggu Step 9 selesai* |
| **Step 11**| Final | Kontribusi Project Brief & Slide Presentasi | Antrean | *Menunggu Step 10 selesai* |

---

## 3. IDENTIFIKASI ANGGOTA TIM & KANAL
* **Organisasi GitHub:** `ASAH-A26-CS286`
* **Akun GitHub Krisna:** `indoroyale210`
* **Repositori Krisna:** `ASAH-A26-CS286/javara-events-data`
* **Anggota Tim Lain:**
  1. Naufal Falah Abdurrazaq (AE005B6Y1952) - Next-Gen AI Lead / Admin GitHub (`naufalfalah`)
  2. Aminadab Yunus (AE355B6Y0166) - Next-Gen AI Specialist (Model Intent & RAG)
  3. Ahmad Zaky Alfuady (DS355B6Y0109) - Data Science Specialist (Business Questions & Dashboard)
  4. Farrel Danendra Rifqi (FS009B6Y0579) - AI Full-Stack Developer (Front-End Lead)
  5. Bardana Eka Nugraha (FS009B6Y1854) - AI Full-Stack Developer (Back-End Lead)
