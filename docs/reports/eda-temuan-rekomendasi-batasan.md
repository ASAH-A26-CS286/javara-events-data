# Temuan, rekomendasi, dan batasan EDA

**PIC formal:** Zaky. **Konteks:** deliverable usulan untuk review `javara-events-data`. Dasar: EDA (`docs/reports/eda-business-analysis.md`) dan data bersih sintetis, bukan data operasional peserta Javara. Angka berikut adalah deskripsi hasil simulasi, bukan pengukuran layanan atau dampak intervensi nyata.

## Pertanyaan bisnis dan metode

Analisis menjawab bagaimana keterisian, kehadiran dan feedback berbeda menurut event, lokasi, tema, dan kelompok kolaborator. Angka pooled dihitung sebagai jumlah pembilang dibagi jumlah penyebut, bukan rata-rata persentase per event. Sumber utama `docs/reports/eda-business-analysis.md` §2–4; tabel `outputs/eda/tables/`. Dataset berisi 320 event, 11.042 pendaftaran, 10.664 rekaman presensi (8.823 hadir, 1.841 tidak hadir), dan 5.162 feedback. Rekaman presensi tidak identik dengan jumlah hadir.

## Temuan, interpretasi dan rekomendasi

### 1. Keterisian dan kehadiran

- **Fakta simulasi:** pooled fill rate 91,86% (11.042/12.020); attendance rate 80,86% (8.823/10.911 pendaftaran pada event non-cancelled); achievement rate 73,40% (8.823/12.020). No-show rate pada definisi laporan adalah 19,14% (= 1 − attendance rate). Sumber: EDA §3–4.A dan `overall_metrics_summary.csv`.
- **Interpretasi:** pada simulasi, jumlah hadir lebih kecil daripada jumlah pendaftar dan target agregat. Penyebut serta cakupan status berbeda; angka-angka ini tidak sendirinya menunjukkan penyebab selisih.
- **Rekomendasi:** ketika data riil dan izin tersedia, ukur pendaftaran→hadir per status event dan teliti alasan ketidakhadiran. Uji pengingat H-1 sebagai hipotesis dengan rancangan pembanding yang layak; jangan mengklaim pengingat telah berjalan atau efektif.

### 2. Kapasitas dan pemesanan

- **Fakta simulasi:** 115 dari 320 event memiliki `fill_rate > 1`; 19 memiliki `achievement_rate >= 1`. Sumber: EDA §4.A dan `event_level_metrics.csv`.
- **Interpretasi:** keduanya adalah hitungan dengan ambang dan penyebut berbeda. Hitungan agregat tersebut tidak membuktikan hubungan sebab-akibat antara overbooking, no-show, atau keselamatan ruang.
- **Rekomendasi:** validasi aturan kapasitas dan definisi metrik pada data nyata; jika digunakan untuk operasional, review kebutuhan daftar tunggu dan batas kapasitas bersama pemilik event.

### 3. Perbandingan lokasi

- **Fakta simulasi:** 214 event Kemang dan 106 lokasi mitra. Attendance pooled Kemang 79,50% dibanding lokasi mitra 83,64% (selisih 4,14 poin persentase). No-show masing-masing 20,50% dan 16,36%. Sumber: EDA §4.B dan `location_comparison.csv`.
- **Interpretasi:** perbedaan merupakan pola deskriptif sintetis. Tidak ada uji signifikansi atau penyesuaian terhadap tema, status, waktu, kapasitas, dan faktor lain; tidak dapat ditafsirkan sebagai keunggulan lokasi nyata.
- **Rekomendasi:** bila data nyata tersedia, bandingkan lokasi dengan definisi status dan periode yang sama serta laporkan ukuran sampel dan faktor pembaur sebelum mengambil keputusan lokasi.

### 4. Tema dan feedback

- **Fakta simulasi:** `shop` memiliki feedback positif 84,23% (545/647 terklasifikasi), sedangkan `workshop_tasting` 81,58% (1.098/1.346 terklasifikasi); selisih 2,65 poin persentase. Pada simulasi `workshop_tasting` memiliki fill rate 95,13% dan achievement rate 79,68%. Sumber: EDA §4.C dan `feedback_by_theme.csv`.
- **Interpretasi:** dalam data ini, tingginya keterisian tidak otomatis disertai rasio feedback positif tertinggi. Ini bukan bukti hubungan kausal atau kepuasan peserta nyata; 18 template feedback dipakai berulang.
- **Rekomendasi:** gunakan perbedaan sebagai contoh kebutuhan dashboard untuk melihat performa dan feedback berdampingan. Kumpulkan dan tinjau feedback nyata secara sah sebelum memutuskan perubahan materi, audio, ruang, parkir, atau penyelenggaraan. Contoh keluhan pada EDA adalah teks simulasi, bukan keluhan nyata.

### 5. Perbandingan kolaborator

- **Fakta simulasi:** kelompok mandiri mencakup 86 event dan 1.311 feedback terklasifikasi; kelompok kolaborator mencakup 234 event dan 3.671 feedback terklasifikasi. Rasio kelompok kolaborator pada tabel berkisar 80,40%–85,40%. Sumber: EDA §4.D dan `feedback_by_collaborator.csv`.
- **Interpretasi:** peringkat dan selisih sekitar 5 poin persentase berasal dari simulasi dan template berulang. Banyaknya baris tidak membuktikan banyak pendapat independen atau performa mitra sebenarnya.
- **Rekomendasi:** jangan gunakan peringkat sintetis untuk menilai mitra nyata. Jika nanti dilakukan perbandingan, gunakan data nyata yang memadai, jelaskan ukuran sampel dan batasannya, serta review dengan pemilik bisnis.

## Definisi feedback yang perlu diputuskan

EDA dan `contracts/DATA_CONTRACT.md` §3.3 menghitung positif dibagi feedback **terklasifikasi**: 4.127/(5.162−180) = **82,84%**. Definisi di `docs/data-science/business-questions-and-metrics.md` §4.5 menyebut positif dibagi **seluruh feedback**: 4.127/5.162 = **79,95%**. Kontrak API §3.1 juga mengecualikan unclassified, tetapi klausul bersangkutan ditandai usulan v1.1 di dokumen baseline. Kedua angka menggunakan data yang sama dengan penyebut berbeda; ini bukan koreksi angka EDA. Minta keputusan pemilik metrik/PM dan sinkronisasi dokumen sebelum menggunakan angka lintas sistem. Laporkan 180 unclassified (3,49% dari seluruh feedback) secara terpisah; jangan menganggapnya negatif.

## Batasan dan tindak lanjut validasi

1. Data dibangkitkan sintetis berdasarkan asumsi tim (`seed=42` menurut laporan EDA), bukan hasil observasi peserta/pelanggan nyata; periode sintetis Jan 2025–Des 2026 tidak menunjukkan aktivitas aktual.
2. Feedback 5.162 baris berasal dari 18 teks unik berulang; label simulasi dan proporsi sentimen tidak membuktikan kualitas model atau persepsi peserta. Dataset pelatihan sentimen (`data/sentiment/`) adalah artefak terpisah.
3. Tidak ada validasi eksternal independen, uji generalisasi atau pengukuran dampak intervensi pada data nyata yang dibuktikan oleh artefak ini. Perbedaan antar kelompok bersifat deskriptif, bukan kausal atau inferensi statistik.
4. Dataset bersih mencerminkan aturan cleaning, imputasi, pembatasan relasi dan status event; hasil bergantung pada aturan tersebut. Beberapa event belum selesai atau dibatalkan sehingga definisi penyebut pooled dan rata-rata per event harus dibaca bersama EDA §3 dan laporan cleaning.
5. Hasil tersimpan pada notebook bukan bukti pengujian ulang atau integrasi API/dashboard aktif. Dalam penyerahan, review metodologi, definisi, kesesuaian versi dan data nyata sebelum pemakaian untuk keputusan operasional.

## Sumber

- `docs/reports/eda-business-analysis.md` §2–6 dan `notebooks/eda-business-analysis.ipynb`.
- `outputs/eda/tables/overall_metrics_summary.csv`, `event_level_metrics.csv`, `location_comparison.csv`, `feedback_by_theme.csv`, dan `feedback_by_collaborator.csv`.
- `data/clean/events_clean.csv`, `registrations_clean.csv`, `attendances_clean.csv`, `feedbacks_clean.csv`; `docs/reports/DATA_CLEANING_REPORT.md`.
- `contracts/DATA_CONTRACT.md` §3.3 dan `docs/data-science/business-questions-and-metrics.md` §4.5; kontrak API berada di repository PM.