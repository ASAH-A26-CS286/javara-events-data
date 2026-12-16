# Keterbatasan Sistem, Data, dan Rekomendasi Pengembangan

Dokumen ini merangkum batasan teknis dan analitik seluruh artefak Data Science pada repositori `javara-events-data` beserta rekomendasi pengembangan bertahap untuk tim **A26-CS286** dan mitra **Javara**.

---

## 1. Keterbatasan Data dan Validitas Eksternal

1. **Seluruh Dataset Operasional Bersifat Sintetis:**
   Dataset 4 entitas (`320` event bersih, `11.042` pendaftar, `10.664` catatan kehadiran, dan `5.162` ulasan di `data/clean/`) dibangkitkan secara deterministik (`seed=42`) menggunakan asumsi internal tim. Angka seperti `fill_rate = 0.9186`, `attendance_rate = 0.8086`, `achievement_rate = 0.7340`, `no_show_rate = 0.1914`, `positive_feedback_rate = 0.8284`, `115` event *overbooking*, maupun selisih antara `javara_store_kemang` (`214` event) dan `partner_location` (`106` event) **tidak dapat ditafsirkan sebagai performa historis nyata UMKM Javara**.
2. **Keterbatasan Variasi Template pada Analitik Kolaborator:**
   Pada `feedbacks_clean.csv`, teks ulasan diturunkan dari 18 template sehingga perbedaan `positive_feedback_rate` antar-kolaborator berada pada rentang sempit `80,40%–85,40%` dan tidak layak dipakai menilai kinerja mitra sebenarnya.
3. **Belum Tersedianya Holdout Peserta Nyata:**
   Dataset NLP (`600` ujaran intent dan `400` ulasan sentimen) juga bersifat sintetis. Berkas `data/sentiment/feedback_test.csv` (`80` baris, `20` klaster) merupakan split historis yang sengaja tidak digunakan untuk seleksi model lanjutan agar evaluasi tetap adil; pengujian terhadap umpan balik peserta acara Javara yang sesungguhnya belum dilakukan.

---

## 2. Keterbatasan Pemodelan Sentimen dan Kontrak Biner

1. **Kontrak Biner Belum Menampung Kelas `neutral` / Campuran:**
   Endpoint `POST /predict-sentiment` saat ini hanya mengembalikan `positive` atau `negative` (`unclassified` hanya muncul saat backfill/null). Pada benchmark 5 kandidat di atas `feedback_train.csv` (`n = 320`, 5-fold `StratifiedGroupKFold`), ketika model zero-shot 3-kelas dijalankan dalam mode argmax mentah, **`117/320` (`36,56%`)** ulasan pada `0xrsydn/nuansa-base` dan **`115/320` (`35,94%`)** ulasan pada `0xrsydn/nuansa-large` jatuh ke kelas `neutral` — terutama pada kalimat bergaya `implicit` atau deskriptif tanpa kata sifat pujian eksplisit.
2. **Kelemahan Model Klasik pada Negasi & Kalimat Implisit:**
   Model TF-IDF + Logistic Regression hanya mencapai Macro F1 CV `0.6650` (Baseline PR #6) hingga `0.6865` (Varian PR #20; McNemar `p = 0.2649`, tidak signifikan secara statistik), dengan performa rendah pada slice negasi (`0.5490` dan `0.4755`) serta gaya `formal`/`implicit`.
3. **Confidence Belum Terkalibrasi & Keterbatasan Validasi Manual:**
   Skor probabilitas `confidence` dari softmax/logistic regression belum melalui kalibrasi probabilitas (Platt scaling atau *temperature scaling*), sehingga tidak dapat diperlakukan langsung sebagai probabilitas empiris yang terkalibrasi. Audit manual `40` sampel sintetis (`20` positif / `20` negatif sumber) oleh 2 penilai (`Krisna` & `Zaky`) telah **selesai** dengan kesepakatan `40/40` (`kappa = 1.0000`), konsensus biner cocok `39/39` (`100%`), dan `1` kasus `MV-012` disepakati `needs_review` (`ambiguous`, sumber `negative`/`implicit`/`overall_experience`). Namun salah satu penilai (`Zaky`) memiliki *partial prior exposure* terhadap beberapa contoh teks pada pembahasan dataset sebelumnya, dan hasil tersebut hanya berlaku untuk sampel sintetis (`n=40`), belum data peserta nyata.

---

## 3. Keterbatasan Infrastruktur dan Operasional

1. **Kapasitas Memori Cloud Run (`1 vCPU (1000m)`, `512 MiB` RAM):**
   Layanan `javara-events-ai` saat ini dikonfigurasi pada `1 vCPU (1000m)`, `512 MiB` RAM, `concurrency 80` request per instance, dan `timeout 300 detik`. Model transformer (`IndoBERT` / `Nuansa`) baru pada tahap benchmark eksperimental dan **belum live di Cloud Run** (kapasitas dapat di-upgrade apabila di masa depan dilakukan migrasi ke model transformer). Profil pengukuran CPU menunjukkan bahwa kandidat transformer memiliki jejak disk dan memori jauh melampaui batas tersebut:
   - `indobenchmark/indobert-base-p1`: `475.41 MB` disk, `rss_after_mb = 2218.12 MB`, CPU latency `261.11 ms` (`batch=1` p50).
   - `0xrsydn/nuansa-base`: `422.48 MB` disk, `rss_after_mb = 2567.11 MB`, CPU latency `111.68 ms` (`batch=1` p50).
   - `0xrsydn/nuansa-large`: `1279.20 MB` disk, `rss_after_mb = 3552.87 MB`, CPU latency `464.46 ms` (`batch=1` p50).
   Pengukuran `delta_ram_rss_mb` *in-process* merupakan batas bawah (*lower bound*) akibat penggunaan ulang memori allocator Python, sehingga menjalankan model transformer pada `512 MiB` RAM akan menyebabkan kegagalan *Out-of-Memory* (OOM).
2. **Sinkronisasi Dependensi & Verifikasi Live:**
   Branch `main` pada `javara-events-ai` (`9df17aa`) telah menggabungkan PR `#20` (`FeatureUnion + LogReg C=0.5`, CV Macro F1 `0.6865`) dengan `scikit-learn>=1.9.1,<1.10` (`uv.lock = 1.9.1`) dan inisialisasi `lifespan` aktif untuk `/health`. Meski integrasi kode AI sudah tergabung di `main`, verifikasi end-to-end live bersama BE–FE termasuk pencocokan angka live dashboard `/admin/dashboard` masih menunggu sinkronisasi kredensial admin.

---

## 4. Keterbatasan Knowledge Base dan Privasi Data Nyata

1. **Verifikasi Konten Knowledge Base:**
   Dokumen di `data/knowledge-base/public/` bersumber dari halaman publik resmi Javara yang diakses pada `2026-12-05`, sedangkan `data/knowledge-base/dummy/event-faq.md` berisi skenario simulasi. Admin Javara wajib memverifikasi ulang seluruh jawaban FAQ sebelum chatbot dipakai oleh peserta publik.
2. **Kepatuhan Privasi Data Peserta Nyata (PII):**
   Saat sistem mulai merekam data peserta asli, seluruh informasi identitas pribadi (nama lengkap, nomor telepon/WhatsApp, alamat email, dan akun Telegram) wajib disamarkan/dianonimkan sebelum data ulasan digunakan untuk pelabelan manual maupun pelatihan ulang model.

---

## 5. Rekomendasi Pengembangan Bertahap

### A. Jangka Pendek (Pra-Produksi)
1. **Tindak Lanjut Hasil Validasi Manual:** Gunakan temuan kasus ambigu `MV-012` sebagai dasar penentuan ambang `needs_review` saat meninjau ulasan peserta nyata.
2. **Uji End-to-End Live `/predict-sentiment` & Dashboard:** Lakukan verifikasi live antarlayanan BE–AI–FE termasuk pencocokan angka live `/admin/dashboard` segera setelah kredensial admin tersedia.
3. **Verifikasi Konten & Ganti Data Seed:** Minta tim operasional Javara memverifikasi FAQ pada knowledge base dan mengganti seluruh data seed sintetis sebelum peluncuran publik.

### B. Jangka Menengah (Pasca-Operasional Awal)
1. **Bangun Holdout Peserta Nyata (`200–500` Ulasan):** Kumpulkan ulasan asli peserta event Javara secara teranonimisasi, beri label oleh penilai manusia menggunakan pedoman anotasi validasi manual, dan jadikan set evaluasi independen pertama.
2. **Upgrade Model & Infrastruktur Cloud Run:** Jika anggaran cloud mengizinkan peningkatan memori ke `2–4 GiB` RAM (`2 vCPU`), migrasi model sentimen ke `indobenchmark/indobert-base-p1` (lisensi permisif `MIT`, OOF Macro F1 `0.8812`) berformat ONNX CPU agar performa negasi (`0.8487`) dan konteks bahasa Indonesia meningkat signifikan tanpa kendala lisensi *ShareAlike*.
3. **Kalibrasi & Penanganan Ambiguitas:** Terapkan kalibrasi probabilitas dan perluas kontrak API agar mendukung kelas `neutral` atau status `needs_review` saat `confidence` di bawah ambang batas.

### C. Jangka Panjang
1. **Pemantauan *Data Drift* & Retraining Terjadwal:** Pantau distribusi kelas prediksi dan tren ulasan negatif per tema event secara berkala, lalu jadwalkan pelatihan ulang model dengan pengayaan contoh negasi serta kalimat implisit nyata.
2. **Analitik Retensi & Efektivitas Kanal:** Kembangkan pelacakan peserta berulang (*repeat attendance*) dan efektivitas pengingat Telegram H-1 terhadap penurunan `no_show_rate` di lokasi Kemang maupun mitra.
