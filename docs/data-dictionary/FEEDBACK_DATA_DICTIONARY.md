# KAMUS DATA DATASET FEEDBACK SENTIMEN SINTETIS

**Cakupan:** Dataset Feedback Berlabel Sintetis + Split Train/Test Tanpa Kebocoran<br>
**Proyek:** Javara - Event Management & AI-Powered Promotional Content<br>
**Tim Capstone:** A26-CS286 (Program Asah 2026 led by Dicoding supported by GoTo)<br>
**Mitra UMKM:** Javara (Food and Beverage / Artisan Pangan Lokal Indonesia)<br>
**Penyusun:** Krisna Indra Sakti Wibowo Nugroho (`DS002B6Y1898`) – Data Science Specialist<br>
**Referensi Kontrak:** `contracts/DATA_CONTRACT.md` (v1.2.0) & `api-contract.md` (v1.2-draft)<br>
**Tanggal Rilis:** 5 Desember 2026<br>
**Versi Dokumen:** 1.0.0<br>
**Klasifikasi:** Data Sintetis (*Synthetic Sentiment Dataset for Model Training & Evaluation*)

> [!IMPORTANT]
> **Pernyataan Keterbatasan & Pelabelan Data Sintetis:**<br>
> Seluruh 400 baris ulasan peserta pada dataset ini merupakan **data sintetis (*synthetic*)** yang disusun secara terprogram (`seed=42`) untuk kebutuhan pelatihan, eksperimen, dan pengujian model klasifikasi sentimen biner (`positive` / `negative`). Dataset ini **bukan** ulasan aktual peserta kegiatan UMKM Javara, tidak memuat informasi pribadi nyata, serta **terpisah secara tegas** dari `data/clean/feedbacks_clean.csv` (artefak Sprint 1 untuk *database seeding* Back-End dan simulasi dashboard).

---

## 1. Pemetaan Path Repositori & Pemisahan Entitas

Sesuai struktur resmi repositori `javara-events-data` v1.2.0 yang disetujui pada PR #2, penempatan berkas dataset feedback sentimen diselaraskan dari usulan path awal sebagai berikut:

| Usulan Path Awal | Path Aktual di `javara-events-data` | Keterangan Penyelarasan |
|---|---|---|
| `data/synthetic/feedback_full.csv` | `data/sentiment/feedback_full.csv` | Menempati folder khusus dataset sentimen Sprint 2 (`data/sentiment/`) sesuai `README.md` v1.2.0 |
| `data/synthetic/feedback_train.csv` | `data/sentiment/feedback_train.csv` | Subset pelatihan 80% (320 baris / 80 klaster) |
| `data/synthetic/feedback_test.csv` | `data/sentiment/feedback_test.csv` | Subset pengujian 20% (80 baris / 20 klaster) |
| `dictionaries/feedback_data_dictionary.md` | `docs/data-dictionary/FEEDBACK_DATA_DICTIONARY.md` | Konsisten dengan lokasi kamus data repositori (`docs/data-dictionary/`) |
| `reports/feedback_dataset_report.md` | `docs/reports/FEEDBACK_DATASET_REPORT.md` | Konsisten dengan lokasi laporan kualitas data repositori (`docs/reports/`) |
| Skrip generator & splitter | `scripts/generate_feedback_dataset.py` | Konsisten dengan konvensi `scripts/` (*pure Python standard library*, `seed=42`) |

### Perbedaan dengan `data/clean/feedbacks_clean.csv`
* **`data/clean/feedbacks_clean.csv` (Sprint 1):** Dataset relasional berisi 5.162 baris (berasal dari 18 template teks berulang + 3,49% (180 baris) dengan sentimen kosong/unclassified) khusus untuk simulasi metrik dashboard (`positive_feedback_rate`) dan *database seeding* Back-End (`FDB-YYYYMMDD-XXXX`).
* **`data/sentiment/feedback_*.csv` (Sprint 2):** Dataset korpus teks beragam berisi 400 ujaran unik bebas duplikasi (format ID `SFB-0001` s/d `SFB-0400`) khusus untuk pelatihan dan evaluasi model NLP klasifikasi sentimen biner.

---

## 2. Skema Kolom CSV (7 Atribut Baku)

Seluruh tiga berkas CSV (`feedback_full.csv`, `feedback_train.csv`, `feedback_test.csv`) disimpan dengan encoding **UTF-8 tanpa BOM**, baris pemisah **LF (`\n`)**, tanpa baris komentar `#`, dan urutan 7 kolom persis berikut:

| No | Nama Kolom | Tipe Data | Nullable | Format / Batasan Nilai | Deskripsi & Fungsi | Contoh Nilai |
|:--:|---|---|:---:|---|---|---|
| 1 | `feedback_id` | String | NO | `SFB-0001` s/d `SFB-0400` | Primary Key unik (prefix `SFB` membedakannya dari entitas relasional `FDB-*`) | `SFB-0001` |
| 2 | `text` | String | NO | 15–300 karakter (aktual: 32–169), sudah di-*trim* | Ujaran opini peserta bahasa Indonesia terkait pengalaman event Javara | `Seru banget ngeracik teh rempah sendiri!` |
| 3 | `sentiment` | Enum String | NO | `positive` atau `negative` (`snake_case`) | Label target klasifikasi sentimen biner (selaras Kontrak Data v1.2.0) | `positive` |
| 4 | `source_type` | Enum String | NO | Selalu `"synthetic"` | Penanda eksplisit sumber pembangkitan data fiktif | `synthetic` |
| 5 | `aspect` | Enum String | NO | Salah satu dari 7 aspek domain event Javara (`snake_case`) | Kategori aspek utama yang dibahas dalam komentar peserta | `event_experience` |
| 6 | `style` | Enum String | NO | `formal`, `informal`, `typo_slang`, `implicit` | Ragam gaya bahasa penulisan komentar | `informal` |
| 7 | `cluster_id` | String | NO | `pos_c01`..`pos_c50` atau `neg_c01`..`neg_c50` | Penanda kelompok skenario semantik (4 variasi gaya/klaster) untuk isolasi split | `pos_c01` |

---

## 3. Definisi Label Kelas Sentimen (`sentiment`)

Selaras dengan `contracts/DATA_CONTRACT.md` v1.2.0 dan `api-contract.md` v1.2-draft, label sentimen menggunakan huruf kecil `snake_case`:

| Label | Jumlah Full | Jumlah Train (80%) | Jumlah Test (20%) | Definisi Operasional |
|---|---:|---:|---:|---|
| `positive` | 200 | 160 | 40 | Ulasan mengekspresikan kepuasan, apresiasi, manfaat belajar, kenyamanan lokasi, atau pengalaman menyenangkan selama mengikuti rangkaian acara Javara (baik eksplisit maupun implisit). |
| `negative` | 200 | 160 | 40 | Ulasan mengekspresikan ketidakpuasan, keluhan teknis, hambatan registrasi, ketidaknyamanan ruang, ketidaksiapan pemateri, atau kekecewaan peserta (baik eksplisit maupun implisit). |

*(Catatan: Kelas `unclassified` tidak muncul di dataset latih ini karena label `unclassified` di sistem API merupakan hasil keluaran inferensi/kegagalan prediksi model saat `confidence < threshold` atau `null` pada antrean backfill.)*

---

## 4. Taksonomi 7 Aspek Domain (`aspect`) & 4 Gaya Bahasa (`style`)

### 4.1. Sebaran 7 Aspek Event Javara
Setiap kelas sentimen memiliki tepat 50 klaster semantik unik yang tersebar merata ke dalam 7 aspek:

| No | Nilai Enum (`aspect`) | Klaster / Kelas | Baris / Kelas | Total Baris (Full) | Cakupan Topik Domain Javara |
|:--:|---|---:|---:|---:|---|
| 1 | `event_experience` | 7 | 28 | 56 | Interaktivitas praktek, sesi tasting madu/cokelat/jamu, diskusi kelompok, dinamika kelas |
| 2 | `material_content` | 7 | 28 | 56 | Modul resep, takaran gramasi, materi komoditas petani mitra, slide presentasi, nutrisi |
| 3 | `speaker_collaborator` | 7 | 28 | 56 | Chef kolaborator, petani organik, tea master, barista mitra, moderator, kejelasan penyampaian |
| 4 | `event_execution` | 7 | 28 | 56 | Ketepatan waktu, audio mic, kesiapan alat dapur & bahan, kebersihan sendok tasting, koordinasi sesi |
| 5 | `venue_facilities` | 7 | 28 | 56 | Lantai 2 Kemang, lokasi mitra kafe taman, AC/ventilasi, parkir, wastafel, toilet, penunjuk arah |
| 6 | `registration_attendance` | 7 | 28 | 56 | Formulir web RSVP, pengingat bot Telegram H-1, antrean check-in, peta lokasi, waiting list |
| 7 | `overall_experience` | 8 | 32 | 64 | Kepuasan menyeluruh, nilai manfaat waktu luang, pengalaman belanja etalase, niat rekomendasi/kembali |
| — | **Total** | **50** | **200** | **400** | **100 klaster semantik unik total across 2 kelas** |

### 4.2. Definisi 4 Gaya Bahasa (`style`) per Klaster
Setiap 1 klaster memuat tepat 4 kalimat dengan gaya berbeda (proporsi tepat **25,0%** per gaya pada Full, Train, maupun Test):
1. **`formal`:** Bahasa Indonesia baku, terstruktur rapi, dan sopan sebagaimana formulir survei pasca-acara.
2. **`informal`:** Gaya bahasa percakapan kasual harian (*"banget", "gak", "kayaknya", "bikin"*).
3. **`typo_slang`:** Singkatan pesan singkat dan salah ketik wajar tanpa merusak kejelasan makna (*"bgt", "yg", "wshop", "pndftran", "kslhn", "krg"*).
4. **`implicit`:** Pengungkapan kepuasan atau kritik secara situasional/naratif tanpa bergantung pada kata sifat klise (*bagus, mantap, seru, buruk, kecewa, parah*).

---

## 5. Aturan Pemisahan Data (Stratified Cluster-Grouped 80:20 Split)

Untuk menjamin evaluasi model bebas *data leakage* dan menghindari kebocoran pola kalimat:
1. **Isolasi Tingkat Klaster (`cluster_id`):** Keempat gaya bahasa dalam satu skenario `cluster_id` selalu dialokasikan ke partisi yang sama (`100%` di `train` atau `100%` di `test`). Tidak ada satu pun `cluster_id` yang muncul di kedua split.
2. **Stratifikasi Per `(sentiment, aspect)`:** Pemisahan dilakukan secara deterministik menggunakan `random.Random(42)` pada tiap pasangan `(sentiment, aspect)` sehingga seluruh 7 aspek dan seluruh 4 gaya bahasa terwakili di set uji (`test`) maupun set latih (`train`):
   * `feedback_train.csv`: **320 baris (80,0%)** — 80 klaster (40 `positive` = 160 baris, 40 `negative` = 160 baris).
   * `feedback_test.csv`: **80 baris (20,0%)** — 20 klaster (10 `positive` = 40 baris, 10 `negative` = 40 baris).
3. **Pengurutan Deterministik:** Ketiga berkas CSV diurutkan berdasarkan `feedback_id` menaik (`SFB-0001` s/d `SFB-0400`).

---

## 6. Contoh Pemuatan Dataset (Python)

```python
import pandas as pd

full_df = pd.read_csv("data/sentiment/feedback_full.csv")
train_df = pd.read_csv("data/sentiment/feedback_train.csv")
test_df = pd.read_csv("data/sentiment/feedback_test.csv")

assert len(full_df) == 400
assert len(train_df) == 320 and len(test_df) == 80
assert set(train_df["cluster_id"]).isdisjoint(set(test_df["cluster_id"]))
assert set(full_df["sentiment"]) == {"positive", "negative"}
print(train_df["sentiment"].value_counts().to_dict(), test_df["sentiment"].value_counts().to_dict())
```

---

## 7. Suplemen Latih & Set Tantangan

Dataset utama hampir tidak memuat kata sentimen sehari-hari ("bagus", "enak", "jelek") maupun negasi yang membalik makna ("tidak mengecewakan"). Dua berkas tambahan menutup celah itu. Dataset utama (`full`, `train`, `test`) tidak berubah.

| Berkas | Baris | Positif / negatif | ID | Peran |
|---|---:|---:|---|---|
| `data/sentiment/feedback_train_supplement.csv` | 540 | 270 / 270 | `SFB-0401`–`SFB-0940` | Hanya pelatihan |
| `data/sentiment/feedback_challenge.csv` | 100 | 50 / 50 | `SFC-0001`–`SFC-0100` | Hanya evaluasi. Jangan dipakai melatih, menyetel, atau memilih model |

Keduanya **sintetis**, dibuat oleh `scripts/generate_feedback_supplement.py`, dan memakai 7 kolom yang sama. Perbedaan dari dataset utama:

- **Panjang teks:** ulasan boleh lebih pendek dari 15 karakter ("Payah"), karena ulasan sependek itu wajar di chat.
- **Klaster suplemen memuat kedua label.** `sup_c01`–`sup_c45` berisi satu topik dalam versi positif dan negatif (4 + 4 baris). `sup_p01`–`sup_p30` dan `sup_n01`–`sup_n30` berisi satu kata sentimen dalam bentuk biasa dan dinegasikan (1 + 2 baris). Dengan begitu topik tidak menjadi petunjuk label, dan validasi silang per klaster selalu menaruh pasangan di fold yang sama.
- **Klaster tantangan:** satu baris per klaster (`cha_c001`–`cha_c100`).
- **Gaya tidak seimbang:** suplemen tidak memuat `implicit`. Baris pasangan kata memakai aspek `overall_experience`.

`tests/test_feedback_supplement.py` memeriksa bahwa tidak ada ID, klaster, atau teks yang sama antarberkas. Test itu juga memeriksa bahwa kemiripan kata (Jaccard) antara suplemen dan data uji, set tantangan, serta teks di `feedbacks_clean.csv` selalu di bawah 0,6.

**Keterbatasan:** suplemen dan set tantangan disusun oleh pihak yang sama, jadi skor pada set tantangan cenderung optimistis. Ulasan dari penulis lain atau peserta nyata tetap dibutuhkan.
