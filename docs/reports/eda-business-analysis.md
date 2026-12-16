# LAPORAN ANALISIS EDA & PERTANYAAN BISNIS EVENT JAVARA

**Proyek:** Javara - Event Management & AI-Powered Promotional Content (Tim A26-CS286, Asah 2026)
**Penanggung Jawab:** Ahmad Zaky Alfuady (`DS355B6Y0109`) â€“ Data Science Specialist
**Acuan Utama:** `contracts/DATA_CONTRACT.md` (v1.2.0), `docs/data-science/business-questions-and-metrics.md`, & `docs/reports/DATA_CLEANING_REPORT.md`
**Tanggal Rilis:** 5 Desember 2026
**Status Dokumen:** **`VALIDATED (MATCHES SPRINT 1 METRICS 100%)`**

> [!IMPORTANT]
> **Pernyataan Data Sintetis & Keterbatasan:**
> Seluruh hasil eksplorasi, angka metrik, dan temuan pada laporan ini dihitung dari **dataset bersih sintetis** (`data/clean/*.csv`). Hasil ini **tidak** menggambarkan performa operasional aktual UMKM Javara di dunia nyata. Khusus untuk ulasan peserta (`feedbacks_clean.csv`), seluruh 5.162 baris berasal dari **18 template kalimat simulasi yang diulang**, sehingga analisis sentimen hanya merepresentasikan skenario prototipe.

---

## 1. Tujuan Analisis & Pemetaan Path Repositori

Analisis ini bertujuan mengevaluasi performa kegiatan promosi UMKM Javara secara terukur melalui 4 kelompok pertanyaan bisnis, memvalidasi integritas data bersih pasca-cleaning, serta menyiapkan dasar statistik yang sinkron untuk prototipe dashboard.

* **Pemetaan Struktur Resmi `javara-events-data` v1.2.0:**
  * Skrip analisis: [`scripts/run_eda_analysis.py`](../../scripts/run_eda_analysis.py)
  * Notebook tereksekusi: [`notebooks/eda-business-analysis.ipynb`](../../notebooks/eda-business-analysis.ipynb)
  * Tabel agregasi (`UTF-8`, rasio `0â€“1` 4 desimal): [`outputs/eda/tables/`](../../outputs/eda/tables/) (6 berkas CSV)
  * Grafik visualisasi (`180 DPI`): [`outputs/eda/figures/`](../../outputs/eda/figures/) (8 berkas PNG)
  * Laporan analisis: `docs/reports/eda-business-analysis.md` (menempati `docs/reports/` sesuai konvensi v1.2.0).

---

## 2. Sumber Data & Hasil Pemeriksaan Kualitas Awal (Anti-Join Duplication)

Dataset masukan terdiri atas 4 tabel bersih Kontrak Data v1.2.0 ([`data_quality_check_summary.csv`](../../outputs/eda/tables/data_quality_check_summary.csv)):
* `events_clean.csv`: **320 event** (`completed`: 295, `cancelled`: 9, `published`: 7, `draft`: 5, `ongoing`: 4).
* `registrations_clean.csv`: **11.042 pendaftar** (`10.911` pada event non-`cancelled`; `131` historis pada 9 event `cancelled`; `0` pada `draft`).
* `attendances_clean.csv`: **10.664 rekaman presensi** (`8.823` hadir / `is_attended = true`, `1.841` tidak hadir / `is_attended = false`; `0` pada `draft`/`published`/`cancelled`).
* `feedbacks_clean.csv`: **5.162 ulasan** (`4.127` `positive`, `855` `negative`, `180` `unclassified` null pada `sentiment` & `confidence`).

Untuk mencegah **ledakan baris (*fan-out join*)**, skrip terlebih dahulu mengagregasikan `registrations`, `attendances`, dan `feedbacks` berdasarkan `event_id` sebelum melakukan *left-join* ke `events_clean.csv`. Validasi akhir membuktikan [`event_level_metrics.csv`](../../outputs/eda/tables/event_level_metrics.csv) berjumlah tepat **320 baris unik**, `0` duplikasi PK/FK, dan `0` event dengan kondisi `hadir > pendaftar`.

---

## 3. Metode Perhitungan Metrik: Agregat Pooled vs Rata-Rata Tingkat Event

Sesuai `DATA_CONTRACT.md` Â§3.3, `clean_data.py`, dan `business-questions-and-metrics.md` Â§4.6:
1. **Metode Agregat Pooled (Standar KPI Sistem & API):** Menghitung $\sum \text{pembilang} / \sum \text{penyebut}$ dengan pengecualian event `cancelled` pada penyebut/pembilang `attendance_rate` dan `no_show_rate`, serta pengecualian `180` baris `unclassified` dari penyebut `positive_feedback_rate`. Penyimpanan tabel mempertahankan **rasio `0â€“1` (4 desimal)**; konversi persentase `%` digunakan pada narasi laporan & grafik.
2. **Metode Rata-Rata Tingkat Event (*Event-Level Mean & Median*):** Menghitung statistik deskriptif per event hanya pada event berpenyebut valid (`n=320` untuk `fill_rate` & `achievement_rate`; `n=306` untuk `attendance_rate` & `no_show_rate` setelah mengecualikan `9 cancelled` dan `5 draft`; `n=295` untuk `positive_feedback_rate` pada event `completed`).

| Metrik (`DATA_CONTRACT.md` v1.2.0) | Agregat Pooled (Rasio) | Tampilan (%) | Ekspresi Pooled | Valid `n` Event | Event-Level Mean | Event-Level Median | Min â€“ Max Event |
|---|---:|:---:|---|---:|---:|---:|---|
| `fill_rate` | **`0.9186`** | **91,86%** | `11.042 / 12.020` | 320 | `0.9124` | `0.9333` | `0.0000 â€“ 1.2667` |
| `attendance_rate` | **`0.8086`** | **80,86%** | `8.823 / 10.911` | 306 | `0.8091` | `0.8281` | `0.0000 â€“ 1.0000` |
| `achievement_rate` | **`0.7340`** | **73,40%** | `8.823 / 12.020` | 320 | `0.7294` | `0.7667` | `0.0000 â€“ 1.2000` |
| `no_show_rate` | **`0.1914`** | **19,14%** | `1 - 0.8086` | 306 | `0.1909` | `0.1719` | `0.0000 â€“ 1.0000` |
| `positive_feedback_rate` | **`0.8284`** | **82,84%** | `4.127 / 4.982` | 295 | `0.8264` | `0.8421` | `0.4000 â€“ 1.0000` |

*(Sumber: [`overall_metrics_summary.csv`](../../outputs/eda/tables/overall_metrics_summary.csv) â€” cocok 100% 4 desimal dengan `DATA_CLEANING_REPORT.md` Sprint 1.)*

---

## 4. Jawaban Lengkap Pertanyaan Bisnis (Kelompok A, B, C, & D)

### Kelompok A â€” Performa Event Secara Keseluruhan
* **A1. Volume Event & Partisipasi:** Dari **320 event** (`12.020` total target kapasitas), terkumpul **11.042 pendaftar** (`10.911` pada event non-`cancelled`), dan **8.823 peserta hadir aktual**.
* **A2. Tingkat Keterisian Target (`fill_rate`):** Secara keseluruhan sangat tinggi di angka **`0.9186` (`91,86%`)**; bahkan terdapat **115 event (`35,9%`)** yang melampaui kuota target (`fill_rate > 1.0`, puncak `1.2667` akibat *overbooking*). Lihat [`02_target_vs_registrations.png`](../../outputs/eda/figures/02_target_vs_registrations.png) & [`04_fill_and_achievement_rate.png`](../../outputs/eda/figures/04_fill_and_achievement_rate.png).
* **A3. Tingkat Kehadiran & Ketidakhadiran (`attendance_rate` & `no_show_rate`):** Pada event non-`cancelled`, **80,86%** (`0.8086`) pendaftar hadir di lokasi, sedangkan **19,14%** (`0.1914`) tidak hadir (*no-show*). Lihat [`03_registrations_vs_attendances.png`](../../outputs/eda/figures/03_registrations_vs_attendances.png).
* **A4. Pencapaian Target Kehadiran (`achievement_rate`):** Sebanyak **73,40%** (`0.7340`) dari total target kapasitas tercapai secara fisik, dengan **19 event** berhasil memenuhi atau melampaui 100% target (`achievement_rate >= 1.0`, maks `1.2000`).
* **A5. Sebaran & Variasi Antar-Event:** Sebaran performa memiliki deviasi cukup lebar karena perbedaan siklus status: `5` event `draft` memiliki seluruh laju `0.0000`, `7` event `published` belum mencatat kehadiran (`attendance_rate = 0.0000`, `no_show_rate = 1.0000`), sedangkan pada `295` event `completed` sebagian besar terkonsentrasi pada rentang keterisian tinggi (`median fill_rate = 93,33%`, `median attendance_rate = 82,81%`). Lihat [`08_performance_metrics_distribution.png`](../../outputs/eda/figures/08_performance_metrics_distribution.png).
* **A6. Proporsi Sentimen Keseluruhan:** Sebanyak **82,84%** (`0.8284`) dari `4.982` ulasan terklasifikasi bernilai `positive` (`4.127` vs `855` `negative`), sementara `180` ulasan berstatus `unclassified`.

### Kelompok B â€” Perbandingan `javara_store_kemang` vs `partner_location`

| Lokasi (`location_type`) | Event | Completed / Cancelled | Rata2 Pendaftar | Rata2 Hadir | `fill_rate` | `attendance_rate` | `achievement_rate` | `no_show_rate` | `positive_feedback_rate` |
|---|---:|:---:|---:|---:|---:|---:|---:|---:|---:|
| `javara_store_kemang` | **214** (66,9%) | 195 / 4 | **34,78** | 27,16 | **0.9239** (92,39%) | 0.7950 (79,50%) | 0.7215 (72,15%) | 0.2050 (20,50%) | 0.8223 (82,23%) |
| `partner_location` | **106** (33,1%) | 100 / 5 | 33,96 | **28,41** | 0.9079 (90,79%) | **0.8364** (83,64%) | **0.7594** (75,94%) | **0.1636** (16,36%) | **0.8399** (83,99%) |

*(Sumber: [`location_comparison.csv`](../../outputs/eda/tables/location_comparison.csv), grafik [`01_event_distribution_by_location.png`](../../outputs/eda/figures/01_event_distribution_by_location.png) & [`05_kemang_vs_partner_comparison.png`](../../outputs/eda/figures/05_kemang_vs_partner_comparison.png).)*

* **B1. Sebaran Lokasi:** Dua pertiga event (`214` / `66,9%`) diadakan di `javara_store_kemang` dan sepertiganya (`106` / `33,1%`) di `partner_location`.
* **B2. Keunggulan Pendaftaran:** `javara_store_kemang` lebih unggul dalam volume rata-rata pendaftar per event (`34,78` vs `33,96`) dan `fill_rate` (`92,39%` vs `90,79%`).
* **B3. Keunggulan Kehadiran Aktual:** **`partner_location`** unggul signifikan pada tingkat kehadiran (`83,64%` vs `79,50%`, selisih `+4,14` poin persentase), `no_show_rate` lebih rendah (`16,36%` vs `20,50%`), serta `achievement_rate` lebih tinggi (`75,94%` vs `72,15%`).
* **B4. Kepuasan Feedback:** `partner_location` mencatat `positive_feedback_rate` pooled sedikit lebih tinggi (`83,99%` dari `1.718` classified vs `82,23%` dari `3.264` classified), dengan rata-rata event-level sangat berdekatan (`0.8286` vs `0.8252`).

### Kelompok C â€” Analisis Feedback & Performa Berdasarkan Tema Event

| Tema (`theme`) | Event | Target | Pendaftar | Hadir | `fill_rate` | `attendance_rate` | `achievement_rate` | Classified Fdb (Pos / Neg) | `positive_feedback_rate` |
|---|---:|---:|---:|---:|---:|---:|---:|---|---:|
| `shop` | 40 | 1.540 | 1.365 | 1.118 | 0.8864 | 0.8190 | 0.7260 | 647 (545 / 102) | **0.8423** (84,23%) |
| `learn` | **89** | **3.220** | 2.908 | 2.256 | 0.9031 | 0.7852 | 0.7006 | 1.268 (1.063 / 205) | 0.8383 (83,83%) |
| `eat` | 65 | 2.560 | 2.376 | 1.908 | 0.9281 | 0.8168 | 0.7453 | 1.080 (895 / 185) | 0.8287 (82,87%) |
| `artisan_collab` | 41 | 1.620 | 1.463 | 1.087 | 0.9031 | 0.7726 | 0.6710 | 641 (526 / 115) | 0.8206 (82,06%) |
| `workshop_tasting` | 85 | 3.080 | **2.930** | **2.454** | **0.9513** | **0.8375** | **0.7968** | **1.346** (1.098 / 248) | 0.8158 (81,58%) |

*(Sumber: [`feedback_by_theme.csv`](../../outputs/eda/tables/feedback_by_theme.csv) & grafik [`06_feedback_by_theme.png`](../../outputs/eda/figures/06_feedback_by_theme.png).)*

* **C1. Volume Tema:** `learn` memiliki frekuensi event terbanyak (`89`), sedangkan `workshop_tasting` (`85` event) menghimpun jumlah pendaftar (`2.930`), peserta hadir (`2.454`), dan feedback terklasifikasi terbanyak (`1.346`).
* **C2. Kepuasan Tertinggi vs Terendah:** `shop` tertinggi (**84,23%**) dan `workshop_tasting` terendah (**81,58%**), dengan selisih total antar-5 tema sangat sempit (`2,65` poin persentase).
* **C3. Relasi Keterisian vs Sentimen:** Pada data simulasi, tingginya kehadiran tidak otomatis berarti sentimen lebih tinggi (`workshop_tasting` unggul di `fill_rate` `95,13%` dan `achievement_rate` `79,68%`, tetapi memiliki `positive_feedback_rate` terendah; sebaliknya `shop` paling rendah `fill_rate`-nya `88,64%` namun tertinggi kepuasannya).
* **C4. Tema Keluhan Umum pada Template Negatif:** Dari 18 template `feedbacks_clean.csv`, umpan balik negatif terfokus pada keterlambatan mulai (~25 menit), dengung audio, ruang Kemang sempit saat penuh, parkir lokasi mitra terbatas, porsi tasting terlalu sedikit, papan petunjuk ruangan kurang jelas, dan durasi tanya jawab/praktek terburu-buru.

### Kelompok D â€” Analisis Feedback Berdasarkan Kolaborator & Kecukupan Sampel

| Kolaborator (`collaborator_group`) | Event | `fill_rate` | `attendance_rate` | `achievement_rate` | Classified (`n`) | Pos / Neg | `positive_feedback_rate` | Catatan Kecukupan Sampel |
|---|---:|---:|---:|---:|---:|---|---:|---|
| `Komunitas Slow Food Indonesia` | 22 | 0.9350 | 0.7966 | 0.7050 | **315** | 269 / 46 | **0.8540** (85,40%) | Sampel besar dalam simulasi (`n=315`) |
| `Kebun Kumara Urban Farming` | 29 | 0.9324 | 0.7960 | 0.7422 | **458** | 391 / 67 | **0.8537** (85,37%) | Sampel besar dalam simulasi (`n=458`) |
| `Barista Artisan Roastery` | 24 | 0.8435 | 0.8305 | 0.7005 | **372** | 315 / 57 | 0.8468 (84,68%) | Sampel besar dalam simulasi (`n=372`) |
| `Restoran Nusa Gastronomy` | 16 | 0.9019 | 0.7889 | 0.7115 | **227** | 189 / 38 | 0.8326 (83,26%) | Sampel besar dalam simulasi (`n=227`) |
| `Chef Ragil Imam Wibowo` | 25 | 0.9337 | **0.8452** | 0.7360 | **364** | 302 / 62 | 0.8297 (82,97%) | Sampel besar dalam simulasi (`n=364`) |
| `Baker Sourdough Heritage` | 26 | 0.8789 | 0.8347 | 0.7337 | **399** | 331 / 68 | 0.8296 (82,96%) | Sampel besar dalam simulasi (`n=399`) |
| `Mandiri (Tanpa Kolaborator)` | 86 | 0.8958 | 0.8127 | 0.7281 | **1.311** | 1.087 / 224 | 0.8291 (82,91%) | Event mandiri tanpa kolaborator (`n=1.311`) |
| `Asosiasi Petani Organik Jawa Barat` | 25 | 0.9075 | 0.7737 | 0.7022 | **372** | 305 / 67 | 0.8199 (81,99%) | Sampel besar dalam simulasi (`n=372`) |
| `Komunitas Teh Alami Nusantara` | 22 | 0.9582 | 0.7854 | 0.7525 | **364** | 294 / 70 | 0.8077 (80,77%) | Sampel besar dalam simulasi (`n=364`) |
| `Chef Fernando Sindu` | 20 | 0.9611 | 0.8240 | **0.7919** | **346** | 279 / 67 | 0.8064 (80,64%) | Sampel besar dalam simulasi (`n=346`) |
| `Komunitas Organik Indonesia` | 25 | **1.0142** | 0.7977 | 0.7807 | **454** | 365 / 89 | 0.8040 (80,40%) | Sampel besar dalam simulasi (`n=454`) |

*(Sumber: [`feedback_by_collaborator.csv`](../../outputs/eda/tables/feedback_by_collaborator.csv) & grafik [`07_feedback_by_collaborator.png`](../../outputs/eda/figures/07_feedback_by_collaborator.png).)*

* **D1â€“D4 Ringkasan Temuan Kolaborator:** Event berkolaborator mencakup `234` event (`3.671` classified), sedangkan `Mandiri (Tanpa Kolaborator)` mencakup `86` event (`1.311` classified, `82,91%`). Peringkat tertinggi `positive_feedback_rate` ditempati `Komunitas Slow Food Indonesia` (`85,40%`, `n=315`) dan terendah `Komunitas Organik Indonesia` (`80,40%`, `n=454`, meski `fill_rate` tertinggi `101,42%`). Meskipun secara kuantitatif setiap kolaborator memiliki `n = 227â€“458` ulasan, **perbedaan antar-kolaborator berada di kisaran sempit ~5 poin persentase** dan berasal dari pembangkitan acak `seed=42` atas 18 template teks, sehingga tidak layak dijadikan dasar evaluasi kinerja mitra nyata.

---

## 5. Interpretasi Analitik & Rekomendasi Keputusan (Konteks Simulasi)

1. **Optimalisasi Konversi Pendaftaran ke Kehadiran (`No-Show` 19,14%):** Pada dataset simulasi, `no_show_rate` di `javara_store_kemang` (`20,50%`) lebih tinggi daripada `partner_location` (`16,36%`). Pengiriman pengingat H-1 otomatis lewat Bot Telegram serta penjadwalan ulang terstruktur berpotensi menekan celah *no-show*.
2. **Penanganan Overbooking (`115` Event `fill_rate > 1.0`):** Meskipun pendaftaran tinggi (`91,86%`), hanya `19` event mencapai `achievement_rate >= 1.0` karena adanya *no-show*. Apabila kehadiran mendadak penuh, kapasitas ruang Kemang perlu dijaga batas amannya.
3. **Konsistensi Eksekusi Teknis Lapangan:** Keluhan simulasi pada lokasi mitra (parkir & petunjuk ruangan) serta studio Kemang (suhu/kapasitas & audio) mengindikasikan pentingnya *checklist* prasarana sebelum hari pelaksanaan.

---

## 6. Batasan Data & Catatan Teknis

1. Seluruh angka berasal dari **data sintetis** (`seed=42`) periode Jan 2025 â€“ Des 2026 (`320` event).
2. 18 template teks berulang di `feedbacks_clean.csv` bersifat simulasi dashboard/seeding, **bukan** korpus pelatihan NLP produksi (dataset feedback sentimen `data/sentiment/` disediakan terpisah).
3. Tidak ada uji kausalitas dunia nyata; selisih kecil antar-tema (`2,65 pp`) dan antar-kolaborator (`5,00 pp`) dipengaruhi variasi acak generator sintetis.

---

## 7. Checklist Acceptance Criteria (`5.3.2.md` Â§11 â€” 14 Butir)

| No | Kriteria Penerimaan (`5.3.2.md` Â§11) | Bukti Pengukuran Aktual | Status |
|:--:|---|---|---|
| 1 | Membaca seluruh 4 CSV bersih v1.2.0 (`320`, `11.042`, `10.664`, `5.162`) | Terverifikasi pada `data_quality_check_summary.csv` | PASS |
| 2 | Pemeriksaan kualitas awal & validasi join anti-duplikasi | Pre-agregasi per `event_id`; `event_level_metrics.csv` tepat `320` baris unik | PASS |
| 3 | Mengidentifikasi & memverifikasi 0 event `hadir > pendaftar` | `hadir_gt_pendaftar_after_join == 0` | PASS |
| 4 | Perhitungan 5 metrik resmi menggunakan rasio `0â€“1` (4 desimal) | `0.9186`, `0.8086`, `0.7340`, `0.1914`, `0.8284` cocok Sprint 1 | PASS |
| 5 | Membedakan eksplisit metode pooled aggregate vs event-level mean | Disajikan berdampingan di `overall_metrics_summary.csv` & Â§3 | PASS |
| 6 | Pengecualian eksplisit `cancelled` (`attendance_rate`) & `unclassified` (`positive_feedback_rate`) | Terverifikasi `10.911` non-cancelled reg & `4.982` classified fdb | PASS |
| 7 | Menjawab seluruh 18 sub-pertanyaan bisnis Kelompok Aâ€“D | Terjawab faktual pada Â§4 (Kelompok A1â€“A6, B1â€“B4, C1â€“C4, D1â€“D4) | PASS |
| 8 | Analisis komparasi `javara_store_kemang` vs `partner_location` lengkap | Tersimpan di `location_comparison.csv` & Grafik 01/05 | PASS |
| 9 | Analisis sentimen per `theme` & `collaborator` (termasuk kecukupan sampel `n`) | Tersimpan di `feedback_by_theme.csv` & `feedback_by_collaborator.csv` | PASS |
| 10 | Menghasilkan minimal 8 visualisasi PNG berkualitas & terbaca jelas | 8 file PNG (`180 DPI`, ukuran >10 KB, judul + `n` + label jelas) | PASS |
| 11 | Notebook `.ipynb` valid dan benar-benar tereksekusi dengan output nyata | 7 sel kode `eda-business-analysis.ipynb` tereksekusi nyata (`exit 0`) | PASS |
| 12 | Skrip `scripts/run_eda_analysis.py` deterministik & mendukung mode drop-in/argumen | Mendukung `data/clean/` & `--data-dir` / `--out-dir` | PASS |
| 13 | Transparansi penuh batasan data sintetis & 18 template teks feedback | Dicantumkan di banner, Â§2, Â§4.D, Â§6, & notebook | PASS |
| 14 | Penyelarasan struktur path v1.2.0 (`scripts/`, `notebooks/`, `outputs/eda/`, `docs/reports/`) | 100% mengikuti konvensi repositori `javara-events-data` | PASS |
