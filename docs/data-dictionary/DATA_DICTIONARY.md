# KAMUS DATA (DATA DICTIONARY)
**Proyek:** Javara - Event Management & AI-Powered Promotional Content  
**Kode Tim:** A26-CS286  
**Penanggung Jawab:** Krisna Indra Sakti Wibowo Nugroho (`DS002B6Y1898`) – Data Science Specialist  
**Klasifikasi Dataset:** Data Sintetis (*Synthetic Data for Academic Capstone Asah 2026*)  
**Versi Dokumen:** 1.2.0  
**Tanggal Rilis:** 28 November 2026  
**Status:** Disinkronkan dengan Kontrak Data v1.2.0 & Kontrak API v1.2-draft

---

## 1. RINGKASAN STRUKTUR DATA

Dataset ini dirancang untuk mendukung operasional pengelolaan kegiatan promosi pada UMKM Javara (khususnya *Flagship Store* Kemang dan lokasi mitra kolaborasi). Seluruh data terdistribusi ke dalam 4 (empat) entitas relasional (total 28 atribut kolom):

1. **`events`** (10 kolom): Menyimpan master data seluruh agenda kegiatan promosi, lokakarya (*workshop*), sesi cicip pangan (*tasting*), dan kolaborasi Javara Culture.
2. **`registrations`** (6 kolom): Menyimpan catatan pendaftaran (RSVP) dari calon peserta/pengunjung.
3. **`attendances`** (5 kolom): Menyimpan catatan kehadiran fisik peserta di lokasi yang diverifikasi manual oleh admin.
4. **`feedbacks`** (7 kolom): Menyimpan catatan ulasan, label sentimen, serta skor kepercayaan (*confidence*) peserta pasca-kegiatan (H+1).

---

## 2. DETAIL KAMUS DATA PER ENTITAS

### 2.1. Entitas: `events` (10 Kolom)
* **Deskripsi:** Entitas utama yang memuat profil setiap kegiatan yang diselenggarakan oleh Javara.
* **Primary Key:** `event_id`
* **Foreign Key:** Tidak ada

| Nama Kolom | Tipe Data (SQL / Pandas) | Satuan / Format | Nullable | Rentang Nilai / Pilihan Valid | Deskripsi & Makna Bisnis | Contoh Data | Penanganan Missing Value | Divisi Pengguna |
|---|---|---|:---:|---|---|---|---|---|
| `event_id` | `VARCHAR(16)` / `string` | `EVT-YYYYMMDD-XXX` | NO | Tepat 16 karakter, Unik | Identifikator unik untuk setiap kegiatan. | `EVT-20250115-001` | Tidak boleh null (Ditolak oleh sistem backend jika kosong). | BE, DS |
| `title` | `VARCHAR(150)` / `string` | Teks Bebas | NO | 5 – 150 karakter | Judul resmi kegiatan promosi atau kolaborasi Javara Culture. | `Artisan Tea Blending & Heritage Food Tasting` | Wajib diisi pada form admin. Ditolak jika kosong. | FE, BE, AE |
| `theme` | `ENUM` / `category` | Enum String (`snake_case`) | NO | `shop`, `eat`, `learn`, `artisan_collab`, `workshop_tasting` | Kategori tema kegiatan sesuai pilar Javara Culture. | `workshop_tasting` | Wajib dipilih pada form admin. Ditolak dengan pesan error jika kosong. | FE, DS |
| `scheduled_at` | `TIMESTAMPTZ` / `datetime64[ns, UTC]` | ISO 8601 UTC (`YYYY-MM-DDTHH:mm:ssZ` / `.sssZ`) | NO | Rentang: 2025-01-01 s/d 2026-12-31 | Waktu pelaksanaan kegiatan (disimpan dalam UTC). Jam wajar 09:00–19:00 WIB (02:00–12:00 UTC). | `2025-01-15T03:00:00Z` | Wajib format datetime ISO 8601 UTC valid. | FE, BE, Cloud Scheduler |
| `location_type` | `ENUM` / `category` | Enum String (`snake_case`) | NO | `javara_store_kemang`, `partner_location` | Klasifikasi lokasi kegiatan untuk komparasi performa toko vs lokasi mitra. | `javara_store_kemang` | Wajib dipilih pada form admin. Ditolak dengan pesan error jika kosong. | DS, FE |
| `location_name` | `VARCHAR(255)` / `string` | Alamat / Tempat | NO | 5 – 255 karakter | Nama venue atau alamat fisik lengkap tempat kegiatan berlangsung. | `Javara Flagship Store, Jl. Kemang Raya No. 55, Jakarta Selatan` | Wajib diisi nama/alamat fisik valid. | FE, AE |
| `collaborator` | `VARCHAR(100)` / `string` | Nama Entitas | YES | Bebas, maks 100 karakter | Nama mitra kolaborator (Chef, barista, resto, komunitas). | `Chef Ragil & Komunitas Slow Food` | Diisi `null` jika kegiatan mandiri Javara. | FE, AE, DS |
| `target_participants` | `INTEGER` / `int64` | Jiwa (Orang) | NO | Integer $\ge 1$ (Pembangkitan sintetis: $15 \le n \le 100$) | Target kapasitas peserta yang diharapkan hadir oleh manajemen Javara. | `30` | Validasi input: wajib integer $\ge 1$. | DS, FE |
| `status` | `ENUM` / `category` | Enum String (`snake_case`) | NO | `draft`, `published`, `ongoing`, `completed`, `cancelled` | Status siklus hidup kegiatan. | `completed` | Default sistem awal saat dibuat adalah `draft`. | FE, BE |
| `created_at` | `TIMESTAMPTZ` / `datetime64[ns, UTC]` | ISO 8601 UTC (`YYYY-MM-DDTHH:mm:ssZ` / `.sssZ`) | NO | Timestamp UTC valid | Waktu pertama kali data event dimasukkan ke sistem. | `2024-12-28T08:30:00Z` | Auto-generated oleh sistem backend. | BE |

---

### 2.2. Entitas: `registrations` (6 Kolom)
* **Deskripsi:** Menyimpan catatan pendaftaran pengunjung pada event tertentu.
* **Primary Key:** `registration_id`
* **Foreign Key:** `event_id` $\rightarrow$ `events.event_id`
* **Unique Constraint:** (`event_id`, `user_contact`)

| Nama Kolom | Tipe Data (SQL / Pandas) | Satuan / Format | Nullable | Rentang Nilai / Pilihan Valid | Deskripsi & Makna Bisnis | Contoh Data | Penanganan Missing Value | Divisi Pengguna |
|---|---|---|:---:|---|---|---|---|---|
| `registration_id` | `VARCHAR(17)` / `string` | `REG-YYYYMMDD-XXXX` | NO | Tepat 17 karakter, Unik | Identifikator unik tiket pendaftaran peserta. | `REG-20250110-0001` | Auto-generated oleh backend. | BE, DS |
| `event_id` | `VARCHAR(16)` / `string` | `EVT-YYYYMMDD-XXX` | NO | Foreign Key valid | ID kegiatan yang didaftarkan oleh peserta. | `EVT-20250115-001` | Wajib ada referensi valid ke tabel `events`. | BE, DS |
| `user_name` | `VARCHAR(100)` / `string` | Nama Lengkap | NO | 3 – 100 karakter | Nama pendaftar (Synthetic, nama fiktif Indonesia). | `Aditya Pratama` | Wajib diisi pada form registrasi. | FE, BE |
| `user_contact` | `VARCHAR(100)` / `string` | Email / Nomor HP | NO | Email lowercase / format nomor HP `08xxxxxxxxxx` | Kontak aktif peserta. Unik per `event_id` untuk mencegah pendaftaran dobel. | `aditya.pratama@example.com` | Wajib diisi. Format divalidasi regex dan di-trim. | BE, FE |
| `telegram_chat_id` | `VARCHAR(50)` / `string` | ID Numerik String | YES | Numerik (opsional) | ID Telegram peserta jika opt-in notifikasi pengingat H-1 (terhubung tabel `telegram_links`). | `184920491` | `null` jika peserta tidak menautkan akun bot. | BE, Telegram |
| `registered_at` | `TIMESTAMPTZ` / `datetime64[ns, UTC]` | ISO 8601 UTC (`YYYY-MM-DDTHH:mm:ssZ` / `.sssZ`) | NO | Harus $\le$ `events.scheduled_at` | Waktu submit formulir pendaftaran. | `2025-01-10T07:22:10Z` | Auto-generated saat request pendaftaran sukses. | DS, BE |

---

### 2.3. Entitas: `attendances` (5 Kolom)
* **Deskripsi:** Catatan verifikasi fisik kehadiran peserta saat kegiatan berlangsung di meja registrasi.
* **Primary Key:** `attendance_id`
* **Foreign Key:** `registration_id` $\rightarrow$ `registrations.registration_id`, `event_id` $\rightarrow$ `events.event_id`
* **Unique Constraint:** `registration_id` (Relasi 1:1)

| Nama Kolom | Tipe Data (SQL / Pandas) | Satuan / Format | Nullable | Rentang Nilai / Pilihan Valid | Deskripsi & Makna Bisnis | Contoh Data | Penanganan Missing Value | Divisi Pengguna |
|---|---|---|:---:|---|---|---|---|---|
| `attendance_id` | `VARCHAR(17)` / `string` | `ATT-YYYYMMDD-XXXX` | NO | Tepat 17 karakter, Unik | Identifikator unik catatan absensi fisik. | `ATT-20250115-0001` | Auto-generated oleh backend. | BE, DS |
| `registration_id` | `VARCHAR(17)` / `string` | `REG-YYYYMMDD-XXXX` | NO | Foreign Key (1:1), Unik | Referensi tiket pendaftar yang diabsen (Unique 1:1). | `REG-20250110-0001` | Wajib terdaftar di tabel `registrations`. | BE, DS |
| `event_id` | `VARCHAR(16)` / `string` | `EVT-YYYYMMDD-XXX` | NO | Foreign Key | ID event presensi (wajib sama dengan `registrations.event_id`). | `EVT-20250115-001` | Wajib cocok dengan event pada tiket pendaftaran. | BE, DS |
| `is_attended` | `BOOLEAN` / `bool` | Boolean | NO | `true` atau `false` | Status fisik apakah peserta hadir di lokasi acara. | `true` | Default `false` sebelum di-checklist oleh admin. | DS, FE |
| `attended_at` | `TIMESTAMPTZ` / `datetime64[ns, UTC]` | ISO 8601 UTC (`YYYY-MM-DDTHH:mm:ssZ` / `.sssZ`) | YES | Jam check-in aktual | Waktu kedatangan di meja registrasi. Wajib terisi jika `is_attended = true`. | `2025-01-15T02:45:12Z` | Reset menjadi `null` jika admin membatalkan checklist `is_attended` ke `false`. | BE, DS |

---

### 2.4. Entitas: `feedbacks` (7 Kolom)
* **Deskripsi:** Ulasan evaluasi peserta pasca-kegiatan untuk menilai mutu acara, klasifikasi sentimen, dan tingkat keyakinan model.
* **Primary Key:** `feedback_id`
* **Foreign Key:** `registration_id` $\rightarrow$ `registrations.registration_id`, `event_id` $\rightarrow$ `events.event_id`
* **Unique Constraint:** `registration_id` (Relasi 1:1)

| Nama Kolom | Tipe Data (SQL / Pandas) | Satuan / Format | Nullable | Rentang Nilai / Pilihan Valid | Deskripsi & Makna Bisnis | Contoh Data | Penanganan Missing Value | Divisi Pengguna |
|---|---|---|:---:|---|---|---|---|---|
| `feedback_id` | `VARCHAR(17)` / `string` | `FDB-YYYYMMDD-XXXX` | NO | Tepat 17 karakter, Unik | Identifikator unik ulasan peserta. | `FDB-20250116-0001` | Auto-generated oleh sistem. | BE, DS |
| `registration_id` | `VARCHAR(17)` / `string` | `REG-YYYYMMDD-XXXX` | NO | Foreign Key (1:1), Unik | Tiket pendaftar pengirim ulasan (hanya peserta yang hadir `is_attended = true`). | `REG-20250110-0001` | Wajib merujuk pendaftar hadir terverifikasi. | BE, DS |
| `event_id` | `VARCHAR(16)` / `string` | `EVT-YYYYMMDD-XXX` | NO | Foreign Key | ID event yang diulas (wajib sama dengan `registrations.event_id`). | `EVT-20250115-001` | Wajib cocok dengan event pendaftaran. | BE, DS |
| `feedback_text` | `TEXT` / `string` | Kalimat Bahasa Indonesia | NO | 1 – 1.000 karakter (setelah *trim*) | Komentar peserta tentang produk pangan artisan, pemateri, tempat, atau suasana. | `Workshopnya sangat inspiratif! Pangan lokal Javara ternyata luar biasa.` | Ditolak jika kosong setelah di-trim (minimal 1 karakter, maksimal 1.000 karakter). | AE, DS |
| `sentiment` | `ENUM` / `category` | Enum String (`snake_case`) | YES | `positive`, `negative` | Label sentimen ulasan (hasil inferensi model NLP scikit-learn; filter `unclassified` di API bila `null`). | `positive` | Boleh `null` sementara jika klasifikasi belum tersedia/gagal (ditangani skrip backfill). | DS, FE |
| `confidence` | `DOUBLE PRECISION` / `float64` | Rasio `0.0 – 1.0` | YES | Rentang `[0.0, 1.0]` atau `null` | Skor kepercayaan model klasifikasi sentimen terhadap label `sentiment`. | `0.94` | Wajib `null` jika `sentiment = null`; wajib terisi pada rentang `0.0–1.0` jika `sentiment` terisi. | AE, DS, FE |
| `submitted_at` | `TIMESTAMPTZ` / `datetime64[ns, UTC]` | ISO 8601 UTC (`YYYY-MM-DDTHH:mm:ssZ` / `.sssZ`) | NO | Harus $\ge$ `events.scheduled_at` | Waktu pengiriman ulasan pasca-acara (umumnya H+1). | `2025-01-16T04:10:00Z` | Auto-generated saat ulasan disubmit. | BE, DS |

---

## 3. RELASI DAN KARDINALITAS (ENTITY RELATIONSHIPS)

```text
  [ events ] (1)
      │
      ├───< (N) [ registrations ] (1) ──── (1) [ attendances ]
      │                 │
      │                 └─── (0..1) [ feedbacks ] (syarat bisnis: attendances.is_attended = true)
      │
      └───< (N) [ attendances ]
```

* **`events` ke `registrations` (1 : N):** Satu acara dapat memiliki banyak peserta terdaftar ($n \ge 0$, dapat melebihi target kuota karena overbooking).
* **`registrations` ke `attendances` (1 : 1):** Setiap pendaftaran memiliki tepat satu rekam status kehadiran.
* **`events` ke `attendances` (1 : N):** Satu acara memiliki banyak rekam kehadiran peserta.
* **`registrations` ke `feedbacks` (1 : 0..1):** Setiap pendaftaran maksimal memiliki satu ulasan, dengan syarat bisnis peserta berstatus hadir (`attendances.is_attended = true`).

---

## 4. KAMUS FITUR PERHITUNGAN METRIK BISNIS (BUSINESS METRICS)

> [!NOTE]
> **Disclaimer Metrik:** Kolom *Target Ideal* di bawah ini merupakan **asumsi benchmark internal untuk simulasi dashboard analitik data sintetis**, bukan target resmi dari manajemen UMKM Javara. Seluruh metrik dihitung dan disimpan dalam skala **rasio `0–1` (4 desimal)** selaras `api-contract.md` §3.1 dan `wbs.md` 5.3.1, dengan *guard clause* pencegah error *division by zero*. Tampilan persentase hanya dikonversi pada lapisan UI Front-End.

| Nama Metrik | Formula Matematis & Guard Clause | Tipe Output | Interpretasi Bisnis Javara | Target Ideal (Simulasi) |
|---|---|:---:|---|:---:|
| **`fill_rate`** | $\text{round}\left(\frac{\text{total\_registrations}}{\text{target\_participants}}, 4\right)$<br>*(Guard: jika `target_participants` $\le 0 \rightarrow$ `null`)* | Rasio `0–1` (UI: Persentase %) | Menilai daya tarik promosi awal dan efektivitas kampanye media sosial. Boleh > `1.0` jika overbooking. | $\ge 1.0000$ (UI: 100%) |
| **`attendance_rate`** | $\text{round}\left(\frac{\text{total\_attendances}}{\text{total\_registrations}}, 4\right)$<br>*(Guard: jika `total_registrations` $= 0 \rightarrow$ `null`)* | Rasio `0–1` (UI: Persentase %) | Mengukur komitmen pendaftar untuk benar-benar datang ke lokasi fisik toko/mitra. | $\ge 0.7500$ (UI: 75%) |
| **`achievement_rate`** | $\text{round}\left(\frac{\text{total\_attendances}}{\text{target\_participants}}, 4\right)$<br>*(Guard: jika `target_participants` $\le 0 \rightarrow$ `null`)* | Rasio `0–1` (UI: Persentase %) | Mengukur ketercapaian target traffic fisik pengunjung ke Javara Store Kemang / Lokasi Mitra. Boleh > `1.0`. | $\ge 0.8000$ (UI: 80%) |
| **`no_show_rate`** | $\text{round}(1.0 - \text{attendance\_rate}, 4)$<br>*(Guard: jika `total_registrations` $= 0 \rightarrow$ `null`, bukan `1.0`)* | Rasio `0–1` (UI: Persentase %) | Mengidentifikasi rasio ketidakhadiran pendaftar untuk evaluasi pengingat bot dan waktu pelaksanaan. | $\le 0.2500$ (UI: 25%) |
| **`positive_feedback_rate`** | $\text{round}\left(\frac{\text{total\_positive\_feedbacks}}{\text{total\_feedbacks} - \text{unclassified\_feedbacks}}, 4\right)$<br>*(Guard: jika penyebut $\le 0 \rightarrow$ `null`; `unclassified_feedbacks` dikecualikan dari penyebut)* | Rasio `0–1` (UI: Persentase %) | Mengukur kepuasan pengunjung terhadap pengalaman pangan lokal dan pelayanan Javara. | $\ge 0.8500$ (UI: 85%) |
