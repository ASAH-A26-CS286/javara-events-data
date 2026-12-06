"""Script Generator & Splitter Dataset Feedback Sentimen Sintetis - WBS 5.5.2.

Proyek: Javara Event Management & AI-Powered Promotional Content (Asah 2026)
Tim: A26-CS286
Penanggung Jawab: Krisna Indra Sakti Wibowo Nugroho (DS002B6Y1898) - Data Science Specialist
Klasifikasi Dataset: Synthetic Sentiment Feedback Dataset (400 baris, biner positive/negative)
Catatan Pemisahan: Terpisah dari data/clean/feedbacks_clean.csv (Sprint 1 dashboard/seeding).
"""

from __future__ import annotations

import csv
import random
from collections import Counter
from pathlib import Path

SEED = 42
BASE_DIR = Path(__file__).resolve().parent.parent
SENTIMENT_DIR = BASE_DIR / "data" / "sentiment"

FIELDNAMES = [
    "feedback_id",
    "text",
    "sentiment",
    "source_type",
    "aspect",
    "style",
    "cluster_id",
]

ASPECT_QUOTA_PER_CLASS = {
    "event_experience": 7,
    "material_content": 7,
    "speaker_collaborator": 7,
    "event_execution": 7,
    "venue_facilities": 7,
    "registration_attendance": 7,
    "overall_experience": 8,
}

# 100 klaster semantik unik (50 positive + 50 negative) x 4 gaya = 400 baris.
# Format tuple setiap klaster: (cluster_id, aspect, [(text, style), ...])
RAW_CLUSTERS: dict[str, list[tuple[str, str, list[tuple[str, str]]]]] = {
    "positive": [
        # --- event_experience (7 klaster) ---
        (
            "pos_c01",
            "event_experience",
            [
                (
                    "Sesi meracik teh herbal Nusantara terasa interaktif dari awal hingga selesai dan memberi pengalaman sensorik yang mengesankan bagi seluruh tamu meja.",
                    "formal",
                ),
                ("Seru banget ngeracik teh rempah sendiri!", "informal"),
                ("racik teh rempah sndiri td asikk pol", "typo_slang"),
                (
                    "Dua jam meramu daun teh kering dan sereh wangi berlalu tanpa sempat melirik jam tangan.",
                    "implicit",
                ),
            ],
        ),
        (
            "pos_c02",
            "event_experience",
            [
                (
                    "Pengalaman mencicipi beragam madu hutan liar memberi pemahaman baru mengenai karakter rasa tiap daerah.",
                    "formal",
                ),
                ("Icip madu hutan berbagai pulau seru banget!", "informal"),
                (
                    "tasting mdu htn beda daerah td bikin ketagihan sm rasa yg agak asam manis",
                    "typo_slang",
                ),
                (
                    "Dari meja cicip pertama sampai kelima, saya baru tahu bahwa madu asal Sumatera dan Sulawesi menyimpan aroma bunga hutan yang sangat kontras.",
                    "implicit",
                ),
            ],
        ),
        (
            "pos_c03",
            "event_experience",
            [
                (
                    "Praktek mengulen adonan roti ragi alami berjalan lancar dan seluruh peserta memperoleh giliran mencoba teknik pelipatan adonan dari tahap awal.",
                    "formal",
                ),
                ("Praktek ngulen sourdough langsung terasa asyik banget.", "informal"),
                ("prktek ulen adonan sourdough lngsung jd dapet feel-nya", "typo_slang"),
                (
                    "Tangan penuh tepung selama kelas berlangsung malah membuat suasana meja kerja kami cair dan akrab.",
                    "implicit",
                ),
            ],
        ),
        (
            "pos_c04",
            "event_experience",
            [
                (
                    "Diskusi kelompok mengenai pelestarian varietas beras warisan berlangsung dinamis dan penuh gagasan segar.",
                    "formal",
                ),
                ("Ngobrol soal beras lokal tadi seru banget.", "informal"),
                ("diskusi beras warisan td rame bgt tuker pikiran", "typo_slang"),
                (
                    "Meskipun waktu tanya jawab tinggal lima menit lagi, meja diskusi kami masih terus bertukar catatan mengenai perbedaan tekstur beras hitam organik.",
                    "implicit",
                ),
            ],
        ),
        (
            "pos_c05",
            "event_experience",
            [
                (
                    "Aktivitas mengolah kakao asal Flores menjadi praline memberi kesan mendalam bagi peserta pemula.",
                    "formal",
                ),
                (
                    "Bikin praline dari cokelat Flores ternyata gampang-gampang susah tapi bikin nagih.",
                    "informal",
                ),
                ("cetak praline cokelat flores td seruu pol", "typo_slang"),
                (
                    "Kotak praline hasil karya sendiri langsung saya abadikan lewat kamera ponsel sebelum sempat mencair sedikit pun selama perjalanan pulang ke rumah.",
                    "implicit",
                ),
            ],
        ),
        (
            "pos_c06",
            "event_experience",
            [
                (
                    "Lokakarya jamu modern ini berhasil memadukan teknik tradisional dengan penyajian minuman herbal kekinian yang tetap menjaga keaslian cita rasa rimpang.",
                    "formal",
                ),
                ("Kelas jamu modernnya segar dan gak pahit.", "informal"),
                ("wshop jmu modern td oke bgt racikannya seger n gmpg dipraktekin", "typo_slang"),
                (
                    "Teman kantor saya yang biasanya menghindari jamu ikut menghabiskan dua gelas dingin racikan sore tadi.",
                    "implicit",
                ),
            ],
        ),
        (
            "pos_c07",
            "event_experience",
            [
                (
                    "Demo memasak menu berbasis tepung singkong mokaf membuka perspektif baru tentang pangan bebas gluten.",
                    "formal",
                ),
                (
                    "Asik banget lihat olahan mokaf disulap jadi kue lembut tanpa terigu sama sekali.",
                    "informal",
                ),
                ("demo bolu mokaf td empuk bgt hasilnya", "typo_slang"),
                (
                    "Setelah mencicipi sepotong kue panggang singkong di meja demo, saya segera menghampiri rak kemasan tepung di lantai bawah sebelum kehabisan stok.",
                    "implicit",
                ),
            ],
        ),
        # --- material_content (7 klaster) ---
        (
            "pos_c08",
            "material_content",
            [
                (
                    "Modul panduan fermentasi tempe disusun sangat runtut mulai dari pemilihan jenis kedelai lokal, penimbangan ragi, hingga pengendalian suhu ruang inkubasi.",
                    "formal",
                ),
                ("Buku panduan bikin tempenya jelas banget langkahnya.", "informal"),
                ("modul frmntasi tempe gmpg bgt diikutin step2ny", "typo_slang"),
                (
                    "Kertas resep yang dibagikan masih saya jepit di kulkas karena takaran ragi per kilogram kedelainya tertulis rinci.",
                    "implicit",
                ),
            ],
        ),
        (
            "pos_c09",
            "material_content",
            [
                (
                    "Penjelasan mengenai perbedaan garam laut tradisional Kusamba dan garam industri sangat informatif dan aplikatif.",
                    "formal",
                ),
                ("Baru paham beda garam Kusamba di masakan.", "informal"),
                ("materi bda garam kusamba sm grm biasa ngena bgt di logika masak", "typo_slang"),
                (
                    "Tiba di dapur rumah sore tadi, saya langsung menaburkan sejumput garam piramida di atas tumisan sayur untuk membuktikan catatan perbedaan mineral tadi.",
                    "implicit",
                ),
            ],
        ),
        (
            "pos_c10",
            "material_content",
            [
                (
                    "Materi perbandingan komposisi bumbu dasar Nusantara mudah diterapkan untuk memasak harian di rumah.",
                    "formal",
                ),
                ("Tips nyimpen bumbu dasar merah kepake banget!", "informal"),
                ("isi materi bumbu dsr bner2 praktikal bgtt", "typo_slang"),
                (
                    "Tiga halaman buku catatan saya terisi penuh oleh rasio bawang merah, kemiri sangrai, dan kunyit segar yang ditampilkan pada salindia.",
                    "implicit",
                ),
            ],
        ),
        (
            "pos_c11",
            "material_content",
            [
                (
                    "Infografis peta asal komoditas petani mitra dari Sabang sampai Papua membantu peserta memahami rantai nilai pangan berkelanjutan secara utuh dan jelas.",
                    "formal",
                ),
                ("Peta sebaran petani mitra Javara informatif banget.", "informal"),
                (
                    "slide peta asal bhn pangan dr petani mitra td nambah wawasan bgt sih",
                    "typo_slang",
                ),
                (
                    "Melihat asal daerah lada, pala, dan cengkeh pada diagram membuat label kemasan produk lebih mudah dicerna.",
                    "implicit",
                ),
            ],
        ),
        (
            "pos_c12",
            "material_content",
            [
                (
                    "Pembahasan mengenai titik kritis kehigienisan kultur kombucha memberikan pegangan yang jelas bagi pemula.",
                    "formal",
                ),
                ("Cara jaga scoby kombucha dijelaskan detail banget.", "informal"),
                ("info jaga kbrsihan scoby kombuha jlas bgt", "typo_slang"),
                (
                    "Begitu tabel derajat keasaman dan standar kebersihan stoples kaca dipaparkan pada salindia ketiga, keraguan saya meracik kombucha sendiri langsung sirna seketika.",
                    "implicit",
                ),
            ],
        ),
        (
            "pos_c13",
            "material_content",
            [
                (
                    "Lembar kerja substitusi gula aren organik pada resep kue mudah diikuti tanpa mengubah tekstur akhir.",
                    "formal",
                ),
                ("Takaran ganti gula kelapa tadi akurat banget!", "informal"),
                ("cttan ganti gula ke gula aren dlm resep kue td kepake bgtt", "typo_slang"),
                (
                    "Sore harinya adonan bolu pisang panggang di oven rumah berhasil mengembang merata cukup dengan mengikuti rasio pemanis alami pada lembar panduan.",
                    "implicit",
                ),
            ],
        ),
        (
            "pos_c14",
            "material_content",
            [
                (
                    "Kajian nutrisi daun kelor serta cara mengolahnya tanpa merusak kandungan vitamin dan antioksidan penting disajikan secara rinci berdasarkan referensi ilmiah terbaru.",
                    "formal",
                ),
                (
                    "Penjelasan nutrisi kelor dan suhu seduhnya masuk akal, bukan cuma mitos kesehatan doang.",
                    "informal",
                ),
                ("bahasan gzi kelor n cara seduh oke bgt", "typo_slang"),
                (
                    "Saya langsung mematikan kompor lebih cepat saat menyeduh daun kelor setelah melihat grafik penurunan kadar vitamin pada suhu didih.",
                    "implicit",
                ),
            ],
        ),
        # --- speaker_collaborator (7 klaster) ---
        (
            "pos_c15",
            "speaker_collaborator",
            [
                (
                    "Chef tamu menyampaikan teknik penyajian hidangan warisan dengan gaya komunikatif dan sabar.",
                    "formal",
                ),
                ("Chef tamunya asyik banget diajak diskusi meja.", "informal"),
                ("chef tamu ny ramah bgtt mau nyamperin tiap kmpok pas plating", "typo_slang"),
                (
                    "Ketika emulsi saus di panci meja kami nyaris terpisah, beliau sigap melangkah mendekat dan mencontohkan gerakan pengadukan pelan searah jarum jam.",
                    "implicit",
                ),
            ],
        ),
        (
            "pos_c16",
            "speaker_collaborator",
            [
                (
                    "Kehadiran petani mitra penghasil beras organik memberikan perspektif autentik tentang perjuangan menjaga kesuburan lahan pertanian dari kebun hingga ke meja makan.",
                    "formal",
                ),
                ("Cerita langsung petani beras organiknya tulus banget.", "informal"),
                ("dengerin crta ptani beras organik bkin terharu bgt", "typo_slang"),
                (
                    "Seluruh ruangan terdiam menyimak ketika Pak Darno menceritakan bagaimana hama tikus diatasi tanpa pestisida kimia.",
                    "implicit",
                ),
            ],
        ),
        (
            "pos_c17",
            "speaker_collaborator",
            [
                (
                    "Peracik teh senior membimbing peserta mengenali profil aroma seduhan dengan penuh antusias.",
                    "formal",
                ),
                ("Tea master-nya jago banget ngejelasin aroma melati.", "informal"),
                (
                    "pembimbing teh td piawai bgtt ajarin bedain wangi seduhan prtama n kedua",
                    "typo_slang",
                ),
                (
                    "Cukup lewat mengendus uap cangkir ketiga tanpa mencicip, rekan semeja saya sudah mampu menebak suhu air seduhan yang digunakan sang pemandu.",
                    "implicit",
                ),
            ],
        ),
        (
            "pos_c18",
            "speaker_collaborator",
            [
                (
                    "Moderator mengelola alur diskusi panel komunitas pangan secara adil sehingga peserta dari berbagai latar belakang memperoleh porsi bicara yang berimbang sepanjang acara.",
                    "formal",
                ),
                ("MC acaranya pinter mencairkan suasana tanya jawab.", "informal"),
                ("moderatorny pnter bgt atur ritme diskusi", "typo_slang"),
                (
                    "Bahkan peserta pemalu di baris belakang ikut mengangkat tangan berkat pancingan pertanyaan sang pemandu acara.",
                    "implicit",
                ),
            ],
        ),
        (
            "pos_c19",
            "speaker_collaborator",
            [
                (
                    "Praktisi fermentasi menjawab seluruh pertanyaan teknis mengenai kontaminasi ragi dengan rinci dan lugas.",
                    "formal",
                ),
                ("Narasumber fermentasinya jago jelasin ciri ragi sehat.", "informal"),
                ("narsum fermentasiny enk bgt jlsin tnda ragi idup", "typo_slang"),
                (
                    "Walau lampu studio mulai diredupkan sesudah sesi foto bersama, beliau tetap bertahan dua puluh menit memeriksa foto stoples fermentasi para peserta.",
                    "implicit",
                ),
            ],
        ),
        (
            "pos_c20",
            "speaker_collaborator",
            [
                (
                    "Kolaborasi bersama komunitas penggiat kopi lokal menambah kekayaan wawasan penyeduhan manual yang presisi, mulai dari kehalusan gilingan hingga kontrol aliran air panas.",
                    "formal",
                ),
                (
                    "Barista partnernya sabar banget ngajarin tuang V60 buat yang baru pertama pegang ketel.",
                    "informal",
                ),
                ("barista kolaboratorny telaten bgtt bimbing tuang V60", "typo_slang"),
                (
                    "Berkat koreksi posisi siku dari barista tamu, seduhan kopi Flores saya tidak lagi terasa getir di lidah.",
                    "implicit",
                ),
            ],
        ),
        (
            "pos_c21",
            "speaker_collaborator",
            [
                (
                    "Tim koki mitra menunjukkan sikap profesional dan rapi selama mendemonstrasikan pengolahan ikan asap tradisional.",
                    "formal",
                ),
                ("Koki mitranya rapi banget pas masak demo.", "informal"),
                ("tim chef partner kerjany cekatan bgtt meja demo ttep bersih rapi", "typo_slang"),
                (
                    "Setiap kali satu jenis rempah selesai ditumis, talenan kayu langsung diseka dan diganti asisten dapur sebelum bahan berikutnya disentuh pisau.",
                    "implicit",
                ),
            ],
        ),
        # --- event_execution (7 klaster) ---
        (
            "pos_c22",
            "event_execution",
            [
                (
                    "Rangkaian kegiatan dimulai tepat pukul sembilan pagi dan berakhir akurat sesuai urutan jadwal yang telah dikirimkan kepada seluruh peserta melalui surel.",
                    "formal",
                ),
                ("Acara mulai jam sembilan teng tanpa ngaret.", "informal"),
                ("wktu mulai ontime bgt beres jg pas", "typo_slang"),
                (
                    "Kereta komuter pulang yang sudah saya pesan pukul dua siang sempat terkejar karena penutupan acara akurat.",
                    "implicit",
                ),
            ],
        ),
        (
            "pos_c23",
            "event_execution",
            [
                (
                    "Pembagian paket bahan masakan di setiap meja kerja berlangsung tertib tanpa antrean panjang.",
                    "formal",
                ),
                ("Panitia sigap bagikan kit bahan ke meja.", "informal"),
                (
                    "pnyerahan kit bahan masak rapi bgt tiap org dpt porsi lengkap tanpa rebutan",
                    "typo_slang",
                ),
                (
                    "Begitu saya melangkah menuju bangku bernomor empat, timbangan digital beserta delapan mangkuk kecil berisi rempah sudah tersusun sesuai urutan resep.",
                    "implicit",
                ),
            ],
        ),
        (
            "pos_c24",
            "event_execution",
            [
                (
                    "Kualitas tata suara dan mikrofon nirkabel terdengar jernih hingga ke barisan kursi paling belakang tanpa gangguan dengung meski peralatan dapur aktif.",
                    "formal",
                ),
                ("Suara speaker jernih sampai kursi paling belakang.", "informal"),
                ("audio mic n speakerny bening bgtt", "typo_slang"),
                (
                    "Meskipun tiga kompor induksi di meja depan menyala bersamaan, penjelasan tahap demi tahap tetap terdengar bulat.",
                    "implicit",
                ),
            ],
        ),
        (
            "pos_c25",
            "event_execution",
            [
                (
                    "Transisi antara sesi penyampaian materi teori dan praktek dapur berjalan mulus tanpa jeda kosong.",
                    "formal",
                ),
                ("Perpindahan sesi teori ke praktek rapi banget.", "informal"),
                ("transisi teori k praktek dapur mulus bgtt alat sdh stand by", "typo_slang"),
                (
                    "Tepat ketika layar proyektor dimatikan panitia, minyak kelapa pada wajan di meja demonstrasi sudah hangat siap menerima irisan bawang putih.",
                    "implicit",
                ),
            ],
        ),
        (
            "pos_c26",
            "event_execution",
            [
                (
                    "Kebersihan peralatan makan dan pergantian sendok uji rasa diterapkan secara disiplin oleh petugas di setiap stasiun cicip sepanjang sesi berlangsung.",
                    "formal",
                ),
                ("Sendok tester di meja selalu diganti bersih.", "informal"),
                ("sendok cicip slalu dganti baru jd aman", "typo_slang"),
                (
                    "Petugas di samping nampan keju artisan langsung mengambil wadah sendok bekas sebelum tangan saya meraih sampel kedua.",
                    "implicit",
                ),
            ],
        ),
        (
            "pos_c27",
            "event_execution",
            [
                (
                    "Pencahayaan studio serta sudut kamera proyeksi ke layar utama memudahkan peserta melihat tekstur adonan.",
                    "formal",
                ),
                ("Kamera proyektornya nyorot panci demo dengan jelas.", "informal"),
                ("sorotan kamera k wajan jlas bgt kliatan tekstur adonanny", "typo_slang"),
                (
                    "Peserta yang duduk enam meter dari meja peraga pun masih bisa menghitung jumlah gelembung karamel yang pecah di layar gantung.",
                    "implicit",
                ),
            ],
        ),
        (
            "pos_c28",
            "event_execution",
            [
                (
                    "Pengaturan jumlah peserta di setiap kelompok praktek cukup proporsional sehingga koordinasi alat dan pembagian tugas mengaduk adonan berjalan sangat efektif.",
                    "formal",
                ),
                ("Satu kelompok cuma berempat, jadi lega banget.", "informal"),
                ("porsi org per grup pas bgtt cm br4 jd lluasa gantian aduk panci", "typo_slang"),
                (
                    "Tidak ada peserta yang terpaksa berdiri memotret dari kejauhan karena tiap meja cukup lapang untuk empat tangan.",
                    "implicit",
                ),
            ],
        ),
        # --- venue_facilities (7 klaster) ---
        (
            "pos_c29",
            "venue_facilities",
            [
                (
                    "Ruang workshop di lantai dua Javara Store Kemang terasa sejuk dan memiliki pencahayaan alami yang nyaman.",
                    "formal",
                ),
                ("Ruangan lantai duanya adem dan terang banget.", "informal"),
                ("rungan lt 2 kmng adem terang bgt", "typo_slang"),
                (
                    "Pendingin ruangan mampu mengimbangi panas tiga kompor sekaligus sehingga baju peserta tetap kering sampai acara ditutup menjelang senja.",
                    "implicit",
                ),
            ],
        ),
        (
            "pos_c30",
            "venue_facilities",
            [
                (
                    "Penataan meja kerja kayu panjang serta jarak antar kursi di ruang belajar memudahkan peserta bergerak membawa nampan tanpa khawatir bersenggolan.",
                    "formal",
                ),
                ("Jarak antar kursinya lega dan gak sempit.", "informal"),
                ("tata letak mja kayu n lorong jlan luas gmpang lwat bawa nampan", "typo_slang"),
                (
                    "Dua peserta yang membawa tas kamera besar masih bisa melintas di belakang kursi saya tanpa perlu menggeser bangku.",
                    "implicit",
                ),
            ],
        ),
        (
            "pos_c31",
            "venue_facilities",
            [
                (
                    "Tersedia wastafel cuci tangan lengkap dengan sabun serta lap kering di sudut ruang praktek.",
                    "formal",
                ),
                ("Wastafel langsung di dalam ruangan praktis banget.", "informal"),
                ("ada wastafel d dlm ruang praktek n sabunny wangi praktis bgtt", "typo_slang"),
                (
                    "Sesudah mencelupkan sepuluh jari ke dalam adonan gula semut lengket, cukup melangkah tiga meter saja untuk membilas tangan hingga bersih kesat.",
                    "implicit",
                ),
            ],
        ),
        (
            "pos_c32",
            "venue_facilities",
            [
                (
                    "Lokasi mitra di kafe taman bernuansa terbuka menghadirkan suasana sejuk nan asri untuk menikmati rangkaian kegiatan edukatif di akhir pekan.",
                    "formal",
                ),
                ("Tempat di taman kafe mitra sejuk banget!", "informal"),
                ("venue kebun kafe asri bgtt seger anginny", "typo_slang"),
                (
                    "Suara gemericik kolam di samping pendopo menemani sesi minum teh sore tanpa suara bising lalu lintas.",
                    "implicit",
                ),
            ],
        ),
        (
            "pos_c33",
            "venue_facilities",
            [
                (
                    "Ketersediaan ruang parkir kendaraan roda empat dan papan petunjuk di gerbang depan sangat membantu.",
                    "formal",
                ),
                ("Parkiran di lokasi gampang dan aman banget.", "informal"),
                ("parkirny luas plang ptunjuk k lantai atas jlas bgtt", "typo_slang"),
                (
                    "Mobil keluarga kami langsung mendapat ruang teduh di dekat pintu masuk dan petunjuk arah terbaca rapi sejak dari gerbang pagar.",
                    "implicit",
                ),
            ],
        ),
        (
            "pos_c34",
            "venue_facilities",
            [
                (
                    "Fasilitas toilet bersih, kering, dan terjaga kondisinya dari pagi hingga penghujung kegiatan sore meskipun jumlah hadirin cukup padat.",
                    "formal",
                ),
                ("Toiletnya bersih banget sampai sore.", "informal"),
                ("toilet d lokasi brsih kering tisu jg msh penuh smpe acr slesai", "typo_slang"),
                (
                    "Ketika saya singgah sebelum acara ditutup pukul lima sore, lantai kamar mandi tetap kering dan tempat sampahnya kosong.",
                    "implicit",
                ),
            ],
        ),
        (
            "pos_c35",
            "venue_facilities",
            [
                (
                    "Area pajang produk artisan yang menyatu dengan lobi memberi kemudahan untuk melihat sampel bahan baku secara dekat.",
                    "formal",
                ),
                ("Etalase rempah dekat ruang kelas estetik banget!", "informal"),
                ("display bhan pangan rapi bgt estetik buat foto2", "typo_slang"),
                (
                    "Puluhan botol kaca berisi biji sorgum, wijen hitam, dan bunga telang kering tertata sejajar pandangan mata tepat di sepanjang dinding lobi masuk.",
                    "implicit",
                ),
            ],
        ),
        # --- registration_attendance (7 klaster) ---
        (
            "pos_c36",
            "registration_attendance",
            [
                (
                    "Proses pengisian formulir pendaftaran daring di situs resmi berlangsung sangat cepat, ringkas, dan tidak memunculkan kendala teknis apa pun pada peramban.",
                    "formal",
                ),
                ("Daftar lewat webnya gak sampe dua menit!", "informal"),
                ("pndftran online d web lsg jdi gmpg bgt gak muter2 isi formny", "typo_slang"),
                (
                    "Sambil menunggu kopi pagi diseduh, tiket konfirmasi sudah mendarat di kotak masuk surel saya.",
                    "implicit",
                ),
            ],
        ),
        (
            "pos_c37",
            "registration_attendance",
            [
                (
                    "Pesan pengingat otomatis melalui bot Telegram satu hari sebelum acara sangat membantu jadwal pribadi saya.",
                    "formal",
                ),
                ("Pengingat H-1 Telegramnya berguna banget buat jadwal.", "informal"),
                ("notif reminder h-1 d telegram ngebantu bgtt", "typo_slang"),
                (
                    "Beruntung notifikasi Telegram berdering pada Jumat malam lengkap dengan jam kedatangan karena sebelumnya saya nyaris mengira kelas berlangsung siang hari.",
                    "implicit",
                ),
            ],
        ),
        (
            "pos_c38",
            "registration_attendance",
            [
                (
                    "Verifikasi kehadiran di meja registrasi berlangsung efisien dengan memindai kode konfirmasi digital sehingga tidak terjadi penumpukan tamu di lobi depan.",
                    "formal",
                ),
                ("Check-in di meja depan cepat banget!", "informal"),
                ("check-in dpn cpet bgt tgl tnjuk kode lgsg msk ruangn", "typo_slang"),
                (
                    "Antrean di meja depan habis terlayani bahkan lima menit sebelum sesi pembukaan dimulai.",
                    "implicit",
                ),
            ],
        ),
        (
            "pos_c39",
            "registration_attendance",
            [
                (
                    "Informasi batas kuota peserta pada halaman event diperbarui secara akurat sehingga mencegah pendaftaran ganda.",
                    "formal",
                ),
                ("Sisa kursi di web terpantau real-time terus.", "informal"),
                ("info kuota tersisa akurt bgt gak bkin php pas klik daftar", "typo_slang"),
                (
                    "Saat dua kursi terakhir tampak di layar dan saya menyelesaikan isian kontak, angka penanda di halaman situs langsung berubah menjadi penuh.",
                    "implicit",
                ),
            ],
        ),
        (
            "pos_c40",
            "registration_attendance",
            [
                (
                    "Tim admin menanggapi permintaan penjadwalan ulang tiket ke sesi pekan berikutnya secara sangat responsif sehingga rencana keikutsertaan tetap dapat berjalan.",
                    "formal",
                ),
                ("Adminnya sigap bantu pindah jadwal tiketku.", "informal"),
                ("minta reschedule tkt lsg dproses cpet sm admin", "typo_slang"),
                (
                    "Dua puluh lima menit sesudah pesan permohonan terkirim, nama saya sudah tercatat rapi pada daftar hadir kelas Sabtu pekan berikutnya.",
                    "implicit",
                ),
            ],
        ),
        (
            "pos_c41",
            "registration_attendance",
            [
                (
                    "Tautan lokasi peta pada surel konfirmasi mengarahkan pengemudi tepat ke pintu masuk lokasi acara.",
                    "formal",
                ),
                ("Titik maps di tiket konfirmasi akurat banget.", "informal"),
                ("pin google maps dr pesan konfirm akurt bgtt lsg berenti dpn pintu", "typo_slang"),
                (
                    "Pengemudi taksi daring kami langsung menurunkan penumpang persis di depan kanopi pintu kaca toko tanpa satu kali pun menelepon bertanya patokan.",
                    "implicit",
                ),
            ],
        ),
        (
            "pos_c42",
            "registration_attendance",
            [
                (
                    "Daftar perlengkapan pribadi yang perlu dibawa dijelaskan secara rinci pada lembar tiket konfirmasi elektronik beberapa hari sebelum tanggal pelaksanaan acara.",
                    "formal",
                ),
                ("Info bawa wadah sendiri di tiket jelas banget.", "informal"),
                ("catatan bawa wadah sndri d tkt konfirmasi jls bgt jd gak klupaan", "typo_slang"),
                (
                    "Karena imbauan membawa kotak makan tercantum di bawah kode registrasi, kue hasil kelas bisa dibawa utuh tanpa plastik.",
                    "implicit",
                ),
            ],
        ),
        # --- overall_experience (8 klaster) ---
        (
            "pos_c43",
            "overall_experience",
            [
                (
                    "Keseluruhan penyelenggaraan kelas akhir pekan ini memberikan pengalaman edukatif yang sangat memuaskan.",
                    "formal",
                ),
                ("Acaranya berkesan banget, weekend pagi jadi produktif!", "informal"),
                ("overall acra weekend kmren top bgt dpt ilmu trus dpt tmn bru", "typo_slang"),
                (
                    "Setibanya di rumah siang tadi, saya langsung meneruskan tautan jadwal kelas bulan depan ke grup keluarga besar untuk mengajak mereka mendaftar.",
                    "implicit",
                ),
            ],
        ),
        (
            "pos_c44",
            "overall_experience",
            [
                (
                    "Integrasi antara sesi praktek memasak di dapur dan etalase belanja bahan pangan lokal terasa harmonis tanpa kesan memaksa pengunjung untuk berbelanja.",
                    "formal",
                ),
                ("Abis belajar masak bebas belanja tanpa dipaksa.", "informal"),
                ("konsep bljr smbil blnja panganny enak gak ada kesan maksa jualan", "typo_slang"),
                (
                    "Staf di kasir bawah hanya tersenyum membantu membungkus dua pak tepung mocaf tanpa menjejalkan promo lain.",
                    "implicit",
                ),
            ],
        ),
        (
            "pos_c45",
            "overall_experience",
            [
                (
                    "Keramahan seluruh tim di lapangan menciptakan suasana hangat bagi peserta yang baru pertama kali hadir.",
                    "formal",
                ),
                ("Semua panitia ramah banget ke tamu baru.", "informal"),
                ("team javara ramah2 pol dateng sndiri jg gak canggung", "typo_slang"),
                (
                    "Baru satu langkah melewati pintu kaca lobi utama, seorang staf segera menyapa akrab sambil menyodorkan segelas kecil air infus daun pandan hangat.",
                    "implicit",
                ),
            ],
        ),
        (
            "pos_c46",
            "overall_experience",
            [
                (
                    "Nilai pengetahuan dan keterampilan kuliner yang dibawa pulang terasa sepadan dengan waktu akhir pekan yang diluangkan untuk mengikuti kegiatan sejak pagi.",
                    "formal",
                ),
                ("Worth it banget ikut acara ini seharian.", "informal"),
                ("sepadan bgt sm wktu libur yg dpake dpt resep n bhan praktek lgsg", "typo_slang"),
                (
                    "Meja makan Minggu pagi keluarga kami kini menyajikan sarapan granola bumbu rempah hasil catatan kemarin.",
                    "implicit",
                ),
            ],
        ),
        (
            "pos_c47",
            "overall_experience",
            [
                (
                    "Pelaksanaan kegiatan promosi budaya pangan Nusantara dikemas elegan dan menghormati tradisi lokal.",
                    "formal",
                ),
                ("Cara kenalin pangan lokalnya elegan banget!", "informal"),
                (
                    "cara kemas budaya pangan lokalny kece bgtt jd bangga sm rempah kita",
                    "typo_slang",
                ),
                (
                    "Mengetahui kisah panjang petani garam pesisir Bali membuat saya menjadi jauh lebih berhati-hati menakar setiap jumput bumbu di meja makan rumah.",
                    "implicit",
                ),
            ],
        ),
        (
            "pos_c48",
            "overall_experience",
            [
                (
                    "Peserta merasa terdorong untuk kembali menghadiri rangkaian kegiatan tematik bulanan Javara karena kualitas penyelenggaraan yang konsisten sejak awal hingga penutupan.",
                    "formal",
                ),
                ("Pasti balik lagi buat kelas bulan depan!", "informal"),
                ("fix bkal ikut lg kl ad seri kelas selanjutny bulan dpn", "typo_slang"),
                (
                    "Belum juga beranjak dari halaman parkir Kemang, saya sudah menekan tombol notifikasi untuk agenda edisi Mei.",
                    "implicit",
                ),
            ],
        ),
        (
            "pos_c49",
            "overall_experience",
            [
                (
                    "Keseimbangan antara teori sejarah pangan dan sesi mencicip produk menciptakan pengalaman belajar yang utuh.",
                    "formal",
                ),
                ("Kombinasi cerita sejarah sama icip-icipnya pas banget.", "informal"),
                (
                    "perpaduan cerita sejarah sm tasting produkny pas bgtt anti ngantuk",
                    "typo_slang",
                ),
                (
                    "Dua jam mendengarkan kisah sorgum Nusantara diselingi camilan renyah panggang membuat perhatian saya bertahan utuh tanpa sedikit pun rasa kantuk.",
                    "implicit",
                ),
            ],
        ),
        (
            "pos_c50",
            "overall_experience",
            [
                (
                    "Kegiatan ini sangat layak direkomendasikan kepada rekan kerja maupun komunitas keluarga yang tertarik mendalami gaya hidup pangan lokal berkelanjutan.",
                    "formal",
                ),
                ("Bakal saya rekomendasiin ke teman kantor deh.", "informal"),
                ("recommended pol buat tmn2 yg demen eksplor bahan mknan nusantara", "typo_slang"),
                (
                    "Tautan pendaftaran agenda berikutnya langsung saya bagikan ke komunitas ibu-ibu komplek begitu acara berakhir.",
                    "implicit",
                ),
            ],
        ),
    ],
    "negative": [
        # --- event_experience (7 klaster) ---
        (
            "neg_c01",
            "event_experience",
            [
                (
                    "Sesi lokakarya terasa terlalu berpusat pada paparan satu arah dengan porsi praktek yang sangat minim.",
                    "formal",
                ),
                ("Kebanyakan dengerin presentasi doang, dikit banget prakteknya.", "informal"),
                ("wshopny byk teori cramah praktek cm bntr", "typo_slang"),
                (
                    "Celemek yang dibagikan di pintu masuk akhirnya tetap terlipat rapi dalam tas karena hanya dua perwakilan peserta yang dipanggil ke meja depan.",
                    "implicit",
                ),
            ],
        ),
        (
            "neg_c02",
            "event_experience",
            [
                (
                    "Interaksi tanya jawab antara peserta dan pemateri utama terputus terlampau cepat akibat manajemen durasi yang belum memadai pada sesi pembuka.",
                    "formal",
                ),
                ("Sesi tanya jawabnya terlalu cepat disetop panitia.", "informal"),
                (
                    "tnya jwbny cpet bgt udh dstop pdhl byk yg blm ngeh sm langkah akhir",
                    "typo_slang",
                ),
                (
                    "Lima tangan masih terangkat di baris tengah ketika moderator mengucapkan kalimat penutup acara.",
                    "implicit",
                ),
            ],
        ),
        (
            "neg_c03",
            "event_experience",
            [
                (
                    "Aktivitas mencicip pangan terasa kurang bervariasi karena sebagian besar sampel memiliki rasa yang serupa.",
                    "formal",
                ),
                ("Menu cicipannya monoton dan mirip semua rasanya.", "informal"),
                ("sampel tastingny krg variasi mirip smua rsanya", "typo_slang"),
                (
                    "Sesudah menelan sampel minuman ketiga, lidah kami tidak lagi sanggup membedakan keasaman antarvarian karena seluruh gelas berasa manis pekat.",
                    "implicit",
                ),
            ],
        ),
        (
            "neg_c04",
            "event_experience",
            [
                (
                    "Suasana diskusi kelompok berjalan pasif tanpa adanya panduan topik terstruktur ataupun pertanyaan pemantik dari fasilitator di masing-masing meja peserta.",
                    "formal",
                ),
                ("Diskusi kelompoknya sepi tanpa arahan topik jelas.", "informal"),
                ("diskusi klompokny garing bgtt gak ada pndamping yg arahin obrolan", "typo_slang"),
                (
                    "Dua puluh menit waktu diskusi di meja kami habis dipakai menebak instruksi apa yang sebenarnya harus dikerjakan.",
                    "implicit",
                ),
            ],
        ),
        (
            "neg_c05",
            "event_experience",
            [
                (
                    "Keterbatasan peralatan di meja kerja memaksa sebagian peserta hanya berdiri menyaksikan anggota lain bekerja.",
                    "formal",
                ),
                ("Alat di meja kurang, banyak yang nganggur.", "informal"),
                (
                    "alat praktek per meja krg bgt jdinya banyakan nganggur cm liatin tmn",
                    "typo_slang",
                ),
                (
                    "Dari total empat puluh lima menit jadwal meracik bumbu basah, empat peserta di kelompok kami hanya sempat menyentuh cobek batu selama lima menit saja.",
                    "implicit",
                ),
            ],
        ),
        (
            "neg_c06",
            "event_experience",
            [
                (
                    "Penekanan promosi penjualan produk ritel mendominasi setengah bagian akhir acara sehingga mengaburkan tujuan utama pembelajaran yang sebelumnya dijanjikan.",
                    "formal",
                ),
                ("Setengah acara akhir malah kayak jualan terus.", "informal"),
                ("stengah acr akhir jd promo jualan trus", "typo_slang"),
                (
                    "Presentasi terakhir lebih banyak membahas diskon kemasan bundel dibandingkan teknik pengeringan rempah yang dijanjikan.",
                    "implicit",
                ),
            ],
        ),
        (
            "neg_c07",
            "event_experience",
            [
                (
                    "Pengalaman kelas hibrida kurang optimal karena peserta di lokasi terabaikan saat pembawa acara fokus ke kamera.",
                    "formal",
                ),
                ("Peserta yang datang offline dicuekin sama host.", "informal"),
                (
                    "peserta offline d lokasi krg dprhatiin krn host fkus bca chat zoom",
                    "typo_slang",
                ),
                (
                    "Tiga pertanyaan lisan dari baris depan panggung berulang kali terlewat sementara pemandu acara terus membacakan komentar daring dari layar monitor.",
                    "implicit",
                ),
            ],
        ),
        # --- material_content (7 klaster) ---
        (
            "neg_c08",
            "material_content",
            [
                (
                    "Materi yang disampaikan terlampau dangkal dan belum menyentuh teknik pemecahan masalah ketika adonan fermentasi gagal mengembang pada suhu ruang normal.",
                    "formal",
                ),
                ("Materinya dangkal banget, gak bahas solusi gagal.", "informal"),
                ("mtriny msh dngkal bgt g ada bhsn troubleshooting", "typo_slang"),
                (
                    "Seluruh poin di slide tadi sudah pernah saya baca di unggahan blog singkat tanpa penjelasan rasio bakteri dan ragi.",
                    "implicit",
                ),
            ],
        ),
        (
            "neg_c09",
            "material_content",
            [
                (
                    "Salinan resep digital maupun cetak tidak dibagikan sehingga peserta kesulitan mencatat takaran gramasi secara akurat.",
                    "formal",
                ),
                ("Gak dikasih lembar resep sama sekali nih.", "informal"),
                ("gak ada modul ato pdf resep jd ktinggalan catet tkrn gram bhan", "typo_slang"),
                (
                    "Ketika tiba kembali di dapur rumah untuk mengulang saus kacang mete tadi sore, catatan buru-buru saya ternyata kehilangan dua takaran cairan cuka.",
                    "implicit",
                ),
            ],
        ),
        (
            "neg_c10",
            "material_content",
            [
                (
                    "Tampilan ukuran huruf pada salindia presentasi terlalu kecil dengan kontras warna buram sehingga sangat menyulitkan pembacaan dari bangku bagian tengah.",
                    "formal",
                ),
                ("Tulisan slide proyektor kekecilan dan burem banget.", "informal"),
                ("font slide kcil pol wrnany jg pudar", "typo_slang"),
                (
                    "Separuh ruangan terpaksa mengarahkan zoom kamera ponsel ke layar putih hanya untuk membaca angka suhu pemanggangan.",
                    "implicit",
                ),
            ],
        ),
        (
            "neg_c11",
            "material_content",
            [
                (
                    "Isi materi kurang selaras dengan deskripsi tingkat lanjutan yang dicantumkan pada laman publikasi kegiatan.",
                    "formal",
                ),
                ("Katanya kelas lanjutan tapi isinya dasar banget.", "informal"),
                (
                    "deskripsi bilng kls lnjutan tp isiny msh pngenalan dsr yg umum bgt",
                    "typo_slang",
                ),
                (
                    "Empat puluh menit pertama habis dipakai mengulang definisi dasar protein gluten padahal mayoritas peserta yang datang hari ini sudah rutin berjualan roti.",
                    "implicit",
                ),
            ],
        ),
        (
            "neg_c12",
            "material_content",
            [
                (
                    "Terdapat ketidaksesuaian angka takaran air antara tampilan proyektor di depan dan ucapan lisan pemateri selama sesi praktek berlangsung.",
                    "formal",
                ),
                ("Takaran di slide beda sama omongan pemateri.", "informal"),
                ("tkrn air d layar sm yg dsebut narsum beda bkin bngung nmbng", "typo_slang"),
                (
                    "Meja sebelah memakai 200 mililiter air mengikuti proyektor sedangkan kami memakai 150 mililiter mengikuti suara mikrofon.",
                    "implicit",
                ),
            ],
        ),
        (
            "neg_c13",
            "material_content",
            [
                (
                    "Bahan substitusi yang disarankan dalam modul sulit dijangkau masyarakat umum di luar kota besar.",
                    "formal",
                ),
                ("Bahannya mahal dan susah dicari di pasar.", "informal"),
                ("bhan d modul trlalu ribet n mhal susah dcri", "typo_slang"),
                (
                    "Daftar belanja resep kedua mencantumkan ekstrak vanili impor berikut termometer inframerah yang belum tentu tersedia pada toko bahan kue di kota kami.",
                    "implicit",
                ),
            ],
        ),
        (
            "neg_c14",
            "material_content",
            [
                (
                    "Urutan penyajian materi terasa meloncat-loncat tanpa jembatan logika yang rapi antara tahap persiapan bahan mentah hingga teknik penyimpanan produk akhir.",
                    "formal",
                ),
                ("Alur penjelasan materinya meloncat-loncat gak urut.", "informal"),
                ("alur pnjlasan ny loncat2 krg runtut jd bngung nyambungin stepny", "typo_slang"),
                (
                    "Di menit kesepuluh peserta sudah diminta menghitung umur simpan padahal bahan bakunya belum selesai dicuci.",
                    "implicit",
                ),
            ],
        ),
        # --- speaker_collaborator (7 klaster) ---
        (
            "neg_c15",
            "speaker_collaborator",
            [
                (
                    "Pemateri berbicara terlalu cepat dengan banyak istilah teknis tanpa memberikan penjelasan dalam bahasa populer.",
                    "formal",
                ),
                ("Pembicara ngomongnya kecepetan dan susah ditangkap.", "informal"),
                ("narsum ngmngny kceptan n byk bhs teknis", "typo_slang"),
                (
                    "Ujung pena saya terhenti total sejak menit kelima belas akibat lima istilah biokimia disebutkan dalam satu tarikan napas tanpa penjelasan ulang.",
                    "implicit",
                ),
            ],
        ),
        (
            "neg_c16",
            "speaker_collaborator",
            [
                (
                    "Chef tamu tampak kurang siap mendemonstrasikan resep karena beberapa kali menghentikan urutan kerja demi menanyakan letak bumbu ke asisten dapur.",
                    "formal",
                ),
                ("Chef tamunya kelihatan kurang siap di meja.", "informal"),
                (
                    "kolaboratorny ky blm siap bbrp kali kliru ambil takaran bhan sndiri",
                    "typo_slang",
                ),
                (
                    "Pada menit kedua puluh panci harus diangkat ulang karena garam halus baru ditemukan asisten di kardus belakang.",
                    "implicit",
                ),
            ],
        ),
        (
            "neg_c17",
            "speaker_collaborator",
            [
                (
                    "Tanggapan pemateri atas pertanyaan kritis peserta mengenai efek samping alergi terasa kurang empatik.",
                    "formal",
                ),
                ("Jawaban pemateri soal alergi bahan agak ketus.", "informal"),
                ("jwban pmateri ps dtya alergi bhan judes", "typo_slang"),
                (
                    "Pengunjung yang menanyakan alternatif bebas kacang mete hanya dijawab singkat agar tidak usah ikut mencicip menu tersebut sama sekali.",
                    "implicit",
                ),
            ],
        ),
        (
            "neg_c18",
            "speaker_collaborator",
            [
                (
                    "Pembawa acara mendominasi percakapan dengan candaan pribadi yang berulang kali memotong durasi berharga milik narasumber utama di panggung.",
                    "formal",
                ),
                ("MC-nya kebanyakan bercanda sampai potong waktu pembicara.", "informal"),
                ("host ny kbykn becanda gk nyambung wktu inti narasumber jd kpotong", "typo_slang"),
                (
                    "Separuh sesi perkenalan dihabiskan untuk cerita liburan pembawa acara sementara sesi tanya jawab tinggal tujuh menit.",
                    "implicit",
                ),
            ],
        ),
        (
            "neg_c19",
            "speaker_collaborator",
            [
                (
                    "Kolaborator lebih banyak berfokus pada pengalamannya di luar negeri ketimbang konteks pangan lokal Javara.",
                    "formal",
                ),
                ("Terlalu banyak cerita restoran luar negeri melulu.", "informal"),
                ("narsum lbih byk crta eropa drpd lokal", "typo_slang"),
                (
                    "Selama empat puluh menit paparan di depan peserta, seluruh contoh memasak selalu memakai mentega impor kendati botol minyak kelapa murni berdiri tepat di sampingnya.",
                    "implicit",
                ),
            ],
        ),
        (
            "neg_c20",
            "speaker_collaborator",
            [
                (
                    "Koordinasi antara pemateri utama di depan dan petugas pendamping meja tidak sinkron ketika memberi instruksi penambahan air ke dalam mangkuk adonan.",
                    "formal",
                ),
                ("Instruksi asisten meja beda sama chef depan.", "informal"),
                ("instruksi chef dpn sm pendamping meja beda2 bkin adonan jd lembek", "typo_slang"),
                (
                    "Dua loyang roti di meja kami berakhir terlalu basah setelah mengikuti instruksi tambahan air dari dua petugas berbeda.",
                    "implicit",
                ),
            ],
        ),
        (
            "neg_c21",
            "speaker_collaborator",
            [
                (
                    "Kehadiran pembicara utama digantikan secara mendadak tanpa pemberitahuan terlebih dahulu kepada peserta.",
                    "formal",
                ),
                ("Pembicara di poster diganti mendadak tanpa info.", "informal"),
                ("narsum utama d ganti dadakan tnp notif", "typo_slang"),
                (
                    "Saya baru menyadari tokoh pakar rempah yang fotonya terpasang besar pada poster promosi berhalangan hadir tepat ketika pembawa acara membacakan susunan acara.",
                    "implicit",
                ),
            ],
        ),
        # --- event_execution (7 klaster) ---
        (
            "neg_c22",
            "event_execution",
            [
                (
                    "Kegiatan dimulai terlambat lebih dari empat puluh menit melewati jadwal resmi tanpa penjelasan atau permohonan maaf dari panitia di lokasi.",
                    "formal",
                ),
                ("Acaranya ngaret parah sampai empat puluh menit!", "informal"),
                ("mulainy molor 40 mnit gk ad kabar", "typo_slang"),
                (
                    "Sudah datang pukul setengah sembilan pagi, tetapi pintu ruang lokakarya baru dibuka lewat pukul sembilan lewat tiga puluh lima.",
                    "implicit",
                ),
            ],
        ),
        (
            "neg_c23",
            "event_execution",
            [
                (
                    "Sistem pengeras suara mengalami gangguan dengung dan mati mendadak berulang kali sepanjang paparan berlangsung.",
                    "formal",
                ),
                ("Mic-nya putus-nyambung terus, bikin capek dengernya.", "informal"),
                ("mic ny mati idup trus dr awal smpe tgh acr bkin pusing nyimakny", "typo_slang"),
                (
                    "Setiap kali pemateri menoleh menghadap papan tulis putih, suara penjelasannya lenyap seketika lalu disusul bunyi mendesis tajam dari pengeras suara sebelah kanan.",
                    "implicit",
                ),
            ],
        ),
        (
            "neg_c24",
            "event_execution",
            [
                (
                    "Persediaan bahan demo dan mesin penghalus tidak disiapkan sebelum pintu dibuka sehingga membuang banyak waktu peserta saat acara sudah dimulai.",
                    "formal",
                ),
                ("Panitia baru nyari blender pas acara mulai.", "informal"),
                ("panitia klabakan nyari blender n colokan", "typo_slang"),
                (
                    "Peserta sempat menatap layar mati selama dua belas menit menunggu petugas mencari kabel ekstensi ke lantai bawah.",
                    "implicit",
                ),
            ],
        ),
        (
            "neg_c25",
            "event_execution",
            [
                (
                    "Porsi produk cicipan habis sebelum barisan kursi belakang mendapat bagian pada sesi istirahat siang.",
                    "formal",
                ),
                ("Barisan belakang gak kebagian sampel kue cicipan.", "informal"),
                ("jatah cicipan udh ludes dpn sblum giliran baris blkg kebagian", "typo_slang"),
                (
                    "Ketika nampan sampel penganan akhirnya digeser menuju barisan kursi keempat, isinya tinggal menyisakan remahan biskuit beserta tiga gelas kertas yang sudah kosong.",
                    "implicit",
                ),
            ],
        ),
        (
            "neg_c26",
            "event_execution",
            [
                (
                    "Pembagian waktu di penghujung acara terkesan terlalu terburu-buru sehingga sesi menghias hasil karya terpaksa dipangkas habis oleh pembawa acara.",
                    "formal",
                ),
                ("Sesi penutup dikejar waktu banget, prakteknya kepotong.", "informal"),
                ("akhir acra d kejar wktu jd dskip", "typo_slang"),
                (
                    "Baru saja panci rebusan mendidih di atas meja, petugas sudah meminta seluruh alat dikembalikan ke boks cucian.",
                    "implicit",
                ),
            ],
        ),
        (
            "neg_c27",
            "event_execution",
            [
                (
                    "Petugas pengarah acara tampak kurang sigap menangani kemacetan antrean di meja pembagian suvenir.",
                    "formal",
                ),
                ("Antrean suvenir macet nutupin akses pintu keluar.", "informal"),
                ("antrian goodie bag macet d pntu keluar gk ad staff yg ngratain", "typo_slang"),
                (
                    "Selama lima belas menit usai penutupan, dua puluh tamu tertahan di anak tangga teratas karena meja pembagian suvenir menutup penuh akses jalan turun.",
                    "implicit",
                ),
            ],
        ),
        (
            "neg_c28",
            "event_execution",
            [
                (
                    "Peralatan dapur yang diletakkan di area kerja peserta masih dalam kondisi basah dan menyisakan bekas lengket ketika diterima sebelum praktek dimulai.",
                    "formal",
                ),
                ("Mangkuk di meja kerjaku masih basah kotor.", "informal"),
                ("alat masak d meja msh basah n lengket", "typo_slang"),
                (
                    "Sebelum menimbang tepung, saya menghabiskan tiga lembar tisu pribadi untuk mengeringkan bagian dalam gelas ukur.",
                    "implicit",
                ),
            ],
        ),
        # --- venue_facilities (7 klaster) ---
        (
            "neg_c29",
            "venue_facilities",
            [
                (
                    "Ruang kegiatan terasa pengap dan panas akibat pendingin udara tidak berfungsi optimal menampung seluruh hadirin.",
                    "formal",
                ),
                ("Ruangannya gerah banget, AC-nya gak dingin blas.", "informal"),
                ("ac ruangn gak dingin blas pengap pol pas peserta udh rme", "typo_slang"),
                (
                    "Baru tiga puluh menit sesi dimulai, lima peserta yang duduk di pojok kanan terus mengipasi wajah menggunakan lembar agenda acara.",
                    "implicit",
                ),
            ],
        ),
        (
            "neg_c30",
            "venue_facilities",
            [
                (
                    "Kapasitas tempat duduk tidak mencukupi jumlah pendaftar yang hadir sehingga memaksa sejumlah tamu berdiri sepanjang dua jam paparan materi.",
                    "formal",
                ),
                ("Kursinya kurang, telat dikit langsung berdiri terus.", "informal"),
                ("kursiny krg bgt bbrp org trpksa brdiri", "typo_slang"),
                (
                    "Sepanjang dua jam pemaparan materi, empat peserta di sisi jendela menyandar ke dinding karena tidak tersedia bangku tambahan.",
                    "implicit",
                ),
            ],
        ),
        (
            "neg_c31",
            "venue_facilities",
            [
                (
                    "Akses lahan parkir pada lokasi acara mitra sangat sempit dan menyulitkan kendaraan keluar masuk.",
                    "formal",
                ),
                ("Parkiran di lokasi mitra sempit dan susah.", "informal"),
                ("parkir d lokasi mitra susahnya mnta ampun hrus parkir d gang luar", "typo_slang"),
                (
                    "Saya menghabiskan waktu dua puluh lima menit berputar mencari celah di jalan sempit perumahan sebelum berhenti tiga ratus meter dari pagar.",
                    "implicit",
                ),
            ],
        ),
        (
            "neg_c32",
            "venue_facilities",
            [
                (
                    "Kebisingan suara musik keras dari area kafe di lantai bawah terus menembus sekat ruangan kelas dan mengganggu konsentrasi peserta sepanjang acara.",
                    "formal",
                ),
                ("Suara musik dari kafe sebelah berisik banget.", "informal"),
                ("bising musik dr lantai bwh knceng bgtt", "typo_slang"),
                (
                    "Dentuman bas lagu kafe dari ruangan seberang jauh lebih terdengar di baris belakang dibanding suara narasumber.",
                    "implicit",
                ),
            ],
        ),
        (
            "neg_c33",
            "venue_facilities",
            [
                (
                    "Aroma asap dapur dan bau pengap tanpa penyedot udara membuat mata perih saat sesi menumis bersama.",
                    "formal",
                ),
                ("Asap masakannya ngumpul bikin mata perih batuk.", "informal"),
                ("asap tumisan ngumpul gk ad ventilasi bkin pusing n mata perih", "typo_slang"),
                (
                    "Pintu tangga darurat akhirnya terpaksa diganjal tempat sampah agar kepulan asap cabai sangrai dari lima kompor meja bisa keluar dari ruangan.",
                    "implicit",
                ),
            ],
        ),
        (
            "neg_c34",
            "venue_facilities",
            [
                (
                    "Kondisi kamar kecil di lokasi kegiatan kurang terpelihara kebersihannya dengan bau menyengat serta persediaan tisu tangan yang kosong sebelum tengah hari.",
                    "formal",
                ),
                ("Tisu toiletnya habis sejak pertengahan acara.", "informal"),
                ("toilet krg trawat bau n tisuny abis", "typo_slang"),
                (
                    "Setelah mencuci tangan bekas mengolah adonan, saya keluar kamar mandi sambil mengibas tangan basah karena kotak tisu kosong.",
                    "implicit",
                ),
            ],
        ),
        (
            "neg_c35",
            "venue_facilities",
            [
                (
                    "Penanda arah menuju ruang workshop di lantai atas tidak terlihat jelas bagi pengunjung yang baru datang.",
                    "formal",
                ),
                ("Gak ada papan petunjuk ke lantai atas.", "informal"),
                ("plang ptunjuk arah ruang kelasny gk ada bkin nyasar k area staf", "typo_slang"),
                (
                    "Tiga peserta baru sampai ke ruang kelas setelah dua kali naik turun anak tangga karena tidak terpampang satu pun papan panah petunjuk.",
                    "implicit",
                ),
            ],
        ),
        # --- registration_attendance (7 klaster) ---
        (
            "neg_c36",
            "registration_attendance",
            [
                (
                    "Situs pendaftaran daring mengalami galat berulang saat tombol kirim ditekan sehingga calon peserta terpaksa mengisi ulang formulir berkali-kali sebelum berhasil.",
                    "formal",
                ),
                ("Form daftar error pas diklik tombol submit.", "informal"),
                ("web pndftran eror trs ps submit ksel", "typo_slang"),
                (
                    "Sesudah mengetik ulang nomor kontak hingga percobaan keempat barulah pesan konfirmasi muncul di layar peramban.",
                    "implicit",
                ),
            ],
        ),
        (
            "neg_c37",
            "registration_attendance",
            [
                (
                    "Tidak ada pesan pengingat jadwal sebelum hari pelaksanaan padahal kolom tautan Telegram sudah diisi.",
                    "formal",
                ),
                ("Pengingat bot Telegramnya gak masuk sama sekali.", "informal"),
                ("sdh cantumin telegram tp gk ad notif pengingat msk sm skali h-1", "typo_slang"),
                (
                    "Pagi hari pelaksanaan saya masih harus membuka berulang kotak masuk email dan riwayat Telegram guna memastikan apakah acaranya jadi berlangsung.",
                    "implicit",
                ),
            ],
        ),
        (
            "neg_c38",
            "registration_attendance",
            [
                (
                    "Antrean proses daftar ulang di lobi depan berjalan lambat akibat petugas masih mencari daftar nama peserta satu per satu pada lembaran kertas.",
                    "formal",
                ),
                ("Antrean meja registrasi numpuk dan lelet banget.", "informal"),
                ("antrian registrasi dpn lelet nyari d kertas", "typo_slang"),
                (
                    "Garis antrean di depan pintu masuk mengular hingga ke rak display beras padahal jam mulai tinggal tiga menit.",
                    "implicit",
                ),
            ],
        ),
        (
            "neg_c39",
            "registration_attendance",
            [
                (
                    "Informasi pembatalan perubahan jam mulai tidak dikirimkan secara merata kepada seluruh peserta terdaftar.",
                    "formal",
                ),
                ("Jam mulai dimajuin tapi gak ada kabar.", "informal"),
                ("jdwal d majuin sejam tp gk ad kbr msk k hp jdinya dtg ktelat", "typo_slang"),
                (
                    "Begitu melangkah masuk lobi pukul sebelas siang sesuai waktu pada tiket awal, ternyata sesi pembukaan berikut demo utama sudah selesai digelar.",
                    "implicit",
                ),
            ],
        ),
        (
            "neg_c40",
            "registration_attendance",
            [
                (
                    "Status daftar tunggu pendaftaran tidak memberikan kepastian waktu konfirmasi slot kosong hingga larut malam menjelang hari pelaksanaan acara berlangsung.",
                    "formal",
                ),
                ("Status waiting list digantung sampai malam hari.", "informal"),
                ("waiting list d gntung gk jlas slotny", "typo_slang"),
                (
                    "Baru pukul tujuh pagi di hari acara pesan pembukaan slot masuk saat rencana perjalanan ke Kemang sudah dibatalkan.",
                    "implicit",
                ),
            ],
        ),
        (
            "neg_c41",
            "registration_attendance",
            [
                (
                    "Tautan peta lokasi yang dicantumkan pada pesan konfirmasi mengarahkan pengunjung ke alamat cabang lama.",
                    "formal",
                ),
                ("Link maps di tiketnya salah alamat lokasi.", "informal"),
                ("link maps d email konfirmasi nyasar k alamat lama bkn venue baru", "typo_slang"),
                (
                    "Pengemudi ojek daring berhenti di depan deretan ruko tutup tanpa plang Javara persis pada titik koordinat yang disalin dari surel.",
                    "implicit",
                ),
            ],
        ),
        (
            "neg_c42",
            "registration_attendance",
            [
                (
                    "Balasan petugas admin mengenai pertanyaan ketentuan membawa pendamping tiba terlampau lambat jauh melewati waktu dimulainya rangkaian lokakarya akhir pekan.",
                    "formal",
                ),
                ("Admin balas chatnya dua hari sesudah acara.", "informal"),
                ("tnya k admin blsny lama pas kelar", "typo_slang"),
                (
                    "Pesan balasan berbunyi silakan hadir sendiri akhirnya terbaca di layar ponsel saat acara sudah dua jam berakhir.",
                    "implicit",
                ),
            ],
        ),
        # --- overall_experience (8 klaster) ---
        (
            "neg_c43",
            "overall_experience",
            [
                (
                    "Secara umum pelaksanaan kegiatan akhir pekan ini masih jauh di bawah ekspektasi yang dibangun materi promosi.",
                    "formal",
                ),
                ("Jujur kecewa, acaranya gak sebagus iklan posternya.", "informal"),
                ("overal acr ny mengecewakan bgt gk ssuai sm janji d poster promo", "typo_slang"),
                (
                    "Lima puluh menit sebelum pembacaan penutup resmi dimulai oleh pembawa acara, saya sudah mengemas buku catatan dan memesan ojek pulang.",
                    "implicit",
                ),
            ],
        ),
        (
            "neg_c44",
            "overall_experience",
            [
                (
                    "Koordinasi antarpetugas pelaksana di lapangan tampak kacau sehingga mengganggu alur duduk peserta berulang kali sepanjang waktu tunggu sebelum acara dibuka.",
                    "formal",
                ),
                ("Koordinasi panitianya berantakan dan bikin bingung terus.", "informal"),
                ("panitia krg kompak koordinasi acak2an bgtt", "typo_slang"),
                (
                    "Selama acara berlangsung kami harus pindah meja dua kali karena petugas registrasi dan petugas dapur memegang denah berbeda.",
                    "implicit",
                ),
            ],
        ),
        (
            "neg_c45",
            "overall_experience",
            [
                (
                    "Waktu luang akhir pekan terasa kurang termanfaatkan dengan baik karena padatnya gangguan teknis di lokasi.",
                    "formal",
                ),
                ("Minggu pagi habis cuma nungguin alat error.", "informal"),
                (
                    "rugi bgt buang wktu libur dtg jauh2 tp isinya cm nungguin alat beres",
                    "typo_slang",
                ),
                (
                    "Apabila dijumlahkan secara cermat, durasi menunggu perbaikan pengeras suara berikut keterlambatan pembukaan hampir menyamai keseluruhan sesi demo memasak.",
                    "implicit",
                ),
            ],
        ),
        (
            "neg_c46",
            "overall_experience",
            [
                (
                    "Kesenjangan antara judul kegiatan bertajuk kelas artisan premium dan kondisi nyata penyelenggaraan di lapangan meninggalkan kesan persiapan yang sangat minimalis.",
                    "formal",
                ),
                ("Judulnya doang keren, persiapannya kesannya seadanya.", "informal"),
                ("judul kls keren tp lapangan asa seadanya", "typo_slang"),
                (
                    "Alih-alih mempelajari fermentasi tradisional secara mendalam, kami pulang hanya membawa dua lembar brosur toko.",
                    "implicit",
                ),
            ],
        ),
        (
            "neg_c47",
            "overall_experience",
            [
                (
                    "Sikap kurang ramah dari penjaga meja registrasi menciptakan kesan awal yang dingin bagi pengunjung baru.",
                    "formal",
                ),
                ("Penjaga meja registrasi mukanya ketus bikin males.", "informal"),
                ("penjaga meja dpn jutek bgt pas nyapa jd ilfil dr awal msk", "typo_slang"),
                (
                    "Pertanyaan saya soal letak ruang kelas dijawab petugas depan hanya lewat anggukan dingin tanpa menoleh sedikit pun dari layar ponselnya.",
                    "implicit",
                ),
            ],
        ),
        (
            "neg_c48",
            "overall_experience",
            [
                (
                    "Peserta merasa ragu menghadiri edisi lokakarya berikutnya apabila aspek manajemen waktu serta kelengkapan alat kerja belum mengalami pembenahan menyeluruh.",
                    "formal",
                ),
                ("Mikir dua kali buat daftar acara lagi.", "informal"),
                ("kapok sih kl blm dbenahin manajemen wktu n alatny mls ikut lg", "typo_slang"),
                (
                    "Brosur jadwal kegiatan bulan depan yang diletakkan di meja suvenir akhirnya saya tinggalkan di bangku sebelum keluar.",
                    "implicit",
                ),
            ],
        ),
        (
            "neg_c49",
            "overall_experience",
            [
                (
                    "Ketidakteraturan jadwal dan kurangnya komunikasi panitia mengurangi nilai pengalaman wisata kuliner yang diharapkan.",
                    "formal",
                ),
                ("Niat cari wisata kuliner malah bikin stres.", "informal"),
                ("niat refreshing kuliner malah ksel gara2 jadwalny amburadul bgt", "typo_slang"),
                (
                    "Alih-alih bersantai menikmati akhir pekan bersama teman, sore hari saya habis dipakai berdiri kepanasan sambil menebak-nebak urutan sesi.",
                    "implicit",
                ),
            ],
        ),
        (
            "neg_c50",
            "overall_experience",
            [
                (
                    "Pengalaman mengikuti edisi perdana kegiatan ini belum cukup meyakinkan untuk saya rekomendasikan kepada kenalan kerja maupun komunitas hobi memasak di sekitar.",
                    "formal",
                ),
                ("Belum berani ngajak teman buat ikut lagi.", "informal"),
                ("blm rekomen ajak tmn sblum prbaikin kslhn", "typo_slang"),
                (
                    "Ketika rekan kerja menanyakan bagaimana acara Sabtu tadi di grup kantor, saya memilih hanya mengirim pesan singkat sudah selesai.",
                    "implicit",
                ),
            ],
        ),
    ],
}


def build_dataset() -> tuple[list[dict[str, str]], list[dict[str, str]], list[dict[str, str]]]:
    """Bangun dataset penuh 400 baris dan split terstratifikasi 80:20 per (sentiment, aspect)."""
    rng = random.Random(SEED)
    all_rows: list[dict[str, str]] = []
    cluster_meta: dict[str, tuple[str, str]] = {}
    sample_idx = 1

    for sentiment in ("positive", "negative"):
        clusters = RAW_CLUSTERS[sentiment]
        aspect_counts = Counter(aspect for _, aspect, _ in clusters)
        if dict(aspect_counts) != ASPECT_QUOTA_PER_CLASS:
            raise AssertionError(
                f"Kuota aspek kelas {sentiment} tidak sesuai: {dict(aspect_counts)}"
            )
        for cluster_id, aspect, variations in clusters:
            if len(variations) != 4:
                raise AssertionError(f"Klaster {cluster_id} harus memiliki 4 variasi")
            cluster_meta[cluster_id] = (sentiment, aspect)
            for raw_text, style in variations:
                text = raw_text.strip()
                if not (15 <= len(text) <= 300):
                    raise AssertionError(
                        f"Panjang teks {cluster_id}/{style} di luar [15,300]: {len(text)}"
                    )
                all_rows.append(
                    {
                        "feedback_id": f"SFB-{sample_idx:04d}",
                        "text": text,
                        "sentiment": sentiment,
                        "source_type": "synthetic",
                        "aspect": aspect,
                        "style": style,
                        "cluster_id": cluster_id,
                    }
                )
                sample_idx += 1

    # Stratified cluster-grouped 80:20 split per (sentiment, aspect)
    seven_aspects = sorted(k for k, v in ASPECT_QUOTA_PER_CLASS.items() if v == 7)
    train_clusters: set[str] = set()
    test_clusters: set[str] = set()

    for sentiment in ("positive", "negative"):
        bonus_aspects = set(rng.sample(seven_aspects, 2))
        for aspect in sorted(ASPECT_QUOTA_PER_CLASS):
            bucket = sorted(
                cid
                for cid, (sent, asp) in cluster_meta.items()
                if sent == sentiment and asp == aspect
            )
            rng.shuffle(bucket)
            if aspect == "overall_experience" or aspect in bonus_aspects:
                n_test = 2
            else:
                n_test = 1
            test_clusters.update(bucket[:n_test])
            train_clusters.update(bucket[n_test:])

    if train_clusters & test_clusters:
        raise AssertionError("Cluster overlap terdeteksi antara train dan test!")

    train_rows = sorted(
        (r for r in all_rows if r["cluster_id"] in train_clusters),
        key=lambda r: r["feedback_id"],
    )
    test_rows = sorted(
        (r for r in all_rows if r["cluster_id"] in test_clusters),
        key=lambda r: r["feedback_id"],
    )
    full_rows = sorted(all_rows, key=lambda r: r["feedback_id"])
    return full_rows, train_rows, test_rows


def write_csv(path: Path, rows: list[dict[str, str]]) -> None:
    """Tulis CSV UTF-8 tanpa BOM dengan line ending LF konsisten."""
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main() -> int:
    """Jalankan pembangkitan dan cetak ringkasan distribusi."""
    SENTIMENT_DIR.mkdir(parents=True, exist_ok=True)
    full_rows, train_rows, test_rows = build_dataset()

    write_csv(SENTIMENT_DIR / "feedback_full.csv", full_rows)
    write_csv(SENTIMENT_DIR / "feedback_train.csv", train_rows)
    write_csv(SENTIMENT_DIR / "feedback_test.csv", test_rows)

    print("=" * 72)
    print("GENERATOR & SPLITTER DATASET FEEDBACK SENTIMEN SINTETIS (WBS 5.5.2)")
    print("Penanggung Jawab: Krisna Indra Sakti Wibowo Nugroho (DS002B6Y1898)")
    print("=" * 72)
    print(
        f"Full  : {len(full_rows):>4} baris -> {dict(Counter(r['sentiment'] for r in full_rows))}"
    )
    print(
        f"Train : {len(train_rows):>4} baris -> {dict(Counter(r['sentiment'] for r in train_rows))}"
    )
    print(
        f"Test  : {len(test_rows):>4} baris -> {dict(Counter(r['sentiment'] for r in test_rows))}"
    )
    print(f"Styles Full  : {dict(Counter(r['style'] for r in full_rows))}")
    print(f"Styles Train : {dict(Counter(r['style'] for r in train_rows))}")
    print(f"Styles Test  : {dict(Counter(r['style'] for r in test_rows))}")
    print(
        f"Aspects Test (pos): {dict(Counter(r['aspect'] for r in test_rows if r['sentiment'] == 'positive'))}"
    )
    print(
        f"Aspects Test (neg): {dict(Counter(r['aspect'] for r in test_rows if r['sentiment'] == 'negative'))}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
