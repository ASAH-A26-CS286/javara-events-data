# javara-events-data

[![CI](https://github.com/ASAH-A26-CS286/javara-events-data/actions/workflows/ci.yml/badge.svg)](https://github.com/ASAH-A26-CS286/javara-events-data/actions/workflows/ci.yml)

Repositori pusat artefak Data Science untuk **Javara Events** (**Tim A26-CS286**, Program **Asah 2026 led by Dicoding supported by GoTo**), prototype untuk use case *Event Management & AI-Powered Promotional Content* dari mitra UMKM **Javara** (*Food & Beverage / Artisan Pangan Lokal Indonesia*, *Flagship Store* Kemang, Jakarta Selatan). Repo ini menyediakan data bersih, metrik, dataset NLP, dan knowledge base yang dipakai `javara-events-api` dan `javara-events-ai`.

> Bagian dari **Javara Events** (Capstone Asah 2026, Tim **A26-CS286**):
> [web](https://github.com/ASAH-A26-CS286/javara-events-web) · [api](https://github.com/ASAH-A26-CS286/javara-events-api) · [ai](https://github.com/ASAH-A26-CS286/javara-events-ai) · [data](https://github.com/ASAH-A26-CS286/javara-events-data) · Live: [asah-a26-cs286.web.app](https://asah-a26-cs286.web.app) (dashboard di `/admin/dashboard`, perlu login admin) · PIC: **Krisna Indra Sakti Wibowo Nugroho** (Data & Wrangling, `DS002B6Y1898`) · **Ahmad Zaky Alfuady** (Analisis & Dashboard, `DS355B6Y0109`)

**Kontrak Acuan:** Kontrak Data & Kamus Data **v1.2.0** (28 November 2026), selaras dengan Kontrak API **v1.2-draft** dan WBS **v3.2**.

> [!IMPORTANT]
> Seluruh data event, pendaftaran, kehadiran, feedback peserta, dataset intent (`600` baris), dan dataset sentimen (`400` baris) di repositori ini merupakan **data sintetis (*synthetic*)** yang dibangkitkan secara deterministik (`seed=42`) untuk pengembangan, pengujian, dan simulasi sistem. Angka metrik dashboard, performa model, dan temuan analitik **belum menggambarkan kinerja operasional nyata UMKM Javara** sebelum divalidasi dengan data lapangan.

---

## 1. Masalah & Solusi

Javara menyelenggarakan kegiatan edukasi pangan, lokakarya (*workshop*), dan kolaborasi artisan di *Flagship Store* Kemang maupun lokasi mitra. Pengelolaan event menghadapi empat kendala utama: pencatatan pendaftaran dan kehadiran yang masih terpisah, belum tersedianya metrik baku untuk mengevaluasi keterisian dan ketidakhadiran (*no-show*), kesulitan menelaah ratusan ulasan peserta pasca-acara, serta kebutuhan basis pengetahuan terstruktur untuk menjawab pertanyaan calon peserta melalui chatbot.

Peran Data Science dalam solusi tim A26-CS286 mencakup empat pilar:
1. **Standardisasi Skema & Kualitas Data:** Menyusun kontrak data 4 entitas (`events`, `registrations`, `attendances`, `feedbacks`), kamus data, audit kualitas 5 dimensi, dan pipeline pembersihan deterministik.
2. **Analitik Bisnis & Dashboard KPI:** Menjawab pertanyaan bisnis operasional melalui EDA dan menyediakan prototipe dashboard interaktif untuk menyelaraskan integrasi Back-End (`/api/v1/dashboard/summary`) dan Front-End (`/admin/dashboard`).
3. **Dataset & Evaluasi Model NLP:** Menyediakan dataset klasifikasi intent 5 kelas (`WBS 5.5.1`) dan dataset sentimen biner (`WBS 5.5.2`) bebas kebocoran klaster, serta menyusun benchmark objektif model sentimen (`WBS 9`).
4. **Korpus Pengetahuan RAG (`WBS 5.5.3`):** Menyusun basis pengetahuan informasi publik resmi Javara yang dipisahkan tegas dari FAQ simulasi untuk layanan tanya-jawab chatbot.

---

## 2. Tech Stack

- **Bahasa:** Python `3.12` ([.python-version](.python-version)). Skrip generator dan pembersihan (`generate_*`, `assess_data.py`, `clean_data.py`) hanya memakai standard library.
- **Analisis & Visualisasi:** pandas 3.1, NumPy 2.5, matplotlib 3.11, seaborn 0.13, Jupyter Notebook
- **Pemodelan Sentimen:** scikit-learn 1.9 (TF-IDF + Logistic Regression), Hugging Face Transformers di Google Colab untuk benchmark IndoBERT dan Nuansa
- **Prototipe Dashboard:** HTML + CSS + JavaScript + SVG inline, tanpa CDN (dibuka langsung lewat `file://`)
- **Kualitas Kode & Pengujian:** `ruff` (lint + format), `pytest`, `pre-commit`, validator kontrak data, GitHub Actions CI

---

## 3. Menjalankan Secara Lokal

### Prasyarat

- **Python 3.12** (sesuai [.python-version](.python-version) yang juga dipakai CI)
- Tidak perlu database, API key, maupun variabel environment.

### Instalasi

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt -r requirements-dev.txt
```

### Meregenerasi Data & Artefak

Jalankan berurutan untuk membangkitkan ulang dataset sintetis, laporan pembersihan, artefak EDA, dan data prototipe dashboard. Hasilnya identik dengan isi `data/` dan `outputs/` di repo (dicek otomatis oleh CI).

```bash
python scripts/generate_synthetic_data.py
python scripts/assess_data.py
python scripts/clean_data.py
python scripts/generate_intent_dataset.py
python scripts/generate_feedback_dataset.py
python scripts/run_eda_analysis.py
python scripts/build_dashboard_prototype_data.py
```

### Membuka Prototipe Dashboard

Buka [outputs/dashboard-prototype/index.html](outputs/dashboard-prototype/index.html) langsung di browser. Data sudah disematkan di halaman, jadi tidak perlu server.

---

## 4. Penggunaan (Katalog Dataset)

| Dataset | Lokasi | Isi | Dipakai oleh | Dokumentasi |
| --- | --- | --- | --- | --- |
| Data event bersih | [data/clean/](data/clean/) | 4 CSV (`events`, `registrations`, `attendances`, `feedbacks`), `27.188` baris, + `cleaning_log.csv` | `javara-events-api` (seed database lewat `npm run db:seed:sync`), EDA, dashboard | [DATA_DICTIONARY.md](docs/data-dictionary/DATA_DICTIONARY.md) |
| Intent chatbot (`WBS 5.5.1`) | [data/intent/](data/intent/) | `600` ujaran Bahasa Indonesia, 5 kelas baku (`tanya_event`, `cara_daftar`, `info_javara`, `hubungi_admin`, `di_luar_konteks`); `450` latih / `150` uji, `0` kebocoran `cluster_id` | `javara-events-ai` (pelatihan model intent) | [INTENT_DATA_DICTIONARY.md](docs/data-dictionary/INTENT_DATA_DICTIONARY.md) |
| Feedback sentimen (`WBS 5.5.2`) | [data/sentiment/](data/sentiment/) | `400` ulasan seimbang (`200` `positive` / `200` `negative`, `100` klaster); `320` latih (`80` klaster) / `80` uji (`20` klaster), `0` overlap klaster maupun teks | `javara-events-ai` (pelatihan model sentimen), benchmark §5.4 | [FEEDBACK_DATA_DICTIONARY.md](docs/data-dictionary/FEEDBACK_DATA_DICTIONARY.md) · [FEEDBACK_DATASET_REPORT.md](docs/reports/FEEDBACK_DATASET_REPORT.md) |
| Knowledge base RAG (`WBS 5.5.3`) | [data/knowledge-base/](data/knowledge-base/) | 4 dokumen informasi publik resmi Javara (`public/`) dipisah dari 1 FAQ simulasi event (`dummy/`) | `javara-events-ai` (indeks RAG dibangun dari repo ini saat deploy) | [README.md](data/knowledge-base/README.md) · [source-register.md](data/knowledge-base/sources/source-register.md) |

Contoh memuat dataset dari root repo:

```python
import pandas as pd

events = pd.read_csv("data/clean/events_clean.csv")
intent_train = pd.read_csv("data/intent/intent_train.csv")
intent_test = pd.read_csv("data/intent/intent_test.csv")

assert len(events) == 320
assert set(intent_train["cluster_id"]).isdisjoint(intent_test["cluster_id"])
```

---

## 5. Analisis Data, Dashboard & Model Sentimen

### 5.1 Pertanyaan Bisnis & Definisi Metrik

Analisis Data Science diarahkan untuk menjawab **7 pertanyaan bisnis** utama pada [docs/data-science/business-questions-and-metrics.md](docs/data-science/business-questions-and-metrics.md):
1. Bagaimana tingkat keterisian pendaftaran setiap event (`fill_rate`)?
2. Bagaimana tingkat kehadiran peserta dari total pendaftar (`attendance_rate`)?
3. Apakah jumlah peserta hadir sudah mencapai target kapasitas event (`achievement_rate`)?
4. Berapa proporsi pendaftar yang tidak hadir setelah mendaftar (`no_show_rate`)?
5. Bagaimana tanggapan peserta terhadap pelaksanaan event (`positive_feedback_rate`)?
6. Bagaimana perbandingan performa antara `javara_store_kemang` dan `partner_location`?
7. Tema event dan kolaborator mana yang memperoleh tanggapan peserta lebih tinggi?

Seluruh metrik disimpan dalam **skala rasio `0–1` (4 desimal)** pada lapisan data dan API, lalu dikonversi ke persentase (`%`) hanya pada antarmuka pengguna:

| Metrik | Rumus & Guard Clause | Nilai Aktual (`data/clean/`) | Tampilan UI (%) |
| --- | --- | :---: | :---: |
| `fill_rate` | `round(total_registrations / target_participants, 4)` (`null` jika target `<= 0`) | `0.9186` | 91,86% |
| `attendance_rate` | `round(total_attendances / total_registrations, 4)` (mengecualikan `cancelled`) | `0.8086` | 80,86% |
| `achievement_rate` | `round(total_attendances / target_participants, 4)` (`null` jika target `<= 0`) | `0.7340` | 73,40% |
| `no_show_rate` | `round(1.0 - attendance_rate, 4)` (mengecualikan `cancelled`) | `0.1914` | 19,14% |
| `positive_feedback_rate` | `round(positive / (total_feedbacks - unclassified), 4)` | `0.8284` | 82,84% |

### 5.2 Data Wrangling & Jaminan Kualitas Data

1. **Pembangkitan & Kontrak (`WBS 5.1.1` & `5.1.2`):** [scripts/generate_synthetic_data.py](scripts/generate_synthetic_data.py) membangkitkan 4 tabel mentah pada rentang Januari 2025–Desember 2026 (tanggal acuan 28 November 2026) dengan injeksi anomali terencana 1–3% per jenis (`28.188` baris total). Spesifikasi tipe, enum `snake_case`, dan kardinalitas dikunci di [contracts/data_contract.json](contracts/data_contract.json), [contracts/DATA_CONTRACT.md](contracts/DATA_CONTRACT.md), dan [docs/data-dictionary/DATA_DICTIONARY.md](docs/data-dictionary/DATA_DICTIONARY.md).
2. **Audit Kualitas (`WBS 5.2.1`):** [scripts/assess_data.py](scripts/assess_data.py) memeriksa 5 dimensi kualitas (kelengkapan, keunikan, integritas relasional, validitas skema, serta akurasi batas bisnis) dan mendeteksi `1.869` temuan anomali, terdokumentasi di [docs/reports/DATA_ASSESSMENT_REPORT.md](docs/reports/DATA_ASSESSMENT_REPORT.md).
3. **Pembersihan Deterministik (`WBS 5.2.2`):** [scripts/clean_data.py](scripts/clean_data.py) membersihkan seluruh anomali secara idempoten dari **`28.188` baris mentah menjadi `27.188` baris bersih** (`-1.000` baris dihapus; `events`: `327 -> 320`, `registrations`: `11.433 -> 11.042`, `attendances`: `11.028 -> 10.664`, `feedbacks`: `5.400 -> 5.162`) dan mencatat **`1.914` tindakan pembersihan** ke [data/clean/cleaning_log.csv](data/clean/cleaning_log.csv) dengan `0` error integritas relasional. Rincian lengkap tersedia di [docs/reports/DATA_CLEANING_REPORT.md](docs/reports/DATA_CLEANING_REPORT.md).

Penjagaan kualitas otomatis (`WBS 12.1.4`) dijelaskan di [§6 Pengujian & Kualitas Kode](#6-pengujian--kualitas-kode).

### 5.3 Hasil EDA & Prototipe Dashboard

Analisis eksplorasi (`WBS 5.3.2`) dijalankan pada [notebooks/5.3.2-eda-business-analysis.ipynb](notebooks/5.3.2-eda-business-analysis.ipynb) dan [scripts/run_eda_analysis.py](scripts/run_eda_analysis.py), menghasilkan `8` grafik dan `6` tabel agregasi di [outputs/eda/](outputs/eda/) serta laporan [docs/reports/5.3.2-eda-business-analysis.md](docs/reports/5.3.2-eda-business-analysis.md):
- **Performa Keseluruhan:** Dari **`320` event** (`12.020` target kapasitas, `11.042` pendaftar, `8.823` peserta hadir), terdapat **`115` event (`35,9%`)** dengan kondisi *overbooking* (`fill_rate > 1.0`), namun hanya **`19` event** yang mencapai `achievement_rate >= 1.0` karena rata-rata `no_show_rate` mencapai `19,14%`.
- **Perbandingan Lokasi:** **`214` event (`66,9%`)** berlangsung di `javara_store_kemang` dengan `fill_rate` lebih tinggi (`0.9239` vs `0.9079`), sedangkan **`106` event (`33,1%`)** di `partner_location` unggul pada `attendance_rate` (`0.8364` vs `0.7950`) dan `achievement_rate` (`0.7594` vs `0.7215`).
- **Tema & Kolaborator:** Tema `workshop_tasting` memimpin `fill_rate` (`0.9513`) dan `achievement_rate` (`0.7968`), sedangkan `shop` memimpin `positive_feedback_rate` (`0.8423`). Antar-kolaborator berada pada rentang sempit `80,40%–85,40%`.
- **Prototipe Dashboard (`WBS 5.4.1`):** [outputs/dashboard-prototype/index.html](outputs/dashboard-prototype/index.html) (bersama [outputs/dashboard-prototype/dashboard_data.json](outputs/dashboard-prototype/dashboard_data.json) dan spesifikasi [docs/data-science/5.4.1-dashboard-prototype-spec.md](docs/data-science/5.4.1-dashboard-prototype-spec.md)) menyajikan `4` filter sinkron, `9` kartu KPI, `7` visualisasi, dan fungsi `safeRatio` (`N/A` bila penyebut `<= 0`). Spesifikasi ini diintegrasikan ke antarmuka web (`React + Vite 8 + TypeScript`) melalui endpoint Back-End `GET /api/v1/dashboard/summary` $\rightarrow$ `/admin/dashboard` sesuai definisi rumus KPI DS, sedangkan uji pencocokan angka live terhadap notebook masih menunggu sinkronisasi kredensial admin dari tim BE/FE.

### 5.4 Benchmark Model Sentimen

Untuk mengevaluasi kesiapan model sentimen secara adil dan bebas kebocoran data (`WBS 9`), dilakukan benchmark 5 kandidat pada `feedback_train.csv` (`n = 320`, `80` klaster) menggunakan **5-fold `StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42)`** tanpa pernah menyentuh `feedback_test.csv` untuk pelatihan maupun pemilihan kandidat:

| Kandidat Model | Lisensi | Fold Macro F1 (Mean ± Std) | OOF Accuracy | Disk (MB) | CPU Batch=1 p50 (ms) | Catatan Teknis |
| --- | --- | :---: | :---: | :---: | :---: | --- |
| Baseline PR #6 (`TF-IDF` + `LogReg C=0.1`) | Internal | `0.6650` ± `0.0527` | `0.6656` | `0.0191` | `1.566` | Skrip pelatihan utama di [scripts/sentiment/train.py](scripts/sentiment/train.py) |
| Varian PR #20 (`FeatureUnion` + `LogReg C=0.5`) | Internal | `0.6865` ± `0.0518` | `0.6875` | `0.1917` | `3.763` | Ter-merge di `javara-events-ai:main`; McNemar vs PR #6 `p = 0.2649` |
| Fine-tuned `indobenchmark/indobert-base-p1` | `mit` | `0.8806` ± `0.0693` | `0.8812` | `475.41` | `261.11` | `rss_after_mb = 2218.12`, eksperimental (belum live di Cloud Run) |
| Zero-shot `0xrsydn/nuansa-base` | `cc-by-sa-4.0` | `0.8806` ± `0.0346` | `0.8812` | `422.48` | `111.68` | `117/320` jatuh ke `neutral` pada mode 3-kelas (belum live) |
| Zero-shot `0xrsydn/nuansa-large` | `cc-by-sa-4.0` | `0.9312` ± `0.0377` | `0.9313` | `1279.20` | `464.46` | `rss_after_mb = 3552.87`, `115/320` `neutral` top-1 (belum live) |

> **Catatan perbandingan dengan README `javara-events-ai`:** model yang live adalah varian PR #20 (`tfidf-logreg-sentiment-v1`). README `javara-events-ai` mencatat CV Macro F1 model yang sama sebesar `0.714`, sedangkan tabel di atas `0.6865`. Selisihnya berasal dari pembagian fold: `javara-events-ai` memakai `StratifiedGroupKFold(n_splits=5)` tanpa *shuffle*, sedangkan benchmark ini memakai `shuffle=True, random_state=42` agar kelima kandidat diuji pada fold yang sama. Rincian ada di [docs/reports/wbs-9-reconciliation-pr6-vs-pr20.md](docs/reports/wbs-9-reconciliation-pr6-vs-pr20.md).

**Status Operasional & Validasi Terkini:**
- **Status Integrasi Repo AI & Cloud Run:**
  - Varian PR #20 (`FeatureUnion` + `LogReg C=0.5`) sudah ada di `main` `javara-events-ai` dan live di Cloud Run. Model dimuat saat startup, dan `/health` melaporkan `sentiment: true`.
  - Service AI di Cloud Run berjalan dengan **1 vCPU, 512 MiB RAM**, concurrency 80, dan timeout 300 detik. Kapasitas ini cukup untuk model TF-IDF.
  - Model transformer (IndoBERT / Nuansa) unggul pada benchmark, tapi **belum live**: model ini butuh RAM 2–4 GiB, sehingga baru menjadi opsi pengembangan lanjutan.
- **Status Validasi Manual (`WBS 9.1.1` — Selesai):**
  - Evaluasi `40` sampel sintetis terstratifikasi (`20` positif / `20` negatif sumber) dikerjakan oleh 2 penilai independen (`Krisna` dan `Zaky`).
  - Kesepakatan antarpenilai mencapai **`40/40` (`kappa = 1.0000`)**. Kecocokan konsensus terhadap label sumber pada subset biner mencapai **`39/39` (`100%`, `kappa = 1.0000`)**.
  - `1` sampel (`MV-012`, sumber `negative` / `implicit` / `overall_experience`) disepakati sebagai `needs_review` (`ambiguous`).
  - Catatan jujur: penilai `Zaky` memiliki *partial prior exposure* terhadap beberapa contoh teks saat pembahasan dataset sebelumnya, dan hasil ini hanya mencakup data sintetis (`n=40`, belum validasi peserta nyata). Laporan lengkap: [docs/reports/wbs-9-1-1-manual-validation-report.md](docs/reports/wbs-9-1-1-manual-validation-report.md).

### 5.5 Rekomendasi

Ringkasan rekomendasi dari temuan EDA ([5.3.3-temuan-rekomendasi-batasan.md](docs/reports/5.3.3-temuan-rekomendasi-batasan.md)) dan evaluasi model ([12.2.3-limitations-and-recommendations.md](docs/reports/12.2.3-limitations-and-recommendations.md)). Karena berbasis data sintetis, semuanya adalah langkah validasi, bukan keputusan bisnis:

1. **Kehadiran:** begitu data nyata tersedia, ukur alur pendaftaran → hadir per status event dan teliti alasan tidak hadir. Uji pengingat Telegram H-1 sebagai hipotesis dengan pembanding yang layak.
2. **Kapasitas:** validasi aturan kapasitas pada data nyata. Jika *overbooking* memang terjadi, tinjau perlunya daftar tunggu dan batas kapasitas bersama pemilik event.
3. **Feedback & Sentimen:** kumpulkan `200–500` ulasan peserta nyata yang dianonimkan, beri label dengan pedoman `WBS 9.1.1`, dan jadikan set evaluasi pertama sebelum mengganti model. Jika memori Cloud Run dinaikkan ke `2–4 GiB`, IndoBERT (lisensi MIT) adalah kandidat pengganti model TF-IDF.

---

## 6. Pengujian & Kualitas Kode

| Perintah | Fungsi |
| :-- | :-- |
| `python scripts/validate_data_contract.py` | Validasi skema, PK/FK, enum, dan paritas 5 metrik terhadap [contracts/data_contract.json](contracts/data_contract.json) |
| `ruff check .` / `ruff format --check .` | Lint dan cek format kode Python |
| `pytest -v` | Jalankan seluruh test di [tests/](tests/) |

- **Ringkasan bukti pengujian:** **30 test** dalam 7 file `pytest` ([tests/](tests/)), semuanya lulus. Cakupannya: pembersihan data dan determinismenya, kontrak data, paritas 5 metrik, dataset intent dan sentimen (termasuk `0` kebocoran klaster), struktur knowledge base, dan pipeline sentimen.
- **CI otomatis ([.github/workflows/ci.yml](.github/workflows/ci.yml)):** Menjalankan `ruff check`, `ruff format --check`, `pytest`, dan validator kontrak pada setiap PR dan push ke `main`. CI juga menjalankan ulang 5 skrip generator dan gagal bila isi `data/` berubah, sehingga reproducibility dataset terjaga di setiap PR.
- **Pre-commit hook ([.pre-commit-config.yaml](.pre-commit-config.yaml)):** Aktifkan dengan `pre-commit install` agar `ruff` dan pemeriksaan berkas berjalan sebelum commit lokal.
- **Validasi manual model sentimen:** hasil uji 2 penilai atas `40` sampel ada di [§5.4](#54-benchmark-model-sentimen).

---

## 7. Deploy

Repo ini **tidak di-deploy sebagai layanan**. Artefaknya dipakai repo lain lewat salinan:

- **`javara-events-api`:** `npm run db:seed:sync` menyalin 4 CSV dari `data/clean/` sebagai data seed database.
- **`javara-events-ai`:** dataset `data/intent/` dan `data/sentiment/` dipakai untuk melatih model. `deploy.sh` membangun indeks RAG dari `data/knowledge-base/` di `origin/main` repo ini saat membuat image.

Karena itu, perubahan data baru sampai ke sistem live setelah di-merge ke `main` lalu api di-seed ulang atau ai di-deploy ulang.

---

## 8. Struktur Folder

```text
javara-events-data/
├── .github/workflows/ci.yml               # CI quality gate: ruff, pytest, validasi kontrak, cek reproducibility
├── contracts/                             # Kontrak skema & formula metrik v1.2.0
├── data/
│   ├── raw/                               # 4 CSV mentah (28.188 baris, arsip anomali)
│   ├── clean/                             # 4 CSV bersih (27.188 baris) + cleaning_log.csv (1.914 baris)
│   ├── intent/                            # Dataset intent 5 kelas (600 baris: 450 train / 150 test)
│   ├── sentiment/                         # Dataset sentimen biner (400 baris: 320 train / 80 test)
│   └── knowledge-base/                    # Korpus RAG publik vs FAQ dummy + source-register.md
├── docs/
│   ├── data-dictionary/                   # Kamus data entitas, intent, dan feedback sentimen
│   ├── data-science/                      # Pertanyaan bisnis, spesifikasi dashboard, dan panduan admin
│   └── reports/                           # Laporan assessment, cleaning, EDA, WBS 9, 9.1.1, dan 12.2.3
├── notebooks/                             # Notebook EDA (5.3.2) & benchmark 5 model sentimen (WBS 9)
├── outputs/
│   ├── eda/                               # 8 grafik PNG dan 6 tabel CSV agregat
│   ├── dashboard-prototype/               # Prototipe HTML offline-ready + dashboard_data.json
│   └── sentiment/                         # Output tuning eksperimen & artefak validasi manual (manual_validation/)
├── scripts/                               # Pipeline generator, audit, cleaning, EDA, dan validasi kontrak
├── tests/                                 # 7 suite pytest (clean_data, data_contract, feedback, intent, kb, metrics, sentiment_pipeline)
├── pyproject.toml                         # Konfigurasi ruff dan pytest
├── requirements.txt                       # Dependensi runtime Python 3.12
└── requirements-dev.txt                   # Dependensi tooling pengujian dan linting
```

### Dokumen Utama

| Topik | Dokumen |
| --- | --- |
| Kontrak Data & Skema JSON | [contracts/DATA_CONTRACT.md](contracts/DATA_CONTRACT.md) · [contracts/data_contract.json](contracts/data_contract.json) |
| Kamus Data Entitas, Intent, & Sentimen | [docs/data-dictionary/DATA_DICTIONARY.md](docs/data-dictionary/DATA_DICTIONARY.md) · [docs/data-dictionary/INTENT_DATA_DICTIONARY.md](docs/data-dictionary/INTENT_DATA_DICTIONARY.md) · [docs/data-dictionary/FEEDBACK_DATA_DICTIONARY.md](docs/data-dictionary/FEEDBACK_DATA_DICTIONARY.md) |
| Laporan Audit & Pembersihan Data | [docs/reports/DATA_ASSESSMENT_REPORT.md](docs/reports/DATA_ASSESSMENT_REPORT.md) · [docs/reports/DATA_CLEANING_REPORT.md](docs/reports/DATA_CLEANING_REPORT.md) |
| Pertanyaan Bisnis, EDA, & Temuan `5.3.3` | [docs/data-science/business-questions-and-metrics.md](docs/data-science/business-questions-and-metrics.md) · [docs/reports/5.3.2-eda-business-analysis.md](docs/reports/5.3.2-eda-business-analysis.md) · [docs/reports/5.3.3-temuan-rekomendasi-batasan.md](docs/reports/5.3.3-temuan-rekomendasi-batasan.md) · [docs/data-science/5.4.1-dashboard-prototype-spec.md](docs/data-science/5.4.1-dashboard-prototype-spec.md) |
| Pemodelan Sentimen (`WBS 9`) & Benchmark 5 Model | [docs/reports/wbs-9-preprocessing-report.md](docs/reports/wbs-9-preprocessing-report.md) · [docs/reports/wbs-9-model-comparison.md](docs/reports/wbs-9-model-comparison.md) · [docs/reports/wbs-9-sentiment-tuning.md](docs/reports/wbs-9-sentiment-tuning.md) · [docs/reports/wbs-9-bert-benchmark-report.md](docs/reports/wbs-9-bert-benchmark-report.md) · [docs/reports/wbs-9-reconciliation-pr6-vs-pr20.md](docs/reports/wbs-9-reconciliation-pr6-vs-pr20.md) · [notebooks/wbs-9-model-benchmark-colab.ipynb](notebooks/wbs-9-model-benchmark-colab.ipynb) |
| Validasi Manual (`WBS 9.1.1`) | [docs/reports/wbs-9-1-1-manual-validation-report.md](docs/reports/wbs-9-1-1-manual-validation-report.md) · [outputs/sentiment/manual_validation/adjudication_consensus.csv](outputs/sentiment/manual_validation/adjudication_consensus.csv) |
| Panduan Admin Dashboard & Sentimen (`12.2.2`) | [docs/data-science/12.2.2-admin-dashboard-guide.md](docs/data-science/12.2.2-admin-dashboard-guide.md) |
| Keterbatasan & Rekomendasi (`12.2.3`) | [docs/reports/12.2.3-limitations-and-recommendations.md](docs/reports/12.2.3-limitations-and-recommendations.md) |
| Laporan Dataset Sentimen & Knowledge Base | [docs/reports/FEEDBACK_DATASET_REPORT.md](docs/reports/FEEDBACK_DATASET_REPORT.md) · [data/knowledge-base/README.md](data/knowledge-base/README.md) · [data/knowledge-base/sources/source-register.md](data/knowledge-base/sources/source-register.md) |

---

## 9. Sumber Data, Aset & Lisensi

### Sumber Data

- **Data event, intent, dan sentimen:** sepenuhnya **data sintetis** yang dibangkitkan skrip di [scripts/](scripts/) dengan `seed=42`. Tidak ada data pribadi peserta atau pelanggan nyata.
- **Knowledge base `public/`:** diringkas dari 24 sumber di situs resmi Javara ([javara.co.id](https://javara.co.id/)) yang diakses pada 5 Desember 2026. Setiap sumber, URL, dan status verifikasinya tercatat di [source-register.md](data/knowledge-base/sources/source-register.md). Hak cipta konten tetap milik Javara, dan pemakaiannya terbatas untuk prototype capstone.
- **Knowledge base `dummy/`:** FAQ event simulasi buatan tim, bukan kebijakan resmi Javara.

### Lisensi Library Open-Source Utama

| Paket | Peran | Lisensi |
| :-- | :-- | :-- |
| `pandas`, `numpy` | Olah data tabular dan numerik | BSD-3-Clause |
| `scikit-learn` | Model TF-IDF + Logistic Regression, validasi silang | BSD-3-Clause |
| `matplotlib` | Grafik EDA | Matplotlib License (berbasis PSF) |
| `seaborn` | Grafik EDA statistik | BSD-3-Clause |
| `ruff`, `pytest`, `pre-commit`, `pyyaml` | Lint, format, test, git hooks | MIT |

### Lisensi Model Pembanding (Benchmark §5.4)

| Model | Lisensi | Catatan |
| :-- | :-- | :-- |
| `indobenchmark/indobert-base-p1` | MIT | Permisif, kandidat utama jika model transformer dipakai |
| `0xrsydn/nuansa-base`, `0xrsydn/nuansa-large` | CC-BY-SA-4.0 | *ShareAlike*: turunan model wajib memakai lisensi yang sama |

---

## 10. Keterbatasan

- **Data Sintetis:** Seluruh angka di repositori ini berbasis data sintetis, sehingga wajib divalidasi ulang dengan data peserta Javara nyata sebelum dipakai untuk keputusan bisnis.
- **Sentimen Biner:** Skema sentimen hanya `positive` / `negative`, belum mengakomodasi kelas `neutral`, dan probabilitas model belum terkalibrasi.
- **Model Transformer Belum Live:** IndoBERT dan Nuansa unggul pada benchmark, tapi butuh RAM `2–4 GiB`, sedangkan kontainer AI saat ini `512 MiB`.
- **Validasi Manual Terbatas:** Hanya `40` sampel sintetis dari 2 penilai, dan salah satu penilai pernah melihat sebagian teks sebelumnya.
- **Dashboard Live Belum Dicocokkan:** Uji pencocokan angka `/admin/dashboard` terhadap notebook EDA masih menunggu kredensial admin dari tim BE/FE.
- **Knowledge Base:** Konten `public/` perlu diverifikasi tim operasional Javara, dan FAQ `dummy/` harus diganti dengan kebijakan nyata sebelum peluncuran publik.

Pembahasan rinci serta rekomendasi bertahap tersedia pada [docs/reports/12.2.3-limitations-and-recommendations.md](docs/reports/12.2.3-limitations-and-recommendations.md).
