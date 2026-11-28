# KONTRAK DATA DATASET SYNTHETIC (WBS 1.1.4)
**Program:** Asah 2026 led by Dicoding supported by GoTo  
**Tim Capstone:** A26-CS286  
**Mitra UMKM:** Javara (Food and Beverage / Artisan Pangan Indonesia)  
**Judul Proyek:** Javara - Event Management & AI-Powered Promotional Content  
**Penyusun:** Krisna Indra Sakti Wibowo Nugroho (`DS002B6Y1898`) – Data Science Specialist  
**Peninjau / Kolaborator:** Naufal Falah Abdurrazaq (`AE005B6Y1952` - Next-Gen AI Lead), Bardana Eka Nugraha (`FS009B6Y1854` - Back-End Lead), Aminadab Yunus (`AE355B6Y0166` - Next-Gen AI Engineer)  
**Referensi Penyelarasan:** `api-contract.md` (v1.2-draft, 26 November 2026) & `wbs.md` (v3.2)  
**Tanggal Efektif:** 28 November 2026  
**Versi Dokumen:** 1.2.0  
**Status Dokumen:** Disepakati & Disinkronkan dengan Kontrak API v1.2-draft

---

## 1. TUJUAN & RUANG LINGKUP KONTRAK

Dokumen ini menetapkan spesifikasi baku, skema, format, dan aturan integritas untuk **dataset synthetic** yang digunakan bersama oleh tiga divisi teknis:
1. **Back-End (BE - Bardana):** Sebagai acuan skema Prisma ORM/PostgreSQL, validasi skema Joi, dan *database seeding*.
2. **Data Science (DS - Krisna & Zaky):** Sebagai data mentah untuk pengolahan (*gathering, assessing, cleaning*), rekayasa fitur, kalkulasi metrik bisnis performa event, dan visualisasi dashboard.
3. **Next-Gen AI (AE - Naufal & Aminadab):** Sebagai parameter teks pembuatan poster/caption promosi, serta korpus ulasan untuk evaluasi model klasifikasi sentimen dan pengenalan intent chatbot.

Seluruh data yang diproduksi bertaraf **synthetic** (fiktif realistis) dan wajib diberi label `"synthetic"` pada metadata dokumen guna mematuhi etika perlindungan privasi tanpa mempublikasikan informasi pribadi nyata.

---

## 2. SPESIFIKASI SKEMA ENTITAS DATA (PRISMA & POSTGRESQL COMPLIANT)

Seluruh nilai enum dibakukan dalam format **`snake_case` huruf kecil** agar selaras 100% dengan payload JSON pada `api-contract.md` (v1.2-draft §1.4). Prisma ORM dan PostgreSQL mendukung penuh nilai enum huruf kecil, termasuk nilai `positive` dan `negative` pada `sentiment` (mengikuti konvensi bahasa Inggris untuk nilai enum di Kontrak API, sedangkan label tampilan UI tetap menggunakan bahasa Indonesia `Positif` dan `Negatif`).

### Tabel Pemetaan Enum ke Label Tampilan (UI Display Mapping):
| Nama Enum | Nilai Baku Database (Enum `snake_case`) | Label Tampilan UI / Front-End |
|---|---|---|
| `theme` | `shop`<br>`eat`<br>`learn`<br>`artisan_collab`<br>`workshop_tasting` | Shop<br>Eat<br>Learn<br>Artisan Collab<br>Workshop & Tasting |
| `location_type` | `javara_store_kemang`<br>`partner_location` | Javara Store Kemang<br>Lokasi Mitra |
| `status` | `draft`<br>`published`<br>`ongoing`<br>`completed`<br>`cancelled` | Draft<br>Published<br>Ongoing<br>Completed<br>Cancelled |
| `sentiment` | `positive`<br>`negative` | Positif<br>Negatif |

---

### 2.1. Entitas `events` (Tabel Acara Javara — 10 Kolom)
Menyimpan master data seluruh agenda kegiatan promosi, lokakarya (*workshop*), sesi cicip pangan (*tasting*), dan kolaborasi Javara Culture.

| No | Nama Kolom | Tipe Data | Nullable | Format / Satuan | Aturan Validasi & Batasan | Keterangan Pemakai |
|:--:|---|---|:---:|---|---|---|
| 1 | `event_id` | String | NO | `EVT-YYYYMMDD-XXX` | Tepat 16 karakter, Primary Key, Unik. Contoh: `EVT-20250115-001` | BE, DS |
| 2 | `title` | String | NO | 5 – 150 karakter | Judul kegiatan resmi yang representatif dan menarik | FE, BE, AE |
| 3 | `theme` | Enum | NO | `theme` | Nilai baku: `shop`, `eat`, `learn`, `artisan_collab`, `workshop_tasting` | FE, DS |
| 4 | `scheduled_at` | Timestamp | NO | ISO 8601 UTC (`YYYY-MM-DDTHH:mm:ssZ`, milidetik `.sssZ` opsional wajib didukung parser) | Rentang: Jan 2025 – Des 2026. Jam operasional wajar (09:00–19:00 WIB / 02:00–12:00 UTC) | FE, BE, Cloud Scheduler |
| 5 | `location_type` | Enum | NO | `location_type` | Nilai baku: `javara_store_kemang` atau `partner_location` | DS, FE |
| 6 | `location_name` | String | NO | 5 – 255 karakter | Nama venue atau alamat fisik spesifik. Jika `javara_store_kemang`, wajib beralamat di Flagship Store Kemang | FE, AE |
| 7 | `collaborator` | String | YES | Maks. 100 karakter | Nama mitra kolaborator (Chef, Restoran, Komunitas). Diisi `null` jika kegiatan mandiri Javara | AE, DS |
| 8 | `target_participants` | Integer | NO | Jiwa (Orang) | Aturan Validasi Aplikasi/BE: integer $\ge 1$. Aturan Pembangkitan Data Sintetis: $15 \le n \le 100$ | DS, FE |
| 9 | `status` | Enum | NO | `status` | Nilai baku: `draft`, `published`, `ongoing`, `completed`, `cancelled` | FE, BE |
| 10 | `created_at` | Timestamp | NO | ISO 8601 UTC (`YYYY-MM-DDTHH:mm:ssZ` atau `.sssZ`) | Waktu pembuatan data event pada sistem backend | BE (Audit trail) |

---

### 2.2. Entitas `registrations` (Tabel Pendaftaran / RSVP — 6 Kolom)
Menyimpan data calon pengunjung yang mendaftar pada suatu event.

| No | Nama Kolom | Tipe Data | Nullable | Format / Satuan | Aturan Validasi & Batasan | Keterangan Pemakai |
|:--:|---|---|:---:|---|---|---|
| 1 | `registration_id` | String | NO | `REG-YYYYMMDD-XXXX` | Tepat 17 karakter, Primary Key, Unik. Contoh: `REG-20250110-0001` | BE, DS |
| 2 | `event_id` | String | NO | Foreign Key | Merujuk ke `events.event_id` | BE, DS |
| 3 | `user_name` | String | NO | 3 – 100 karakter | Nama fiktif realistis Indonesia (Synthetic) | FE, BE |
| 4 | `user_contact` | String | NO | Email / No. Ponsel | Format email lowercase + trim (mis. `userXXX@example.com`) atau nomor HP format baku `08xxxxxxxxxx`. Bersifat unik per `event_id` | BE (Pencegahan dobel RSVP) |
| 5 | `telegram_chat_id` | String | YES | Numerik (String) | ID obrolan Telegram opt-in peserta; `null` jika tidak menautkan. *(Pada skema 8 tabel Project Plan BE, kolom ini berelasi dengan tabel `telegram_links`)* | BE (Webhook Bot Telegram) |
| 6 | `registered_at` | Timestamp | NO | ISO 8601 UTC (`YYYY-MM-DDTHH:mm:ssZ` atau `.sssZ`) | Waktu submit pendaftaran. Wajib $\le$ `events.scheduled_at` | DS, BE |

* **Unique Constraint:** Kombinasi (`event_id`, `user_contact`) wajib unik.
* **Aturan Event Draft:** Event berstatus `draft` **tidak boleh** memiliki pendaftaran (0 pendaftar).

---

### 2.3. Entitas `attendances` (Tabel Presensi / Kehadiran Fisik — 5 Kolom)
Menyimpan catatan verifikasi kehadiran peserta di lokasi oleh admin Javara secara manual.

| No | Nama Kolom | Tipe Data | Nullable | Format / Satuan | Aturan Validasi & Batasan | Keterangan Pemakai |
|:--:|---|---|:---:|---|---|---|
| 1 | `attendance_id` | String | NO | `ATT-YYYYMMDD-XXXX` | Tepat 17 karakter, Primary Key, Unik. Contoh: `ATT-20250115-0001` | BE, DS |
| 2 | `registration_id` | String | NO | Foreign Key (1:1) | Merujuk ke `registrations.registration_id` (**Unique Constraint: 1 pendaftaran maksimal 1 record presensi**) | BE, DS |
| 3 | `event_id` | String | NO | Foreign Key | Merujuk ke `events.event_id` (**Wajib identik dengan `registrations.event_id`**) | BE, DS |
| 4 | `is_attended` | Boolean | NO | `true` / `false` | Status fisik kehadiran peserta di lokasi acara | DS, FE |
| 5 | `attended_at` | Timestamp | YES | ISO 8601 UTC (`YYYY-MM-DDTHH:mm:ssZ` atau `.sssZ`) | Jam check-in aktual. Wajib terisi jika `is_attended = true`; wajib `null` jika `is_attended = false` | BE, DS |

* **Integritas Relasional:** `attendances.event_id == registrations.event_id` dan $\text{total\_attendances} \le \text{total\_registrations}$ per event.

---

### 2.4. Entitas `feedbacks` (Tabel Ulasan Peserta H+1 — 7 Kolom)
Menyimpan teks ulasan dari peserta yang terbukti hadir, dikumpulkan H+1 pasca-acara melalui survei/Telegram.

| No | Nama Kolom | Tipe Data | Nullable | Format / Satuan | Aturan Validasi & Batasan | Keterangan Pemakai |
|:--:|---|---|:---:|---|---|---|
| 1 | `feedback_id` | String | NO | `FDB-YYYYMMDD-XXXX` | Tepat 17 karakter, Primary Key, Unik. Contoh: `FDB-20250116-0001` | BE, DS |
| 2 | `registration_id` | String | NO | Foreign Key (1:1) | Merujuk ke `registrations.registration_id` (**Unique Constraint: 1 pendaftar maksimal 1 feedback**) | BE, DS |
| 3 | `event_id` | String | NO | Foreign Key | Merujuk ke `events.event_id` (**Wajib identik dengan `registrations.event_id`**) | BE, DS |
| 4 | `feedback_text` | Text | NO | 1 – 1.000 karakter (setelah *trim*) | Ulasan bahasa Indonesia tentang produk pangan artisan, materi, pemateri, tempat, atau suasana (selaras `api-contract.md` §2.3 & §6) | AE, DS |
| 5 | `sentiment` | Enum | YES | `sentiment` | Nilai baku: `positive` atau `negative`. Bernilai `null` apabila belum/gagal diklasifikasi dan difilter sebagai `unclassified` di endpoint `GET /feedbacks` | DS, FE |
| 6 | `confidence` | Double Precision | YES | Rasio `0.0 – 1.0` | Skor kepercayaan model sentimen. Wajib `null` apabila `sentiment = null`, dan wajib terisi pada rentang `[0.0, 1.0]` apabila `sentiment` tidak `null` | AE, DS, FE |
| 7 | `submitted_at` | Timestamp | NO | ISO 8601 UTC (`YYYY-MM-DDTHH:mm:ssZ` atau `.sssZ`) | Waktu pengiriman ulasan. Wajib $\ge$ `events.scheduled_at` (umumnya H+1 pasca selesai) | BE, DS |

* **Unique Constraint:** `["registration_id"]`.
* **Syarat Mutlak Feedback:** Hanya peserta dengan `attendances.is_attended = true` yang berhak mengirim ulasan, `feedbacks.event_id == registrations.event_id`, dan konsistensi pasangan `(sentiment, confidence)` wajib terpenuhi.

---

## 3. ATURAN INTEGRITAS BISNIS & KALKULASI 5 METRIK

### 3.1. Aturan Khusus 5 Status Event
* **`draft`:** Belum dapat diakses publik; wajib memiliki 0 `registrations`, 0 `attendances`, dan 0 `feedbacks`.
* **`published`:** Terbuka untuk publik; diperbolehkan memiliki `registrations`, wajib memiliki 0 `attendances` dan 0 `feedbacks`.
* **`ongoing`:** Kegiatan sedang berlangsung; diperbolehkan memiliki `registrations` serta pencatatan `attendances` berjalan, namun wajib memiliki 0 `feedbacks` (pengumpulan ulasan dilakukan H+1 pasca selesai).
* **`completed`:** Kegiatan telah selesai; memiliki `registrations`, `attendances`, dan `feedbacks`.
* **`cancelled`:** Kegiatan dibatalkan; diperbolehkan memiliki `registrations` historis, wajib memiliki 0 `attendances` dan 0 `feedbacks`; dikecualikan dari kalkulasi `attendance_rate` dan `no_show_rate` agar tidak mendistorsi performa acara aktif/selesai.

### 3.2. Penanganan Zona Waktu (Timezone Standard)
Seluruh timestamp pada dataset, database, dan payload API disimpan dalam format ISO 8601 **UTC berakhiran `Z`** (`YYYY-MM-DDTHH:mm:ssZ`), dengan dukungan opsional milidetik (`YYYY-MM-DDTHH:mm:ss.sssZ`, format standar keluaran `Date.toISOString()` pada Node.js/BE). Offset selain `Z` (seperti `+07:00`) tidak digunakan pada payload data maupun API. Untuk teks yang dibaca manusia pada antarmuka web (FE), caption promosi, teks tempel gambar, dan balasan bot Telegram, waktu dikonversi ke Waktu Indonesia Barat (**WIB / `Asia/Jakarta`**, UTC+7).

### 3.3. Rumus 5 Metrik Bisnis Utama (Skala Rasio `0–1`, 4 Desimal — Persentase Hanya untuk Tampilan UI)
Selaras dengan `api-contract.md` §3.1 dan `wbs.md` 5.3.1, seluruh nilai metrik di lapisan penyimpanan data, perhitungan Data Science, dan payload API disimpan sebagai **rasio pada skala `0–1`** dengan pembulatan **4 angka di belakang koma (`decimal_places: 4`)**. Konversi ke tampilan persentase hanya dilakukan di lapisan antarmuka pengguna (Front-End UI).

1. **`fill_rate` (Rasio Keterisian Kuota):**
   $$\text{fill\_rate} = \begin{cases} \text{round}\left(\frac{\text{total\_registrations}}{\text{target\_participants}}, 4\right) & \text{jika } \text{target\_participants} > 0 \\ \text{null} & \text{jika } \text{target\_participants} \le 0 \end{cases}$$
   *(Catatan: Diperbolehkan > `1.0` apabila terjadi overbooking pendaftaran, `allow_over_1: true`).*

2. **`attendance_rate` (Rasio Kehadiran Aktual):**
   $$\text{attendance\_rate} = \begin{cases} \text{round}\left(\frac{\text{total\_attendances}}{\text{total\_registrations}}, 4\right) & \text{jika } \text{total\_registrations} > 0 \\ \text{null} & \text{jika } \text{total\_registrations} = 0 \end{cases}$$

3. **`achievement_rate` (Rasio Pencapaian Target Traffic):**
   $$\text{achievement\_rate} = \begin{cases} \text{round}\left(\frac{\text{total\_attendances}}{\text{target\_participants}}, 4\right) & \text{jika } \text{target\_participants} > 0 \\ \text{null} & \text{jika } \text{target\_participants} \le 0 \end{cases}$$
   *(Catatan: Diperbolehkan > `1.0` apabila kehadiran melebihi target kapasitas, `allow_over_1: true`).*

4. **`no_show_rate` (Rasio Ketidakhadiran):**
   $$\text{no\_show\_rate} = \begin{cases} \text{round}(1.0 - \text{attendance\_rate}, 4) & \text{jika } \text{total\_registrations} > 0 \\ \text{null} & \text{jika } \text{total\_registrations} = 0 \end{cases}$$
   *(PENTING: Apabila pendaftar = 0, kembalikan `null`, BUKAN `1.0`, guna menghindari distorsi statistik No-Show).*

5. **`positive_feedback_rate` (Rasio Kepuasan Peserta):**
   $$\text{positive\_feedback\_rate} = \begin{cases} \text{round}\left(\frac{\text{total\_positive\_feedbacks}}{\text{total\_feedbacks} - \text{unclassified\_feedbacks}}, 4\right) & \text{jika } (\text{total\_feedbacks} - \text{unclassified\_feedbacks}) > 0 \\ \text{null} & \text{jika } (\text{total\_feedbacks} - \text{unclassified\_feedbacks}) \le 0 \end{cases}$$
   *(Catatan: Feedback dengan `sentiment = null` atau `unclassified_feedbacks` **dikecualikan dari penyebut**, tetapi tetap dihitung dan dilaporkan pada field `total_feedbacks` dan `unclassified_feedbacks`).*

---

## 4. STANDAR FORMAT DAN PENYIMPANAN BERKAS

* **Format Berkas:** CSV (Comma-Separated Values, UTF-8) dan JSON.
* **Aturan Baris Pertama CSV:** Berkas `.csv` **TIDAK MENYISIPKAN** baris komentar (seperti `# Dataset Type:...`) pada baris pertama agar tidak merusak parser CSV standar dan proses database seeder backend (`prisma db seed`).
* **Representasi Null pada CSV:** Kolom bernilai `null` ditulis sebagai string kosong `""` di antara pemisah koma.
* **Pelabelan Sintetis:** Identifikasi bahwa dataset ini fiktif/sintetis dicantumkan secara resmi di berkas `README.md`, `DATA_DICTIONARY.md`, dan manifest `data_contract.json`.
