# SPESIFIKASI & HANDOFF PROTOTIPE DASHBOARD PERFORMA EVENT

**Proyek:** Javara - Event Management & AI-Powered Promotional Content (Tim A26-CS286, Asah 2026)
**Penanggung Jawab:** Ahmad Zaky Alfuady (`DS355B6Y0109`) â€“ Data Science Specialist
**Penerima Handoff:** Farrel Danendra Rifqi (Front-End) & Bardana Eka Nugraha (Back-End)
**Referensi Utama:** `contracts/DATA_CONTRACT.md` (v1.2.0), `docs/data-science/business-questions-and-metrics.md`, `docs/reports/eda-business-analysis.md`, & `javara-events-web` (`src/pages/admin/Dashboard.tsx`, `src/lib/dashboard.ts`, `src/components/ui/chart.tsx`)
**Tanggal Rilis:** 5 Desember 2026
**Status Dokumen:** **`READY FOR HANDOFF (SYNTHETIC PROTOTYPE)`**

> [!IMPORTANT]
> **Batasan Data Simulasi & Ruang Lingkup Prototipe:**
> Prototipe dashboard pada `outputs/dashboard-prototype/` bersifat **offline-ready dengan data sintetis** (`data/clean/*.csv`, `320` event pada `2025-01-15` s/d `2026-12-21`). Angka pada prototipe ini **bukan** data operasional aktual UMKM Javara dan **belum terhubung** ke API maupun database produksi (integrasi ke aplikasi web dikerjakan oleh Front-End/Back-End).

---

## 1. Alasan Pemilihan Teknologi & Pemetaan ke Stack `javara-events-web`

1. **Alasan Memilih Prototipe HTML/CSS/JS + Inline SVG Mandiri (Bukan Streamlit Terpisah):**
   * `streamlit` tidak terdapat pada dependensi `javara-events-data/requirements.txt` maupun lingkungan eksekusi, dan prototipe lintas tim membutuhkan berkas yang dapat langsung dibuka tanpa server atau instalasi paket.
   * `outputs/dashboard-prototype/index.html` menggunakan **0 dependensi CDN eksternal** dengan data `dashboard_data.json` disematkan langsung (*zero CORS error* ketika dibuka melalui protokol `file://`).
   * Secara arsitektur, pemisahan fungsi JS (`aggregateSlice`, `safeRatio`, render KPI & chart dari `dashboard_data.json`) dirancang agar berkorespondensi langsung dengan pola `javara-events-web` (`src/lib/dashboard.ts` + `src/pages/admin/Dashboard.tsx`).
2. **Pemetaan 1-ke-1 ke Stack Front-End `javara-events-web` (`React 19 + Vite + Tailwind CSS v4 + shadcn/ui + Recharts`):**
   Hasil inspeksi langsung terhadap `javara-events-web-readonly` (`main` `7db55e2`) menunjukkan:
   * **Library Aktif FE:** `react ^19.3.1`, `vite ^8.3.6`, `tailwindcss ^4.3.5`, komponen Radix/shadcn (`Card`, `Select`, `Badge`, `Alert`, `Progress`, `Tooltip`, `Table`), `lucide-react`, `axios`, dan **`recharts ^3.11.2`** (dibungkus `ChartContainer` di `src/components/ui/chart.tsx`).
   * **Celah (*Gap*) pada `Dashboard.tsx` & `dashboard.ts` Saat Ini vs Spesifikasi Prototipe:**
     1. *Data Dummy Lama di `src/lib/dashboard.ts`:* masih memuat `10` event mock (`Aguâ€“Des 2026`) dan `21` ulasan dengan label tema non-kontrak (`Rempah`, `Kopi`, `Fermentasi`, `Jamu`). Prototipe sudah memakai **320 event** dan enum baku v1.2.0 (`shop`, `eat`, `learn`, `artisan_collab`, `workshop_tasting`, `javara_store_kemang`, `partner_location`).
     2. *Kelengkapan KPI Cards:* `Dashboard.tsx` baru menampilkan **4 kartu** (`Fill`, `Attendance`, `Achievement`, `Positive Feedback`). Prototipe melengkapinya menjadi **9 KPI** (`Total Event`, `Total Target Peserta`, `Total Pendaftar`, `Total Kehadiran` + 5 kartu rasio termasuk `No-Show Rate` eksplisit).
     3. *Kelengkapan Filter:* `Dashboard.tsx` memiliki `3` filter (`Lokasi`, `Periode` preset bulan, `Tema`). Prototipe menambahkan filter **`Kolaborator`** serta input **rentang tanggal (`dateStart` â€“ `dateEnd`)**.
     4. *Kelengkapan Grafik:* `Dashboard.tsx` menampilkan `GrafikLokasi`, `GrafikTren`, dan `PanelFeedback`. Prototipe menyediakan seluruh **7 visualisasi wajib** (`Target vs Pendaftar`, `Pendaftar vs Kehadiran`, `Top/Bottom Achievement Rate`, `Distribusi Attendance Rate`, `Kemang vs Lokasi Mitra`, `Feedback per Tema`, `Feedback per Kolaborator`).

---

## 2. Arsitektur Layout, 9 KPI, 4 Filter, & 7 Visualisasi

1. **Header & Banner Transparansi:** Judul dashboard, periode data (`2025-01-15` s/d `2026-12-21`), label versi Kontrak Data `v1.2.0`, dan banner tegas **`DATA SIMULASI / SYNTHETIC`**.
2. **4 Kontrol Filter Sinkron + Reset Filter:**
   * **Periode Event (`dateStart` â€“ `dateEnd`):** Menyaring `scheduled_date` secara inklusif.
   * **Lokasi Penyelenggaraan:** `Semua`, `javara_store_kemang`, `partner_location`.
   * **Tema Event:** `Semua` + 5 enum Kontrak Data v1.2.0.
   * **Kolaborator:** `Semua`, `Mandiri (Tanpa Kolaborator)`, serta 10 kolaborator mitra.
3. **9 KPI Cards (dengan Tooltip Definisi & Rumus):**
   * Volume (`4` kartu): `Total Event`, `Total Target Peserta`, `Total Pendaftar`, `Total Kehadiran`.
   * Rasio (`5` kartu): `Fill Rate`, `Attendance Rate`, `Achievement Rate`, `No-Show Rate`, `Positive Feedback Rate` (data disimpan sebagai rasio `0â€“1` 4 desimal; antarmuka menampilkan format persentase `%` 2 desimal + rasio mentah di subteks).
4. **Penanganan Pembagi Nol & Filter Kosong:**
   * Fungsi `safeRatio(num, denom)` mengembalikan `null` saat `denom <= 0`; fungsi tampilan `fmtPct(r)` mengembalikan **`N/A`** (tidak pernah menampilkan `NaN`, `Infinity`, atau `0%` palsu).
   * Bila filter menghasilkan `0` event cocok, UI menampilkan kotak *empty state* terstruktur beserta tombol **Reset Semua Filter**.
5. **7 Visualisasi Wajib:**
   1. *Target vs Pendaftar per Tema* (Grouped Bar Chart)
   2. *Pendaftar vs Kehadiran per Tema (Non-Cancelled)* (Grouped Bar Chart)
   3. *Achievement Rate: Top 5 & Bottom 5 Event* (Horizontal Bar Chart dengan garis referensi Target 100%)
   4. *Distribusi Attendance Rate Tingkat Event* (Histogram 6 rentang persentase, mengecualikan `draft`/`cancelled`)
   5. *Perbandingan Lokasi: Javara Store Kemang vs Lokasi Mitra* (Grouped Bar Chart 4 metrik + Tabel perbandingan jumlah event, rata-rata pendaftar/event, Attendance Rate, Achievement Rate, & Positive Feedback)
   6. *Sentimen & Positive Feedback Rate per Tema* (Stacked Bar Chart `Positive` vs `Negative` mengecualikan `unclassified`)
   7. *Distribusi Feedback Berdasarkan Kolaborator* (Stacked Horizontal Bar Chart disertai anotasi `n` terklasifikasi dan penanda `[n<30]` otomatis saat filter menyisakan sampel kecil)

---

## 3. Sumber Data, Definisi Metrik, & Validasi Kecocokan dengan Hasil EDA

Seluruh angka pada `outputs/dashboard-prototype/dashboard_data.json` dihasilkan oleh `scripts/build_dashboard_prototype_data.py` melalui agregasi pre-join per `event_id` atas `events_clean.csv` (`320`), `registrations_clean.csv` (`11.042`), `attendances_clean.csv` (`10.664`, `is_attended=true`: `8.823`), dan `feedbacks_clean.csv` (`5.162`, `positive`: `4.127`, `negative`: `855`, `unclassified`: `180`).

### Bukti Kecocokan 100% KPI Unfiltered (Prototipe Dashboard vs Hasil EDA)

| Metrik KPI | Rumus Resmi (`DATA_CONTRACT.md` v1.2.0) | Nilai `dashboard_data.json` | Nilai EDA (`overall_metrics_summary.csv`) | Tampilan Dashboard UI | Status |
|---|---|---:|---:|:---:|:---:|
| `fill_rate` | `11.042 / 12.020` | `0.9186` | `0.9186` | `91,86%` | IDENTIK |
| `attendance_rate` | `8.823 / 10.911` (non-`cancelled`) | `0.8086` | `0.8086` | `80,86%` | IDENTIK |
| `achievement_rate` | `8.823 / 12.020` | `0.7340` | `0.7340` | `73,40%` | IDENTIK |
| `no_show_rate` | `1.0 - 0.8086` | `0.1914` | `0.1914` | `19,14%` | IDENTIK |
| `positive_feedback_rate` | `4.127 / 4.982` (non-`unclassified`) | `0.8284` | `0.8284` | `82,84%` | IDENTIK |

*(Pemetaan Path Repositori: Spesifikasi tugas `5.4.1.md` menempatkan output di `outputs/dashboard-prototype/` dan dokumen di `docs/data-science/` â€” penempatan di workspace ini mengikuti 100% konvensi `javara-events-data` v1.2.0.)*

---

## 4. Batasan Scope & Keterbatasan Prototipe

1. **Belum Integrasi API/DB Produksi:** Prototipe tidak memanggil endpoint `/dashboard/summary` atau `/feedbacks` milik Back-End (`javara-events-api`). Untuk integrasi produksi, tim FE menggunakan `src/lib/api.ts` + `src/lib/kontrak.ts` pada `javara-events-web` dengan skema JSON dan enum yang sudah seragam.
2. **Sifat Data Sintetis:** Angka performa lokasi, tema, dan kolaborator hanya mendemonstrasikan mekanisme analitik prototipe dan tidak dapat dijadikan dasar keputusan bisnis nyata bagi UMKM Javara.
3. **Feedback dari 18 Template Simulasi:** Seluruh sentimen ulasan bersumber dari 18 variasi kalimat simulasi Sprint 1 (`feedbacks_clean.csv`), belum mencerminkan sentimen riil pelanggan maupun hasil inferensi model ML produksi.

---

## 5. Final Validation Report (10 Poin `5.4.1.md` Â§11)

1. **Daftar File Output:** `scripts/build_dashboard_prototype_data.py`, `outputs/dashboard-prototype/dashboard_data.json`, `outputs/dashboard-prototype/index.html`, dan `docs/data-science/dashboard-prototype-spec.md`.
2. **Jenis & Stack Prototipe:** HTML + CSS + JS + Inline SVG mandiri (offline-ready, 0 CDN eksternal) dengan pemetaan penuh ke `React 19 + Recharts` di `javara-events-web`.
3. **Sumber Dataset:** `data/clean/*.csv` (`320` event, `11.042` pendaftar, `8.823` kehadiran aktual, `5.162` feedback â€” sumber snapshot bersih v1.2.0).
4. **Daftar KPI yang Ditampilkan:** 9 KPI (`Total Event`, `Total Target Peserta`, `Total Pendaftar`, `Total Kehadiran`, `Fill Rate`, `Attendance Rate`, `Achievement Rate`, `No-Show Rate`, `Positive Feedback Rate`).
5. **Daftar Filter Interaktif:** 4 filter aktif (`Periode Mulaiâ€“Sampai`, `Lokasi`, `Tema`, `Kolaborator`) + tombol `Reset Filter`.
6. **Daftar Visualisasi:** 7 grafik utama sesuai spesifikasi `5.4.1.md` + tabel perbandingan lokasi (`Kemang` vs `Lokasi Mitra`).
7. **Verifikasi Angka vs Hasil EDA:** Tervalidasi otomatis oleh `verify_against_eda_summary()` dan `verify_phase2a.py` â€” selisih `0.0000` pada seluruh 5 metrik utama.
8. **Uji Kondisi Kosong & Pembagi Nol:** Terverifikasi bahwa `denom <= 0` atau filter kosong menghasilkan `null` / tampilan `N/A` dan *empty state* tanpa `NaN`/`Infinity`.
9. **Kejelasan Pelabelan Data Dummy/Sintetis:** Banner atas, badge header, metadata JSON (`"source_type": "synthetic"`), dan footer mencantumkan status data simulasi secara eksplisit.
10. **Catatan Keterbatasan & Rekomendasi Pengembangan Lanjut:** Dilengkapi panduan adopsi 4 KPI volume + filter Kolaborator + 4 grafik tambahan ke komponen `Recharts` di `javara-events-web`.

---

## 6. Checklist Acceptance Criteria (16 Butir `5.4.1.md` Â§10)

| No | Kriteria Penerimaan (`5.4.1.md` Â§10) | Bukti Verifikasi | Status |
|:--:|---|---|---|
| 1 | Prototipe membaca data dummy/bersih hasil EDA v1.2.0 (`320` event) | `dashboard_data.json` memuat `320` event & disematkan identik di `index.html` | PASS |
| 2 | Berjalan mandiri offline tanpa server/CDN | 0 link CDN (`http`/`https`), buka langsung via `file://` | PASS |
| 3 | Banner jelas bertuliskan Data Simulasi / Synthetic | Tersedia pada badge header, banner kuning atas, metadata JSON, & footer | PASS |
| 4 | Menampilkan seluruh 9 KPI wajib (`4` volume + `5` rasio) | Render terprogram pada `#kpiGrid` | PASS |
| 5 | Tooltip / definisi rumus metrik tersedia di tiap KPI | Atribut `data-tip` + badge rumus pada ke-9 kartu KPI | PASS |
| 6 | Penyimpanan data menggunakan rasio `0â€“1` (4 desimal), UI menampilkan `%` | `dashboard_data.json` menyimpan 4 desimal; `fmtPct` merender `%` | PASS |
| 7 | Menyediakan 4 filter interaktif (`Periode`, `Lokasi`, `Tema`, `Kolaborator`) | Tersedia di `.filter-card` + sinkron ke seluruh KPI & grafik | PASS |
| 8 | Menyediakan tombol `Reset Filter` | Tersedia pada header filter & di dalam panel *empty state* | PASS |
| 9 | Grafik 1 & 2 (`Target vs Pendaftar` & `Pendaftar vs Kehadiran`) tersedia & terbaca | Render inline SVG grouped bar per tema | PASS |
| 10 | Grafik 3 & 4 (`Achievement Rate Top/Bottom` & `Distribusi Attendance Rate`) tersedia | Render horizontal bar + histogram 6 bin yang mengecualikan `draft`/`cancelled` | PASS |
| 11 | Grafik 5 (`Javara Store Kemang` vs `Lokasi Mitra`) + tabel komparasi tersedia | Render grouped bar 4 rasio + tabel perbandingan lengkap | PASS |
| 12 | Grafik 6 & 7 (`Feedback per Tema` & `per Kolaborator` + anotasi `n`) tersedia | Render stacked bar + label `%` & `n` classified (mengecualikan `unclassified`) | PASS |
| 13 | Angka KPI unfiltered 100% cocok dengan hasil EDA | `0.9186`, `0.8086`, `0.7340`, `0.1914`, `0.8284` identik 4 desimal | PASS |
| 14 | Penanganan pembagi nol & filter kosong eksplisit (`N/A` + *empty state*) | `safeRatio` -> `null`, `fmtPct` -> `N/A`, `#emptyState` aktif saat `0` event | PASS |
| 15 | Tidak melampaui batas scope prototipe (belum menyambung ke DB/API produksi) | 0 panggilan `fetch`/`axios`/DB produksi | PASS |
| 16 | Dokumentasi spesifikasi & pemetaan handoff ke `javara-events-web` lengkap | Tercakup lengkap pada Â§1â€“Â§6 dokumen ini | PASS |
