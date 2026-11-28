# Javara Event Management & AI-Powered Promotional Content — Data Science Repository

Repositori pusat artefak Data Science (**Tim A26-CS286**, Program **Asah 2026 led by Dicoding supported by GoTo**) untuk studi kasus mitra UMKM **Javara** (*Food & Beverage / Artisan Pangan Lokal Indonesia*, *Flagship Store* Kemang, Jakarta Selatan).

* **Penanggung Jawab Data & Wrangling:** Krisna Indra Sakti Wibowo Nugroho (`DS002B6Y1898`)
* **Penanggung Jawab Analisis & Dashboard:** Ahmad Zaky Alfuady (`DS355B6Y0109`)
* **Spesifikasi Kontrak Acuan:** Kontrak Data & Kamus Data **v1.2.0** (28 November 2026), disinkronkan dengan Kontrak API **v1.2-draft** (26 November 2026) dan WBS **v3.2**.

> [!IMPORTANT]
> **Pernyataan Keterbatasan & Pelabelan Data Sintetis (WBS 12.2.3):**  
> Seluruh data event, pendaftaran, kehadiran, feedback peserta, serta dataset klasifikasi intent di dalam repositori ini merupakan **data sintetis (*synthetic*)** yang dibangkitkan secara deterministik dari asumsi internal tim untuk kebutuhan pengembangan, pengujian, dan simulasi sistem. Seluruh angka metrik dashboard, performa model, dan temuan analitik yang diturunkan dari data ini **belum menggambarkan perilaku aktual peserta maupun hasil operasional nyata UMKM Javara**, dan wajib divalidasi kembali menggunakan data produksi lapangan.

---

## 1. Peran Data, Sumber & Asumsi Pembangkitan

### 1.1. Peran Lintas Divisi Tim A26-CS286
* **Back-End (`javara-events-api` — Bardana Eka Nugraha):** Memanfaatkan Kontrak Data [contracts/data_contract.json](contracts/data_contract.json) dan dataset bersih [data/clean/](data/clean/) untuk skema Prisma ORM/PostgreSQL, validasi skema Joi, *database seeding* (`prisma db seed`), serta endpoint agregasi metrik dashboard dan antrean backfill sentimen (`/predict-sentiment/batch`).
* **Next-Gen AI (`javara-events-ai` — Aminadab Yunus & Naufal Falah):** Memanfaatkan dataset berlabel [data/intent/](data/intent/) dan kamus [docs/data-dictionary/INTENT_DATA_DICTIONARY.md](docs/data-dictionary/INTENT_DATA_DICTIONARY.md) untuk melatih model klasifikasi intent 5 kelas (*Main Quest*, WBS 6) serta memvalidasi *routing* chatbot "Tanya Javara".
* **Front-End (`javara-events-web` — Farrel Danendra Rifqi):** Mengonsumsi nilai enum `snake_case` serta rasio metrik `0–1` untuk tampilan katalog event, kalender kegiatan, grafik dashboard performa, dan panel sentimen peserta.
* **Data Science (`javara-events-data` — Krisna & Zaky):** Mengelola kontrak & kamus data, pembangkitan data sintetis, audit kualitas 5 dimensi, pipeline pembersihan deterministik, eksplorasi analitik (EDA), dan penyediaan dataset latih AI.

### 1.2. Sumber & Asumsi Pembangkitan Data Sintetis
Seluruh dataset dibangkitkan secara terprogram dengan **`random.seed(42)`** dan format karakter **UTF-8** tanpa baris komentar `#` di baris awal CSV agar kompatibel langsung dengan `pandas.read_csv()` dan seeder basis data:
* **Rentang Waktu & Jam Operasional:** Periode pelaksanaan kegiatan membentang dari **Januari 2025 hingga Desember 2026** (tanggal referensi status: **28 November 2026**), berlangsung pada jam operasional wajar **09.00–19.00 WIB (`02:00–12:00 UTC`)**. Seluruh timestamp disimpan dalam format **ISO 8601 UTC (`Z`)**, mendukung variasi milidetik opsional `.sssZ` dari `Date.toISOString()`, sementara tampilan antarmuka pengguna menggunakan **WIB (`Asia/Jakarta`, UTC+7)**.
* **Skema Relasional 4 Entitas (28 Kolom Total):**
  * `events` (10 kolom): PK `event_id` (`EVT-YYYYMMDD-XXX`), mencakup 5 tema pilar (`shop`, `eat`, `learn`, `artisan_collab`, `workshop_tasting`), 2 tipe lokasi (`javara_store_kemang` 65% vs `partner_location` 35%), serta 5 siklus status (`draft`, `published`, `ongoing`, `completed`, `cancelled`).
  * `registrations` (6 kolom): PK `registration_id` (`REG-YYYYMMDD-XXXX`), batasan unik `(event_id, user_contact)`, dan `telegram_chat_id` *nullable* (~45% *opt-in*).
  * `attendances` (5 kolom): PK `attendance_id` (`ATT-YYYYMMDD-XXXX`), relasi unik 1:1 terhadap `registration_id` pada event `completed` dan `ongoing`.
  * `feedbacks` (7 kolom): PK `feedback_id` (`FDB-YYYYMMDD-XXXX`), relasi unik 1:1 untuk peserta hadir (`is_attended = true`) pada event `completed`, dilengkapi kolom `sentiment` (`positive`, `negative`, atau kosong/`unclassified`) dan `confidence` (`[0.0, 1.0]`). Menyisakan ~1,5% baris `unclassified` sah (`null`, `null`) untuk menguji antrean backfill, dengan catatan 18 template teks pada `feedbacks_raw.csv` **khusus untuk simulasi dashboard & seeding**, bukan untuk melatih model sentimen NLP.
* **Dataset Intent Chatbot (`WBS 5.5.1`):** **600 ujaran** bahasa Indonesia (3 gaya bahasa merata: `formal`, `informal`, `typo_slang`) dalam 200 cluster semantik (40 cluster per kelas) dengan 5 label baku sesuai Kontrak API v1.2-draft: `tanya_event`, `cara_daftar`, `info_javara`, `hubungi_admin`, dan `di_luar_konteks`.

---

## 2. Struktur Direktori Repositori

```text
javara-events-data/
├── .gitignore                                     # Aturan pengabaian cache & berkas state pribadi
├── README.md                                      # Dokumentasi utama repositori (WBS 12.1.4 & 12.2.3)
├── requirements.txt                               # Daftar dependensi Python (EDA & validasi ML)
├── contracts/
│   ├── DATA_CONTRACT.md                           # Spesifikasi kontrak data v1.2.0 (28 kolom, 5 metrik)
│   └── data_contract.json                         # Manifest skema & formula metrik terstruktur v1.2.0
├── data/
│   ├── raw/                                       # Dataset sintetis mentah dengan injeksi anomali 1–3%
│   │   ├── events_raw.csv                         # 327 baris x 10 kolom
│   │   ├── registrations_raw.csv                  # 11.433 baris x 6 kolom
│   │   ├── attendances_raw.csv                    # 11.028 baris x 5 kolom
│   │   └── feedbacks_raw.csv                      # 5.400 baris x 7 kolom
│   ├── clean/                                     # Dataset bersih siap seeder & analisis
│   │   ├── events_clean.csv                       # 320 baris x 10 kolom (0 duplikat PK)
│   │   ├── registrations_clean.csv                # 11.042 baris x 6 kolom
│   │   ├── attendances_clean.csv                  # 10.664 baris x 5 kolom (completed: 10.515, ongoing: 149)
│   │   ├── feedbacks_clean.csv                    # 5.162 baris x 7 kolom
│   │   └── cleaning_log.csv                       # Log audit 1.914 baris tindakan pembersihan
│   ├── intent/                                    # Dataset klasifikasi intent bebas kebocoran (WBS 5.5.1)
│   │   ├── intent_dataset_full.csv                # 600 baris x 5 kolom (120 per kelas)
│   │   ├── intent_train.csv                       # 450 baris x 5 kolom (90 per kelas, 30 cluster/kelas)
│   │   └── intent_test.csv                        # 150 baris x 5 kolom (30 per kelas, 10 cluster unik/kelas)
│   ├── sentiment/                                 # Placeholder Sprint 2: Dataset sentimen (WBS 5.5.2)
│   └── knowledge-base/                            # Placeholder Sprint 2: Korpus RAG Javara (WBS 5.5.3)
├── docs/
│   ├── data-dictionary/
│   │   ├── DATA_DICTIONARY.md                     # Kamus data 4 entitas v1.2.0
│   │   ├── data_dictionary.csv                    # Kamus data tabular terstruktur (28 baris x 11 kolom)
│   │   └── INTENT_DATA_DICTIONARY.md              # Kamus dataset intent & aturan routing v1.2.0
│   ├── reports/
│   │   ├── DATA_ASSESSMENT_REPORT.md              # Laporan audit 5 dimensi data mentah (WBS 5.2.1)
│   │   └── DATA_CLEANING_REPORT.md                # Laporan hasil pembersihan & log agregat (WBS 5.2.2)
│   └── data-science/                              # Placeholder Sprint 2: Laporan analisis bisnis (WBS 5.3)
├── notebooks/                                     # Placeholder Sprint 2: Notebook eksplorasi & EDA
├── outputs/                                       # Placeholder Sprint 2: Artefak grafik & tabel analitik
└── scripts/
    ├── generate_synthetic_data.py                 # Generator dataset event mentah v1.2.0 (WBS 5.1.1)
    ├── assess_data.py                             # Audit kualitas 5 dimensi data mentah (WBS 5.2.1)
    ├── clean_data.py                              # Pipeline cleaning idempotent & audit log (WBS 5.2.2)
    └── generate_intent_dataset.py                 # Generator & splitter intent anti-leakage (WBS 5.5.1)
```

---

## 3. Ringkasan Data Wrangling & 5 Metrik Bisnis

### 3.1. Perbandingan Volume Mentah (`data/raw/`) vs Bersih (`data/clean/`)
Skrip [scripts/generate_synthetic_data.py](scripts/generate_synthetic_data.py) menyuntikkan **20 kategori anomali terencana** pada rentang **1,07% – 2,75% per jenis** (terdeteksi **1.869 temuan** di `scripts/assess_data.py`), meliputi duplikat PK/1:1/double RSVP, enum `theme`/`location_type`/`sentiment` non-baku, kontak belum ternormalisasi, *missing value* multi-kolom (`location_name`, `target_participants`, `user_name`, `user_contact`, `attended_at`, `feedback_text`), *orphan attendance* pemicu **8 event dengan kondisi `hadir > pendaftar`**, feedback *unauthorized*, serta pasangan `(sentiment, confidence)` rusak/di luar `[0.0, 1.0]`.

Pipeline [scripts/clean_data.py](scripts/clean_data.py) membersihkan seluruh anomali secara **idempotent** dan mencatat **1.914 tindakan** (1.000 penghapusan baris + 914 aksi normalisasi/imputasi/reset) ke [data/clean/cleaning_log.csv](data/clean/cleaning_log.csv):

| Entitas / Berkas | Raw (Before) | Clean (After) | Selisih | Rincian Status Bersih |
|---|---:|---:|---:|---|
| `events` | 327 | **320** | -7 | `completed`: 295, `cancelled`: 9, `published`: 7, `draft`: 5, `ongoing`: 4 (`javara_store_kemang`: 214, `partner_location`: 106) |
| `registrations` | 11.433 | **11.042** | -391 | 0 kontak kosong, 0 duplikat PK/RSVP, kontak 100% trim + lowercase |
| `attendances` | 11.028 | **10.664** | -364 | `completed`: 10.515, `ongoing`: 149; **0** event `hadir > pendaftar` |
| `feedbacks` | 5.400 | **5.162** | -238 | `positive`: 4.127, `negative`: 855, `unclassified`: 180 (`sentiment` & `confidence` null) |
| **Total** | **28.188** | **27.188** | **-1.000** | **0 error integritas relasional, 0 pelanggaran skema v1.2.0** |

### 3.2. Definisi & Nilai Aktual 5 Metrik Bisnis (Skala Rasio `0–1`, 4 Desimal)
Selaras Kontrak API v1.2-draft §3.1 dan WBS 5.3.1, lapisan data dan API menyimpan metrik sebagai **rasio pada rentang `0–1`** (pembulatan 4 desimal); konversi ke persentase hanya dilakukan pada antarmuka Front-End:

| Metrik | Formula & Guard Clause | Nilai Aktual (`data/clean/`) | Tampilan UI (%) | Catatan Aturan |
|---|---|:---:|:---:|---|
| `fill_rate` | `round(total_registrations / target_participants, 4)` | **`0.9186`** | 91,86% | `11.042 / 12.020`; boleh `> 1.0` saat overbooking; `null` jika target `<= 0` |
| `attendance_rate` | `round(total_attendances / total_registrations, 4)` | **`0.8086`** | 80,86% | `8.823 / 10.911`; mengecualikan 9 event `cancelled` (131 registrasi) |
| `achievement_rate` | `round(total_attendances / target_participants, 4)` | **`0.7340`** | 73,40% | `8.823 / 12.020`; boleh `> 1.0`; `null` jika target `<= 0` |
| `no_show_rate` | `round(1.0 - attendance_rate, 4)` | **`0.1914`** | 19,14% | Mengecualikan `cancelled`; `null` (bukan `1.0`) bila pendaftar `0` |
| `positive_feedback_rate` | `round(total_positive_feedbacks / (total_feedbacks - unclassified_feedbacks), 4)` | **`0.8284`** | 82,84% | `4.127 / 4.982`; mengecualikan `180` `unclassified` dari penyebut |

---

## 4. Katalog & Cara Memakai Dataset dan File Output (WBS 12.1.4)

### 4.1. Daftar File, Lokasi, Format, Kolom Penting & Pemakai

| Kategori | Nama & Lokasi File | Format | Volume / Shape | Kolom Penting | Pemakai | Status |
|---|---|---|---|---|---|---|
| Kontrak Skema | [contracts/data_contract.json](contracts/data_contract.json) | JSON | 4 entitas, 28 kolom | `entities`, `metrics_definitions`, `status_rules` | BE, DS, AE | Tersedia — Sprint 1 |
| Kontrak Dokumen | [contracts/DATA_CONTRACT.md](contracts/DATA_CONTRACT.md) | Markdown | v1.2.0 | Spesifikasi tipe, enum `snake_case`, 5 metrik rasio | BE, DS, AE, FE | Tersedia — Sprint 1 |
| Kamus Data | [docs/data-dictionary/data_dictionary.csv](docs/data-dictionary/data_dictionary.csv) | CSV | 28 baris x 11 kolom | `table_name`, `column_name`, `allowed_values_or_range` | BE, DS, AE, FE | Tersedia — Sprint 1 |
| Kamus Dokumen | [docs/data-dictionary/DATA_DICTIONARY.md](docs/data-dictionary/DATA_DICTIONARY.md) | Markdown | v1.2.0 | Detail atribut, ERD relasi 1:1/1:N, disclaimer metrik | BE, DS, AE, FE | Tersedia — Sprint 1 |
| Data Bersih (Events) | [data/clean/events_clean.csv](data/clean/events_clean.csv) | CSV | 320 baris x 10 kolom | `event_id`, `theme`, `scheduled_at`, `location_type`, `status` | BE, DS, FE | Tersedia — Sprint 1 |
| Data Bersih (Registrations) | [data/clean/registrations_clean.csv](data/clean/registrations_clean.csv) | CSV | 11.042 baris x 6 kolom | `registration_id`, `event_id`, `user_contact`, `registered_at` | BE, DS | Tersedia — Sprint 1 |
| Data Bersih (Attendances) | [data/clean/attendances_clean.csv](data/clean/attendances_clean.csv) | CSV | 10.664 baris x 5 kolom | `attendance_id`, `registration_id`, `is_attended`, `attended_at` | BE, DS | Tersedia — Sprint 1 |
| Data Bersih (Feedbacks) | [data/clean/feedbacks_clean.csv](data/clean/feedbacks_clean.csv) | CSV | 5.162 baris x 7 kolom | `feedback_id`, `feedback_text`, `sentiment`, `confidence` | BE, DS, AE | Tersedia — Sprint 1 |
| Log Cleaning | [data/clean/cleaning_log.csv](data/clean/cleaning_log.csv) | CSV | 1.914 baris x 11 kolom | `log_id`, `table_name`, `anomaly_type`, `action_taken` | DS, Asesor | Tersedia — Sprint 1 |
| Data Mentah (Raw) | [data/raw/](data/raw/) (4 CSV) | CSV | 28.188 baris total | Skema identik v1.2.0 + injeksi anomali 1–3% | DS | Tersedia — Sprint 1 |
| Laporan Audit & Cleaning | [docs/reports/DATA_ASSESSMENT_REPORT.md](docs/reports/DATA_ASSESSMENT_REPORT.md) & [docs/reports/DATA_CLEANING_REPORT.md](docs/reports/DATA_CLEANING_REPORT.md) | Markdown | WBS 5.2.1 & 5.2.2 | Matriks 22 temuan, agregat log, rasio metrik | DS, Lead, Asesor | Tersedia — Sprint 1 |
| Dataset Intent Penuh | [data/intent/intent_dataset_full.csv](data/intent/intent_dataset_full.csv) | CSV | 600 baris x 5 kolom | `id`, `text`, `intent`, `style`, `cluster_id` | AE, DS | Tersedia — Sprint 1 |
| Split Latih/Uji Intent | [data/intent/intent_train.csv](data/intent/intent_train.csv) & [data/intent/intent_test.csv](data/intent/intent_test.csv) | CSV | 450 & 150 baris | `text`, `intent`, `cluster_id` (0 overlap cluster) | AE | Tersedia — Sprint 1 |
| Kamus Data Intent | [docs/data-dictionary/INTENT_DATA_DICTIONARY.md](docs/data-dictionary/INTENT_DATA_DICTIONARY.md) | Markdown | v1.2.0 | 5 label intent baku, `route` `/chat`, Boundary Rules | AE, BE, DS | Tersedia — Sprint 1 |
| Analisis & EDA Bisnis | [docs/data-science/](docs/data-science/), [notebooks/](notebooks/), [outputs/](outputs/) | Placeholder | — | Perbandingan lokasi, tema, kolaborator (`WBS 5.3`) | Zaky (DS) | Direncanakan — Sprint 2 |
| Dataset Feedback Sentimen | [data/sentiment/](data/sentiment/) | Placeholder | — | ≥150/kelas sentimen + split (`WBS 5.5.2`) | Krisna (DS) | Direncanakan — Sprint 2 |
| Knowledge Base RAG | [data/knowledge-base/](data/knowledge-base/) | Placeholder | — | Info publik Javara & FAQ dummy (`WBS 5.5.3`) | Zaky (DS) | Direncanakan — Sprint 2 |

### 4.2. Instalasi & Menjalankan Pipeline Secara Berurutan
Keempat skrip pada `scripts/` hanya memakai Python 3.10+ *standard library*. Untuk analisis data dan validasi baseline ML, pasang dependensi melalui [requirements.txt](requirements.txt):

```bash
pip install -r requirements.txt
```

Jalankan keempat skrip dari root repositori (`javara-events-data/`) dalam urutan berikut:

```bash
python scripts/generate_synthetic_data.py
python scripts/assess_data.py
python scripts/clean_data.py
python scripts/generate_intent_dataset.py
```

### 4.3. Contoh Kode Memuat Dataset (Siap Jalankan — Read-Only)

```python
import json
import pandas as pd

with open("contracts/data_contract.json", "r", encoding="utf-8") as f:
    contract = json.load(f)

events = pd.read_csv(
    "data/clean/events_clean.csv",
    parse_dates=["scheduled_at", "created_at"],
)
registrations = pd.read_csv(
    "data/clean/registrations_clean.csv",
    parse_dates=["registered_at"],
)
attendances = pd.read_csv(
    "data/clean/attendances_clean.csv",
    parse_dates=["attended_at"],
)
feedbacks = pd.read_csv(
    "data/clean/feedbacks_clean.csv",
    parse_dates=["submitted_at"],
)

intent_train = pd.read_csv("data/intent/intent_train.csv")
intent_test = pd.read_csv("data/intent/intent_test.csv")

assert len(events) == 320
assert len(intent_train) + len(intent_test) == 600
assert set(intent_train["cluster_id"]).isdisjoint(set(intent_test["cluster_id"]))

unclassified_count = int(feedbacks["sentiment"].isna().sum())
print(f"Contract v{contract['version']} | Events: {len(events)} | Registrations: {len(registrations)}")
print(f"Attendances: {len(attendances)} | Feedbacks: {len(feedbacks)} (unclassified={unclassified_count})")
print(f"Intent Train: {len(intent_train)} | Intent Test: {len(intent_test)}")
```

### 4.4. Catatan Integrasi Seeding Database (Back-End — Prisma ORM & PostgreSQL)
1. **Urutan *Seeding* Wajib:** Muat CSV bersih dari [data/clean/](data/clean/) berurutan sesuai dependensi *Foreign Key*: `events_clean.csv` $\rightarrow$ `registrations_clean.csv` $\rightarrow$ `attendances_clean.csv` $\rightarrow$ `feedbacks_clean.csv`.
2. **Pemetaan Nilai Null:** String kosong `""` pada CSV (mis. `collaborator`, `telegram_chat_id`, `attended_at` saat `is_attended = false`, serta `sentiment` dan `confidence` pada 180 baris `unclassified`) wajib dikonversi menjadi `NULL` saat memasukkan baris ke PostgreSQL.
3. **Backfill Sentimen Otomatis:** Baris pada `feedbacks` dengan `sentiment IS NULL` diproses melalui endpoint AI `/predict-sentiment/batch` (maksimum 100 item per *request*, sesuai Kontrak API v1.2-draft §2.3 & WBS 4.4.1).

---

## 5. Peta Pekerjaan Lanjutan (Sprint 2 — Belum Tersedia Saat Ini)

Berdasarkan `wbs.md` (v3.2), paket kerja Data Science berikut dijadwalkan untuk Sprint 2 dan direkam transparan pada folder placeholder:
* **WBS 5.3.2 & 5.3.3 — EDA, Analisis Bisnis & Temuan (`docs/data-science/`, `notebooks/`, `outputs/`):** Perbandingan performa *Javara Store Kemang* vs *Lokasi Mitra*, analisis berdasarkan tema/kolaborator, serta dokumentasi keterbatasan data sintetis (PJ: Ahmad Zaky Alfuady).
* **WBS 5.5.2 — Dataset Feedback Sentimen Berlabel (`data/sentiment/`):** Penyusunan $\ge 150$ sampel per kelas (`positive`/`negative`) beserta split train/test bebas kebocoran dan kamus data untuk pelatihan model sentimen WBS 9 (PJ: Krisna Indra Sakti).
* **WBS 5.5.3 — Knowledge Base Publik Javara (`data/knowledge-base/`):** Korpus pengetahuan profil Javara, filosofi *Javara Culture*, produk pangan lokal, dan FAQ event dummy berlabel sumber untuk indeks ChromaDB RAG (PJ: Ahmad Zaky Alfuady).

---

## 6. Tautan Dokumen Teknis Utama

* [contracts/DATA_CONTRACT.md](contracts/DATA_CONTRACT.md) — Kontrak Data v1.2.0 (28 kolom, 5 status, 5 metrik rasio `0–1`)
* [contracts/data_contract.json](contracts/data_contract.json) — Skema JSON tervalidasi v1.2.0
* [docs/data-dictionary/DATA_DICTIONARY.md](docs/data-dictionary/DATA_DICTIONARY.md) — Kamus Data 4 Entitas & ERD Relasi
* [docs/data-dictionary/data_dictionary.csv](docs/data-dictionary/data_dictionary.csv) — Kamus Data Tabular (28 baris x 11 kolom)
* [docs/data-dictionary/INTENT_DATA_DICTIONARY.md](docs/data-dictionary/INTENT_DATA_DICTIONARY.md) — Kamus Dataset Intent 5 Kelas & Alur Routing `/chat`
* [docs/reports/DATA_ASSESSMENT_REPORT.md](docs/reports/DATA_ASSESSMENT_REPORT.md) — Laporan Audit Kualitas Data 5 Dimensi
* [docs/reports/DATA_CLEANING_REPORT.md](docs/reports/DATA_CLEANING_REPORT.md) — Laporan Hasil Pembersihan, Log Agregat & Metrik Rasio
