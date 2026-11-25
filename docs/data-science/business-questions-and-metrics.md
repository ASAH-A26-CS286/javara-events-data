# Dokumentasi Peran Data, Pertanyaan Bisnis, dan Definisi Metrik

**Proyek:** Prototype Event Management & AI-Powered Promotional Content
Javara\
**Tim:** A26-CS286\
**Area:** Data Science\
**ID WBS:** 5.3.1\
**Penanggung Jawab:** Ahmad Zaky Alfuady

## 1. Pendahuluan

Proyek ini bertujuan mengembangkan prototipe sistem pengelolaan event
Javara yang membantu admin dalam mengelola informasi event, pendaftaran
peserta, pencatatan kehadiran, serta pemantauan hasil pelaksanaan event.

Dalam solusi tersebut, Data Science berperan mengolah dan menganalisis
data event untuk menghasilkan informasi yang membantu admin memahami
kinerja setiap event. Analisis dilakukan melalui indikator seperti
jumlah pendaftar dibandingkan target, jumlah peserta yang hadir,
pencapaian target peserta, dan tanggapan peserta terhadap event.

Karena data operasional aktual Javara belum tersedia untuk proyek ini,
pengembangan dan analisis menggunakan data dummy atau sintetis yang
disusun berdasarkan kebutuhan prototipe. Data tersebut tidak dianggap
sebagai gambaran kinerja aktual Javara.

## 2. Peran Data Science dalam Solusi

Data Science berperan dalam mengolah data event menjadi informasi yang
dapat digunakan untuk membantu admin mengevaluasi pelaksanaan event
Javara. Data yang digunakan mencakup informasi target peserta,
pendaftaran, kehadiran aktual, serta feedback peserta.

Peran Data Science dalam solusi ini meliputi:

1.  **Mengolah data event**\
    Mengumpulkan, memeriksa, dan menyiapkan data event agar memiliki
    format yang konsisten dan dapat digunakan untuk analisis.

2.  **Menganalisis pendaftaran peserta**\
    Membandingkan jumlah peserta yang mendaftar dengan target peserta
    untuk mengetahui tingkat keterisian event.

3.  **Menganalisis kehadiran peserta**\
    Membandingkan jumlah peserta yang hadir dengan jumlah peserta yang
    mendaftar untuk mengetahui tingkat kehadiran dan jumlah peserta yang
    tidak hadir (*no-show*).

4.  **Mengevaluasi pencapaian event**\
    Membandingkan jumlah peserta yang hadir dengan target peserta untuk
    mengetahui apakah target kehadiran tercapai.

5.  **Menganalisis feedback peserta**\
    Mengolah tanggapan peserta untuk mengetahui persentase feedback
    positif serta membantu memahami tanggapan terhadap pelaksanaan
    event.

6.  **Menyajikan hasil analisis melalui dashboard**\
    Menampilkan indikator dan hasil analisis dalam bentuk dashboard agar
    admin dapat memahami kondisi event dengan lebih mudah.

Hasil pengolahan dan analisis data tersebut diharapkan dapat membantu
admin memantau pelaksanaan event, mengevaluasi pencapaian target, serta
mengidentifikasi aspek yang perlu diperbaiki pada penyelenggaraan event
berikutnya.

### Catatan Sumber dan Keterbatasan Data

Pihak Javara tidak memberikan akses terhadap data operasional internal
untuk keperluan proyek ini. Oleh karena itu, pengembangan prototipe dan
analisis Data Science menggunakan data dummy atau sintetis yang disusun
berdasarkan kebutuhan sistem, informasi yang diperoleh selama proses
diskusi, serta asumsi yang relevan dengan skenario penyelenggaraan
event.

Data dummy atau sintetis digunakan untuk keperluan simulasi, pengujian
fitur, dan demonstrasi analisis. Data tersebut bukan merupakan data
aktual maupun representasi kinerja operasional Javara. Setiap hasil
analisis dan rekomendasi harus dipahami dalam konteks simulasi, bukan
sebagai kesimpulan mengenai kondisi bisnis Javara yang sebenarnya.


## 3. Pertanyaan Bisnis (*Business Questions*)

Berdasarkan kebutuhan prototipe pengelolaan event Javara, analisis Data Science diarahkan untuk menjawab beberapa pertanyaan bisnis berikut:

1. **Bagaimana tingkat keterisian pendaftaran setiap event?**
   Mengetahui perbandingan jumlah peserta yang mendaftar dengan target peserta yang telah ditentukan.

   **Keputusan yang didukung:** Jika Fill Rate rendah, admin dapat meningkatkan promosi event atau mengevaluasi kembali target peserta yang ditetapkan.

2. **Bagaimana tingkat kehadiran peserta pada setiap event?**
   Mengetahui perbandingan jumlah peserta yang benar-benar hadir dengan jumlah peserta yang telah mendaftar.

   **Keputusan yang didukung:** Jika Attendance Rate rendah, admin dapat mengevaluasi proses konfirmasi kehadiran, mengirim pengingat kepada peserta sebelum event, atau meninjau kembali jadwal pelaksanaan.

3. **Apakah jumlah peserta yang hadir telah mencapai target event?**
   Mengetahui sejauh mana target peserta tercapai berdasarkan jumlah kehadiran aktual.

   **Keputusan yang didukung:** Jika Achievement Rate belum mencapai target, admin dapat mengevaluasi strategi promosi, target peserta, atau kapasitas lokasi untuk penyelenggaraan event berikutnya.

4. **Berapa banyak peserta yang tidak hadir setelah melakukan pendaftaran?**
   Mengidentifikasi tingkat ketidakhadiran peserta (*no-show*) pada setiap event.

   **Keputusan yang didukung:** Jika No-Show Rate tinggi, admin dapat mengirim pengingat H-1 kepada peserta atau mengevaluasi waktu pelaksanaan event.

5. **Bagaimana tanggapan peserta terhadap pelaksanaan event?**
   Mengetahui persentase feedback positif dari seluruh feedback yang diterima.

   **Keputusan yang didukung:** Jika Positive Feedback Rate rendah, admin dapat mengevaluasi konsep, materi, atau pelaksanaan event untuk menentukan aspek yang perlu diperbaiki.

6. **Bagaimana perbandingan kinerja event antara Javara Store Kemang dan lokasi mitra?**
   Membandingkan indikator pendaftaran, kehadiran, pencapaian target, dan feedback berdasarkan lokasi penyelenggaraan.

   **Keputusan yang didukung:** Admin dapat menggunakan hasil perbandingan untuk mempertimbangkan pemilihan lokasi penyelenggaraan event berikutnya berdasarkan indikator yang tersedia.

7. **Tema event atau kolaborator mana yang memperoleh tanggapan peserta lebih positif?**
   Menganalisis feedback berdasarkan tema event atau kolaborator untuk mengidentifikasi pola tanggapan peserta.

   **Keputusan yang didukung:** Admin dapat mempertimbangkan tema atau kolaborator dengan tanggapan lebih positif sebagai referensi dalam merencanakan event berikutnya.

Pertanyaan bisnis tersebut menjadi dasar dalam menentukan metrik, kebutuhan data, dan tahapan analisis. Hasilnya akan digunakan sebagai informasi pendukung bagi admin dalam memantau dan mengevaluasi pelaksanaan event.

**Batasan analisis:** Pertanyaan mengenai perbandingan lokasi, tema, dan kolaborator hanya dapat dianalisis apabila atribut tersebut tersedia dalam dataset simulasi. Hasilnya tidak dapat dianggap sebagai gambaran kondisi aktual Javara karena menggunakan data dummy atau sintetis.


## 4. Definisi Metrik

Metrik digunakan untuk mengukur dan mengevaluasi pelaksanaan event
berdasarkan data pendaftaran, kehadiran, target peserta, dan feedback.
Setiap metrik memiliki rumus, kebutuhan data, serta tujuan penggunaan.

### 4.1 Fill Rate (Tingkat Keterisian Pendaftaran)

Mengukur persentase jumlah peserta yang mendaftar dibandingkan dengan
target peserta event.

**Rumus:**

``` text
Fill Rate = (Jumlah Pendaftar / Target Peserta) × 100%
```

**Tujuan:** Mengetahui seberapa besar target peserta telah terisi
melalui pendaftaran.

### 4.2 Attendance Rate (Tingkat Kehadiran)

Mengukur persentase peserta yang hadir dibandingkan dengan seluruh
peserta yang mendaftar.

**Rumus:**

``` text
Attendance Rate = (Jumlah Peserta Hadir / Jumlah Pendaftar) × 100%
```

**Tujuan:** Mengetahui tingkat kehadiran peserta yang telah mendaftar.

### 4.3 Achievement Rate (Tingkat Pencapaian Target Kehadiran)

Mengukur persentase jumlah peserta yang benar-benar hadir dibandingkan
dengan target peserta event.

**Rumus:**

``` text
Achievement Rate = (Jumlah Peserta Hadir / Target Peserta) × 100%
```

**Tujuan:** Mengetahui apakah target jumlah peserta yang hadir telah
tercapai.

### 4.4 No-Show Rate (Tingkat Ketidakhadiran)

Mengukur persentase peserta yang mendaftar tetapi tidak hadir pada event.

**Rumus utama:**

```text
No-Show Rate = 1 - Attendance Rate
```

**Rumus penjelas (ekuivalen):**

```text
No-Show Rate = (Jumlah Pendaftar - Jumlah Peserta Hadir) / Jumlah Pendaftar
```

Kedua rumus menghasilkan nilai yang identik selama jumlah pendaftar lebih dari nol dan data kehadiran menggunakan dasar perhitungan yang sama.

**Tujuan:** Mengetahui tingkat ketidakhadiran peserta yang telah mendaftar sebagai bahan evaluasi pelaksanaan event.

### 4.5 Positive Feedback Rate (Tingkat Feedback Positif)

Mengukur persentase feedback positif dibandingkan dengan seluruh
feedback yang diterima.

**Rumus:**

``` text
Positive Feedback Rate = (Jumlah Feedback Positif / Total Feedback) × 100%
```

**Tujuan:** Mengetahui proporsi tanggapan positif peserta terhadap
pelaksanaan event.

**Catatan:** Rumus pada bagian 4.1–4.5 menggunakan perkalian dengan 100% untuk menyajikan hasil dalam bentuk persentase pada dashboard. Nilai metrik yang disimpan dan dikirim melalui API tetap menggunakan rasio 0–1 dengan pembulatan hingga 4 angka di belakang koma.

### 4.6 Ketentuan Perhitungan Metrik

1. Seluruh metrik disimpan dan dikirim melalui API dalam bentuk rasio dengan rentang nilai 0–1.
2. Nilai rasio dibulatkan hingga 4 angka di belakang koma.
3. Pada dashboard, nilai rasio dikonversi menjadi persentase (%) dengan mengalikan nilai rasio dengan 100 untuk keperluan tampilan.
4. Rumus metrik pada bagian 4.1–4.5 yang menggunakan perkalian dengan 100% merupakan format penyajian untuk tampilan dashboard, bukan format nilai yang disimpan atau dikirim melalui API.
5. Jika target peserta, jumlah pendaftar, atau total feedback yang menjadi penyebut bernilai nol atau tidak tersedia, hasil metrik mengikuti ketentuan yang berlaku pada Kontrak API.

## 5. Kebutuhan Data

Untuk menjawab pertanyaan bisnis dan menghitung metrik yang telah
ditentukan, prototipe membutuhkan data event, pendaftaran peserta,
kehadiran, dan feedback.

Karena pihak Javara tidak memberikan akses terhadap data operasional
internal, kebutuhan data berikut digunakan sebagai acuan penyusunan
dataset dummy atau sintetis untuk simulasi prototipe.

### 5.1 Data Event

Data event digunakan sebagai informasi utama dalam pengelompokan dan
analisis kinerja setiap event.

| Nama Kolom | Tipe Data | Keterangan |
|---|---|---|
| `event_id` | String | Identitas unik setiap event |
| `title` | String | Nama atau judul event |
| `scheduled_at` | DateTime | Tanggal dan waktu pelaksanaan event |
| `location_type` | Enum | Jenis atau kategori lokasi penyelenggaraan event sesuai nilai enum pada Kontrak API |
| `theme` | String | Tema atau kategori event |
| `collaborator` | String | Nama atau jenis kolaborator, jika ada |
| `target_participants` | Integer | Target jumlah peserta event |

### 5.2 Data Pendaftaran dan Kehadiran

Data ini digunakan untuk menghitung Fill Rate, Attendance Rate,
Achievement Rate, dan No-Show Rate.

  -----------------------------------------------------------------------
  Nama Kolom              Tipe Data               Keterangan
  ----------------------- ----------------------- -----------------------
  `registration_id`       String                  Identitas unik
                                                  pendaftaran

  `event_id`              String                  Identitas event yang
                                                  diikuti

  `registration_date`     Date                    Tanggal pendaftaran

  `attendance_status`     String                  Status kehadiran,
                                                  misalnya hadir atau
                                                  tidak hadir
  -----------------------------------------------------------------------

### 5.3 Data Feedback Peserta

Data feedback digunakan untuk menghitung Positive Feedback Rate dan
mendukung analisis tanggapan peserta berdasarkan tema atau kolaborator.

  -----------------------------------------------------------------------
  Nama Kolom              Tipe Data               Keterangan
  ----------------------- ----------------------- -----------------------
  `feedback_id`           String                  Identitas unik feedback

  `event_id`              String                  Identitas event terkait

  `feedback_text`         String                  Isi tanggapan peserta

  `feedback_category`     String                  Kategori atau tema
                                                  tanggapan

  `sentiment`             String                  Klasifikasi tanggapan,
                                                  misalnya positif,
                                                  negatif, atau netral

    Klasifikasi sentimen harus memiliki aturan pelabelan yang konsisten.
  -----------------------------------------------------------------------

### 5.4 Penggunaan Data untuk Perhitungan Metrik

| Metrik                 | Data yang Dibutuhkan                                 |
| :--------------------- | :--------------------------------------------------- |
| Fill Rate              | `target_participants` dan jumlah `registration_id`   |
| Attendance Rate        | Jumlah peserta hadir dan jumlah pendaftar            |
| Achievement Rate       | Jumlah peserta hadir dan `target_participants`       |
| No-Show Rate           | Jumlah pendaftar dan jumlah peserta hadir            |
| Positive Feedback Rate | Jumlah feedback positif dan total feedback           |

Jumlah pendaftar dihitung berdasarkan jumlah `registration_id` unik untuk setiap event.

### 5.5 Ketentuan Penyusunan Dataset

1.  Setiap event memiliki `event_id` yang unik agar data dari beberapa
    tabel dapat dihubungkan.
2.  Setiap pendaftaran memiliki `registration_id` yang unik dan
    terhubung dengan `event_id`.
3.  Status kehadiran hanya menggunakan nilai yang telah disepakati,
    misalnya `hadir` dan `tidak_hadir`.
4.  Setiap feedback harus terhubung dengan `event_id` yang sesuai.
5.  Kolom lokasi, tema, dan kolaborator disediakan untuk mendukung
    analisis perbandingan event.
6.  Nilai target peserta harus berupa bilangan bulat nonnegatif.
7.  Data sintetis harus memiliki label yang jelas dan tidak menggunakan
    identitas atau informasi pribadi peserta nyata.
8.  Dataset perlu memiliki dokumentasi berupa *data dictionary* yang
    menjelaskan nama kolom, tipe data, arti, dan contoh nilainya.

**Catatan:** Struktur di atas merupakan rancangan kebutuhan data, bukan
klaim bahwa seluruh kolom tersebut telah tersedia dalam sistem Javara.
Implementasinya perlu diselaraskan dengan kontrak data dan struktur
database yang disepakati bersama tim Full-Stack dan Gen AI.

## 6. Batasan Analisis

Analisis Data Science dalam proyek ini memiliki beberapa batasan yang
perlu diperhatikan dalam proses pengolahan data, interpretasi hasil, dan
penyusunan rekomendasi.

### 6.1 Keterbatasan Sumber Data

Pihak Javara tidak memberikan akses terhadap data operasional internal
untuk keperluan proyek. Oleh karena itu, dataset yang digunakan berupa
data dummy atau sintetis yang disusun berdasarkan kebutuhan prototipe,
informasi yang diperoleh selama diskusi, serta asumsi yang relevan.

Dataset tersebut bukan data aktual Javara dan tidak dapat digunakan
untuk menggambarkan kondisi operasional bisnis yang sebenarnya.

### 6.2 Keterbatasan Hasil Analisis

1.  Hasil perhitungan metrik hanya menggambarkan kondisi pada dataset
    simulasi.
2.  Perbandingan antara Javara Store Kemang dan lokasi mitra tidak dapat
    dianggap sebagai perbandingan kinerja aktual.
3.  Analisis berdasarkan tema event atau kolaborator bergantung pada
    kelengkapan dan konsistensi atribut dalam dataset.
4.  Feedback sintetis tidak mewakili pendapat atau pengalaman peserta
    event yang sebenarnya.
5.  Temuan dan rekomendasi hanya digunakan sebagai demonstrasi kemampuan
    analisis pada prototipe.

### 6.3 Keterbatasan Penggunaan Dashboard

Dashboard berfungsi sebagai sarana pemantauan dan demonstrasi hasil
analisis berdasarkan data simulasi. Informasi yang ditampilkan tidak
dapat dijadikan dasar tunggal untuk mengambil keputusan operasional atau
strategis oleh pihak Javara.

### 6.4 Prinsip Penggunaan dan Interpretasi Data

1.  Seluruh data dummy atau sintetis harus diberi label yang jelas.
2.  Sumber informasi publik yang digunakan harus dicatat dan dicantumkan
    dalam dokumentasi.
3.  Asumsi dalam pembuatan dataset harus dijelaskan agar proses
    penyusunan data dapat dipahami.
4.  Hasil analisis harus disertai penjelasan mengenai keterbatasan data.
5.  Rekomendasi tidak boleh diklaim sebagai fakta atau kesimpulan
    mengenai kondisi aktual Javara.

Dengan memperhatikan batasan tersebut, hasil pekerjaan Data Science
diharapkan tetap transparan, dapat dipertanggungjawabkan, dan sesuai
dengan ruang lingkup prototipe proyek.
