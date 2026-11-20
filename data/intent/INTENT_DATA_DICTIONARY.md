# KAMUS DATA DATASET INTENT (INTENT DATA DICTIONARY)
**WBS:** 5.5.1 · Dataset Intent Berlabel + Split Train/Test  
**Program:** Asah 2026 led by Dicoding supported by GoTo  
**Tim Capstone:** A26-CS286  
**Mitra UMKM:** Javara (Food and Beverage / Artisan Pangan Lokal Indonesia)  
**Penyusun:** Krisna Indra Sakti Wibowo Nugroho (`DS002B6Y1898`) – Data Science Specialist  
**Penerima / Pengguna:** Aminadab Yunus (`AE355B6Y0166`) – Next-Gen AI Engineer  
**Tanggal Rilis:** 22 – 28 November 2026  
**Klasifikasi:** Data Sintetis (*Synthetic Intent Dataset for AI Model Training*)

---

## 1. PENDAHULUAN & TUJUAN DATASET

Dataset ini dibuat oleh tim Data Science (Krisna Indra) untuk diserahkan kepada tim Next-Gen AI (Aminadab Yunus) guna melatih model klasifikasi intent buatan sendiri (*custom ML model* menggunakan TF-IDF + Logistic Regression / Linear SVM) tanpa AutoML dan tanpa langsung bergantung pada API berbayar, sesuai checklist **Main Quest Gen AI Asah 2026**.

Dataset ini memuat teks pertanyaan calon pengunjung atau peserta dalam bahasa Indonesia sehari-hari, mencakup ragam gaya bahasa:
1. **Bahasa Formal:** Tata bahasa baku dan lengkap.
2. **Bahasa Santai / Informal:** Percakapan ramah pengunjung media sosial/chat (*"min", "kak", "spill"*).
3. **Typo & Slang:** Salah ketik umum ponsel dan singkatan (*"tgl brp", "dftar dmn", "jdwl"*).

---

## 2. DEFINISI 5 KELAS INTENT (INTENT TAXONOMY)

| No | Label Intent | Definisi & Makna Bisnis | Contoh Pertanyaan | Alur Penanganan Sistem (Routing) |
|:--:|---|---|---|---|
| 1 | `info_event` | Pertanyaan seputar agenda, tanggal, jam, lokasi toko/mitra, tema, pembicara/kolaborator, atau biaya kegiatan. | *"min jadwal workshop teh tgl brp ya?"*, *"lokasi acaranya di kemang sebelah mana?"* | Back-End mengambil data event aktif dari database PostgreSQL. |
| 2 | `cara_daftar` | Pertanyaan tentang prosedur registrasi, link formulir, sisa slot kuota, atau konfirmasi RSVP. | *"cara daftarnya gimana ya kak?"*, *"kuota workshopnya masih ada ga min?"* | Back-End membalas dengan panduan alur form registrasi web Javara. |
| 3 | `info_javara` | Pertanyaan tentang profil brand Javara, filosofi pangan artisan nusantara, jam buka toko Kemang, dan petani lokal. | *"javara itu jual produk apa aja kak?"*, *"toko kemang buka jam berapa sampai jam berapa?"* | Diarahkan ke sistem RAG (ChromaDB + SLM/Gemini) berbasis informasi publik Javara. |
| 4 | `hubungi_admin` | Permintaan berbicara langsung dengan narahubung manusia, nomor WhatsApp PIC, komplain fasilitas, atau kendala pendaftaran. | *"minta no wa admin dong kak"*, *"form pendaftaranku error terus tolong dibantu"* | Menampilkan kontak WhatsApp PIC atau meneruskan pesan ke grup Telegram admin Javara. |
| 5 | `out_of_context` | Pertanyaan di luar konteks bisnis Javara, kuliner, dan event (pertanyaan umum, politik, ramalan, random). | *"berapa harga bitcoin hari ini?"*, *"cara benerin motor mogok gimana?"* | Sistem menolak dengan sopan: *"Maaf, saya hanya dapat membantu informasi seputar Javara dan kegiatan promosi kami."* |

---

## 3. STRUKTUR KOLOM DATASET

Berkas tersimpan dalam format CSV UTF-8 dengan kolom berikut:

| Nama Kolom | Tipe Data | Deskripsi | Contoh Data |
|---|---|---|---|
| `id` | String | Identifikator unik data sampel (`INT-XXXX`). | `INT-0042` |
| `text` | Text | Kalimat pertanyaan pengguna dalam bahasa Indonesia. | `min event workshop selanjutnya tgl brp ya?` |
| `intent` | String (Categorical) | Label target klasifikasi (1 dari 5 intent baku). | `info_event` |
| `style` | String | Gaya bahasa teks (`formal`, `informal`, `typo_slang`, `variation`). | `informal` |
| `cluster_id` | String | Penanda rumpun variasi pertanyaan untuk mencegah kebocoran data. | `info_event_2` |

---

## 4. METODOLOGI SPLIT TRAIN/TEST (ANTI-DATA LEAKAGE)

Untuk memenuhi standar evaluasi model Machine Learning Asah 2026:
* **Stratified Cluster Grouping:** Pembagian data latih (*train*) dan data uji (*test*) dilakukan dengan mengelompokkan kalimat berdasar `cluster_id`. Kalimat yang memiliki struktur parafrasa mirip **tidak boleh tersebar di train dan test sekaligus**.
* **Proporsi:** 
  * **Train Set (`intent_train.csv`):** 449 baris (78,1%)
  * **Test Set (`intent_test.csv`):** 126 baris (21,9%)
* **Distribusi Kelas yang Seimbang:**
  * `info_event`: Train 92 \| Test 23
  * `cara_daftar`: Train 91 \| Test 24
  * `info_javara`: Train 89 \| Test 26
  * `hubungi_admin`: Train 88 \| Test 27
  * `out_of_context`: Train 89 \| Test 26

Dataset ini telah diverifikasi bebas bocor dan siap digunakan langsung oleh Aminadab untuk ekstraksi TF-IDF dan pelatihan model klasifikasi.
