# Laporan Perbandingan Model Sentimen (WBS 9.1.2)

**WBS:** 9.1.2 — Perbandingan 2 Model Sentimen Berbasis TF-IDF
**Repositori:** `javara-events-data` (`ASAH-A26-CS286`)
**Modul & Artefak Terkait:** `scripts/sentiment/train.py`, `scripts/sentiment/evaluate.py`, `outputs/sentiment/experiment.json`

---

## 1. Protokol Evaluasi & Pemilihan Model

1. **Data Latih (`feedback_train.csv`):** `320` baris (`160` `negative`, `160` `positive`, `80` `cluster_id` unik).
2. **Skema Validasi Silang (Train-Only):** `StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=42)` dengan `groups=cluster_id` untuk mencegah variasi kalimat dari klaster yang sama terpecah antara fold latih dan fold validasi.
3. **Kandidat Baseline:**
   - **Logistic Regression:** `Pipeline([("tfidf", TfidfVectorizer()), ("classifier", LogisticRegression(max_iter=2000, random_state=42))])`
   - **Multinomial Naive Bayes:** `Pipeline([("tfidf", TfidfVectorizer()), ("classifier", MultinomialNB())])`
4. **Aturan Pemilihan:** Algoritma dipilih murni berdasarkan **rata-rata Macro F1-score pada 5-fold grouped CV di data train**, tanpa melihat performa pada `feedback_test.csv`.

---

## 2. Hasil Cross-Validation Train-Only (Seleksi Model)

| Algoritma | Skor Macro F1 per Fold (5-Fold Grouped CV) | Rata-rata Macro F1 CV |
|---|---|---:|
| **Logistic Regression** | `0.6398`, `0.6508`, `0.6718`, `0.6070`, `0.7338` | **`0.6606`** |
| Multinomial Naive Bayes | `0.6246`, `0.6156`, `0.5780`, `0.5934`, `0.6875` | `0.6198` |

Berdasarkan skor CV train-only, **Logistic Regression** terpilih (`0.6606` vs `0.6198`) untuk tahap tuning hyperparameter (WBS 9.1.3).

---

## 3. Evaluasi Deskriptif pada Holdout Test (`n = 80`)

Evaluasi dijalankan pada `feedback_test.csv` (`40` `negative`, `40` `positive`, `20` klaster unik). Urutan label pada *confusion matrix* adalah baris = aktual (`[negative, positive]`) dan kolom = prediksi (`[negative, positive]`), yaitu `[[TN, FP], [FN, TP]]`:

| Model | Accuracy | Negative (P / R / F1) | Positive (P / R / F1) | Macro F1 | Confusion Matrix |
|---|---:|---|---|---:|---|
| `logistic_regression` (baseline) | `0.7000` | `0.7000` / `0.7000` / `0.7000` | `0.7000` / `0.7000` / `0.7000` | `0.7000` | `[[28, 12], [12, 28]]` |
| `multinomial_nb` (baseline) | `0.7000` | `0.6818` / `0.7500` / `0.7143` | `0.7222` / `0.6500` / `0.6842` | `0.6992` | `[[30, 10], [14, 26]]` |
| `final_tuned` (LogReg GridSearch) | `0.7125` | `0.6809` / `0.8000` / `0.7356` | `0.7576` / `0.6250` / `0.6849` | `0.7103` | `[[32, 8], [15, 25]]` |

### Catatan Reproduksibilitas Lingkungan
Eksekusi ulang deterministik di lingkungan `.venv` repositori (`Python 3.12.16`, `scikit-learn 1.9.1`, `pandas 3.1.2`) menghasilkan seluruh skor 5-fold CV, parameter terbaik, serta metrik holdout test yang **100% identik** hingga seluruh digit desimal terhadap artefak acuan sebelumnya (`Python 3.13.13`, `scikit-learn 1.8.0`, `pandas 2.3.3`).

---

## 4. Analisis Perbandingan & Keterbatasan

- **Mengapa Logistic Regression dipilih:** Unggul konsisten pada seluruh 5 fold grouped CV (`+0.0408` Macro F1 di atas Naive Bayes), memiliki bobot fitur linier yang mudah diaudit, serta tidak bergantung pada asumsi independensi bersyarat antar-kata seperti Multinomial Naive Bayes. Meskipun demikian, pendekatan TF-IDF linier tetap memiliki keterbatasan terhadap ekspresi negasi berjarak, gaya bahasa implisit (`style=implicit`), serta kosakata slang yang jarang muncul pada data latih (`320` baris).
- **Sifat Deskriptif Uji Test:** Holdout test `80` baris digunakan bersama untuk pelaporan baseline dan kandidat final setelah tuning, sehingga angka ini bersifat deskriptif dan tidak boleh dipakai untuk memilih ulang algoritma secara *post-hoc*.
- **Keterbatasan Data Sintetis & Kalibrasi Confidence:** Seluruh sampel latih dan uji adalah teks sintetis dengan jumlah relatif kecil. Selain itu, skor probabilitas (`predict_proba`) model linier TF-IDF **belum melalui pengujian kalibrasi**; angka `confidence` keluaran model tidak boleh dianggap sebagai probabilitas terkalibrasi kebenaran prediksi di lingkungan produksi.
