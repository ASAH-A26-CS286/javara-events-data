# KONTRAK DATA DATASET SYNTHETIC (WBS 1.1.4)
**Program:** Asah 2026 led by Dicoding supported by GoTo  
**Tim Capstone:** A26-CS286  
**Mitra UMKM:** Javara (Food and Beverage / Artisan Pangan Indonesia)  
**Judul Proyek:** Javara - Event Management & AI-Powered Promotional Content  
**Penyusun:** Krisna Indra Sakti Wibowo Nugroho (`DS002B6Y1898`) – Data Science Specialist  
**Peninjau / Kolaborator:** Bardana Eka Nugraha (`FS009B6Y1854` - Back-End Lead), Aminadab Yunus (`AE355B6Y0166` - Next-Gen AI Engineer)  
**Tanggal Efektif:** 21 November 2026  
**Versi Dokumen:** 1.1.0  
**Status Dokumen:** Disepakati & Disinkronkan (Final)

---

## 1. TUJUAN & RUANG LINGKUP KONTRAK

Dokumen ini menetapkan spesifikasi baku, skema, format, dan aturan integritas untuk **dataset synthetic** yang digunakan bersama oleh tiga divisi teknis:
1. **Back-End (BE - Bardana):** Sebagai acuan skema Prisma ORM/PostgreSQL, validasi skema Joi, dan *database seeding*.
2. **Data Science (DS - Krisna & Zaky):** Sebagai data mentah untuk pengolahan (*gathering, assessing, cleaning*), rekayasa fitur, kalkulasi metrik bisnis performa event, dan visualisasi dashboard.
3. **Next-Gen AI (AE - Naufal & Aminadab):** Sebagai parameter teks pembuatan poster/caption promosi, serta korpus ulasan untuk evaluasi model klasifikasi sentimen dan pengenalan intent chatbot.

Seluruh data yang diproduksi bertaraf **synthetic** (fiktif realistis) dan wajib diberi label `"synthetic"` pada metadata dokumen guna mematuhi etika perlindungan privasi tanpa mempublikasikan informasi pribadi nyata.

---

## 2. SPESIFIKASI SKEMA ENTITAS DATA (PRISMA & POSTGRESQL COMPLIANT)

Nilai enum didefinisikan secara baku dalam format `UPPER_SNAKE_CASE` agar 100% kompatibel dengan Prisma ORM dan PostgreSQL tanpa error kompilasi.

### Tabel Pemetaan Enum ke Label Tampilan (UI Display Mapping):
| Nama Enum | Nilai Baku Database (Enum) | Label Tampilan UI / Front-End |
|---|---|---|
| `theme` | `SHOP`<br>`EAT`<br>`LEARN`<br>`ARTISAN_COLLAB`<br>`WORKSHOP_TASTING` | Shop<br>Eat<br>Learn<br>Artisan Collab<br>Workshop & Tasting |
| `location_type` | `JAVARA_STORE_KEMANG`<br>`LOKASI_MITRA` | Javara Store Kemang<br>Lokasi Mitra |
| `status` | `DRAFT`<br>`PUBLISHED`<br>`COMPLETED`<br>`CANCELLED` | Draft<br>Published<br>Completed<br>Cancelled |
| `sentiment_label` | `POSITIF`<br>`NEGATIF` | Positif<br>Negatif |

---

### 2.1. Entitas `events` (Tabel Acara Javara)
Menyimpan master data seluruh agenda kegiatan promosi, lokakarya (*workshop*), sesi cicip pangan (*tasting*), dan kolaborasi Javara Culture.

| No | Nama Kolom | Tipe Data | Nullable | Format / Satuan | Aturan Validasi & Batasan | Keterangan Pemakai |
|:--:|---|---|:---:|---|---|---|
| 1 | `event_id` | String | NO | `EVT-YYYYMMDD-XXX` | Tepat 16 karakter, Primary Key, Unik. Contoh: `EVT-20250115-001` | BE, DS |
| 2 | `title` | String | NO | 5 – 150 karakter | Judul kegiatan resmi yang representatif dan menarik | FE, BE, AE |
| 3 | `theme` | Enum | NO | `theme` | Nilai baku: `SHOP`, `EAT`, `LEARN`, `ARTISAN_COLLAB`, `WORKSHOP_TASTING` | FE, DS |
| 4 | `schedule` | Timestamp | NO | ISO 8601 UTC (`YYYY-MM-DDTHH:mm:ssZ`) | Rentang: Jan 2025 – Des 2026. Jam operasional wajar (09:00–19:00 WIB / 02:00–12:00 UTC) | FE, BE, Scheduler |
| 5 | `location_type` | Enum | NO | `location_type` | Nilai baku: `JAVARA_STORE_KEMANG` atau `LOKASI_MITRA` | DS, FE |
| 6 | `location_detail` | String | NO | 5 – 255 karakter | Alamat fisik spesifik. Jika `JAVARA_STORE_KEMANG`, wajib beralamat di Flagship Store Kemang | FE, AE |
| 7 | `collaborator` | String | YES | Maks. 100 karakter | Nama mitra kolaborator (Chef, Restoran, Komunitas). Diisi `null` jika kegiatan mandiri Javara | AE, DS |
| 8 | `target_participants` | Integer | NO | Jiwa (Orang) | Aturan Validasi Aplikasi/BE: integer $\ge 1$. Aturan Pembangkitan Data Sintetis: $15 \le n \le 100$ | DS, FE |
| 9 | `status` | Enum | NO | `status` | Nilai baku: `DRAFT`, `PUBLISHED`, `COMPLETED`, `CANCELLED` | FE, BE |
| 10 | `created_at` | Timestamp | NO | ISO 8601 UTC | Waktu pembuatan data event pada sistem backend | BE (Audit trail) |

---

### 2.2. Entitas `registrations` (Tabel Pendaftaran / RSVP)
Menyimpan data calon pengunjung yang mendaftar pada suatu event.

| No | Nama Kolom | Tipe Data | Nullable | Format / Satuan | Aturan Validasi & Batasan | Keterangan Pemakai |
|:--:|---|---|:---:|---|---|---|
| 1 | `registration_id` | String | NO | `REG-YYYYMMDD-XXXX` | Tepat 17 karakter, Primary Key, Unik. Contoh: `REG-20250110-0001` | BE, DS |
| 2 | `event_id` | String | NO | Foreign Key | Merujuk ke `events.event_id` | BE, DS |
| 3 | `user_name` | String | NO | 3 – 100 karakter | Nama fiktif realistis Indonesia (Synthetic) | FE, BE |
| 4 | `user_contact` | String | NO | Email / No. Ponsel | Format email lowercase + trim (mis. `userXXX@example.com`) atau nomor HP format baku `08xxxxxxxxxx`. Bersifat unik per `event_id` | BE (Pencegahan dobel RSVP) |
| 5 | `telegram_chat_id` | String | YES | Numerik (String) | ID obrolan Telegram opt-in peserta; `null` jika tidak menautkan. *(Penyelarasan BE: Pada skema 8 tabel Project Plan, kolom ini berelasi dengan tabel `telegram_links`)* | BE (Webhook Bot Telegram) |
| 6 | `registered_at` | Timestamp | NO | ISO 8601 UTC | Waktu submit pendaftaran. Wajib $\le$ `events.schedule` | DS, BE |

* **Unique Constraint:** Kombinasi (`event_id`, `user_contact`) wajib unik.
* **Aturan Event Draft:** Event berstatus `DRAFT` **tidak boleh** memiliki pendaftaran (0 pendaftar).

---

### 2.3. Entitas `attendances` (Tabel Presensi / Kehadiran Fisik)
Menyimpan catatan verifikasi kehadiran peserta di lokasi oleh admin Javara secara manual.

| No | Nama Kolom | Tipe Data | Nullable | Format / Satuan | Aturan Validasi & Batasan | Keterangan Pemakai |
|:--:|---|---|:---:|---|---|---|
| 1 | `attendance_id` | String | NO | `ATT-YYYYMMDD-XXXX` | Tepat 17 karakter, Primary Key, Unik. Contoh: `ATT-20250115-0001` | BE, DS |
| 2 | `registration_id` | String | NO | Foreign Key (1:1) | Merujuk ke `registrations.registration_id` (**Unique Constraint: 1 pendaftaran maksimal 1 record presensi**) | BE, DS |
| 3 | `event_id` | String | NO | Foreign Key | Merujuk ke `events.event_id` (**Wajib identik dengan `registrations.event_id`**) | BE, DS |
| 4 | `is_attended` | Boolean | NO | `true` / `false` | Status fisik kehadiran peserta di lokasi acara | DS, FE |
| 5 | `attended_at` | Timestamp | YES | ISO 8601 UTC | Jam check-in aktual. Wajib terisi jika `is_attended = true`; wajib `null` jika `is_attended = false` | BE, DS |

* **Integritas Relasional:** $\text{Total Hadir} \le \text{Total Pendaftar}$ per event.

---

### 2.4. Entitas `feedbacks` (Tabel Ulasan Peserta H+1)
Menyimpan teks ulasan dari peserta yang terbukti hadir, dikumpulkan H+1 pasca-acara melalui link survei/Telegram.

| No | Nama Kolom | Tipe Data | Nullable | Format / Satuan | Aturan Validasi & Batasan | Keterangan Pemakai |
|:--:|---|---|:---:|---|---|---|
| 1 | `feedback_id` | String | NO | `FDB-YYYYMMDD-XXXX` | Tepat 17 karakter, Primary Key, Unik. Contoh: `FDB-20250116-0001` | BE, DS |
| 2 | `registration_id` | String | NO | Foreign Key (1:1) | Merujuk ke `registrations.registration_id` (**Unique Constraint: 1 pendaftar maksimal 1 feedback**) | BE, DS |
| 3 | `event_id` | String | NO | Foreign Key | Merujuk ke `events.event_id` (**Wajib identik dengan `registrations.event_id`**) | BE, DS |
| 4 | `feedback_text` | Text | NO | 5 – 500 karakter | Ulasan bahasa Indonesia tentang produk pangan artisan, materi, pemateri, tempat, atau suasana | AE, DS |
| 5 | `sentiment_label` | Enum | YES | `sentiment_label` | Nilai baku: `POSITIF` atau `NEGATIF`. Diisi hasil inferensi model NLP scikit-learn (nullable jika API timeout/backfill) | DS, FE |
| 6 | `submitted_at` | Timestamp | NO | ISO 8601 UTC | Waktu pengiriman ulasan. Wajib $\ge$ `events.schedule` (umumnya H+1) | BE, DS |

* **Syarat Mutlak Feedback:** Hanya peserta dengan `attendances.is_attended = true` yang berhak mengisi ulasan.

---

## 3. ATURAN INTEGRITAS BISNIS & KALKULASI 5 METRIK

### 3.1. Aturan Khusus Status Event
* **Event `DRAFT`:** Tidak dapat diakses publik; dilarang memiliki pendaftaran (`registrations`), kehadiran, maupun ulasan.
* **Event `CANCELLED`:** Dikecualikan dari kalkulasi tingkat kehadiran (*Attendance Rate*) dan tingkat ketidakhadiran (*No-Show Rate*) agar tidak mendistorsi performa acara berjalan.

### 3.2. Penanganan Zona Waktu (Timezone Standard)
Seluruh timestamp disimpan dalam format **UTC (`YYYY-MM-DDTHH:mm:ssZ`)**. Aplikasi FE dan bot pengingat H-1/H+1 mengonversinya ke Waktu Indonesia Barat (**WIB / UTC+7**) saat ditampilkan atau dijadwalkan.

### 3.3. Rumus 5 Metrik Bisnis Utama (Dengan Guard Clause Division by Zero & Pembulatan 2 Desimal):

1. **Fill Rate (Tingkat Keterisian Kuota):**
   $$\text{Fill Rate} = \begin{cases} \text{round}\left(\frac{\text{total\_registrations}}{\text{target\_participants}} \times 100, 2\right) & \text{jika } \text{target\_participants} > 0 \\ \text{null ("N/A")} & \text{jika } \text{target\_participants} \le 0 \end{cases}$$
   *(Catatan: Boleh > 100% jika terjadi overbooking pendaftaran).*

2. **Attendance Rate (Tingkat Kehadiran Aktual):**
   $$\text{Attendance Rate} = \begin{cases} \text{round}\left(\frac{\text{total\_attended}}{\text{total\_registrations}} \times 100, 2\right) & \text{jika } \text{total\_registrations} > 0 \\ \text{null ("N/A")} & \text{jika } \text{total\_registrations} = 0 \end{cases}$$

3. **No-Show Rate (Tingkat Ketidakhadiran / Bolos):**
   $$\text{No-Show Rate} = \begin{cases} \text{round}(100.0 - \text{Attendance Rate}, 2) & \text{jika } \text{total\_registrations} > 0 \\ \text{null ("N/A")} & \text{jika } \text{total\_registrations} = 0 \end{cases}$$
   *(PENTING: Jika pendaftar = 0, kembalikan `null` / "N/A", BUKAN 100%, untuk menghindari jebakan statistik No-Show).*

4. **Achievement Rate (Tingkat Pencapaian Target Traffic):**
   $$\text{Achievement Rate} = \begin{cases} \text{round}\left(\frac{\text{total\_attended}}{\text{target\_participants}} \times 100, 2\right) & \text{jika } \text{target\_participants} > 0 \\ \text{null ("N/A")} & \text{jika } \text{target\_participants} \le 0 \end{cases}$$
   *(Catatan: Boleh > 100% jika peserta hadir melebihi target kapasitas).*

5. **Positive Feedback Rate (Tingkat Kepuasan Peserta):**
   $$\text{Positive Feedback Rate} = \begin{cases} \text{round}\left(\frac{\text{total\_positive\_feedback}}{\text{total\_feedbacks}} \times 100, 2\right) & \text{jika } \text{total\_feedbacks} > 0 \\ \text{null ("N/A")} & \text{jika } \text{total\_feedbacks} = 0 \end{cases}$$

---

## 4. STANDAR FORMAT DAN PENYIMPANAN BERKAS

* **Format Berkas:** CSV (Comma-Separated Values, UTF-8) dan JSON.
* **Aturan Baris Pertama CSV:** Berkas `.csv` **TIDAK MENYISIPKAN** baris komentar (seperti `# Dataset Type:...`) pada baris pertama agar tidak merusak parser CSV standar dan proses database seeder backend (`prisma db seed`).
* **Representasi Null pada CSV:** Kolom bernilai `null` ditulis sebagai string kosong `""` di antara pemisah koma.
* **Pelabelan Sintetis:** Identifikasi bahwa dataset ini fiktif/sintetis dicantumkan secara resmi di berkas `README.md`, `DATA_DICTIONARY.md`, dan manifest `data_contract.json`.
