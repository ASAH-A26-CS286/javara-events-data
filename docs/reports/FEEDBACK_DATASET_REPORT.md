# LAPORAN VALIDASI DATASET FEEDBACK SENTIMEN SINTETIS (WBS 5.5.2)

**WBS:** 5.5.2 · Dataset Feedback Berlabel Sintetis + Split Train/Test Tanpa Kebocoran<br>
**Proyek:** Javara - Event Management & AI-Powered Promotional Content<br>
**Tim Capstone:** A26-CS286 (Asah 2026 led by Dicoding supported by GoTo)<br>
**Penanggung Jawab:** Krisna Indra Sakti Wibowo Nugroho (`DS002B6Y1898`) – Data Science Specialist<br>
**Status Integrasi:** `main` (digabungkan melalui PR #4 dari `feat/wbs-5.5.2-feedback-dataset`)<br>
**Tanggal Validasi:** 5 Desember 2026<br>
**Status Validasi:** **`VALIDATED (ALL CHECKS PASSED)`**

> [!NOTE]
> Laporan ini menyajikan metrik aktual hasil eksekusi deterministik skrip `scripts/generate_feedback_dataset.py` (`seed=42`) dan suite uji terprogram [`tests/test_feedback_dataset.py`](../../tests/test_feedback_dataset.py). Tidak ada proses pelatihan model sentimen maupun klaim akurasi model di dalam laporan ini.

---

## 1. Daftar Berkas Deliverable & Pemetaan Struktur Repositori

Seluruh artefak WBS 5.5.2 ditempatkan mengikuti struktur resmi `javara-events-data` v1.2.0 (`main`, PR #4), sedangkan berkas placeholder `data/sentiment/.gitkeep` telah dihapus:

| No | Berkas Deliverable | Lokasi Spesifikasi Generik (`5.5.2.md`) | Ukuran / Volume | Status |
|:--:|---|---|---:|---|
| 1 | `scripts/generate_feedback_dataset.py` | Skrip generator & splitter pure-stdlib | `seed=42`, 100 klaster | Tersedia |
| 2 | `data/sentiment/feedback_full.csv` | `data/synthetic/feedback_full.csv` | 400 baris x 7 kolom | Tersedia |
| 3 | `data/sentiment/feedback_train.csv` | `data/synthetic/feedback_train.csv` | 320 baris x 7 kolom (80%) | Tersedia |
| 4 | `data/sentiment/feedback_test.csv` | `data/synthetic/feedback_test.csv` | 80 baris x 7 kolom (20%) | Tersedia |
| 5 | `docs/data-dictionary/FEEDBACK_DATA_DICTIONARY.md` | `dictionaries/feedback_data_dictionary.md` | 7 kolom, 7 aspek, 4 gaya | Tersedia |
| 6 | `docs/reports/FEEDBACK_DATASET_REPORT.md` | `reports/feedback_dataset_report.md` | 10 bagian (mencakup 11 poin validasi) + 15 checklist | Tersedia |

---

## 2. Total Data & Jumlah per Kelas

* **Total Keseluruhan (`feedback_full.csv`):** **400 baris** (`100` klaster semantik unik $\times 4$ gaya bahasa).
* **Distribusi Kelas Biner (`sentiment`):**
  * `positive`: **200 baris (50,0%)** — 50 klaster (`pos_c01` s/d `pos_c50`).
  * `negative`: **200 baris (50,0%)** — 50 klaster (`neg_c01` s/d `neg_c50`).
  * *Memenuhi syarat minimal WBS 5.5.2 ($\ge 150$ sampel/kelas dan $\ge 300$ total).*

---

## 3. Distribusi Train/Test per Kelas, Aspek, dan Gaya Bahasa

### 3.1. Distribusi Kelas Sentimen per Split

| Split | Total Baris | Proporsi | Klaster | `positive` | `negative` |
|---|---:|---:|---:|---:|---:|
| `feedback_train.csv` | **320** | 80,0% | 80 | 160 (50,0%) | 160 (50,0%) |
| `feedback_test.csv` | **80** | 20,0% | 20 | 40 (50,0%) | 40 (50,0%) |
| `feedback_full.csv` | **400** | 100,0% | 100 | 200 (50,0%) | 200 (50,0%) |

### 3.2. Distribusi 7 Aspek Domain (`aspect`) per Kelas dan Split

| Aspek Domain | Full (`pos` / `neg` / Total) | Train (`pos` / `neg` / Total) | Test (`pos` / `neg` / Total) |
|---|---:|---:|---:|
| `event_experience` | 28 / 28 / **56** | 24 / 24 / **48** | 4 / 4 / **8** |
| `material_content` | 28 / 28 / **56** | 24 / 24 / **48** | 4 / 4 / **8** |
| `speaker_collaborator` | 28 / 28 / **56** | 24 / 24 / **48** | 4 / 4 / **8** |
| `event_execution` | 28 / 28 / **56** | 20 / 20 / **40** | 8 / 8 / **16** |
| `venue_facilities` | 28 / 28 / **56** | 20 / 24 / **44** | 8 / 4 / **12** |
| `registration_attendance` | 28 / 28 / **56** | 24 / 20 / **44** | 4 / 8 / **12** |
| `overall_experience` | 32 / 32 / **64** | 24 / 24 / **48** | 8 / 8 / **16** |
| **Total** | **200 / 200 / 400** | **160 / 160 / 320** | **40 / 40 / 80** |

### 3.3. Distribusi 4 Gaya Bahasa (`style`)

| Gaya Bahasa | Full (`pos` / `neg` / Total) | Train (`pos` / `neg` / Total) | Test (`pos` / `neg` / Total) | Proporsi di Tiap Split |
|---|---:|---:|---:|---:|
| `formal` | 50 / 50 / **100** | 40 / 40 / **80** | 10 / 10 / **20** | **25,0%** |
| `informal` | 50 / 50 / **100** | 40 / 40 / **80** | 10 / 10 / **20** | **25,0%** |
| `typo_slang` | 50 / 50 / **100** | 40 / 40 / **80** | 10 / 10 / **20** | **25,0%** |
| `implicit` | 50 / 50 / **100** | 40 / 40 / **80** | 10 / 10 / **20** | **25,0%** |
| **Total** | **200 / 200 / 400** | **160 / 160 / 320** | **40 / 40 / 80** | **100,0%** |

---

## 4. Metode Pembangkitan Data & Variasi Panjang Kalimat

1. **Penulisan Skenario Mikro Unik (Non-Template):** Setiap baris dari 400 kalimat disusun khusus berdasarkan 100 skenario mikro kegiatan UMKM Javara (meracik teh herbal, cicip madu hutan & kakao Flores, ulen *sourdough*, beras warisan, garam Kusamba, jamu modern, tepung mokaf, bot Telegram H-1, fasilitas Kemang & lokasi mitra), **tanpa** mekanisme *slot-filling* berulang.
2. **Statistik Panjang Teks Aktual:**
   * **Panjang Karakter:** `min = 32` karakter, `max = 169` karakter, `rata-rata = 88,9` karakter (100% di dalam batas `15–300`).
   * **Panjang Kata:** `min = 5` kata, `max = 24` kata, `rata-rata = 13,1` kata.
   * **Sebaran Kategori Panjang Kata:**
     * Kalimat pendek (`4–8` kata): **140 baris (35,0%)**
     * Kalimat sedang (`9–18` kata): **162 baris (40,5%)**
     * Kalimat panjang (`19–35` kata): **98 baris (24,5%)**

---

## 5. Metode Split & Reproduksibilitas (`seed=42`)

* **Algoritma Split:** *Cluster-grouped stratified split* menggunakan `random.Random(42)` pada setiap strata `(sentiment, aspect)` di `scripts/generate_feedback_dataset.py`.
* **Jaminan Deterministik & Idempoten:** Eksekusi ganda berturut-turut menghasilkan hash SHA-256 yang 100% identik untuk ketiga berkas CSV (`UTF-8` tanpa BOM, pemisah baris LF `\n`, urut berdasarkan `feedback_id`).

---

## 6. Hasil Pemeriksaan Duplikasi & Integritas Skema

| Pemeriksaan Integritas | Hasil Aktual | Status |
|---|---|:---:|
| Urutan 7 header kolom (`feedback_id,text,sentiment,source_type,aspect,style,cluster_id`) | Identik 100% di 3 CSV | PASS |
| Nilai kosong / *whitespace-only* di seluruh 7 kolom | `0` baris | PASS |
| Duplikat `feedback_id` (`SFB-0001` s/d `SFB-0400`) | `0` duplikat | PASS |
| Duplikat teks mentah eksak | `0` duplikat (`400/400` unik) | PASS |
| Duplikat teks ternormalisasi (lowercase + hapus tanda baca + rapikan spasi) | `0` duplikat (`400/400` unik) | PASS |
| Kepatuhan enum `sentiment` (`positive`/`negative`) & `source_type` (`synthetic`) | 100% patuh | PASS |
| Konsistensi partisi `train \| test == full` dan `train & test == empty` | `320 + 80 = 400`, overlap `0` | PASS |

---

## 7. Hasil Pemeriksaan Data Leakage & Kemiripan Teks (Jaccard Similarity)

1. **Cluster Overlap (`train_clusters & test_clusters`):** **`0`** (isolasi klaster semantik 100%).
2. **Exact & Normalized Text Overlap (Train vs Test):** **`0`** kalimat.
3. **Isolasi terhadap `data/clean/feedbacks_clean.csv`:** **`0`** kalimat identik (baik mentah maupun ternormalisasi) terhadap 18 template teks pada `feedbacks_clean.csv`.
4. **Cross-Split Token Jaccard Similarity (25.600 pasangan Train vs Test):**
   * Jumlah pasangan dengan Jaccard $\ge 0,50$: **`0` pasangan**.
   * **Nilai Maksimum Aktual:** **`0,4000`** pada pasangan:
     * Train: `SFB-0322` (`neg_c31/informal`): *"Parkiran di lokasi mitra sempit dan susah."*
     * Test: `SFB-0130` (`pos_c33/informal`): *"Parkiran di lokasi gampang dan aman banget."*
5. **Intra-Dataset Pairwise Jaccard Similarity (79.800 pasangan dalam 400 baris):**
   * Jumlah pasangan berbeda dengan Jaccard $\ge 0,75$: **`0` pasangan**.
   * **Nilai Maksimum Aktual:** **`0,4000`** (`SFB-0130` vs `SFB-0322`).

---

## 8. Hasil Pemeriksaan Kualitas Label & Sampling Verifikasi Manual

* **Pemeriksaan Kata Klise pada `implicit`:** Dari seluruh 100 baris bergaya `implicit`, tercatat **`0` kemunculan** kata klise langsung (`bagus`, `baik`, `mantap`, `mantep`, `puas`, `seru`, `keren`, `enak`, `hebat`, `sukses`, `buruk`, `jelek`, `kecewa`, `parah`, `kacau`, `mengecewakan`, `gagal`).
* **Sampling Manual 8 Sampel Representatif (Lintas Kelas & Lintas Gaya dari `feedback_full.csv`):**

| ID | Kelas | Aspek | Gaya | Teks Ulasan Aktual | Verifikasi Makna |
|---|---|---|---|---|---|
| `SFB-0001` | `positive` | `event_experience` | `formal` | *Sesi meracik teh herbal Nusantara terasa interaktif dari awal hingga selesai dan memberi pengalaman sensorik yang mengesankan bagi seluruh tamu meja.* | Apresiasi pengalaman interaktif & sensorik (konsisten `positive`) |
| `SFB-0006` | `positive` | `event_experience` | `informal` | *Icip madu hutan berbagai pulau seru banget!* | Antusiasme langsung pengalaman cicip (konsisten `positive`) |
| `SFB-0011` | `positive` | `event_experience` | `typo_slang` | *prktek ulen adonan sourdough lngsung jd dapet feel-nya* | Ekspresi manfaat praktek langsung (konsisten `positive`) |
| `SFB-0200` | `positive` | `overall_experience` | `implicit` | *Tautan pendaftaran agenda berikutnya langsung saya bagikan ke komunitas ibu-ibu komplek begitu acara berakhir.* | Perilaku merekomendasikan tanpa kata sifat klise (konsisten `positive`) |
| `SFB-0201` | `negative` | `event_experience` | `formal` | *Sesi lokakarya terasa terlalu berpusat pada paparan satu arah dengan porsi praktek yang sangat minim.* | Kritik atas minimnya porsi praktek (konsisten `negative`) |
| `SFB-0206` | `negative` | `event_experience` | `informal` | *Sesi tanya jawabnya terlalu cepat disetop panitia.* | Keluhan pemotongan sesi diskusi (konsisten `negative`) |
| `SFB-0211` | `negative` | `event_experience` | `typo_slang` | *sampel tastingny krg variasi mirip smua rsanya* | Kritik kurangnya variasi sampel (konsisten `negative`) |
| `SFB-0212` | `negative` | `event_experience` | `implicit` | *Sesudah menelan sampel minuman ketiga, lidah kami tidak lagi sanggup membedakan keasaman antarvarian karena seluruh gelas berasa manis pekat.* | Kritik sensorik rasa monoton tanpa kata klise negatif (konsisten `negative`) |

---

## 9. Checklist Acceptance Criteria (15 Butir Spesifikasi `5.5.2.md`)

| No | Kriteria Penerimaan (`5.5.2.md` §9) | Bukti Pengukuran Aktual | Status |
|:--:|---|---|---|
| 1 | Total sampel $\ge 300$ baris | `400` baris (`feedback_full.csv`) | PASS |
| 2 | Jumlah per kelas seimbang & $\ge 150$/kelas | `200` `positive` + `200` `negative` | PASS |
| 3 | Skema 7 kolom wajib tepat & 0 null | Header persis 7 kolom, `0` null/kosong | PASS |
| 4 | Enum sentimen `snake_case` huruf kecil | `{'positive', 'negative'}` 100% | PASS |
| 5 | Pelabelan eksplisit sumber data sintetis | Kolom `source_type == "synthetic"` + disclaimer WBS 12.2.3 | PASS |
| 6 | Cakupan merata pada 7 aspek event Javara | Semua 7 aspek terisi (56–64 baris/aspek) & hadir di train/test | PASS |
| 7 | Keseimbangan 4 gaya bahasa | Tepat `25,0%` per gaya (`100` Full / `80` Train / `20` Test) | PASS |
| 8 | Variasi panjang kalimat (pendek, sedang, panjang) | `140` pendek (`4–8`), `162` sedang (`9–18`), `98` panjang (`19–35`) | PASS |
| 9 | Bukan hasil *slot-filling* mekanis / bebas duplikat | `0` duplikat raw/norm; max intra-dataset Jaccard `0,4000` `< 0,75` | PASS |
| 10 | Gaya `implicit` mengekspresikan opini bernuansa tanpa kata klise | `100` baris `implicit`, `0` kemunculan kata klise langsung | PASS |
| 11 | Split train/test terstratifikasi `80:20` per `(sentiment, aspect)` | `320` Train (`160`/`160`) vs `80` Test (`40`/`40`) | PASS |
| 12 | Zero data leakage lintas train-test | `0` overlap `cluster_id`, `0` overlap teks, max Jaccard `0,4000` `< 0,50` | PASS |
| 13 | Terisolasi total dari `data/clean/feedbacks_clean.csv` | `0` overlap raw/normalized vs 18 template Sprint 1 + ID terpisah (`SFB-*`) | PASS |
| 14 | Skrip pure-stdlib deterministik (`seed=42`) & idempoten | 2x eksekusi menghasilkan hash SHA-256 100% identik | PASS |
| 15 | Dokumentasi kamus, laporan validasi & pemetaan path lengkap | `FEEDBACK_DATA_DICTIONARY.md` & `FEEDBACK_DATASET_REPORT.md` lengkap | PASS |

---

## 10. Keterbatasan Dataset Sintetis (WBS 12.2.3)

1. **Bukan Data Operasional Aktual:** Seluruh teks disusun dari simulasi skenario domain Javara, sehingga distribusi kosakata maupun proporsi aspek seimbang `50:50` tidak mencerminkan proporsi keluhan/pujian riil di lapangan (yang umumnya lebih timpang).
2. **Ukuran Korpus Eksperimen:** Ukuran `400` baris memadai untuk pelatihan model baseline maupun perbandingan metode *classical NLP* (seperti TF-IDF + Logistic Regression/Linear SVM), namun apabila sistem masuk tahap produksi, korpus wajib diperkaya dan dikalibrasi ulang menggunakan ulasan peserta asli Javara.
3. **Cakupan Bahasa & Konteks:** Variasi `typo_slang` berfokus pada pola bahasa Indonesia perkotaan Jabodetabek dan singkatan pesan singkat umum; ujaran sarkasme ekstrem atau bahasa daerah spesifik belum terwakili secara luas.
