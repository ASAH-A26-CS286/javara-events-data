# Laporan Rekonsiliasi WBS 9: PR Data #6 vs PR AI #20 vs Branch Lokal 9.2.1

## 1. Ringkasan Eksekutif
Audit lintas-repositori (`javara-events-data` dan `javara-events-ai`) dilakukan untuk menyelaraskan perbedaan konfigurasi model klasifikasi sentimen antara:
1. **PR Data `#6`** (`javara-events-data`, branch `feat/wbs-9-sentiment`, commit `3bb9a17`).
2. **PR AI `#20`** (`javara-events-ai`, branch `origin/feature/9.2.1-predict-sentiment`, commit `9043977`).
3. **Branch Lokal AI `9.2.1`** (`javara-events-ai`, branch `feat/wbs-9.2.1-predict-sentiment`, commit `72b98b5`).

Rekonsiliasi membuktikan bahwa ketiga jalur memakai **dataset dan pembagian train/test yang identik** (`320` latih / `80` uji dari WBS `5.5.2`), sedangkan perbedaan skor CV (`0.6650` vs `0.7143`) dan skor uji historis (`71.25%` vs `72.50%`) berasal dari kombinasi preprocessing, fitur TF-IDF + regularisasi `C`, serta parameter `shuffle` pada `StratifiedGroupKFold`. Pada validasi silang yang seragam dan bebas kebocoran (`shuffle=True, random_state=42`), keunggulan varian PR `#20` atas PR `#6` hanya **`+0.0213`** Macro F1 (`95% CI: [-0.0096, 0.0534]`, McNemar `p = 0.2649`), sehingga tidak signifikan secara statistik.

## 2. Paritas Dataset Sumber (`feedback_*.csv`)
Seluruh kandidat klasik diuji di atas berkas dataset identik:
- `feedback_full.csv`: `400` baris (`61,634` bytes, SHA-256 `c3c91f546d7328cd2adbd891065d688e0171a7518f364603b73f245e204089b3`)
- `feedback_train.csv`: `320` baris (`160` `positive`, `160` `negative`, `80` `cluster_id` unik, SHA-256 `df8ca36000f77913b3449dcb1ff6ffb4f2c03a5939cb0874bb480179a9e02e79`)
- `feedback_test.csv`: `80` baris (`40` `positive`, `40` `negative`, `20` `cluster_id` unik, `0` overlap klaster terhadap train, SHA-256 `be1d0a276c4363f92831f1d90c7a357187215006d586e522c43695a79b04699a`)

## 3. Perbandingan Teknis Tiga Jalur

| Dimensi | PR Data `#6` (`3bb9a17`) | PR AI `#20` (`9043977`) | Branch Lokal AI (`72b98b5`) |
| --- | --- | --- | --- |
| Base branch | `javara-events-data:main` | `origin/feature/6.4.1-predict-intent` (`35679e7`) | `javara-events-ai:main` (`c5750dfb`) |
| Python / `scikit-learn` training | `3.12.16` / `1.10.0` | `3.11.2` / `1.9.1` | `3.12.16` / `1.10.0` |
| `uv.lock` runtime `scikit-learn` | N/A | `1.9.1` (tertinggal dari `main`) | `1.10.0` (`>=1.9.1,<2.0`) |
| Preprocessing | Lowercase + collapse whitespace (`v1`) | `app/nlp/intent_preprocessing.py` (`v1.0.0`, kamus slang + hapus tanda baca) | `app/nlp/sentiment_preprocessing.py` (`v1`, identik dengan `3bb9a17`) |
| Representasi fitur | `TfidfVectorizer(ngram_range=(1,1), min_df=2, sublinear_tf=False)` | `FeatureUnion([word (1,1), char_wb (3,5)])`, `min_df=2`, `sublinear_tf=True` | `TfidfVectorizer(ngram_range=(1,1), min_df=2, sublinear_tf=False)` |
| Classifier | `LogisticRegression(C=0.1, max_iter=2000, random_state=42)` | `LogisticRegression(C=0.5, max_iter=2000, random_state=42)` | `LogisticRegression(C=0.1, max_iter=2000, random_state=42)` |
| CV Macro F1 terlaporkan | `0.6650` (`shuffle=True, random_state=42`) | `0.7143` (`shuffle=False`) | `0.6650` (`shuffle=True, random_state=42`) |
| Holdout historis (`80` baris) | Accuracy `0.7125` (`57/80`), Macro F1 `0.7103` | Accuracy `0.7250` (`58/80`), Macro F1 `0.7248` | Accuracy `0.7125` (`57/80`), Macro F1 `0.7103` |
| Startup `lifespan` `/health` | N/A | `"sentiment": False` (komentar masih menyebut mock) | `"sentiment": True` (`SentimentClassifier.load()` saat startup) |

## 4. Akar Penyebab Selisih `0.6650` vs `0.7143` dan `71.25%` vs `72.50%`
1. **Perbedaan Split CV (`shuffle=False` vs `shuffle=True, random_state=42`):**
   - Ketika pipeline eksak PR `#20` (`intent_preprocessing` + `FeatureUnion(word, char_wb 3-5)` + `LogisticRegression C=0.5`) dijalankan di atas `StratifiedGroupKFold(n_splits=5, shuffle=False)`, rata-rata Macro F1 5-fold adalah **`0.7143`** (`0.714264`; per fold: `[0.6875, 0.6508, 0.6712, 0.7338, 0.8281]`), cocok tepat dengan `cv_macro_f1_after_tuning: 0.7143` di `metadata.json` PR `#20`.
   - Ketika pipeline yang sama dievaluasi di atas split terkunci `StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42)`, rata-rata Macro F1 5-fold menjadi **`0.6865`** (`0.686534`, OOF Macro F1 `0.6875`, OOF Accuracy `0.6875`).
2. **Perbedaan Fitur, Preprocessing, dan Regularisasi (`+0.0213` pada CV Seragam):**
   - Pada split terkunci `shuffle=True, random_state=42`, PR `#6` mencapai CV Macro F1 mean **`0.6650`** (OOF Macro F1 `0.6656`, OOF Accuracy `0.6656`) dibanding varian PR `#20` sebesar **`0.6865`**.
   - Selisih bootstrap berpasangan hanya **`+0.0213`** (`95% CI: [-0.0096, 0.0534]`), dan uji McNemar exact menunjukkan `n01 = 18`, `n10 = 11`, `p = 0.2649`. Tidak ada bukti statistik kuat bahwa varian PR `#20` lebih unggul daripada PR `#6`.
   - Pada slice negasi (`n = 46`), varian PR `#20` justru turun menjadi Macro F1 `0.4755` dibanding PR `#6` sebesar `0.5490`.
3. **Holdout Historis (`57/80` vs `58/80`):**
   - Selisih `71.25%` vs `72.50%` pada `feedback_test.csv` (`80` baris) hanyalah selisih **1 prediksi benar** (`57/80` vs `58/80`), dengan `feedback_test.csv` merupakan data sintetis kecil yang tetap tergolong di bawah standar target akurasi produksi.

## 5. Temuan Kritis pada PR AI `#20` (`9043977`)
1. **Inkompatibilitas Pickle `scikit-learn 1.9.1` vs `1.10.0`:**
   - Berkas `models/sentiment/tfidf-logreg-sentiment-v1/model.joblib` pada PR `#20` diserialisasi dengan `scikit-learn 1.9.1` (`metadata.json`: `"sklearn_version": "1.9.1"`).
   - Branch `72b98b5` dan lingkungan modern berbasis `uv.lock` terbaru memakai `scikit-learn 1.10.0` (specifier `>=1.9.1,<2.0`). Memuat pickle `LogisticRegression` dari `1.9.1` di runtime `1.10.0` memicu `AttributeError: 'LogisticRegression' object has no attribute 'alpha'`.
   - Selain itu, fungsi `_major_minor(metadata["sklearn_version"]) != _major_minor(sklearn.__version__)` di `app/ml/sentiment_classifier.py` menolak pasangan `1.9` vs `1.10` dan melempar `SentimentModelLoadError` (`503 MODEL_NOT_READY`).
2. **Celah `lifespan` & `/health`:**
   - Pada `app/main.py` di PR `#20` (`9043977`), blok `lifespan` masih memuat `intent_classifier` dan menandai `app.state.models_loaded["sentiment"] = False` dengan komentar `"# Sentiment still runs on mock classifiers until the sentiment model lands."` Model sentimen baru dimuat secara *lazy* melalui `get_sentiment_classifier()` saat request tiba, sehingga `/health` melaporkan status tidak akurat.
   - Sebaliknya, `feat/wbs-9.2.1-predict-sentiment` (`72b98b5`) memvalidasi serta memuat `SentimentClassifier.load()` langsung di `lifespan` dan menyetel `models_loaded["sentiment"] = True`.
3. **Risiko Duplikasi & Konflik Branch:**
   - PR `#20` (`origin/feature/9.2.1-predict-sentiment`, berbasis `feature/6.4.1-predict-intent`) dan branch lokal `feat/wbs-9.2.1-predict-sentiment` (`72b98b5`, berbasis `main`) sama-sama mengubah `app/api/routes/sentiment.py`, `app/ml/sentiment_classifier.py`, `models/sentiment/tfidf-logreg-sentiment-v1/*`, dan `tests/test_sentiment.py`. Keduanya **tidak boleh di-merge paralel tanpa konsolidasi**.

## 6. Protokol Konsolidasi Integrasi `9.2.1`

> **Catatan historis:** Bagian ini mendokumentasikan protokol koordinasi sebelum PR `#20` diselaraskan dan di-merge. Untuk kondisi aktual repositori dan layanan Cloud Run saat ini, lihat [Bagian 7. Catatan Pembaruan Status Merge](#7-catatan-pembaruan-status-merge).

1. **Jangan merge PR `#20` (`9043977`) maupun `72b98b5` secara terpisah sebelum keputusan model final ditetapkan.**
2. **Jika mengintegrasikan model terpilih baru (hasil benchmark 5 model):**
   - Gunakan **satu PR konsolidasi tunggal** di atas `javara-events-ai:main` (atau setelah `6.4.1` ter-merge ke `main`), dengan `lifespan` startup loading + validasi SHA-256 + status `/health` akurat (mengikuti pola `72b98b5`).
   - Pastikan seluruh artefak model dibangun di versi runtime `uv.lock` yang tepat (`Python 3.12`, `transformers` / `scikit-learn` ter-pin) agar tidak pernah terjadi error serialisasi lintas versi.
   - Pastikan kesepakatan perubahan `requirements` / `Dockerfile` / Cloud Run RAM jika model transformer dipilih menggantikan model TF-IDF klasik.

---

## 7. Catatan Pembaruan Status Merge
Pada perkembangan repositori selanjutnya, PR Data `#6` (`3bb9a17`) dan PR `#7` telah ter-merge ke `javara-events-data:main` (`107ac3d`), sedangkan pada `javara-events-ai:main` (`9df17aa`), PR `#20` telah ter-merge dengan pembatasan `scikit-learn>=1.9.1,<1.10` (`uv.lock=1.9.1`) dan `lifespan` aktif yang memuat model sentimen ke `/health`. Layanan Cloud Run AI saat ini berjalan pada `1 vCPU (1000m)`, `512 MiB` RAM, `concurrency 80`, `timeout 300 detik`, sedangkan model transformer benchmark (`IndoBERT` / `Nuansa`) berstatus eksperimental dan belum live di Cloud Run.
