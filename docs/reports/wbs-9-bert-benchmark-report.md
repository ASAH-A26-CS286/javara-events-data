# Laporan Benchmark 5 Kandidat Model Sentimen (WBS 9.1.2 & 9.1.3)

## 1. Ringkasan Eksekutif & Protokol Eksperimen
Eksperimen ini membandingkan **5 kandidat model klasifikasi sentimen** Bahasa Indonesia secara adil dan bebas kebocoran data di atas **`feedback_train.csv`** (`320` baris, `80` klaster `cluster_id` unik, seimbang `160` `positive` / `160` `negative`, `0` missing values, `0` duplikat teks, `0` baris emoji).

**Aturan Protokol Terkunci:**
1. Validasi silang seragam **`StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42)`** berdasarkan `cluster_id` (`0` overlap klaster dan `0` overlap teks eksak pada seluruh 5 fold).
2. **`feedback_test.csv`** (`80` baris, SHA-256 `be1d0a276c4363f92831f1d90c7a357187215006d586e522c43695a79b04699a`) **sama sekali tidak dimuat, tidak dipakai melatih, tidak dipakai tuning, dan tidak dipakai memilih kandidat**.
3. Fine-tuning transformer (`cand3_indobert_base_p1`) memakai hiperparameter tetap (`epochs=4`, `lr=2e-5`, `batch_size=16`, `max_length=128`, `weight_decay=0.01`, `warmup_steps` eksplisit, `load_best_model_at_end=False`, `eval_strategy="no"`) tanpa menyentuh fold validasi untuk pemilihan epoch.
4. Model 3-kelas zero-shot (`nuansa-base` dan `nuansa-large`) dievaluasi secara konsisten lewat masking logit biner `[negative, positive]` menjadi probabilitas 2 kelas, sekaligus mencatat jumlah prediksi top-1 yang jatuh ke kelas `neutral`.
5. Profil *deployment* diukur pada **`device="cpu"`** untuk mencerminkan target layanan Cloud Run non-GPU.

**Provenance Dataset Sumber (`00_raw_sources/`):**
- `feedback_full.csv`: `c3c91f546d7328cd2adbd891065d688e0171a7518f364603b73f245e204089b3`
- `feedback_train.csv`: `df8ca36000f77913b3449dcb1ff6ffb4f2c03a5939cb0874bb480179a9e02e79`
- `feedback_test.csv` (arsip non-eval): `be1d0a276c4363f92831f1d90c7a357187215006d586e522c43695a79b04699a`

**Lingkungan Eksekusi Benchmark (Google Colab):**
- `Python: 3.13.18`
- `PyTorch: 2.14.1+cu130`
- `Transformers: 5.27.1`
- `scikit-learn: 1.10.0`
- `SciPy: 1.18.1`
- `CUDA available: True`
- `GPU: Tesla T4`
- `VRAM (GB): 14.56`
- `CPU count: 2`
- `System RAM (GB): 12.67`

## 2. Provenance & Lisensi Kandidat Model

| Kandidat | Model ID | HF Revision SHA | Lisensi | Sumber Lisensi |
| --- | --- | --- | --- | --- |
| Candidate 1 (PR #6) | `tfidf-logreg-pr6-baseline` | N/A (dilatih lokal) | `Internal (from scratch)` | Internal repo |
| Candidate 2 (PR #20) | `tfidf-featureunion-logreg-pr20` | N/A (dilatih lokal) | `Internal (from scratch)` | Internal repo |
| Candidate 3 (Fine-Tuned) | `indobenchmark/indobert-base-p1` | `c2cd0b51ddce6580eb35263b39b0a1e5fb0a39e2` | `mit` | `hf_card_data` |
| Candidate 4 (Zero-Shot) | `0xrsydn/nuansa-base` | `66f8673426f2d3375b5dd76eca32d95b8f59b7bd` | `cc-by-sa-4.0` | `hf_card_data` |
| Candidate 5 (Zero-Shot) | `0xrsydn/nuansa-large` | `520f21a378a9a95ec97ee7a8a37bbce88a24c802` | `cc-by-sa-4.0` | `hf_card_data` |

## 3. Hasil Perbandingan Performa Utama (5-Fold `StratifiedGroupKFold`)

| Kandidat | Lisensi | Fold Macro F1 (Mean ± Std) | OOF Macro F1 | OOF Accuracy | Neg Recall | Pos Recall | CM `[[TN,FP],[FN,TP]]` | Delta F1 vs PR #6 (95% CI) | Exact McNemar `p` vs PR #6 |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- | --- | --- |
| Candidate 1: Baseline PR #6 (TF-IDF + LogReg C=0.1) | `Internal (from scratch)` | `0.6650` ± `0.0527` | `0.6656` | `0.6656` | `0.6750` | `0.6562` | `[[108, 52], [55, 105]]` | Baseline | 1.0000 |
| Candidate 2: Variant PR #20 (FeatureUnion + LogReg C=0.5) | `Internal (from scratch)` | `0.6865` ± `0.0518` | `0.6875` | `0.6875` | `0.6937` | `0.6813` | `[[111, 49], [51, 109]]` | +0.0213 [-0.0096, 0.0534] | 0.264931 |
| Candidate 3: Fine-Tuned indobenchmark/indobert-base-p1 | `mit` | `0.8806` ± `0.0693` | `0.8812` | `0.8812` | `0.9062` | `0.8562` | `[[145, 15], [23, 137]]` | +0.2152 [0.1587, 0.2720] | < 0.0001 (1.54e-12) |
| Candidate 4: Zero-Shot 0xrsydn/nuansa-base | `cc-by-sa-4.0` | `0.8806` ± `0.0346` | `0.8807` | `0.8812` | `0.9500` | `0.8125` | `[[152, 8], [30, 130]]` | +0.2144 [0.1526, 0.2712] | < 0.0001 (4.95e-12) |
| Candidate 5: Zero-Shot 0xrsydn/nuansa-large | `cc-by-sa-4.0` | `0.9312` ± `0.0377` | `0.9312` | `0.9313` | `0.9500` | `0.9125` | `[[152, 8], [14, 146]]` | +0.2654 [0.2062, 0.3231] | < 0.0001 (6.13e-17) |

*Catatan presisi penuh `oof_accuracy` pada JSON primer: Candidate 1 `0.665625`, Candidate 2 `0.6875`, Candidate 3 `0.88125`, Candidate 4 `0.88125`, Candidate 5 `0.93125`. Nilai McNemar exact untuk Candidate 3 (`n01=85, n10=16`), Candidate 4 (`n01=87, n10=18`), dan Candidate 5 (`n01=99, n10=14`) berada jauh di bawah `0.0001` (dibulatkan `0.0` pada 6 angka desimal di JSON).*

### Rincian Macro F1 Per Fold

| Kandidat | Fold 0 | Fold 1 | Fold 2 | Fold 3 | Fold 4 | Mean | Std |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Candidate 1: Baseline PR #6 (TF-IDF + LogReg C=0.1) | `0.6712` | `0.6384` | `0.6872` | `0.5938` | `0.7343` | `0.6650` | `0.0527` |
| Candidate 2: Variant PR #20 (FeatureUnion + LogReg C=0.5) | `0.7013` | `0.6699` | `0.7025` | `0.6093` | `0.7498` | `0.6865` | `0.0518` |
| Candidate 3: Fine-Tuned indobenchmark/indobert-base-p1 | `0.9054` | `0.9687` | `0.8904` | `0.7793` | `0.8591` | `0.8806` | `0.0693` |
| Candidate 4: Zero-Shot 0xrsydn/nuansa-base | `0.9217` | `0.8904` | `0.8271` | `0.8739` | `0.8900` | `0.8806` | `0.0346` |
| Candidate 5: Zero-Shot 0xrsydn/nuansa-large | `0.9531` | `0.9688` | `0.8906` | `0.8904` | `0.9531` | `0.9312` | `0.0377` |

**Temuan Utama Kinerja:**
1. Kedua kandidat TF-IDF + Logistic Regression (`PR #6` = `0.6650` dan `PR #20` = `0.6865`) tertinggal ~`0.20–0.27` Macro F1 dibanding model transformer, dengan perbedaan antar keduanya tidak signifikan (`p = 0.2649`).
2. **`0xrsydn/nuansa-large` (Zero-Shot)** mencatat performa tertinggi pada seluruh metrik OOF (`Macro F1 = 0.9312`, `Accuracy = 0.9313`, `Fold Mean = 0.9312 ± 0.0377`, peningkatan `+0.2654` atas PR `#6`, `95% CI: [0.2062, 0.3231]`, exact McNemar `< 0.0001 (6.13e-17)`).
3. **`indobenchmark/indobert-base-p1` (Fine-Tuned 4 epoch)** dan **`0xrsydn/nuansa-base` (Zero-Shot)** memiliki performa OOF yang hampir identik (`0.8812` vs `0.8807` OOF Macro F1; sama-sama `0.8812` OOF Accuracy), dengan `nuansa-base` memiliki deviasi antar-fold hampir dua kali lebih kecil (`std = 0.0346` vs `0.0693`) dan `neg_recall` lebih tinggi (`0.9500` vs `0.9062`), sementara `indobert-base-p1` memiliki `pos_recall` lebih baik (`0.8562` vs `0.8125`).

## 4. Analisis Kesalahan & Diagnostik Slice (`feedback_train.csv`)
Berdasarkan `train_data_profile.json`, terdapat ketimpangan distribusi leksikal alami pada data latih:
- Kata negasi (`tidak/bukan/belum/kurang/jangan/gak/ga/nggak/tak`): `36` baris `negative` vs `10` baris `positive` (total `46` baris).
- Topik `teh`: `7` baris `positive` vs `0` baris `negative` (`7` baris total).
- Topik `petugas`: `8` baris `negative` vs `0` baris `positive` (`8` baris total).

| Kandidat | Slice Negasi `n=46` F1 (Acc) | Slice `implicit` `n=80` F1 (Acc) | Slice `formal` `n=80` F1 | Slice `informal` `n=80` F1 | Slice `typo_slang` `n=80` F1 | Topic `teh` `n=7` F1 (Acc) | Topic `petugas` `n=8` F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Candidate 1: Baseline PR #6 (TF-IDF + LogReg C=0.1) | `0.5490` (`0.6522`) | `0.6444` (`0.6500`) | `0.5707` | `0.6742` | `0.7579` | `0.4615` (`0.8571`) | `1.0000` |
| Candidate 2: Variant PR #20 (FeatureUnion + LogReg C=0.5) | `0.4755` (`0.6304`) | `0.6347` (`0.6375`) | `0.6110` | `0.6871` | `0.8111` | `0.4615` (`0.8571`) | `1.0000` |
| Candidate 3: Fine-Tuned indobenchmark/indobert-base-p1 | `0.8487` (`0.9130`) | `0.7616` (`0.7625`) | `0.9624` | `0.8997` | `0.8999` | `0.4615` (`0.8571`) | `1.0000` |
| Candidate 4: Zero-Shot 0xrsydn/nuansa-base | `0.8083` (`0.8696`) | `0.6953` (`0.7125`) | `0.9246` | `0.9499` | `0.9373` | `0.4167` (`0.7143`) | `1.0000` |
| Candidate 5: Zero-Shot 0xrsydn/nuansa-large | `0.9130` (`0.9348`) | `0.8373` (`0.8375`) | `0.9750` | `0.9750` | `0.9374` | `0.4615` (`0.8571`) | `1.0000` |

**Observasi Diagnostik Penting:**
1. **Kelemahan Utama Tetap pada Kalimat Implisit (`style=implicit`):** Seluruh model mencatat skor terendah pada gaya `implicit` (ulasan positif yang diceritakan lewat perilaku/detail observasi tanpa kata sifat pujian eksplisit). Pada `cand3_indobert_base_p1` dan `cand5_nuansa_large_zs`, mayoritas error adalah *false negative* pada kalimat `implicit`:
   - Contoh error `cand3_indobert_base_p1`:
  - `SFB-0004` (`implicit`, true=`positive`, pred=`negative`): "Dua jam meramu daun teh kering dan sereh wangi berlalu tanpa sempat melirik jam tangan."
  - `SFB-0024` (`implicit`, true=`positive`, pred=`negative`): "Teman kantor saya yang biasanya menghindari jamu ikut menghabiskan dua gelas dingin racikan sore tadi."
  - `SFB-0032` (`implicit`, true=`positive`, pred=`negative`): "Kertas resep yang dibagikan masih saya jepit di kulkas karena takaran ragi per kilogram kedelainya tertulis rinci."
  - `SFB-0034` (`informal`, true=`positive`, pred=`negative`): "Baru paham beda garam Kusamba di masakan."
  - `SFB-0064` (`implicit`, true=`positive`, pred=`negative`): "Seluruh ruangan terdiam menyimak ketika Pak Darno menceritakan bagaimana hama tikus diatasi tanpa pestisida kimia."
   - Contoh error `cand5_nuansa_large_zs`:
  - `SFB-0004` (`implicit`, true=`positive`, pred=`negative`): "Dua jam meramu daun teh kering dan sereh wangi berlalu tanpa sempat melirik jam tangan."
  - `SFB-0032` (`implicit`, true=`positive`, pred=`negative`): "Kertas resep yang dibagikan masih saya jepit di kulkas karena takaran ragi per kilogram kedelainya tertulis rinci."
  - `SFB-0034` (`informal`, true=`positive`, pred=`negative`): "Baru paham beda garam Kusamba di masakan."
  - `SFB-0035` (`typo_slang`, true=`positive`, pred=`negative`): "materi bda garam kusamba sm grm biasa ngena bgt di logika masak"
  - `SFB-0056` (`implicit`, true=`positive`, pred=`negative`): "Saya langsung mematikan kompor lebih cepat saat menyeduh daun kelor setelah melihat grafik penurunan kadar vitamin pada suhu didih."
2. **Penanganan Negasi (`n = 46`):** Model TF-IDF bag-of-words gagal membedakan konteks negasi positif (mis. `"segar dan gak pahit"`) dengan Macro F1 `0.5490` (PR `#6`) dan `0.4755` (PR `#20`), sedangkan transformer kontekstual naik drastis ke `0.8487` (`indobert-base-p1`) dan `0.9130` (`nuansa-large`).
3. **Bias Leksikon Topik (`teh` & `petugas`):** Pada `topic_petugas_slice` (`8/8` negatif), seluruh model mendapat F1 `1.0000`. Pada `topic_teh_slice` (`7/7` positif), macro F1 terlihat rendah (`0.4615` atau `0.4167`) karena kelas negatif bernilai `0` pada slice tersebut sehingga `macro_f1` membagi `F1_pos / 2`; akurasi aktualnya `6/7` (`0.8571`) pada 4 model dan `5/7` (`0.7143`) pada `nuansa-base` (satu kalimat `SFB-0004` tentang daun teh salah diprediksi negatif oleh model transformer).
4. **Diagnostik Kelas `neutral` pada Model Nuansa (3-Kelas -> Masking 2-Kelas):**
   - Dalam mode argmax 3-kelas mentah (`id2label = {0: negative, 1: neutral, 2: positive}`), **`117/320` (`36.56%`)** teks pada `0xrsydn/nuansa-base` dan **`115/320` (`35.94%`)** teks pada `0xrsydn/nuansa-large` memiliki logit tertinggi pada kelas `neutral`.
   - Berkas `oof_predictions.csv` tidak menyimpan kolom argmax 3-kelas per baris, sehingga rincian sebaran `source_sentiment` untuk teks yang jatuh ke `neutral` tidak diekstrapolasi di laporan ini. Namun angka agregat >35% ini menegaskan bahwa sebagian kalimat informatif/implisit dalam data `feedback_train.csv` dinilai netral/deskriptif oleh model 3-kelas sebelum dipaksa ke klasifikasi biner `[negative, positive]`.

## 5. Profil Resource & Trade-Off Deployment CPU (Target Cloud Run)

| Kandidat | Parameter | Disk (MB) | Cold Start (s) | RSS Before (MB) | RSS After (MB) | Delta RSS (MB) | Batch=1 p50 (ms) | Batch=1 p95 (ms) | Batch=100 (ms) | Throughput (texts/s) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Candidate 1: Baseline PR #6 (TF-IDF + LogReg C=0.1) | `670` | `0.0191` | `0.006` | `974.82` | `974.82` | `0.0` | `1.566` | `1.742` | `4.049` | `24695.69` |
| Candidate 2: Variant PR #20 (FeatureUnion + LogReg C=0.5) | `7,584` | `0.1917` | `0.0541` | `980.41` | `980.41` | `0.0` | `3.763` | `6.662` | `32.619` | `3065.66` |
| Candidate 3: Fine-Tuned indobenchmark/indobert-base-p1 | `124,442,882` | `475.4124` | `0.8719` | `1879.29` | `2218.12` | `338.83` | `261.113` | `538.777` | `13649.78` | `7.33` |
| Candidate 4: Zero-Shot 0xrsydn/nuansa-base | `110,560,515` | `422.4826` | `0.3154` | `2236.02` | `2567.11` | `331.08` | `111.678` | `137.063` | `6609.301` | `15.13` |
| Candidate 5: Zero-Shot 0xrsydn/nuansa-large | `335,144,963` | `1279.1996` | `0.7972` | `2391.34` | `3552.87` | `1161.53` | `464.464` | `570.815` | `18733.8` | `5.34` |

*Catatan Pengukuran RAM: `delta_ram_rss_mb` in-process merupakan batas bawah (*lower bound*) karena alokasi ulang memori allocator proses Python; evaluasi kapasitas kontainer wajib membaca `disk_mb` dan `rss_after_mb` secara bersamaan (lihat field `rss_note` pada JSON primer).*

## 6. Rekomendasi Pemilihan Model Berdasarkan Skenario RAM Cloud Run
Mengacu pada keterbatasan skema kontrak API biner saat ini (`positive` / `negative`, tanpa kelas `neutral`), pemilihan model perlu disesuaikan dengan batas memori Cloud Run `javara-events-ai`:

1. **Skenario RAM Ketat (`512 MiB` – `1 GiB` Cloud Run, Zero Extra Dependencies):**
   - **Pilihan sementara:** `PR #6` (`tfidf-logreg-pr6-baseline`, `0.0191 MB` disk, `1.566 ms` p50) atau varian `PR #20` (`0.1917 MB` disk, `3.763 ms` p50).
   - **Trade-off:** Sangat ringan dan cepat, tetapi Macro F1 hanya `0.6650–0.6865` (tidak layak dipertahankan sebagai solusi jangka panjang setelah kebutuhan kualitas dinaikkan).
2. **Skenario RAM Menengah (`2 GiB` – `4 GiB` Cloud Run, Rekomendasi Seimbang Kualitas-Biaya):**
   - **Opsi A (`0xrsydn/nuansa-base`, Zero-Shot, `CC BY-SA 4.0`):** OOF Macro F1 **`0.8807`**, `std = 0.0346` paling stabil antar fold, `neg_recall = 0.9500`, disk `422.4826 MB`, cold start `0.3154 s`, latency p50 **`111.678 ms`** (`15.13 texts/s`). **Kewajiban lisensi:** `CC BY-SA 4.0` mewajibkan atribusi dan ketentuan ShareAlike bila model/adaptasi model didistribusikan ulang (untuk layanan API internal tanpa distribusi bobot, tetap perlu konfirmasi kepatuhan lisensi tim).
   - **Opsi B (`indobenchmark/indobert-base-p1`, Fine-Tuned, `MIT`):** OOF Macro F1 **`0.8812`**, lisensi paling permisif (**`MIT`** tanpa ShareAlike), `pos_recall` lebih seimbang (`0.8562`), disk `475.4124 MB`, latency p50 `261.113 ms` (~2.3x lebih lambat dibanding `nuansa-base` di CPU dalam pengukuran ini, dan membutuhkan artefak bobot hasil fine-tuning penuh 320 baris).
3. **Skenario RAM Besar (`>= 4 GiB` – `8 GiB` Cloud Run, Prioritas Akurasi Maksimal):**
   - **`0xrsydn/nuansa-large` (`CC BY-SA 4.0`):** OOF Macro F1 **`0.9312`** (`Accuracy = 0.9313`), unggul di hampir semua slice termasuk negasi (`0.9130`) dan implisit (`0.8373`). Namun bobotnya **`1279.1996 MB`** (`1.25 GiB`), `delta_ram_rss_mb = 1161.53 MB` (`rss_after_mb = 3552.87 MB`), dan CPU throughput batch-100 hanya `5.34 texts/s` (`batch1_p50_ms = 464.464 ms`, `batch100_ms = 18733.8 ms`), sehingga berisiko OOM pada kontainer `<= 2 GiB` dan lambat untuk batch 100 di CPU standar tanpa kuantisasi/ONNX.

**Rekomendasi Utama untuk Diskusi Tim:**
Pilih antara **`indobenchmark/indobert-base-p1` (Fine-Tuned, `MIT`)** jika memprioritaskan lisensi bebas ShareAlike + performa OOF `0.8812`, atau **`0xrsydn/nuansa-base` (`CC BY-SA 4.0`)** jika tim menyetujui lisensi dan menginginkan latensi CPU `2.3x` lebih cepat pada kelas `2–4 GiB` RAM; atau **`0xrsydn/nuansa-large`** hanya jika kuota Cloud Run dinaikkan ke `>= 4 GiB` dan batch latensi `~18.7 s / 100 teks` dapat diterima.

## 7. Keterbatasan Eksplisit
1. **Dataset Sintetis:** Seluruh angka benchmark berasal dari `feedback_train.csv` (`320` baris sintetis), bukan ulasan peserta acara Javara nyata di produksi; performa dunia nyata belum terverifikasi.
2. **Belum Ada Holdout Peserta Nyata:** `feedback_test.csv` (`80` baris sintetis lama) pernah dipakai untuk laporan historis PR `#6` & PR `#20` sehingga sengaja tidak dipakai memilih model di eksperimen ini. Set uji independen dari peserta nyata **belum tersedia**.
3. **Ambiguitas Kelas & Skema Biner:** Lebih dari `35%` ulasan pada model zero-shot Nuansa mendapat skor top-1 `neutral`, namun kontrak API `POST /predict-sentiment` saat ini bersifat biner (`positive`/`negative`) sehingga kasus netral/deskriptif dipaksa memilih salah satu kutub.
4. **Confidence Belum Dikalibrasi:** Skor probabilitas softmax belum melalui kalibrasi suhu/Platt (`temperature scaling`); nilai `confidence` belum dapat langsung ditafsirkan sebagai probabilitas empiris yang terkalibrasi.
5. **Status Integrasi & Pengukuran Memori:** Model transformer belum diintegrasikan ke repo `javara-events-ai`, belum melewati CI/CD, dan belum diuji end-to-end dengan backend (`4.4.1`). Pengukuran RAM RSS *in-process* merupakan batas bawah (*lower bound*) sehingga sizing Cloud Run harus memperhitungkan `disk_mb`, overhead runtime PyTorch/Transformers, serta konkurensi worker.
