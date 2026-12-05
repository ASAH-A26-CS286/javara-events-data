# KAMUS DATA DATASET INTENT (INTENT DATA DICTIONARY)
**WBS:** 5.5.1 · Dataset Intent Berlabel + Split Train/Test  
**Proyek:** Javara - Event Management & AI-Powered Promotional Content  
**Kode Tim:** A26-CS286  
**Mitra UMKM:** Javara (Food and Beverage / Artisan Pangan Lokal Indonesia)  
**Penyusun:** Krisna Indra Sakti Wibowo Nugroho (`DS002B6Y1898`) – Data Science Specialist  
**Penerima / Pengguna:** Aminadab Yunus (`AE355B6Y0166`) – Next-Gen AI Engineer  
**Referensi Penyelarasan:** `api-contract.md` (v1.2-draft §2.2 & §2.6) & `wbs.md` (v3.2 WBS 5.5.1, 6.2.1, 6.4.2, 8.4.2)  
**Tanggal Rilis:** 28 November 2026  
**Versi Dokumen:** 1.2.0  
**Klasifikasi:** Data Sintetis (*Synthetic Intent Dataset for AI Model Training*)

---

## 1. PENDAHULUAN & TUJUAN DATASET

Dataset ini disusun oleh tim Data Science (Krisna Indra) untuk diserahkan kepada tim Next-Gen AI (Aminadab Yunus) guna melatih dan mengevaluasi model klasifikasi *intent* buatan sendiri (*custom ML model* menggunakan TF-IDF + Logistic Regression / Linear SVM) tanpa AutoML dan tanpa ketergantungan API berbayar, sesuai checklist **Main Quest Gen AI Asah 2026**.

Dataset memuat 600 sampel teks ujaran (*utterances*) bahasa Indonesia alami yang mencerminkan pertanyaan riil calon pengunjung dan peserta kegiatan UMKM Javara, mencakup 3 gaya bahasa:
1. **Bahasa Formal:** Tata bahasa baku, sopan, dan terstruktur rapi.
2. **Bahasa Santai / Informal:** Percakapan sehari-hari khas pesan media sosial (*"min", "kak", "spill", "nongkrong"*).
3. **Typo & Slang:** Singkatan pesan singkat dan kesalahan ketik wajar pada keyboard ponsel (*"jdwl", "tgl brp", "gmn", "bsk"*).

---

## 2. TAKSONOMI 5 KELAS INTENT (INTENT TAXONOMY) & ALUR ROUTING

Selaras dengan `api-contract.md` v1.2-draft (§2.2 & §2.6) serta `wbs.md` v3.2 (WBS 6.2.1 & 6.4.2), berikut 5 label intent baku beserta aturan *routing* chatbot `/chat`:

| No | Label Intent | Definisi & Makna Bisnis | Jumlah Sampel | Alur Penanganan Sistem (`route` di `/chat`) |
|:--:|---|---|:---:|---|
| 1 | `tanya_event` | Pertanyaan seputar agenda kegiatan, tanggal, jam mulai/selesai, ruangan/lokasi acara spesifik, tema pilar, narasumber/chef kolaborator, dan materi lokakarya. | 120 (40 cluster) | `route: "event_context"` (`model_used: "rule-based"`). Dijawab langsung tanpa LLM dari `event_context` yang dikirim BE (`current_event`, `registered_events`, `upcoming_events`, bersumber dari database PostgreSQL via `GET /api/v1/events`). |
| 2 | `cara_daftar` | Pertanyaan tentang prosedur registrasi, tautan formulir pendaftaran, sisa kuota, status tiket RSVP, pembatalan (*cancel*), atau ganti jadwal (*reschedule*). | 120 (40 cluster) | `route: "template"` (`model_used: "template"`). Dijawab tanpa LLM menggunakan template panduan pendaftaran dan tautan halaman registrasi web. |
| 3 | `info_javara` | Pertanyaan tentang profil brand Javara, filosofi pangan artisan, produk pangan lokal yang dijual, jam operasional toko Kemang, fasilitas toko, dan petani mitra. | 120 (40 cluster) | `route: "rag"`. Diarahkan ke sistem RAG berbasis korpus pengetahuan publik Javara: ChromaDB + SLM self-host (`javara-events-slm`) $\rightarrow$ fallback LLM eksternal $\rightarrow$ fallback template. |
| 4 | `hubungi_admin` | Permintaan berbicara dengan staf manusia, nomor WhatsApp PIC, komplain pelayanan/fasilitas, kendala teknis form error, atau konfirmasi darurat. | 120 (40 cluster) | `route: "escalate"`. Pada kanal `telegram` (`escalate_to_admin: true`), BE meneruskan pesan ke grup Telegram admin; pada kanal `web` (`escalate_to_admin: false`), bot mengarahkan pengguna ke bot Telegram. |
| 5 | `di_luar_konteks` | Pertanyaan di luar ranah operasional Javara, F&B pangan lokal, dan kegiatan promosi (misal: crypto, perbaikan motor, wisata umum, politik, ramalan, tugas sekolah). | 120 (40 cluster) | `route: "out_of_scope"`. Bot menolak dengan santun tanpa LLM: *"Maaf, saya asisten virtual Javara yang hanya dapat membantu seputar kegiatan dan produk pangan lokal kami."* |

> [!NOTE]
> **Aturan Ambang Keyakinan (*Confidence Threshold*, `api-contract.md` §2.2 & §2.6):**  
> Apabila skor kepercayaan model `confidence < threshold`, maka `is_confident` bernilai `false` dan endpoint `/chat` mengarahkan respons ke `route: "clarification"` tanpa memanggil LLM untuk meminta pengguna memperjelas pertanyaannya.

---

## 3. ATURAN PEMBEDA LABEL (BOUNDARY RULES) & CONTOH KASUS

Untuk mencegah tabrakan kelas (*label noise*) dan ambiguitas klasifikasi, diterapkan batasan semantik yang tegas:

### 3.1. `tanya_event` vs `info_javara` (Lokasi & Alamat)
* **Aturan:** 
  * Jika menanyakan alamat toko, patokan toko, jam buka toko, atau fasilitas umum toko Kemang secara umum $\rightarrow$ **`info_javara`**.
  * Jika menanyakan ruangan, lantai, venue mitra, atau lokasi pelaksanaan dari **suatu kegiatan tertentu** $\rightarrow$ **`tanya_event`**.
* **Contoh Positif `info_javara`:** *"Alamat lengkap toko Javara Kemang di sebelah mana ya?"*
* **Contoh Positif `tanya_event`:** *"Workshop sourdough di Kemang diadainnya di lantai berapa kak?"*

### 3.2. `cara_daftar` vs `tanya_event` (Biaya & Pendaftaran)
* **Aturan:**
  * Sesuai batasan Project Plan, sistem Javara **tidak mengelola transaksi pembayaran tiket** (acara bersifat gratis atau pendaftaran reservasi kuota).
  * Pertanyaan mengenai alur pendaftaran, link form, status tiket, atau *"apakah pendaftaran ini berbayar atau gratis?"* $\rightarrow$ **`cara_daftar`**.
  * Pertanyaan mengenai agenda, narasumber, atau rundown acara $\rightarrow$ **`tanya_event`**.
* **Contoh Positif `cara_daftar`:** *"Gimana cara daftar workshop sourdough di web kak?"*
* **Contoh Positif `tanya_event`:** *"Rundown acara workshop ragi alami besok jam berapa aja?"*

### 3.3. `hubungi_admin` vs `cara_daftar` (Kendala Teknis)
* **Aturan:**
  * Pertanyaan prosedur normal registrasi $\rightarrow$ **`cara_daftar`**.
  * Laporan error sistem, tombol tidak bisa diklik, form gagal submit, komplain fasilitas, atau permintaan eskalasi ke manusia $\rightarrow$ **`hubungi_admin`**.
* **Contoh Positif `hubungi_admin`:** *"Kak tolong form pendaftaranku error terus gak bisa disubmit."*
* **Contoh Positif `cara_daftar`:** *"Link formulir pendaftaran cooking class di sebelah mana ya?"*

---

## 4. STRUKTUR KOLOM & LOKASI BERKAS

* **Generator & Splitter Script:** `scripts/generate_intent_dataset.py`
* **Kamus Data:** `docs/data-dictionary/INTENT_DATA_DICTIONARY.md`
* **Berkas CSV Output:** `data/intent/intent_dataset_full.csv`, `data/intent/intent_train.csv`, dan `data/intent/intent_test.csv`

Seluruh berkas disimpan dalam format CSV standar (UTF-8, tanpa baris komentar) dengan 5 atribut:

| Nama Kolom | Tipe Data | Deskripsi Atribut | Contoh Data |
|---|---|---|---|
| `id` | String | Identifikator unik data sampel (`INT-XXXX`). | `INT-0042` |
| `text` | Text | Kalimat pertanyaan pengguna dalam bahasa Indonesia alami. | `Jadwal workshop teh Javara bulan ini tanggal berapa aja kak?` |
| `intent` | String | Label target klasifikasi (1 dari 5 kelas baku). | `tanya_event` |
| `style` | String | Ragam gaya bahasa (`formal`, `informal`, `typo_slang`). | `informal` |
| `cluster_id` | String | Kunci penanda rumpun parafrasa semantik untuk isolasi data. | `tanya_event_c01` |

---

## 5. METODOLOGI SPLIT ANTI-DATA LEAKAGE (GROUP-BASED STRATIFIED)

Untuk mematuhi kaidah evaluasi Machine Learning yang valid dan menghindari *data leakage*:
1. **Cluster Paraphrase Isolation:**
   * Setiap topik/cluster memuat 3 variasi kalimat (`formal`, `informal`, `typo_slang`) yang memiliki `cluster_id` yang sama.
   * Pemisahan Train dan Test dilakukan pada **level `cluster_id`**, sehingga variasi parafrasa yang identik secara semantik **100% terisolasi** dan tidak pernah muncul di set Train dan Test sekaligus.
2. **Proporsi Pembagian Data:**
   * **Full Dataset (`data/intent/intent_dataset_full.csv`):** 600 baris (100,0%)
   * **Train Set (`data/intent/intent_train.csv`):** 450 baris (**75,0%**) — 30 cluster / 90 sampel per kelas.
   * **Test Set (`data/intent/intent_test.csv`):** 150 baris (**25,0%**) — 10 cluster / 30 sampel per kelas.
3. **Pemenuhan Syarat Uji Playbook & WBS (`wbs.md` 5.5.1 & 8.4.2):**
   * Setiap kelas pada Test Set memiliki **tepat 10 cluster/topik unik baru** yang belum pernah dilihat oleh model pada Train Set.
   * Khusus kelas `di_luar_konteks`, syarat pengujian minimal 10 skenario pertanyaan luar topik (WBS 8.4.2) terpenuhi sempurna (**10 cluster unik / 30 sampel variasi**).
4. **Verifikasi Otomatis:**
   * **Overlap `cluster_id`:** 0 (Zero Leakage terbukti).
   * **Duplikat teks eksak:** 0 kalimat duplikat.
