# javara-events-data

Repositori pusat artefak Data Science untuk **Javara Events** (**Tim A26-CS286**, Program **Asah 2026 led by Dicoding supported by GoTo**), prototype untuk use case *Event Management & AI-Powered Promotional Content* dari mitra UMKM **Javara** (*Food & Beverage / Artisan Pangan Lokal Indonesia*, *Flagship Store* Kemang, Jakarta Selatan).

- **Penanggung Jawab Data & Wrangling:** Krisna Indra Sakti Wibowo Nugroho (`DS002B6Y1898`)
- **Penanggung Jawab Analisis & Dashboard:** Ahmad Zaky Alfuady (`DS355B6Y0109`)
- **Kontrak Acuan:** Kontrak Data & Kamus Data **v1.2.0** (28 November 2026), selaras dengan Kontrak API **v1.2-draft** dan WBS **v3.2**.

> [!IMPORTANT]
> Seluruh data event, pendaftaran, kehadiran, feedback peserta, dataset intent (`600` baris), dan dataset sentimen (`400` baris) di repositori ini merupakan **data sintetis (*synthetic*)** yang dibangkitkan secara deterministik (`seed=42`) untuk pengembangan, pengujian, dan simulasi sistem. Angka metrik dashboard, performa model, dan temuan analitik **belum menggambarkan kinerja operasional nyata UMKM Javara** sebelum divalidasi dengan data lapangan.

---

## 1. Masalah UMKM dan Peran Data

Javara menyelenggarakan kegiatan edukasi pangan, lokakarya (*workshop*), dan kolaborasi artisan di *Flagship Store* Kemang maupun lokasi mitra. Pengelolaan event menghadapi empat kendala utama: pencatatan pendaftaran dan kehadiran yang masih terpisah, belum tersedianya metrik baku untuk mengevaluasi keterisian dan ketidakhadiran (*no-show*), kesulitan menelaah ratusan ulasan peserta pasca-acara, serta kebutuhan basis pengetahuan terstruktur untuk menjawab pertanyaan calon peserta melalui chatbot.

Peran Data Science dalam solusi tim A26-CS286 mencakup empat pilar:
1. **Standardisasi Skema & Kualitas Data:** Menyusun kontrak data 4 entitas (`events`, `registrations`, `attendances`, `feedbacks`), kamus data, audit kualitas 5 dimensi, dan pipeline pembersihan deterministik.
2. **Analitik Bisnis & Dashboard KPI:** Menjawab pertanyaan bisnis operasional melalui EDA dan menyediakan prototipe dashboard interaktif untuk menyelaraskan integrasi Back-End (`/api/v1/dashboard/summary`) dan Front-End (`/admin/dashboard`).
3. **Dataset & Evaluasi Model NLP:** Menyediakan dataset klasifikasi intent 5 kelas (`WBS 5.5.1`) dan dataset sentimen biner (`WBS 5.5.2`) bebas kebocoran klaster, serta menyusun benchmark objektif model sentimen (`WBS 9`).
4. **Korpus Pengetahuan RAG (`WBS 5.5.3`):** Menyusun basis pengetahuan informasi publik resmi Javara yang dipisahkan tegas dari FAQ simulasi untuk layanan tanya-jawab chatbot.

---

## 2. Pertanyaan Bisnis dan Definisi Metrik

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

---

## 3. Data Wrangling dan Jaminan Kualitas Data

1. **Pembangkitan & Kontrak (`WBS 5.1.1` & `5.1.2`):** [scripts/generate_synthetic_data.py](scripts/generate_synthetic_data.py) membangkitkan 4 tabel mentah pada rentang Januari 2025–Desember 2026 (tanggal acuan 28 November 2026) dengan injeksi anomali terencana 1–3% per jenis (`28.188` baris total). Spesifikasi tipe, enum `snake_case`, dan kardinalitas dikunci di [contracts/data_contract.json](contracts/data_contract.json), [contracts/DATA_CONTRACT.md](contracts/DATA_CONTRACT.md), dan [docs/data-dictionary/DATA_DICTIONARY.md](docs/data-dictionary/DATA_DICTIONARY.md).
2. **Audit Kualitas (`WBS 5.2.1`):** [scripts/assess_data.py](scripts/assess_data.py) memeriksa 5 dimensi kualitas (kelengkapan, keunikan, integritas relasional, validitas skema, serta akurasi batas bisnis) dan mendeteksi `1.869` temuan anomali, terdokumentasi di [docs/reports/DATA_ASSESSMENT_REPORT.md](docs/reports/DATA_ASSESSMENT_REPORT.md).
3. **Pembersihan Deterministik (`WBS 5.2.2`):** [scripts/clean_data.py](scripts/clean_data.py) membersihkan seluruh anomali secara idempoten dari **`28.188` baris mentah menjadi `27.188` baris bersih** (`-1.000` baris dihapus; `events`: `327 -> 320`, `registrations`: `11.433 -> 11.042`, `attendances`: `11.028 -> 10.664`, `feedbacks`: `5.400 -> 5.162`) dan mencatat **`1.914` tindakan pembersihan** ke [data/clean/cleaning_log.csv](data/clean/cleaning_log.csv) dengan `0` error integritas relasional. Rincian lengkap tersedia di [docs/reports/DATA_CLEANING_REPORT.md](docs/reports/DATA_CLEANING_REPORT.md).
4. **Penjagaan Kualitas Otomatis (`WBS 12.1.4`):** Seluruh kontrak skema, keunikan PK/FK, paritas 5 metrik, determinisme cleaning, dataset intent/sentiment, dan struktur knowledge base diverifikasi otomatis oleh [scripts/validate_data_contract.py](scripts/validate_data_contract.py) dan `7` suite `pytest` (`30` tes) di [tests/](tests/) melalui GitHub Actions CI ([.github/workflows/ci.yml](.github/workflows/ci.yml)) bersama linter `ruff`. CI juga menjalankan ulang 5 skrip generator dan gagal bila isi `data/` berubah, sehingga reproducibility dataset terjaga di setiap PR.

---

## 4. Hasil Analisis EDA dan Prototipe Dashboard

Analisis eksplorasi (`WBS 5.3.2`) dijalankan pada [notebooks/5.3.2-eda-business-analysis.ipynb](notebooks/5.3.2-eda-business-analysis.ipynb) dan [scripts/run_eda_analysis.py](scripts/run_eda_analysis.py), menghasilkan `8` grafik dan `6` tabel agregasi di [outputs/eda/](outputs/eda/) serta laporan [docs/reports/5.3.2-eda-business-analysis.md](docs/reports/5.3.2-eda-business-analysis.md):
- **Performa Keseluruhan:** Dari **`320` event** (`12.020` target kapasitas, `11.042` pendaftar, `8.823` peserta hadir), terdapat **`115` event (`35,9%`)** dengan kondisi *overbooking* (`fill_rate > 1.0`), namun hanya **`19` event** yang mencapai `achievement_rate >= 1.0` karena rata-rata `no_show_rate` mencapai `19,14%`.
- **Perbandingan Lokasi:** **`214` event (`66,9%`)** berlangsung di `javara_store_kemang` dengan `fill_rate` lebih tinggi (`0.9239` vs `0.9079`), sedangkan **`106` event (`33,1%`)** di `partner_location` unggul pada `attendance_rate` (`0.8364` vs `0.7950`) dan `achievement_rate` (`0.7594` vs `0.7215`).
- **Tema & Kolaborator:** Tema `workshop_tasting` memimpin `fill_rate` (`0.9513`) dan `achievement_rate` (`0.7968`), sedangkan `shop` memimpin `positive_feedback_rate` (`0.8423`). Antar-kolaborator berada pada rentang sempit `80,40%–85,40%`.
- **Prototipe Dashboard (`WBS 5.4.1`):** [outputs/dashboard-prototype/index.html](outputs/dashboard-prototype/index.html) (bersama [outputs/dashboard-prototype/dashboard_data.json](outputs/dashboard-prototype/dashboard_data.json) dan spesifikasi [docs/data-science/5.4.1-dashboard-prototype-spec.md](docs/data-science/5.4.1-dashboard-prototype-spec.md)) menyajikan `4` filter sinkron, `9` kartu KPI, `7` visualisasi, dan fungsi `safeRatio` (`N/A` bila penyebut `<= 0`). Spesifikasi ini diintegrasikan ke antarmuka web (`React + Vite 8 + TypeScript`) melalui endpoint Back-End `GET /api/v1/dashboard/summary` $\rightarrow$ `/admin/dashboard` sesuai definisi rumus KPI DS, sedangkan uji pencocokan angka live terhadap notebook masih menunggu sinkronisasi kredensial admin dari tim BE/FE.

---

## 5. Penyediaan Dataset untuk Tim Gen AI

1. **Dataset Intent Chatbot (`WBS 5.5.1`):** `600` ujaran Bahasa Indonesia (`450` latih di [data/intent/intent_train.csv](data/intent/intent_train.csv) dan `150` uji di [data/intent/intent_test.csv](data/intent/intent_test.csv)) terbagi merata ke dalam 5 kelas baku (`tanya_event`, `cara_daftar`, `info_javara`, `hubungi_admin`, `di_luar_konteks`) dengan `0` kebocoran `cluster_id`. Dokumentasi lengkap: [docs/data-dictionary/INTENT_DATA_DICTIONARY.md](docs/data-dictionary/INTENT_DATA_DICTIONARY.md).
2. **Dataset Feedback Sentimen (`WBS 5.5.2`):** `400` ulasan sintetis seimbang (`200` `positive`, `200` `negative`, `100` klaster semantik unik) yang dipecah 80:20 berbasis klaster menjadi `320` baris latih (`80` klaster) di [data/sentiment/feedback_train.csv](data/sentiment/feedback_train.csv) dan `80` baris uji (`20` klaster) di [data/sentiment/feedback_test.csv](data/sentiment/feedback_test.csv) dengan `0` overlap klaster maupun teks. Rincian skema & validasi tersedia di [docs/data-dictionary/FEEDBACK_DATA_DICTIONARY.md](docs/data-dictionary/FEEDBACK_DATA_DICTIONARY.md) dan [docs/reports/FEEDBACK_DATASET_REPORT.md](docs/reports/FEEDBACK_DATASET_REPORT.md).
3. **Knowledge Base RAG (`WBS 5.5.3`):** Korpus informasi publik resmi Javara (`public/`) dipisahkan secara ketat dari FAQ simulasi event (`dummy/`) di [data/knowledge-base/](data/knowledge-base/) beserta register verifikasi sumber URL pada [data/knowledge-base/sources/source-register.md](data/knowledge-base/sources/source-register.md).

---

## 6. Pemodelan dan Benchmark Sentimen (WBS 9)

Untuk mengevaluasi kesiapan model sentimen secara adil dan bebas kebocoran data, dilakukan benchmark 5 kandidat pada `feedback_train.csv` (`n = 320`, `80` klaster) menggunakan **5-fold `StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42)`** tanpa pernah menyentuh `feedback_test.csv` untuk pelatihan maupun pemilihan kandidat:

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
- **Status Validasi Manual (`WBS 9.1.1` — Selesai):** Evaluasi `40` sampel sintetis terstratifikasi (`20` positif / `20` negatif sumber) oleh 2 penilai independen (`Krisna` dan `Zaky`) telah **selesai**: kesepakatan antarpenilai mencapai **`40/40` (`kappa = 1.0000`)**, kecocokan konsensus terhadap label sumber pada subset biner mencapai **`39/39` (`100%`, `kappa = 1.0000`)**, dan `1` sampel (`MV-012`, sumber `negative` / `implicit` / `overall_experience`) disepakati sebagai `needs_review` (`ambiguous`). Catatan jujur: penilai `Zaky` memiliki *partial prior exposure* terhadap beberapa contoh teks saat pembahasan dataset sebelumnya, dan hasil ini hanya mencakup data sintetis (`n=40`, belum validasi peserta nyata). Lihat laporan lengkap di [docs/reports/wbs-9-1-1-manual-validation-report.md](docs/reports/wbs-9-1-1-manual-validation-report.md).

---

## 7. Struktur Direktori dan Panduan Penggunaan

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

### Menjalankan Pipeline & Pengujian Lokal

Prasyarat: **Python 3.12** (sesuai [.python-version](.python-version) yang juga dipakai CI).

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt -r requirements-dev.txt
python scripts/validate_data_contract.py
ruff check .
ruff format --check .
pytest -v
```

Untuk meregenerasi seluruh dataset sintetis, laporan pembersihan, artefak EDA, dan data prototipe dashboard secara berurutan:

```bash
python scripts/generate_synthetic_data.py
python scripts/assess_data.py
python scripts/clean_data.py
python scripts/generate_intent_dataset.py
python scripts/generate_feedback_dataset.py
python scripts/run_eda_analysis.py
python scripts/build_dashboard_prototype_data.py
```

---

## 8. Keterbatasan dan Tautan Dokumen Utama

Seluruh angka di repositori ini berbasis data sintetis sehingga wajib divalidasi ulang dengan data peserta Javara nyata; skema sentimen biner belum mengakomodasi kelas `neutral`, probabilitas model belum terkalibrasi, dan model transformer belum layak dijalankan pada kontainer `512 MiB` RAM. Pembahasan rinci serta rekomendasi bertahap tersedia pada dokumen [docs/reports/12.2.3-limitations-and-recommendations.md](docs/reports/12.2.3-limitations-and-recommendations.md).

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
