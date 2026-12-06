# Event FAQ

> Status: DUMMY DATA
>
> Seluruh pertanyaan dan jawaban pada dokumen ini merupakan
> simulasi untuk kebutuhan pengembangan dan pengujian.

## FAQ

### Topik 1: Informasi Umum Event [DUMMY]

*Catatan kelompok [DUMMY]: Seluruh jawaban berikut mengacu pada skema kontrak data simulasi Tim A26-CS286 (`DATA_CONTRACT.md` v1.2.0) dan bukan kebijakan resmi Javara.*

### Q: [DUMMY] Apa saja jenis dan tema event yang tersedia dalam simulasi kalender Javara Events?

A: [DUMMY] Pada rancangan simulasi sistem Javara Events, kegiatan dibagi ke dalam 5 tema utama sesuai kontrak data aplikasi: `shop` (bazar dan pasar produk artisan), `eat` (jamuan makan atau degustasi menu), `learn` (kelas dan diskusi edukasi pangan lokal), `artisan_collab` (acara kolaborasi bersama petani/perajin/mitra), serta `workshop_tasting` (lokakarya praktik dan mencicipi bahan pangan). Rincian tema spesifik tiap acara dapat dilihat pada `<halaman detail event>`.

### Q: [DUMMY] Siapa saja yang dapat mengikuti event dalam simulasi aplikasi Javara Events?

A: [DUMMY] Secara umum, event simulasi dibuka untuk masyarakat umum, komunitas kuliner, maupun calon pengunjung gerai yang berminat pada pangan lokal. Apabila suatu kegiatan memiliki batasan usia atau prasyarat khusus (misalnya pendampingan anak pada kelas tertentu), ketentuannya tercantum langsung pada `<bagian deskripsi dan syarat peserta di halaman detail event>`.

### Q: [DUMMY] Apakah peserta simulasi perlu membawa peralatan atau bahan sendiri saat mengikuti workshop?

A: [DUMMY] Dalam skenario pengujian `DUMMY DATA`, kebutuhan perlengkapan workshop (seperti apron, bahan pangan contoh, atau catatan materi) disesuaikan per acara dan diinformasikan di bagian `<daftar perlengkapan peserta pada halaman detail event>`. Apabila informasi perlengkapan belum tercantum di halaman detail, peserta diarahkan untuk mengonfirmasi kepada `<admin acara>`.

### Topik 2: Jadwal dan Lokasi Event [DUMMY]

*Catatan kelompok [DUMMY]: Dokumen ini tidak memuat jadwal event nyata; rujukan waktu dan lokasi di bawah hanya contoh struktur aplikasi web.*

### Q: [DUMMY] Kapan jadwal event Javara terdekat dilaksanakan?

A: [DUMMY] Dokumen simulasi ini tidak mencantumkan jadwal acara nyata. Untuk melihat tanggal dan jam pelaksanaan event aktif yang berstatus `published`, pengunjung diarahkan ke `<halaman daftar event di aplikasi web>` (`<URL_WEB_EVENTS>`). Sebagai catatan pengujian data sintetis kontrak v1.2.0, rentang waktu simulasi sistem diatur pada pukul `09:00–19:00 WIB`, sedangkan waktu aktual masing-masing acara tertera pada `<tanggal dan jam mulai WIB di halaman detail event>`.

### Q: [DUMMY] Di mana saja lokasi penyelenggaraan event dalam sistem simulasi?

A: [DUMMY] Sesuai tipe lokasi pada kontrak data aplikasi, event simulasi dapat berlangsung di lokasi internal flagship (`Javara Store Kemang` / `javara_store_kemang`) atau di lokasi mitra (`partner_location`, misalnya `<nama venue mitra>`). Alamat lengkap, nama ruangan, dan patokan venue spesifik untuk setiap acara ditampilkan langsung pada `<halaman detail event>`.

### Q: [DUMMY] Bagaimana cara mengetahui apakah sebuah acara masih dijadwalkan atau sudah dibatalkan?

A: [DUMMY] Status siklus event (`published`, `ongoing`, `completed`, atau `cancelled`) dikelola secara dinamis di sistem web aplikasi. Hanya event berstatus aktif yang tampil pada daftar publik web (`<halaman daftar event>`), sedangkan event bertanda `cancelled` atau `draft` tidak lagi menerima pendaftaran peserta baru.

### Topik 3: Cara Melakukan Pendaftaran [DUMMY]

*Catatan kelompok [DUMMY]: Alur registrasi di bawah mengikuti arsitektur sistem `javara-events-web` & `javara-events-api` dan bersifat simulasi.*

### Q: [DUMMY] Bagaimana langkah mendaftar event di aplikasi Javara Events?

A: [DUMMY] Pada simulasi sistem Javara Events, pendaftaran peserta dilakukan langsung melalui **formulir pendaftaran pada halaman web event** (`<tautan formulir event>`), **bukan melalui pesan chatbot**. Peserta memilih acara yang diinginkan, mengisi `<nama lengkap>`, `<alamat email atau nomor telepon>`, lalu mengirimkan formulir selama acara berstatus menerima registrasi.

### Q: [DUMMY] Apakah saya bisa mendaftar event cukup dengan membalas chat di chatbot web atau bot Telegram?

A: [DUMMY] Tidak; dalam rancangan aplikasi ini chatbot tidak memproses pengiriman formulir pendaftaran secara langsung di ruang chat. Chatbot hanya memberikan penjelasan alur registrasi serta mengirimkan `<tautan halaman pendaftaran web>` agar peserta mengisi data melalui formulir resmi web.

### Q: [DUMMY] Untuk apa tautan Telegram pada alur pendaftaran dan bagaimana cara menghentikannya?

A: [DUMMY] Dalam skenario simulasi, peserta dapat menautkan akun Telegram secara sukarela (*opt-in*) melalui kode atau tautan di web untuk menerima pengingat acara. Apabila peserta ingin berhenti berlangganan notifikasi pengingat, peserta cukup mengirim perintah `/stop` pada bot Telegram (`<nama_bot_telegram>`).

### Topik 4: Konfirmasi Pendaftaran [DUMMY]

*Catatan kelompok [DUMMY]: Kebijakan pengingat H-1 dan validasi pendaftaran ganda merupakan aturan simulasi pengujian.*

### Q: [DUMMY] Bagaimana cara memastikan pendaftaran saya sudah berhasil tercatat oleh sistem?

A: [DUMMY] Setelah formulir pendaftaran di web dikirim dengan data valid, layar web akan menampilkan status konfirmasi pendaftaran (`<kode pendaftaran REG-YYYYMMDD-XXXX>`). Pada skenario simulasi pengguna yang menautkan Telegram secara opt-in, sistem mengirimkan pesan pengingat otomatis `H-1` sebelum jadwal acara dimulai (`<pengaturan pengingat sistem>`).

### Q: [DUMMY] Mengapa formulir pendaftaran menolak pengiriman saya dengan keterangan sudah terdaftar?

A: [DUMMY] Dalam aturan basis data simulasi sistem (`DATA_CONTRACT.md` v1.2.0), satu kombinasi identitas acara dan kontak peserta (`event_id` dan `user_contact`) hanya diperbolehkan memiliki satu pendaftaran untuk mencegah pendaftaran ganda (*duplicate registration*). Jika ingin memperbarui data kontak yang sudah terdaftar, silakan hubungi `<admin acara>`.

### Topik 5: Ketentuan Kehadiran [DUMMY]

*Catatan kelompok [DUMMY]: Mekanisme check-in di bawah mengacu pada entitas `attendances` dalam kontrak data simulasi.*

### Q: [DUMMY] Bagaimana prosedur pencatatan kehadiran (check-in) saat hari acara berlangsung?

A: [DUMMY] Pada rancangan operasional simulasi sistem, pencatatan kehadiran dilakukan **secara manual oleh admin atau panitia** saat registrasi ulang di lokasi acara dengan menandai status kehadiran pada daftar peserta (`attended`), bukan melalui pemindaian kode QR mandiri. Peserta cukup menyebutkan `<nama pendaftar>` atau `<kontak yang didaftarkan>` kepada petugas meja registrasi.

### Q: [DUMMY] Kapan peserta sebaiknya tiba di lokasi dan bagaimana jika berhalangan hadir?

A: [DUMMY] Dalam skenario simulasi acara, peserta dianjurkan hadir sekitar `<15–30 menit>` sebelum waktu mulai (`<jam mulai WIB di halaman detail event>`). Apabila berhalangan hadir, peserta diminta menghubungi `<kontak admin atau Telegram>` sebelum jadwal acara agar panitia dapat menyesuaikan daftar kehadiran.

### Topik 6: Informasi Kapasitas Peserta [DUMMY]

*Catatan kelompok [DUMMY]: Angka kuota sepenuhnya bergantung pada data simulasi tiap event di Back-End.*

### Q: [DUMMY] Berapa jumlah kuota peserta untuk setiap event?

A: [DUMMY] Kapasitas maksimal (`target_participants`) berbeda untuk tiap acara dan ditampilkan secara dinamis pada `<bagian informasi kuota di halaman detail event>`. Dokumen simulasi ini tidak menetapkan angka kuota tetap karena bergantung pada ukuran ruang, tema kegiatan, dan kebijakan masing-masing acara.

### Q: [DUMMY] Bagaimana cara mengecek apakah kursi atau kuota event masih tersedia?

A: [DUMMY] Ketersediaan slot pendaftaran dapat dipantau pada `<indikator sisa kuota di halaman detail event>` sebelum mengirimkan formulir web. Apabila jumlah pendaftar pada skenario uji sudah memenuhi kapasitas acara atau pendaftaran ditutup, sistem mengarahkan peserta untuk memilih event aktif lain atau menghubungi `<admin acara>`.

### Topik 7: Informasi Pembicara atau Kolaborator [DUMMY]

*Catatan kelompok [DUMMY]: Profil narasumber diambil secara dinamis dari data event aplikasi, tidak menggunakan tokoh fiktif.*

### Q: [DUMMY] Di mana saya bisa melihat daftar pembicara, chef, atau kolaborator suatu acara?

A: [DUMMY] Informasi mengenai pembicara, pemandu lokakarya, perajin pangan, atau mitra kolaborator (`collaborator`) dicantumkan pada `<bagian pembicara atau kolaborator di halaman detail event>` untuk tiap acara spesifik. Tidak semua event memiliki kolaborator eksternal; kolom tersebut dapat kosong (*nullable*) untuk acara reguler internal.

### Q: [DUMMY] Apakah tersedia materi atau profil latar belakang kolaborator sebelum acara dimulai?

A: [DUMMY] Ringkasan profil mitra atau topik yang akan dibawakan oleh kolaborator disediakan oleh penyelenggara di `<halaman detail event>`. Jika membutuhkan rincian materi lanjutan atau permintaan wawancara/media terkait kolaborator, pertanyaan diarahkan kepada `<admin acara>`.

### Topik 8: Pertanyaan yang Perlu Diarahkan kepada Admin [DUMMY]

*Catatan kelompok [DUMMY]: Alur eskalasi mengacu pada definisi intent `hubungi_admin` (`INTENT_DATA_DICTIONARY.md` v1.2.0).*

### Q: [DUMMY] Apakah event Javara dikenakan biaya tiket dan bisakah saya membayar lewat aplikasi ini?

A: [DUMMY] Dalam cakupan pengembangan simulasi aplikasi Javara Events saat ini (`out-of-scope` pembayaran), sistem **tidak memproses penjualan tiket, keranjang belanja, maupun pembayaran daring**. Seluruh pendaftaran di formulir web berfungsi sebagai reservasi keikutsertaan; apabila terdapat konfirmasi biaya khusus untuk kolaborasi tertentu di luar sistem, peserta diarahkan untuk bertanya langsung kepada `<admin acara>`.

### Q: [DUMMY] Apa yang harus saya lakukan jika formulir pendaftaran mengalami error atau gagal terkirim?

A: [DUMMY] Kendala teknis pengisian formulir, salah ketik email/nomor HP, atau pembatalan mendesak ditangani melalui jalur eskalasi `hubungi_admin`. Pada simulasi kanal Telegram, pesan otomatis diteruskan ke grup admin (`escalate_to_admin: true`), sedangkan pada chatbot web pengguna diarahkan menghubungi `<tautan bot Telegram resmi / kontak admin>`.

### Q: [DUMMY] Bagaimana cara menyampaikan informasi alergi makanan atau permintaan kebutuhan khusus peserta?

A: [DUMMY] Informasi alergi bahan pangan tertentu, pantangan diet khusus, atau kebutuhan aksesibilitas lokasi yang belum tertera pada `<halaman detail event>` perlu disampaikan sebelum hari pelaksanaan kepada `<admin acara>` melalui `<bot Telegram atau kontak info@javara.co.id>`.
