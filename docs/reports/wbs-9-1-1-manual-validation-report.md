# Laporan Validasi Manual & Evaluasi Kesepakatan Penilai (WBS 9.1.1)

## 1. Ringkasan Eksekutif
Audit validasi manual (`WBS 9.1.1`) dilaksanakan terhadap **40 sampel terstratifikasi *blind*** (`MV-001` s.d. `MV-040`) dari `feedback_train.csv` oleh **2 penilai manusia independen** (Krisna dan Zaky) mengacu pada [`outputs/sentiment/manual_validation/annotation_guideline.md`](../../outputs/sentiment/manual_validation/annotation_guideline.md).

Temuan utama validasi ini:
1. **Kesepakatan Antarpenilai (*Inter-Annotator Agreement*):** Kedua penilai mencapai kesepakatan penuh **`40/40` (`p_o = 1.0000`, `p_e = 0.476250`, Cohen's kappa = `1.0000`)** pada skema 3 kelas (`negative`, `positive`, `needs_review`), serta **`39/39` (`p_o = 1.0000`, `p_e = 0.500329`, Cohen's kappa = `1.0000`)** pada subset biner (`n=39`).
2. **Konsensus Manusia vs Label Sintetis Sumber:** Pada seluruh **`39` sampel biner**, konsensus manusia cocok **`39/39` (`100%`, Cohen's kappa = `1.0000`, `0` selisih)** terhadap label sintetis sumber. Satu sampel (`MV-012`) disepakati kedua penilai sebagai `needs_review` (`ambiguous`).
3. **Evaluasi 5 Model pada Subset Biner (`n=39`):** Karena konsensus manusia dan label sintetis identik pada `n=39`, peringkat model tidak berubah; `0xrsydn/nuansa-large` meraih akurasi tertinggi (`0.9744`, `38/39`), disusul `indobenchmark/indobert-base-p1` dan `0xrsydn/nuansa-base` (keduanya `34/39`, Macro F1 `0.8715`), sementara model klasik TF-IDF meraih `30/39` (`PR #6`) dan `28/39` (`PR #20`).

> [!NOTE]
> **Keterbatasan Pembutaan (*Partial Prior Exposure*) & Cakupan Sampel:** Salah satu penilai (`Zaky`) sempat melihat beberapa contoh teks feedback pada pembahasan dataset sebelumnya (*partial prior exposure*), sehingga independensi pembutaan penuh pada seluruh 40 baris memiliki keterbatasan tersebut. Selain itu, nilai `Cohen's kappa = 1.0000` (`40/40`, `39/39` cocok label sumber) hanya berlaku untuk **sampel sintetis yang ditinjau (`n=40`)** serta mencerminkan keterstrukturan dataset simulasi dan kejelasan pedoman, **belum merupakan validasi pada feedback peserta nyata**. Model transformer (`IndoBERT` / `Nuansa`) yang ikut dibandingkan dalam analisis galat ini juga baru berstatus benchmark eksperimental dan **belum live di Cloud Run**.

---

## 2. Protokol Blind Review dan Sampel Validasi
- **Berkas Kerja Penilai:** [`outputs/sentiment/manual_validation/reviewer_template_blind.csv`](../../outputs/sentiment/manual_validation/reviewer_template_blind.csv) (salinan penilai: `reviewer_krisna.csv`, `reviewer_zaky.csv`, dan konsensus `adjudication_consensus.csv` pada folder yang sama) (`40` baris, hanya memuat `sample_id` dan `text`, tanpa `feedback_id`, `cluster_id`, `sentiment`, `style`, maupun prediksi model).
- **Keseimbangan Sampel (Diverifikasi pasca-*unblinding* lewat kunci audit):** `20` label sumber `positive` dan `20` label sumber `negative`, terstratifikasi tepat `5` sampel untuk setiap kombinasi `2 sentiment x 4 style` (`formal`, `informal`, `typo_slang`, `implicit`), seluruhnya berasal dari **`40` `cluster_id` unik**.
- **Aturan Pelabelan:** Setiap penilai mengisi kolom `reviewer_label` (`positive`, `negative`, `needs_review`) dan `ambiguity_flag` (`neutral`, `mixed`, `ambiguous`, atau kosong jika jelas) secara independen sebelum dilakukan komputasi konsensus dan pembukaan kunci (*unblinding*).

---

## 3. Kesepakatan Antarpenilai (Inter-Annotator Agreement)

| Subset Evaluasi | Jumlah Sampel (`n`) | Exact Agreement | `p_o` | `p_e` | Cohen's Kappa | Matriks Kontingensi |
| --- | ---: | :---: | ---: | ---: | ---: | --- |
| Keseluruhan 3 Kelas (`negative`, `positive`, `needs_review`) | `40` | `40/40` (`100%`) | `1.0000` | `0.476250` | `1.0000` | `[[19, 0, 0], [0, 20, 0], [0, 0, 1]]` |
| Subset Biner (`negative`, `positive`) | `39` | `39/39` (`100%`) | `1.0000` | `0.500329` | `1.0000` | `[[19, 0], [0, 20]]` |

- **Jumlah baris beda label antarpenilai:** **`0` baris**.
- **Kasus `needs_review` (`1` baris):**
  - `MV-012` (*"Ketika rekan kerja menanyakan bagaimana acara Sabtu tadi di grup kantor, saya memilih hanya mengirim pesan singkat sudah selesai."*): Kedua penilai secara independen memilih `needs_review` dengan `ambiguity_flag = ambiguous` (catatan Krisna: *"respons singkat datar, ambigu antara netral atau kurang berkesan"*).

---

## 4. Perbandingan Konsensus Manusia terhadap Label Sintetis Sumber
Setelah proses *unblinding* terhadap kunci sumber (`n=39` biner; `MV-012` dievaluasi terpisah):
- **Kecocokan Biner (`n=39`):** **`39/39` (`p_o = 1.0000`, `p_e = 0.500329`, Cohen's kappa = `1.0000`)**, matriks `[[19, 0], [0, 20]]`, dengan **`0` perbedaan label** antara konsensus manusia dan `source_sentiment`.
- **Posisi `MV-012` terhadap Label Sumber Asli:** Pada dataset sintetis sumber, `MV-012` (`style=implicit`, `aspect=overall_experience`) berlabel **`negative`**. Kedua penilai sepakat bahwa secara kalimat berdiri sendiri tanpa konteks ekspresi/nada, mengirim pesan singkat `"sudah selesai"` terlalu datar/menggantung untuk dipaksakan menjadi keluhan `negative` mutlak — menunjukkan batas alami pelabelan biner terhadap kalimat implisit yang bernada netral/ambigu.

### Breakdown Kesesuaian per `style` (`n=39`)
| `style` | `n` | Cocok vs Sumber | Tingkat Kesesuaian |
| --- | ---: | ---: | ---: |
| `typo_slang` | 10 | 10 | `1.0000` (`100%`) |
| `implicit` | 9 | 9 | `1.0000` (`100%`) |
| `formal` | 10 | 10 | `1.0000` (`100%`) |
| `informal` | 10 | 10 | `1.0000` (`100%`) |

### Breakdown Kesesuaian per `aspect` (`n=39`)
| `aspect` | `n` | Cocok vs Sumber | Tingkat Kesesuaian |
| --- | ---: | ---: | ---: |
| `registration_attendance` | 6 | 6 | `1.0000` (`100%`) |
| `material_content` | 8 | 8 | `1.0000` (`100%`) |
| `event_experience` | 3 | 3 | `1.0000` (`100%`) |
| `venue_facilities` | 5 | 5 | `1.0000` (`100%`) |
| `event_execution` | 3 | 3 | `1.0000` (`100%`) |
| `overall_experience` | 6 | 6 | `1.0000` (`100%`) |
| `speaker_collaborator` | 8 | 8 | `1.0000` (`100%`) |

---

## 5. Evaluasi 5 Model Sentimen terhadap Konsensus Manusia
Penggabungan kunci sumber dengan hasil prediksi OOF 5-fold benchmark (`40/40` baris cocok 1-ke-1) menghasilkan metrik evaluasi OOF berikut pada subset biner **`n=39`**:

| Kandidat Model | Benar / Total (`n=39`) | Accuracy (Manusia) | Macro F1 (Manusia) | Recall Negatif | Recall Positif | CM `[[TN,FP],[FN,TP]]` | Macro F1 (Sumber) & Selisih |
| --- | :---: | ---: | ---: | ---: | ---: | --- | --- |
| Baseline PR #6 (TF-IDF + LogReg C=0.1) | 30/39 (9 salah) | `0.7692` (`0.769231`) | `0.7668` (`0.766777`) | `0.6842` | `0.8500` | `[[13, 6], [3, 17]]` | `0.7668` (`delta=0.0000`) |
| Variant PR #20 (FeatureUnion + LogReg C=0.5) | 28/39 (11 salah) | `0.7179` (`0.717949`) | `0.7150` (`0.71495`) | `0.6316` | `0.8000` | `[[12, 7], [4, 16]]` | `0.7150` (`delta=0.0000`) |
| Fine-Tuned indobenchmark/indobert-base-p1 | 34/39 (5 salah) | `0.8718` (`0.871795`) | `0.8715` (`0.871457`) | `0.9474` | `0.8000` | `[[18, 1], [4, 16]]` | `0.8715` (`delta=0.0000`) |
| Zero-Shot 0xrsydn/nuansa-base | 34/39 (5 salah) | `0.8718` (`0.871795`) | `0.8715` (`0.871457`) | `0.9474` | `0.8000` | `[[18, 1], [4, 16]]` | `0.8715` (`delta=0.0000`) |
| Zero-Shot 0xrsydn/nuansa-large | 38/39 (1 salah) | `0.9744` (`0.974359`) | `0.9744` (`0.974359`) | `1.0000` | `0.9500` | `[[19, 0], [1, 19]]` | `0.9744` (`delta=0.0000`) |

*Catatan: Pada `n=39`, skor model terhadap Konsensus Manusia sama persis dengan skor terhadap Label Sintetis Sumber (`delta = 0.0000`) karena seluruh 39 baris biner memiliki label manusia dan sumber yang identik.*

### Perilaku 5 Model pada Kasus Ambigu `MV-012` (Sumber Sintetis = `negative`, Konsensus = `needs_review`)
*(Rekaman prediksi OOF menyimpan prediksi pasca-masking biner dan `prob_pos`, tanpa kolom prediksi 3-kelas `neutral` per baris.)*

| Kandidat Model | Prediksi Biner pada `MV-012` | `prob_pos` |
| --- | :---: | ---: |
| Baseline PR #6 (TF-IDF + LogReg C=0.1) | `negative` | `0.496241` |
| Variant PR #20 (FeatureUnion + LogReg C=0.5) | `negative` | `0.491342` |
| Fine-Tuned indobenchmark/indobert-base-p1 | `negative` | `0.009708` |
| Zero-Shot 0xrsydn/nuansa-base | `negative` | `0.273172` |
| Zero-Shot 0xrsydn/nuansa-large | `positive` | `0.653968` |

- Terlihat bahwa kedua model TF-IDF (`PR #6` `0.496241` dan `PR #20` `0.491342`) berada tepat di batas ketidakpastian (`~0.50`), `indobert-base-p1` dan `nuansa-base` memprediksi `negative`, sedangkan `nuansa-large` memprediksi `positive` (`0.653968`) — memperlihatkan bagaimana paksaan kontrak biner menghasilkan prediksi berseberangan antar-model pada kalimat datar/ambigu.

---

## 6. Kesimpulan dan Implikasi untuk Tahap Produksi
1. **Validitas Label Sintetis Terkonfirmasi:** Audit manual oleh 2 penilai mengonfirmasi konsistensi semantik label sintetis `WBS 5.5.2` (`39/39` biner cocok `100%`, `kappa = 1.0000`), sekaligus mengidentifikasi `1` kasus implisit ambigu (`MV-012`, `2.5%` sampel) yang wajar ditangani sebagai `needs_review`.
2. **Implikasi Kontrak API & Threshold:** Keberadaan kasus seperti `MV-012` menegaskan pentingnya penambahan mekanisme `neutral` / `needs_review` atau kalibrasi *confidence threshold* pada iterasi pasca-capstone, agar ulasan datar tidak dipaksa menjadi sentimen positif atau negatif palsu.
3. **Prioritas Pasca-Demo:** Tahap produksi berikutnya tetap wajib menggunakan data umpan balik peserta nyata yang telah dianonimkan untuk mengukur ulang kesepakatan penilai manusia serta mengevaluasi peningkatan kapasitas Cloud Run (`2–4 GiB`) jika beralih ke model transformer.
