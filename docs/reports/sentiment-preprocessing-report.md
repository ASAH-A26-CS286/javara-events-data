# Laporan Preprocessing & Audit Dataset Sentimen

**Cakupan:** Preprocessing, Normalisasi Teks, & Audit Kelas Bebas Kebocoran Data
**Repositori:** `javara-events-data` (`ASAH-A26-CS286`)
**Modul Kode:** `scripts/sentiment/preprocessing.py`

---

## 1. Tujuan & Prinsip Preprocessing

Tahap ini menyiapkan dataset feedback peserta (`data/sentiment/feedback_*.csv`) untuk pelatihan dan evaluasi model klasifikasi sentimen biner (`positive` vs `negative`) secara portabel dan bebas kebocoran data (*data leakage*).

Keputusan desain preprocessing (`normalize()`):
1. Menurunkan seluruh huruf ke huruf kecil (*lowercase*).
2. Menyatukan seluruh karakter spasi/baris baru berlebih menjadi satu spasi (`" ".join(str(text).lower().split())`).
3. **Mempertahankan kata negasi** (`tidak`, `bukan`, `tanpa`, `kurang`) karena menghapus kata negasi pada sentimen ulasan pendek dapat membalikkan polaritas makna kalimat.
4. **Tidak melakukan stemming, balancing ulang, ataupun augmentasi sintetis tambahan** pada baseline preprocessing agar seluruh evaluasi tetap setia terhadap distribusi split klaster bawaan dataset feedback sentimen.
5. **Pencegahan kebocoran vektorisasi:** Fit `TfidfVectorizer` hanya dilakukan di dalam scikit-learn `Pipeline` pada data training (`feedback_train.csv`) atau pada fold training di dalam cross-validation; data uji (`feedback_test.csv`) tidak pernah dipakai saat fitting kosakata atau bobot IDF.

---

## 2. Hasil Audit Dataset & Kebersihan Data

Hasil validasi deterministik dari `scripts/sentiment/preprocessing.py` dan `outputs/sentiment/experiment.json`:

| Pemeriksaan Audit | Nilai Terukur |
|---|---|
| Total baris `feedback_full.csv` | `400` baris (`200` `positive`, `200` `negative`) |
| Split training (`feedback_train.csv`) | `320` baris (`160` `positive`, `160` `negative`), `80` klaster unik |
| Split testing (`feedback_test.csv`) | `80` baris (`40` `positive`, `40` `negative`), `20` klaster unik |
| Missing values di semua kolom | `0` (`feedback_id`, `text`, `sentiment`, `source_type`, `aspect`, `style`, `cluster_id`) |
| Teks kosong setelah normalisasi | `0` |
| Duplikasi teks setelah normalisasi | `0` |
| Konflik label untuk teks identik | `0` |
| Konflik label dalam satu `cluster_id` | `0` |
| Overlap `cluster_id` (`train` $\cap$ `test`) | `0` |
| Overlap teks ternormalisasi (`train` $\cap$ `test`) | `0` |
| Overlap `feedback_id` (`train` $\cap$ `test`) | `0` |
| Kesesuaian `full == train \| test` | Terverifikasi identik (`400` ID unik) |

---

## 3. Cara Menjalankan & Integrasi Inferensi

Dari direktori root repositori:

```bash
python -m scripts.sentiment.preprocessing
```

Pemanggil atau layanan inferensi yang memuat model TF-IDF terlatih wajib menerapkan fungsi normalisasi yang identik (`normalize(text)`) sebelum memanggil `pipeline.predict` / `pipeline.predict_proba` agar representasi masukan konsisten dengan saat training.

---

## 4. Keterbatasan

- Seluruh `400` baris pada dataset berasal dari data sintetis terkontrol (`source_type == "synthetic"`), belum mencakup variasi penuh umpan balik peserta nyata di lapangan.
- Tinjauan label independen oleh annotator eksternal dan evaluasi pada data produksi nyata belum tersedia pada tahap ini.
