# Knowledge Base Informasi Publik Javara & FAQ Event (WBS 5.5.3)

Korpus pengetahuan (*knowledge base*) berbahasa Indonesia untuk mendukung sistem **Retrieval-Augmented Generation (RAG)** asisten virtual **"Tanya Javara"** pada proyek *Javara Event Management & AI-Powered Promotional Content* (Tim Capstone **A26-CS286**, Asah 2026).

---

## 1. Tujuan & Peran dalam Arsitektur Sistem

Berdasarkan `DATA_CONTRACT.md` v1.2.0 dan `INTENT_DATA_DICTIONARY.md` v1.2.0, chatbot `/chat` membagi pertanyaan pengguna ke dalam 5 kelas *intent*:

1. **`info_javara` (konsumen utama `public/`):** Pertanyaan seputar profil Javara, filosofi *Javara Culture*, alamat *flagship store* Kemang, serta kategori dan contoh produk pangan lokal. Ditangani melalui jalur RAG (`route: "rag"`).
2. **`tanya_event` & `cara_daftar` & `hubungi_admin` (referensi simulasi `dummy/`):** Di jalur produksi sesuai `api-contract.md`, `tanya_event` dijawab dari `event_context` *Back-End* (`route: "event_context"`), `cara_daftar` menggunakan template pendaftaran web (`route: "template"`), dan `hubungi_admin` menggunakan alur eskalasi (`route: "escalate"`). Berkas [`dummy/event-faq.md`](dummy/event-faq.md) disediakan secara terpisah khusus sebagai korpus **simulasi (`DUMMY DATA`)** untuk kebutuhan pengembangan, uji coba RAG, dan validasi FAQ event tanpa mencampuradukkan data uji dengan fakta publik resmi.

---

## 2. Struktur Direktori & Pemetaan Path Repo `javara-events-data` v1.2.0

* **Path Aktual pada Repo (`javara-events-data` v1.2.0):** `data/knowledge-base/`
* **Catatan Sinkronisasi Spesifikasi (`5.5.3.md`):** Dokumen tugas awal `5.5.3.md` menyebut folder generik `knowledge-base/`, sedangkan struktur standar repositori data v1.2.0 menempatkan folder placeholder `data/knowledge-base/.gitkeep`. Oleh karena itu, seluruh artefak WBS 5.5.3 menggunakan path aktual **`data/knowledge-base/`**.
* **Prosedur *Drop-In* saat Penggabungan Akhir:** Saat berkas rekan digabungkan ke `javara-events-data`, hapus berkas placeholder `data/knowledge-base/.gitkeep` dan salin ke-7 berkas di direktori ini dengan mempertahankan struktur relatifnya.

```text
data/knowledge-base/
├── README.md
├── public/
│   ├── javara-profile.md
│   ├── javara-culture.md
│   ├── flagship-store-kemang.md
│   └── product-categories.md
├── dummy/
│   └── event-faq.md
└── sources/
    └── source-register.md
```

---

## 3. Aturan Pemisahan `PUBLIC INFORMATION` vs `DUMMY DATA` & Panduan Chunking RAG

### 3.1. Prinsip Tata Kelola Sumber
1. **Pemisahan Mutlak:** Dokumen di folder `public/` hanya memuat fakta terverifikasi dari situs resmi `https://javara.co.id/` berstatus `HTTP 200` pada `2026-12-05` dan wajib bertanda `> Status: PUBLIC INFORMATION`. Dokumen di `dummy/` wajib bertanda `> Status: DUMMY DATA` serta penanda `[DUMMY]` pada tiap pertanyaan dan jawaban simulasi.
2. **Transparansi Keterbatasan Data (*Zero Fabrication*):** Detail operasional yang tidak dipublikasikan di sumber resmi yang berhasil diakses (seperti jam buka harian gerai Kemang, ketersediaan parkir, dan jadwal event nyata 2026) **tidak dikarang** dari asumsi maupun disalin dari data uji sementara, melainkan dicatat eksplisit pada bagian `## Catatan`.
3. **Kesesuaian dengan Pipeline RAG `javara-events-ai`:** Pemeriksaan baca-saja terhadap repo AI (`rag/README.md`, `rag/kb.py`, `rag/build_index.py`) menunjukkan bahwa *builder* ChromaDB repo AI memecah dokumen berdasarkan heading (`#` s/d `######`) dengan batas `MAX_CHARS = 600` dan `OVERLAP_MAX_CHARS = 200`, mengabaikan `README.md`, dan mengharapkan metadata dokumen (`title`, `source`, `is_dummy`, `category`) di tiap chunk.

### 3.2. Pedoman *Chunking* dan Pengindeksan
* Setiap subbagian `###` pada `public/*.md` dan `dummy/event-faq.md` ditulis ringkas dan berdiri sendiri (*self-contained*, $\le 600$ karakter per subbagian) agar tetap utuh bermakna meskipun hanya satu *chunk* teratas yang terambil oleh penelusuran vektor.
* Saat mengindeks ke ChromaDB: **hanya indeks berkas di `public/` dan `dummy/`** (`README.md` dan `sources/source-register.md` dikecualikan dari indeks percakapan pengguna).
* Setiap *chunk* **wajib membawa metadata sumber** (`doc_id`, `section`, `source_urls`, `status_klasifikasi`, dan `is_dummy: false` untuk `public/` vs `is_dummy: true` untuk `dummy/`).
* **Larangan *Cross-Boundary Chunking*:** Pemotong teks (*splitter*) dilarang menggabungkan paragraf atau *heading* melintasi batas dokumen `public/` dan `dummy/`. Pada mode produksi, sistem wajib memprioritaskan `is_dummy: false` untuk pertanyaan fakta perusahaan/toko.

---

## 4. Daftar Isi Dokumen Knowledge Base

| No | Dokumen | Klasifikasi | Ringkasan Isi |
|:--:|---|---|---|
| 1 | [`public/javara-profile.md`](public/javara-profile.md) | `PUBLIC INFORMATION` | Profil PT Kampung Kearifan Indonesia / Javara, fokus biodiversitas pangan Nusantara, skala rantai pasok petani/artisan, penghargaan, dan kontak resmi. |
| 2 | [`public/javara-culture.md`](public/javara-culture.md) | `PUBLIC INFORMATION` | Filosofi *Javara Culture*, tiga pilar (*Shop, Eat, Learn*), program edukasi *ExploRasa*, tiga lokasi gerai, dan kolaborasi terdokumentasi. |
| 3 | [`public/flagship-store-kemang.md`](public/flagship-store-kemang.md) | `PUBLIC INFORMATION` | Lokasi resmi *Javara Culture Kemang* (`Graha BS 1st Floor, Jl. Kemang Utara A No.3`), kontak resmi, fungsi ruang, serta daftar eksplisit info kunjungan yang belum terverifikasi. |
| 4 | [`public/product-categories.md`](public/product-categories.md) | `PUBLIC INFORMATION` | 14 kategori produk ritel resmi di `javara.co.id/products/` beserta contoh produk terverifikasi (*Heritage Rice*, *Bali Artisan Salt*, *Indonesia Spice Heritage*, dll.). |
| 5 | [`dummy/event-faq.md`](dummy/event-faq.md) | `DUMMY DATA` | 20 pasangan Q&A simulasi bertanda `[DUMMY]` mencakup 8 topik FAQ event selaras kontrak data v1.2.0 (`5` tema, registrasi web, absensi admin, eskalasi admin). |
| 6 | [`sources/source-register.md`](sources/source-register.md) | `SOURCE AUDIT` | Register lengkap seluruh 28 URL `HTTP 200` yang digunakan, referensi kontrak internal, dan daftar sumber yang gagal/dibatasi beserta dampaknya. |
