# KAMUS DATA (DATA DICTIONARY)
**Proyek:** Javara - Event Management & AI-Powered Promotional Content  
**Kode Tim:** A26-CS286  
**Penanggung Jawab:** Krisna Indra Sakti Wibowo Nugroho (`DS002B6Y1898`) – Data Science Specialist  
**Klasifikasi Dataset:** Data Sintetis (*Synthetic Data for Academic Capstone Asah 2026*)  
**Versi Dokumen:** 1.0.0  
**Tanggal Rilis:** 21 November 2026  

---

## 1. RINGKASAN STRUKTUR DATA

Dataset ini dirancang untuk mendukung operasional pengelolaan kegiatan promosi pada UMKM Javara (khususnya *Flagship Store* Kemang dan lokasi kolaborator mitra). Data terdistribusi ke dalam 4 (empat) entitas relasional:

1. **`events`**: Menyimpan master data seluruh agenda kegiatan promosi, workshop, tasting, dan kolaborasi Javara Culture.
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
| `event_id` | `VARCHAR(30)` / `string` | `EVT-YYYYMMDD-XXX` | NO | Unik, 16-18 karakter | Identifikator unik untuk setiap kegiatan. | `EVT-20260315-001` | Tidak boleh null (Wajib diisi saat create). | BE, DS |
| `title` | `VARCHAR(150)` / `string` | Teks Bebas | NO | 10 – 150 karakter | Judul resmi kegiatan promosi atau kolaborasi Javara. | `Artisan Tea Blending & Heritage Food Tasting` | Wajib diisi. Ditolak jika kosong. | FE, BE, AE |
| `theme` | `VARCHAR(50)` / `category` | Enum String | NO | `Shop`, `Eat`, `Learn`, `Artisan Collab`, `Workshop & Tasting` | Kategori tema acara sesuai pilar pengalaman Javara Culture. | `Workshop & Tasting` | Default ke `Learn` jika tidak ditentukan. | FE, DS |
| `schedule` | `TIMESTAMPTZ` / `datetime64[ns, UTC]` | ISO 8601 (`YYYY-MM-DDTHH:mm:ssZ`) | NO | Rentang: 2025-01-01 s/d 2026-12-31 | Waktu pelaksanaan kegiatan. | `2026-03-15T10:00:00Z` | Wajib valid datetime. | FE, BE, Scheduler |
| `location_type` | `VARCHAR(50)` / `category` | Enum String | NO | `Javara Store Kemang`, `Lokasi Mitra` | Klasifikasi lokasi kegiatan untuk komparasi performa toko vs luar. | `Javara Store Kemang` | Default: `Javara Store Kemang`. | DS, FE |
| `location_detail` | `VARCHAR(255)` / `string` | Alamat / Tempat | NO | 10 – 255 karakter | Alamat lengkap atau nama ruangan/tempat kegiatan berlangsung. | `Javara Flagship Store, Jl. Kemang Raya No. 55, Jakarta Selatan` | Wajib diisi alamat fisik. | FE, AE |
| `collaborator` | `VARCHAR(100)` / `string` | Nama Entitas | YES | Bebas, maks 100 karakter | Nama mitra kolaborator (Chef, barista, resto, komunitas). | `Chef Ragil & Komunitas Pangan Alami` | Diisi `null` / string kosong jika event mandiri Javara. | FE, AE, DS |
| `target_participants` | `INTEGER` / `int64` | Jiwa (Orang) | NO | Bilangan bulat: $15 \le n \le 100$ | Target kapasitas peserta yang diharapkan hadir oleh manajemen Javara. | `30` | Validasi input: wajib integer > 0. | DS, FE |
| `status` | `VARCHAR(20)` / `category` | Enum String | NO | `Draft`, `Published`, `Completed`, `Cancelled` | Status siklus hidup kegiatan. | `Completed` | Default awal saat dibuat adalah `Draft`. | FE, BE |
| `created_at` | `TIMESTAMPTZ` / `datetime64[ns, UTC]` | ISO 8601 | NO | Timestamp pembuatan | Waktu pertama kali data event dimasukkan ke sistem. | `2026-02-20T08:30:00Z` | Auto-generated oleh sistem backend. | BE |

---

### 2.2. Entitas: `registrations`
* **Deskripsi:** Menyimpan catatan pendaftaran pengunjung pada event tertentu.
* **Primary Key:** `registration_id`
* **Foreign Key:** `event_id` $\rightarrow$ `events.event_id`

| Nama Kolom | Tipe Data (SQL / Pandas) | Satuan / Format | Nullable | Rentang Nilai / Pilihan Valid | Deskripsi & Makna Bisnis | Contoh Data | Penanganan Missing Value | Divisi Pengguna |
|---|---|---|:---:|---|---|---|---|---|
| `registration_id` | `VARCHAR(30)` / `string` | `REG-YYYYMMDD-XXXX` | NO | Unik, 17-19 karakter | Identifikator unik tiket pendaftaran peserta. | `REG-20260315-0042` | Auto-generated oleh backend. | BE, DS |
| `event_id` | `VARCHAR(30)` / `string` | `EVT-YYYYMMDD-XXX` | NO | Foreign Key valid | ID kegiatan yang didaftarkan oleh peserta. | `EVT-20260315-001` | Wajib ada referensi ke tabel `events`. | BE, DS |
| `user_name` | `VARCHAR(100)` / `string` | Nama Lengkap | NO | 3 – 100 karakter | Nama pendaftar (Synthetic, nama fiktif Indonesia). | `Aditya Pratama` | Wajib diisi pada form registrasi. | FE, BE |
| `user_contact` | `VARCHAR(100)` / `string` | Email / Nomor HP | NO | Format email valid atau nomor ponsel | Kontak aktif pendaftar. Unik per `event_id` untuk mencegah pendaftaran dobel. | `aditya.pratama@example.com` | Wajib diisi. Format divalidasi via regex Joi. | BE, FE |
| `telegram_chat_id` | `VARCHAR(50)` / `string` | ID Numerik String | YES | Numerik (opsional) | ID Telegram peserta jika memilih notifikasi bot pengingat H-1. | `184920491` | `null` jika peserta tidak menautkan akun bot. | BE, Telegram |
| `registered_at` | `TIMESTAMPTZ` / `datetime64[ns, UTC]` | ISO 8601 | NO | Harus $\le$ `events.schedule` | Waktu peserta melakukan submit pendaftaran. | `2026-03-01T14:22:10Z` | Auto-generated saat request pendaftaran sukses. | DS, BE |

---

### 2.3. Entitas: `attendances`
* **Deskripsi:** Catatan verifikasi fisik kehadiran peserta saat kegiatan berlangsung.
* **Primary Key:** `attendance_id`
* **Foreign Key:** `registration_id` $\rightarrow$ `registrations.registration_id`, `event_id` $\rightarrow$ `events.event_id`

| Nama Kolom | Tipe Data (SQL / Pandas) | Satuan / Format | Nullable | Rentang Nilai / Pilihan Valid | Deskripsi & Makna Bisnis | Contoh Data | Penanganan Missing Value | Divisi Pengguna |
|---|---|---|:---:|---|---|---|---|---|
| `attendance_id` | `VARCHAR(30)` / `string` | `ATT-YYYYMMDD-XXXX` | NO | Unik | Identifikator unik catatan absensi. | `ATT-20260315-0042` | Auto-generated oleh backend. | BE, DS |
| `registration_id` | `VARCHAR(30)` / `string` | `REG-YYYYMMDD-XXXX` | NO | Foreign Key (1:1) | Referensi pendaftar yang diabsen. | `REG-20260315-0042` | Wajib terdaftar di tabel `registrations`. | BE, DS |
| `event_id` | `VARCHAR(30)` / `string` | `EVT-YYYYMMDD-XXX` | NO | Foreign Key | ID event tempat kehadiran dicatat. | `EVT-20260315-001` | Wajib cocok dengan event pada pendaftaran. | BE, DS |
| `is_attended` | `BOOLEAN` / `bool` | Boolean | NO | `true` atau `false` | Status fisik apakah peserta datang di lokasi acara. | `true` | Default `false` sebelum di-checklist oleh admin. | DS, FE |
| `attended_at` | `TIMESTAMPTZ` / `datetime64[ns, UTC]` | ISO 8601 | YES | Waktu check-in | Jam aktual peserta hadir di meja registrasi. | `2026-03-15T09:45:12Z` | Terisi jika `is_attended = true`, `null` jika tidak hadir. | BE, DS |

---

### 2.4. Entitas: `feedbacks`
* **Deskripsi:** Ulasan evaluasi peserta pasca-kegiatan untuk menilai mutu acara dan sentimen pengunjung.
* **Primary Key:** `feedback_id`
* **Foreign Key:** `registration_id` $\rightarrow$ `registrations.registration_id`, `event_id` $\rightarrow$ `events.event_id`

| Nama Kolom | Tipe Data (SQL / Pandas) | Satuan / Format | Nullable | Rentang Nilai / Pilihan Valid | Deskripsi & Makna Bisnis | Contoh Data | Penanganan Missing Value | Divisi Pengguna |
|---|---|---|:---:|---|---|---|---|---|
| `feedback_id` | `VARCHAR(30)` / `string` | `FDB-YYYYMMDD-XXXX` | NO | Unik | Identifikator unik feedback. | `FDB-20260316-0015` | Auto-generated oleh sistem. | BE, DS |
| `registration_id` | `VARCHAR(30)` / `string` | `REG-YYYYMMDD-XXXX` | NO | Foreign Key | Peserta pengirim feedback (hanya yang `is_attended = true`). | `REG-20260315-0042` | Wajib merujuk peserta hadir. | BE, DS |
| `event_id` | `VARCHAR(30)` / `string` | `EVT-YYYYMMDD-XXX` | NO | Foreign Key | ID kegiatan yang dinilai. | `EVT-20260315-001` | Wajib cocok dengan event pendaftaran. | BE, DS |
| `feedback_text` | `TEXT` / `string` | Kalimat Bahasa Indonesia | NO | 5 – 500 karakter | Komentar peserta tentang produk pangan, chef, tempat, atau suasana. | `Workshopnya sangat inspiratif! Pangan lokal Javara ternyata enak dan kemasannya ramah lingkungan.` | Ditolak jika kosong (minimal 5 karakter). | AE, DS |
| `sentiment_label` | `VARCHAR(10)` / `category` | Enum String | YES | `positif` atau `negatif` | Label sentimen ulasan (hasil inferensi model NLP scikit-learn). | `positif` | Diisi otomatis oleh API `/predict-sentiment`. | DS, FE |
| `submitted_at` | `TIMESTAMPTZ` / `datetime64[ns, UTC]` | ISO 8601 | NO | Harus $\ge$ `events.schedule` | Waktu pengiriman ulasan (biasanya H+1). | `2026-03-16T11:10:00Z` | Auto-generated saat ulasan disubmit. | BE, DS |

---

## 3. RELASI DAN KARDINALITAS (ENTITY RELATIONSHIPS)

```text
  [ events ] (1)
      │
      ├───< (N) [ registrations ] (1) ──── (1) [ attendances ]
      │                 │
      │                 └───< (1) [ feedbacks ]
      │
      └───< (N) [ feedbacks ]
```

* **`events` ke `registrations` (1 : N):** Satu acara dapat memiliki banyak peserta terdaftar ($0 \le n \le \text{kuota}$).
* **`registrations` ke `attendances` (1 : 1):** Setiap pendaftaran memiliki tepat satu rekam status kehadiran.
* **`attendances` ke `feedbacks` (1 : 0..1):** Hanya peserta dengan `is_attended = true` yang boleh memberikan ulasan.

---

## 4. KAMUS FITUR PERHITUNGAN METRIK BISNIS (BUSINESS METRICS)

| Nama Metrik | Formula Matematis | Tipe Output | Interpretasi Bisnis Javara | Target Ideal |
|---|---|:---:|---|:---:|
| **Fill Rate** | $\frac{\text{Total Pendaftar}}{\text{Target Peserta}} \times 100\%$ | Persentase (%) | Menilai daya tarik promosi awal dan efektivitas konten kampanye media sosial. | $\ge 100\%$ |
| **Attendance Rate** | $\frac{\text{Total Hadir Aktual}}{\text{Total Pendaftar}} \times 100\%$ | Persentase (%) | Mengukur komitmen pendaftar untuk benar-benar datang ke lokasi fisik toko/mitra. | $\ge 75\%$ |
| **Achievement Rate** | $\frac{\text{Total Hadir Aktual}}{\text{Target Peserta}} \times 100\%$ | Persentase (%) | Mengukur ketercapaian target traffic fisik pengunjung ke Javara Store Kemang. | $\ge 80\%$ |
| **No-Show Rate** | $100\% - \text{Attendance Rate}$ | Persentase (%) | Mengidentifikasi tingkat ketidakhadiran peserta (sebagai bahan evaluasi jadwal/pengingat bot). | $\le 25\%$ |
| **Positive Feedback Rate** | $\frac{\text{Jumlah Feedback Positif}}{\text{Total Feedback Masuk}} \times 100\%$ | Persentase (%) | Mengukur kepuasan pengunjung terhadap pengalaman pangan lokal dan pelayanan Javara. | $\ge 85\%$ |
