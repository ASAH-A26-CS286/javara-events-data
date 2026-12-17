# Pedoman Anotasi Manual Sentimen Ulasan Event Javara

## 1. Tujuan & Batasan Paket Validasi Ini
Paket ini disusun sebagai **audit kualitas label sintetis dan kesepakatan antar-penilai (*inter-annotator agreement* / Cohen's Kappa)** menggunakan sampel terstratifikasi *blind* sebanyak **40 ulasan** dari data latih (`feedback_train.csv`).

**Pernyataan Penting:** Paket ini **bukan** evaluasi holdout peserta nyata (*real-user holdout*), karena data masukan yang diaudit masih bersumber dari dataset feedback sentimen sintetis (`data/sentiment/`).

## 2. Prinsip Kerja Penilai (*Blind Protocol*)
1. Berkas kerja yang diisi penilai adalah `reviewer_template_blind.csv` (kolom: `sample_id,text,reviewer_label,ambiguity_flag,notes`).
2. Setiap paket dievaluasi secara **independen oleh 2 penilai manusia**. Dilarang berdiskusi atau menyamakan jawaban sebelum seluruh 40 baris selesai diberi label.
3. **Larangan Keras:** Penilai **dilarang** melihat label sumber (`sentiment`), `style`, `cluster_id`, `feedback_id`, ataupun output prediksi model mana pun sebelum pengisian selesai.
4. **Peran Sistem AI:** Sistem/model AI **hanya alat bantu pendukung**, bukan sumber kebenaran (*ground truth*). Keputusan label akhir berasal dari konsensus penilai manusia dan proses adjudikasi jika terjadi ketidaksepakatan.

## 3. Definisi Label & Flag Ambiguitas

### A. Kolom `reviewer_label` (Wajib Diisi)
Isi kolom `reviewer_label` **hanya** dengan salah satu nilai persis (huruf kecil):
- **`positive`**: Teks mengungkapkan kepuasan, apresiasi, manfaat nyata, ketertarikan lanjutan, antusiasme, rekomendasi, atau pengalaman acara/materi/fasilitas yang baik—baik secara eksplisit maupun implisit melalui tindakan/observasi positif.
- **`negative`**: Teks mengungkapkan kekecewaan, keluhan, kebingungan akibat penyelenggaraan yang buruk, ketidaknyamanan, pemborosan waktu, penyesalan hadir, atau kritik terhadap acara/fasilitas/panitia.
- **`needs_review`**: Gunakan **hanya** apabila setelah membaca utuh, teks benar-benar tidak menunjukkan kecenderungan positif maupun negatif (murni faktual/netral), mengandung pujian dan kritik yang seimbang (*mixed*), atau terlalu ambigu untuk diputuskan ke salah satu kutub biner.

### B. Kolom `ambiguity_flag` (Opsional / Wajib Jika `needs_review`)
Jika teks sulit diputuskan atau memakai `needs_review`, isi salah satu kode berikut (biarkan kosong jika jelas):
- `neutral` — Pernyataan netral atau laporan kejadian tanpa nuansa puas/kecewa.
- `mixed` — Mengandung poin positif sekaligus poin negatif yang bobotnya seimbang.
- `ambiguous` — Makna kalimat menggantung atau bergantung konteks di luar teks.

## 4. Aturan Penanganan Kasus Khusus (Contoh Non-Sampel)

### 1. Penanganan Negasi
Jangan hanya melihat keberadaan kata `"tidak"`, `"gak"`, `"kurang"`, `"bukan"`, atau `"tanpa"`. Perhatikan **target yang dinegasikan**:
- *Contoh Negasi -> `positive`:* `"Ruang bengkel kopinya gak pengap sama sekali meski peserta penuh."` -> Meniadakan hal negatif (`pengap`), sehingga bermakna **`positive`**.
- *Contoh Negasi -> `negative`:* `"Pemandu sama sekali tidak memberi kesempatan peserta mencoba alat."` -> Meniadakan layanan/pengalaman baik, sehingga bermakna **`negative`**.

### 2. Penanganan Sentimen Implisit
Ulasan sering kali tidak memakai kata `"bagus"`, `"keren"`, atau `"buruk"`, melainkan menceritakan perilaku atau hasil konkret:
- *Contoh Implisit -> `positive`:* `"Saya langsung mendaftarkan adik saya untuk sesi bulan depan sepulang dari lokakarya ini."` -> Perilaku merekomendasikan/mengulang mengindikasikan kepuasan (**`positive`**).
- *Contoh Implisit -> `negative`:* `"Baru tiga puluh menit berjalan, setengah kursi barisan depan sudah kosong ditinggal keluar."` -> Menggambarkan rendahnya keterlibatan/kualitas sesi (**`negative`**).
- *Contoh Implisit -> `needs_review` (`neutral`):* `"Sesi pengenalan produk dimulai pukul sepuluh dan berakhir pukul sebelas."` -> Hanya fakta jadwal (**`needs_review`**, flag `neutral`).

### 3. Penanganan Singkatan, Typo, & Bahasa Informal
Normalisasikan makna secara wajar sebagai penutur Bahasa Indonesia sebelum menilai sentimen:
- *Contoh Informal/Slang -> `positive`:* `"materiny dging bgt ga bikin ngantuk"` -> **`positive`**.
- *Contoh Informal/Slang -> `negative`:* `"antri registrasiny lama bgt mpe sesi pembuka kelewat"` -> **`negative`**.

## 5. Tata Cara Pengisian, Adjudikasi, & Privasi Data Nyata
1. **Format Pengisian CSV:** Jangan mengubah isi kolom `sample_id` atau `text`, dan jangan menambah/menghapus baris.
2. **Alur Adjudikasi:** Setelah Penilai 1 dan Penilai 2 mengumpulkan salinan `reviewer_template_blind.csv` masing-masing, koordinator menghitung Cohen's Kappa dan mencocokkannya dengan kunci terpisah (`manual_validation_source_key.csv` di log audit). Baris yang tidak sepakat (`reviewer_1 != reviewer_2`) atau berstatus `needs_review` dibahas bersama oleh adjudikator ketiga.
3. **Kepatuhan Privasi Data Peserta Nyata (Jika Tersedia di Tahap Berikutnya):**
   - Wajib menghapus/menyamarkan data pribadi (PII) seperti nama lengkap peserta, nomor telepon/WhatsApp, alamat email, dan akun media sosial sebelum berkas dibagikan ke penilai.
   - Anotasi dilakukan hanya pada teks yang sudah dianonimkan dan disimpan di ruang akses terbatas tim inti.
