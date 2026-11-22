# KAMUS DATA (DATA DICTIONARY)
**Proyek:** Javara - Event Management & AI-Powered Promotional Content  
**Kode Tim:** A26-CS286  
**Penanggung Jawab:** Krisna Indra Sakti Wibowo Nugroho (`DS002B6Y1898`) – Data Science Specialist  
**Klasifikasi Dataset:** Data Sintetis (*Synthetic Data for Academic Capstone Asah 2026*)  
**Versi Dokumen:** 1.1.0  
**Tanggal Rilis:** 21 November 2026  
**Status:** Disinkronkan dengan Kontrak Data v1.1.0 (Final)

---

## 1. RINGKASAN STRUKTUR DATA

Dataset ini dirancang untuk mendukung operasional pengelolaan kegiatan promosi pada UMKM Javara (khususnya *Flagship Store* Kemang dan lokasi mitra kolaborasi). Seluruh data terdistribusi ke dalam 4 (empat) entitas relasional:

1. **`events`**: Menyimpan master data seluruh agenda kegiatan promosi, lokakarya (*workshop*), sesi cicip pangan (*tasting*), dan kolaborasi Javara Culture.
2. **`registrations`**: Menyimpan catatan pendaftaran (RSVP) dari calon peserta/pengunjung.
3. **`attendances`**: Menyimpan catatan kehadiran fisik peserta di lokasi yang diverifikasi manual oleh admin.
4. **`feedbacks`**: Menyimpan catatan ulasan dan sentimen peserta yang dikumpulkan pasca-kegiatan (H+1).

---

## 2. DETAIL KAMUS DATA PER ENTITAS

### 2.1. Entitas: `events`
* **Deskripsi:** Entitas utama yang memuat profil setiap kegiatan yang diselenggarakan oleh Javara.
* **Primary Key:** `event_id`
* **Foreign Key:** Tidak ada

| Nama Kolom | Tipe Data (SQL / Pandas) | Satuan / Format | Nullable | Rentang Nilai / Pilihan Valid | Deskripsi & Makna Bisnis | Contoh Data | Penanganan Missing Value | Divisi Pengguna |
|---|---|---|:---:|---|---|---|---|---|
| `event_id` | `VARCHAR(16)` / `string` | `EVT-YYYYMMDD-XXX` | NO | Tepat 16 karakter, Unik | Identifikator unik untuk setiap kegiatan. | `EVT-20250115-001` | Tidak boleh null (Ditolak oleh sistem backend jika kosong). | BE, DS |
| `title` | `VARCHAR(150)` / `string` | Teks Bebas | NO | 5 – 150 karakter | Judul resmi kegiatan promosi atau kolaborasi Javara Culture. | `Artisan Tea Blending & Heritage Food Tasting` | Wajib diisi pada form admin. Ditolak jika kosong. | FE, BE, AE |
| `theme` | `ENUM` / `category` | Enum String | NO | `SHOP`, `EAT`, `LEARN`, `ARTISAN_COLLAB`, `WORKSHOP_TASTING` | Kategori tema kegiatan sesuai pilar Javara Culture. | `WORKSHOP_TASTING` | Wajib dipilih pada form admin. Ditolak dengan pesan error jika kosong. | FE, DS |
| `schedule` | `TIMESTAMPTZ` / `datetime64[ns, UTC]` | ISO 8601 UTC (`YYYY-MM-DDTHH:mm:ssZ`) | NO | Rentang: 2025-01-01 s/d 2026-12-31 | Waktu pelaksanaan kegiatan (disimpan dalam UTC). Jam wajar 09:00–19:00 WIB. | `2025-01-15T03:00:00Z` | Wajib format datetime ISO 8601 valid. | FE, BE, Scheduler |
| `location_type` | `ENUM` / `category` | Enum String | NO | `JAVARA_STORE_KEMANG`, `LOKASI_MITRA` | Klasifikasi lokasi kegiatan untuk komparasi performa toko vs luar. | `JAVARA_STORE_KEMANG` | Wajib dipilih pada form admin. Ditolak dengan pesan error jika kosong. | DS, FE |
| `location_detail` | `VARCHAR(255)` / `string` | Alamat / Tempat | NO | 5 – 255 karakter | Alamat fisik lengkap atau ruangan tempat kegiatan berlangsung. | `Javara Flagship Store, Jl. Kemang Raya No. 55, Jakarta Selatan` | Wajib diisi alamat fisik valid. | FE, AE |
| `collaborator` | `VARCHAR(100)` / `string` | Nama Entitas | YES | Bebas, maks 100 karakter | Nama mitra kolaborator (Chef, barista, resto, komunitas). | `Chef Ragil & Komunitas Slow Food` | Diisi `null` jika kegiatan mandiri Javara. | FE, AE, DS |
| `target_participants` | `INTEGER` / `int64` | Jiwa (Orang) | NO | Integer $\ge 1$ (Pembangkitan sintetis: $15 \le n \le 100$) | Target kapasitas peserta yang diharapkan hadir oleh manajemen Javara. | `30` | Validasi input: wajib integer $\ge 1$. | DS, FE |
| `status` | `ENUM` / `category` | Enum String | NO | `DRAFT`, `PUBLISHED`, `COMPLETED`, `CANCELLED` | Status siklus hidup kegiatan. | `COMPLETED` | Default sistem awal saat dibuat adalah `DRAFT`. | FE, BE |
| `created_at` | `TIMESTAMPTZ` / `datetime64[ns, UTC]` | ISO 8601 UTC | NO | Timestamp UTC | Waktu pertama kali data event dimasukkan ke sistem. | `2024-12-28T08:30:00Z` | Auto-generated oleh sistem backend. | BE |

---

### 2.2. Entitas: `registrations`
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
| `registered_at` | `TIMESTAMPTZ` / `datetime64[ns, UTC]` | ISO 8601 UTC | NO | Harus $\le$ `events.schedule` | Waktu submit formulir pendaftaran. | `2025-01-10T07:22:10Z` | Auto-generated saat request pendaftaran sukses. | DS, BE |

---

### 2.3. Entitas: `attendances`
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
| `attended_at` | `TIMESTAMPTZ` / `datetime64[ns, UTC]` | ISO 8601 UTC | YES | Jam check-in aktual | Waktu kedatangan di meja registrasi. Wajib terisi jika `is_attended = true`. | `2025-01-15T02:45:12Z` | Reset menjadi `null` jika admin membatalkan checklist `is_attended` ke `false`. | BE, DS |

---

### 2.4. Entitas: `feedbacks`
* **Deskripsi:** Ulasan evaluasi peserta pasca-kegiatan untuk menilai mutu acara dan sentimen pengunjung.
* **Primary Key:** `feedback_id`
* **Foreign Key:** `registration_id` $\rightarrow$ `registrations.registration_id`, `event_id` $\rightarrow$ `events.event_id`
* **Unique Constraint:** `registration_id` (Relasi 1:1)

| Nama Kolom | Tipe Data (SQL / Pandas) | Satuan / Format | Nullable | Rentang Nilai / Pilihan Valid | Deskripsi & Makna Bisnis | Contoh Data | Penanganan Missing Value | Divisi Pengguna |
|---|---|---|:---:|---|---|---|---|---|
| `feedback_id` | `VARCHAR(17)` / `string` | `FDB-YYYYMMDD-XXXX` | NO | Tepat 17 karakter, Unik | Identifikator unik ulasan peserta. | `FDB-20250116-0001` | Auto-generated oleh sistem. | BE, DS |
| `registration_id` | `VARCHAR(17)` / `string` | `REG-YYYYMMDD-XXXX` | NO | Foreign Key (1:1), Unik | Tiket pendaftar pengirim ulasan (hanya peserta yang hadir `is_attended = true`). | `REG-20250110-0001` | Wajib merujuk pendaftar hadir terverifikasi. | BE, DS |
| `event_id` | `VARCHAR(16)` / `string` | `EVT-YYYYMMDD-XXX` | NO | Foreign Key | ID event yang diulas (wajib sama dengan `registrations.event_id`). | `EVT-20250115-001` | Wajib cocok dengan event pendaftaran. | BE, DS |
| `feedback_text` | `TEXT` / `string` | Kalimat Bahasa Indonesia | NO | 5 – 500 karakter | Komentar peserta tentang produk pangan artisan, pemateri, tempat, atau suasana. | `Workshopnya sangat inspiratif! Pangan lokal Javara ternyata luar biasa.` | Ditolak jika kosong (minimal 5 karakter, maksimal 500 karakter). | AE, DS |
| `sentiment_label` | `ENUM` / `category` | Enum String | YES | `POSITIF`, `NEGATIF` | Label sentimen ulasan (hasil inferensi model NLP scikit-learn). | `POSITIF` | Boleh `null` sementara jika API AI timeout (ditangani proses backfill). | DS, FE |
| `submitted_at` | `TIMESTAMPTZ` / `datetime64[ns, UTC]` | ISO 8601 UTC | NO | Harus $\ge$ `events.schedule` | Waktu pengiriman ulasan pasca-acara (umumnya H+1). | `2025-01-16T04:10:00Z` | Auto-generated saat ulasan disubmit. | BE, DS |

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
> **Disclaimer Metrik:** Kolom *Target Ideal* di bawah ini merupakan **asumsi benchmark internal untuk simulasi dashboard analitik data sintetis**, bukan target resmi dari manajemen UMKM Javara. Seluruh metrik dilengkapi *guard clause* pencegah error *division by zero*.

| Nama Metrik | Formula Matematis & Guard Clause | Tipe Output | Interpretasi Bisnis Javara | Target Ideal (Simulasi) |
|---|---|:---:|---|:---:|
| **Fill Rate** | $\text{round}\left(\frac{\text{Total Pendaftar}}{\text{Target Peserta}} \times 100, 2\right)$<br>*(Guard: jika target $\le 0 \rightarrow$ `null`)* | Persentase (%) | Menilai daya tarik promosi awal dan efektivitas kampanye media sosial. Boleh > 100% jika overbooking. | $\ge 100\%$ |
| **Attendance Rate** | $\text{round}\left(\frac{\text{Total Hadir Aktual}}{\text{Total Pendaftar}} \times 100, 2\right)$<br>*(Guard: jika pendaftar $= 0 \rightarrow$ `null` / "N/A")* | Persentase (%) | Mengukur komitmen pendaftar untuk benar-benar datang ke lokasi fisik toko/mitra. | $\ge 75\%$ |
| **No-Show Rate** | $\text{round}(100.0 - \text{Attendance Rate}, 2)$<br>*(Guard: jika pendaftar $= 0 \rightarrow$ `null` / "N/A", bukan 100%)* | Persentase (%) | Mengidentifikasi tingkat ketidakhadiran pendaftar untuk evaluasi pengingat bot dan jadwal. | $\le 25\%$ |
| **Achievement Rate** | $\text{round}\left(\frac{\text{Total Hadir Aktual}}{\text{Target Peserta}} \times 100, 2\right)$<br>*(Guard: jika target $\le 0 \rightarrow$ `null`)* | Persentase (%) | Mengukur ketercapaian target traffic fisik pengunjung ke Javara Store Kemang / Mitra. | $\ge 80\%$ |
| **Positive Feedback Rate** | $\text{round}\left(\frac{\text{Feedback Positif}}{\text{Total Feedback Masuk}} \times 100, 2\right)$<br>*(Guard: jika feedback $= 0 \rightarrow$ `null` / "N/A")* | Persentase (%) | Mengukur kepuasan pengunjung terhadap pengalaman pangan lokal dan pelayanan Javara. | $\ge 85\%$ |
