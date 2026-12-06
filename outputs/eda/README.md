# Manifest Artefak Exploratory Data Analysis (`outputs/eda/` — WBS 5.3.2)

Direktori ini menyimpan seluruh keluaran tabular (`6` CSV) dan visual (`8` grafik PNG beresolusi `180 DPI`) dari analisis eksplorasi dan evaluasi pertanyaan bisnis pada **WBS 5.3.2**, merujuk pada kontrak data v1.2.0 dan spesifikasi WBS 5.3.1 ([`docs/data-science/business-questions-and-metrics.md`](../../docs/data-science/business-questions-and-metrics.md)).

> [!IMPORTANT]
> **Pernyataan Data Sintetis (WBS 12.2.3):** Seluruh angka, tabel, dan grafik pada direktori ini diturunkan dari dataset bersih sintetis (`data/clean/*.csv`, `seed=42`) dan tidak mencerminkan kondisi operasional riil mitra UMKM Javara.

---

## 1. Daftar Grafik (`outputs/eda/figures/` — 8 PNG)

| No | Berkas Grafik | Kelompok Pertanyaan Bisnis (WBS 5.3.1) | Ringkasan Informasi yang Disajikan |
|:--:|---|---|---|
| 1 | [`01_event_distribution_by_location.png`](figures/01_event_distribution_by_location.png) | **Kelompok B** (`B1`) | Distribusi jumlah & proporsi 320 event antar lokasi (`javara_store_kemang` 214 vs `partner_location` 106) beserta jumlah *completed*. |
| 2 | [`02_target_vs_registrations.png`](figures/02_target_vs_registrations.png) | **Kelompok A & C** (`A2`, `C1`) | Perbandingan total target kapasitas (`12.020`) vs total pendaftar (`11.042`) pada masing-masing 5 tema event. |
| 3 | [`03_registrations_vs_attendances.png`](figures/03_registrations_vs_attendances.png) | **Kelompok A & C** (`A3`, `C1`) | Perbandingan total pendaftar non-`cancelled` (`10.911`) vs kehadiran aktual (`8.823`) per tema event. |
| 4 | [`04_fill_and_achievement_rate.png`](figures/04_fill_and_achievement_rate.png) | **Kelompok A & C** (`A2`, `A4`) | Perbandingan *fill rate* vs *achievement rate* (`%`) antar 5 tema beserta acuan garis *pooled* (`91,86%` dan `73,40%`). |
| 5 | [`05_kemang_vs_partner_comparison.png`](figures/05_kemang_vs_partner_comparison.png) | **Kelompok B** (`B2`, `B3`, `B4`) | Komparasi dua panel Kemang vs Lokasi Mitra: rata-rata pendaftar/hadir per event serta seluruh 5 rasio metrik kinerja. |
| 6 | [`06_feedback_by_theme.png`](figures/06_feedback_by_theme.png) | **Kelompok C** (`C2`, `C3`) | Volume ulasan positif/negatif/terklasifikasi dan persentase *positive feedback rate* pada 5 tema (`shop`, `learn`, `eat`, `artisan_collab`, `workshop_tasting`). |
| 7 | [`07_feedback_by_collaborator.png`](figures/07_feedback_by_collaborator.png) | **Kelompok D** (`D1`–`D4`) | Perbandingan `positive_feedback_rate` dan volume sampel `n` di seluruh 11 kelompok kolaborator/mandiri. |
| 8 | [`08_performance_metrics_distribution.png`](figures/08_performance_metrics_distribution.png) | **Kelompok A** (`A5`) | Histogram distribusi tingkat event beserta *mean* dan *median* untuk keempat rasio metrik performa utama. |

---

## 2. Daftar Tabel Agregasi (`outputs/eda/tables/` — 6 CSV, UTF-8 LF)

| No | Berkas Tabel | Kelompok Pertanyaan Bisnis | Deskripsi & Granularitas |
|:--:|---|---|---|
| 1 | [`data_quality_check_summary.csv`](tables/data_quality_check_summary.csv) | **Audit Pra-EDA** | 12 pemeriksaan integritas skema, PK/FK, anti-join duplikasi, `hadir <= pendaftar`, dan 180 ulasan `unclassified`. |
| 2 | [`overall_metrics_summary.csv`](tables/overall_metrics_summary.csv) | **Kelompok A** (`A1`–`A6`) | Rekap 5 metrik resmi (rasio `0–1`, 4 desimal): *pooled aggregate* (`0.9186`, `0.8086`, `0.7340`, `0.1914`, `0.8284`) vs statistik tingkat event. |
| 3 | [`event_level_metrics.csv`](tables/event_level_metrics.csv) | **Kelompok A–D** | Tabel agregasi datar per `event_id` (tepat `320` baris unik $\times 25$ kolom) tanpa duplikasi join. |
| 4 | [`location_comparison.csv`](tables/location_comparison.csv) | **Kelompok B** (`B1`–`B4`) | Ringkasan metrik teragregasi menurut `location_type` (`javara_store_kemang` vs `partner_location`). |
| 5 | [`feedback_by_theme.csv`](tables/feedback_by_theme.csv) | **Kelompok C** (`C1`–`C3`) | Ringkasan performa dan distribusi sentimen menurut 5 kategori `theme`. |
| 6 | [`feedback_by_collaborator.csv`](tables/feedback_by_collaborator.csv) | **Kelompok D** (`D1`–`D4`) | Ringkasan sentimen, keterisian, dan catatan kecukupan sampel `n` per kelompok kolaborator. |

---

## 3. Cara Regenerasi

Seluruh 8 grafik dan 6 tabel di atas dihasilkan secara deterministik dari `data/clean/*.csv`:

```bash
python scripts/run_eda_analysis.py
```

Alternatif melalui notebook interaktif (jalankan dari root repositori `javara-events-data/`): [`notebooks/5.3.2-eda-business-analysis.ipynb`](../../notebooks/5.3.2-eda-business-analysis.ipynb). Lihat laporan analisis lengkap pada [`docs/reports/5.3.2-eda-business-analysis.md`](../../docs/reports/5.3.2-eda-business-analysis.md).
