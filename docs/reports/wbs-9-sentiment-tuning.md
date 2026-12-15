# Laporan Hyperparameter Tuning & Eksperimen Fitur Sentimen (WBS 9.1.3)

**WBS:** 9.1.3 — Hyperparameter Tuning (`GridSearchCV`) & Eksperimen Feature Engineering (`exp_001`)
**Repositori:** `javara-events-data` (`ASAH-A26-CS286`)
**Modul & Artefak Terkait:** `scripts/sentiment/train.py`, `scripts/sentiment/features.py`, `outputs/sentiment/tuning_cv.csv`, `outputs/sentiment/exp001_*`

---

## 1. Hyperparameter Tuning Baseline (Train-Only `GridSearchCV`)

Tuning dijalankan pada model pemenang WBS 9.1.2 (**Logistic Regression**) menggunakan `GridSearchCV` dengan `StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42)`, `groups=cluster_id`, dan `scoring="f1_macro"` khusus pada `feedback_train.csv` (`320` baris).

Ruang pencarian `12` kombinasi:
- `classifier__C`: `[0.1, 1, 10]`
- `tfidf__ngram_range`: `[(1, 1), (1, 2)]`
- `tfidf__min_df`: `[1, 2]`

### Hasil Teratas `GridSearchCV` (`outputs/sentiment/tuning_cv.csv`)

| Peringkat | Parameter (`tfidf` & `classifier`) | Mean Macro F1 CV | Std CV |
|:--:|---|---:|---:|
| `1` | `C=0.1`, `min_df=2`, `ngram_range=(1, 1)` | **`0.6650`** (`0.664965`) | `0.0472` |
| `2` | `C=1`, `min_df=1`, `ngram_range=(1, 1)` | `0.6606` (`0.660638`) | `0.0422` |
| `3` | `C=0.1`, `min_df=2`, `ngram_range=(1, 2)` | `0.6586` (`0.658639`) | `0.0414` |
| `4` | `C=0.1`, `min_df=1`, `ngram_range=(1, 1)` | `0.6578` (`0.657837`) | `0.0557` |

Regularisasi yang lebih kuat (`C=0.1`) dan penyaringan kata langka (`min_df=2`, unigram `(1, 1)`) menurunkan sensitivitas terhadap variasi kata spesifik klaster pada data latih berukuran `320` baris.

---

## 2. Perbandingan Sebelum vs Sesudah Tuning (Holdout Test `n = 80`)

| Konfigurasi | Accuracy | Macro F1 | Negative P / R / F1 | Positive P / R / F1 | Confusion Matrix |
|---|---:|---:|---|---|---|
| Baseline LogReg (`C=1`, `min_df=1`, `(1,1)`) | `0.7000` | `0.7000` | `0.7000` / `0.7000` / `0.7000` | `0.7000` / `0.7000` / `0.7000` | `[[28, 12], [12, 28]]` |
| Tuned LogReg (`C=0.1`, `min_df=2`, `(1,1)`) | `0.7125` | `0.7103` | `0.6809` / `0.8000` / `0.7356` | `0.7576` / `0.6250` / `0.6849` | `[[32, 8], [15, 25]]` |

**Analisis Perubahan:**
- Accuracy meningkat tipis (`+0.0125`) dan Macro F1 meningkat (`+0.0103`), didorong oleh lonjakan recall kelas `negative` (`0.7000` -> `0.8000`).
- Namun **recall kelas `positive` turun dari `0.7000` menjadi `0.6250`** (15 komentar positif diprediksi negatif dibanding 12 pada baseline). Kenaikan agregat pada `80` sampel test ini tergolong kecil dan tetap harus dipantau terhadap data baru independen.

---

## 3. Eksperimen Feature Engineering & Ablation (`exp_001`)

Selain grid baseline, dilakukan eksperimen lanjutan (`scripts/sentiment/features.py`) yang mengevaluasi **36 konfigurasi grid** (dilaporkan pada `outputs/sentiment/exp001_cv_results.csv`, total `37` baris termasuk baseline acuan) lintas `6` representasi fitur (`unigram`, `bigram`, `informal` normalisasi slang `gk/gak/nggak/ga` -> `tidak`, `negation` prefix `NEG_` hingga tanda baca, `wordchar` gabungan word `(1,2)` + char `(3,5)`, dan `nb`) pada fold `StratifiedGroupKFold` yang sama:

| Kandidat / Konfigurasi | Mean Macro F1 CV | Std CV | OOF Accuracy | OOF Macro F1 | Min Class Recall |
|---|---:|---:|---:|---:|---:|
| `wordchar_s0.1_df2` | `0.6678` | `0.0359` | `0.6688` | `0.6687` | `0.6625` |
| `unigram_s0.1_df2` (baseline tuned) | `0.6650` | `0.0472` | `0.6656` | `0.6656` | `0.6563` |
| `negation_s0.1_df2` | `0.6618` | `0.0429` | `0.6625` | `0.6625` | `0.6563` |
| `informal_s0.1_df2` | `0.6618` | `0.0390` | `0.6625` | `0.6625` | `0.6625` |

### Evaluasi Pembanding & Uji Diagnostik Challenge (`n = 20`)
- Pada holdout test `n = 80` (`outputs/sentiment/exp001_old_test_results.json`), `wordchar_s0.1_df2` mencatat Accuracy `0.7125` dan Macro F1 `0.7114` (recall `negative` `0.7750`, recall `positive` `0.6500`, matriks `[[31, 9], [14, 26]]`), hanya berselisih `+0.0011` Macro F1 dibanding `unigram_s0.1_df2` (`0.7103`).
- Pada uji diagnostik internal `n = 20` kalimat sintetis menantang (`outputs/sentiment/exp001_challenge_metrics.json`), `wordchar` mencatat Accuracy `0.5500` (Macro F1 `0.5200`) vs baseline `0.5000` (Macro F1 `0.4792`), dengan recall kelas positif sama-sama rendah (`0.3000`). Kedua uji ini bersifat diagnostik internal (`test` sudah dilihat berulang dan `n=20` bukan holdout independen).

---

## 4. Keputusan Akhir & Rekomendasi

Keputusan untuk paket model sentimen saat ini adalah **tetap mempertahankan baseline tuned (`LogisticRegression(C=0.1)`, `TfidfVectorizer(ngram_range=(1, 1), min_df=2)`)** dan **tidak menggantinya** ke kandidat `wordchar_s0.1_df2`.

Alasan teknis:
1. Kenaikan CV dari `0.6650` ke `0.6678` (`+0.0029`) jauh lebih kecil daripada varians antar-fold (`std ~0.036–0.047`), sehingga belum signifikan secara statistik maupun praktis.
2. Kombinasi fitur `FeatureUnion` kata + n-gram karakter menambah kompleksitas kosakata dan risiko *overfitting* pada sinyal karakter spesifik data sintetis.
3. Tiga ablation (`informal`, `negation`, `bigram`) pada fold yang sama juga tidak memberikan lonjakan berarti terhadap `unigram` terregularisasi.
4. Evaluasi target akurasi $\ge 80\%$ maupun kalibrasi *confidence score* wajib menunggu pengumpulan dan pelabelan feedback peserta nyata dari produksi/pilot.
