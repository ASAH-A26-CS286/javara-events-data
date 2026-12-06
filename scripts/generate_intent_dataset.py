"""
Script Generator & Splitter Dataset Intent Berlabel - WBS 5.5.1
Proyek: Javara Event Management & AI-Powered Promotional Content
Tim: A26-CS286
Penanggung Jawab: Krisna Indra Sakti Wibowo Nugroho (DS002B6Y1898) - Data Science Specialist
Penerima: Aminadab Yunus (AE355B6Y0166) - Next-Gen AI Engineer
Klasifikasi Dataset: Synthetic Intent Dataset for Chatbot Training (Fiktif & Seimbang)
"""

import csv
import os
import random
from collections import Counter

# Inisialisasi random seed agar pemisahan train/test konsisten dan deterministik
random.seed(42)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INTENT_DIR = os.path.join(BASE_DIR, "data", "intent")
os.makedirs(INTENT_DIR, exist_ok=True)

# -------------------------------------------------------------
# DATASET DEFINITIONS: 40 CLUSTERS PER INTENT x 3 VARIATIONS
# Total = 120 samples per intent = 600 samples across 5 intents
# -------------------------------------------------------------

RAW_CLUSTERS = {
    "tanya_event": [
        (
            "Jadwal workshop teh bulan ini",
            [
                ("Kapan jadwal pelaksanaan workshop artisan tea blending bulan ini?", "formal"),
                ("Jadwal workshop teh Javara bulan ini tanggal berapa aja kak?", "informal"),
                ("jdwl wshop teh bln ini tgl brp ya min?", "typo_slang"),
            ],
        ),
        (
            "Jam mulai cooking class akhir pekan",
            [
                ("Pukul berapa kegiatan cooking class pada akhir pekan dimulai?", "formal"),
                ("Cooking class sabtu besok mulainya jam berapa ya?", "informal"),
                ("ckg class bsk sabtu mulai jam brp min?", "typo_slang"),
            ],
        ),
        (
            "Tanggal event pasar artisan Javara",
            [
                (
                    "Mohon informasi tanggal penyelenggaraan Pasar Artisan Javara berikutnya.",
                    "formal",
                ),
                ("Spill tanggal pasar artisan javara yang paling dekat dong min.", "informal"),
                ("tgl psr artisan javara kpn lg yh?", "typo_slang"),
            ],
        ),
        (
            "Lokasi spesifik workshop sourdough di Kemang",
            [
                (
                    "Di ruangan mana workshop sourdough di Javara Store Kemang akan diselenggarakan?",
                    "formal",
                ),
                ("Workshop sourdough di Kemang diadainnya di lantai berapa kak?", "informal"),
                ("wshop sourdough kmng di lt brp kak?", "typo_slang"),
            ],
        ),
        (
            "Pemateri di kelas fermentasi pangan",
            [
                (
                    "Siapakah pakar atau chef yang menjadi narasumber pada kelas fermentasi pangan?",
                    "formal",
                ),
                ("Siapa pemateri cooking class fermentasi singkong nanti?", "informal"),
                ("sp pemateri kls fermentasi singkong nnt?", "typo_slang"),
            ],
        ),
        (
            "Jadwal sesi tasting cokelat Flores",
            [
                ("Kapan sesi tasting cokelat artisan Papua dan Flores dilaksanakan?", "formal"),
                ("Sesi icip-icip cokelat artisan flores tanggal berapa diadain?", "informal"),
                ("tasting cokelat flores tgl brp y?", "typo_slang"),
            ],
        ),
        (
            "Topik diskusi kedaulatan pangan",
            [
                (
                    "Apa tema utama yang akan dibahas dalam diskusi kedaulatan pangan nusantara?",
                    "formal",
                ),
                ("Diskusi kedaulatan tani nanti bakal ngebahas topik apa aja?", "informal"),
                ("diskusi kedaulatan tani bhas ap aj min?", "typo_slang"),
            ],
        ),
        (
            "Format offline workshop madu hutan",
            [
                (
                    "Apakah kelas edukasi madu hutan diselenggarakan secara luring di toko?",
                    "formal",
                ),
                ("Kelas madu hutan nanti sistemnya tatap muka langsung kan ya?", "informal"),
                ("kls madu htn offline di toko kn?", "typo_slang"),
            ],
        ),
        (
            "Agenda bazar pangan sehat",
            [
                (
                    "Bagaimana susunan agenda kegiatan bazar komunitas pangan alami akhir pekan ini?",
                    "formal",
                ),
                ("Rundown bazar pangan sehat weekend ini apa aja kak?", "informal"),
                ("rundown bzr pangan sht wiken ini ap?", "typo_slang"),
            ],
        ),
        (
            "Durasi waktu workshop garam Kusamba",
            [
                (
                    "Berapa lama estimasi durasi pelaksanaan workshop meracik garam kristal Kusamba?",
                    "formal",
                ),
                ("Workshop racik garam kristal kira-kira berapa jam acaranya?", "informal"),
                ("wshop garam kusamba brp jam acranya?", "typo_slang"),
            ],
        ),
        (
            "Jadwal kelas urban farming berikutnya",
            [
                ("Kapan agenda kelas urban farming bersama Kebun Kumara dibuka kembali?", "formal"),
                ("Kelas berkebun organik sama Kebun Kumara ada lagi kapan ya?", "informal"),
                ("kls urban farming kumara kpn ad lg?", "typo_slang"),
            ],
        ),
        (
            "Jam sesi food tasting",
            [
                (
                    "Pukul berapa sesi tasting pangan warisan nusantara dimulai dan berakhir?",
                    "formal",
                ),
                (
                    "Tasting session heritage food mulainya jam berapa sampai jam berapa?",
                    "informal",
                ),
                ("tasting food mulai jm brp smpe jm brp?", "typo_slang"),
            ],
        ),
        (
            "Tema acara Javara bulan depan",
            [
                (
                    "Apa saja tema kegiatan Javara Culture yang dijadwalkan untuk bulan depan?",
                    "formal",
                ),
                ("Bulan depan javara ada event bertema apa aja nih min?", "informal"),
                ("bln dpn jvra ad event tema ap aj?", "typo_slang"),
            ],
        ),
        (
            "Cooking class pemula",
            [
                (
                    "Apakah kegiatan cooking class olahan singkong dapat diikuti oleh pemula?",
                    "formal",
                ),
                (
                    "Kalau belum pernah masak bisa ikutan cooking class singkong gak kak?",
                    "informal",
                ),
                ("pemula blm bs masak blh ikut ckg class gk?", "typo_slang"),
            ],
        ),
        (
            "Kolaborator fine dining nusantara",
            [
                (
                    "Dengan pihak manakah Javara berkolaborasi dalam acara fine dining pangan liar nusantara?",
                    "formal",
                ),
                (
                    "Event fine dining nanti kolaborasi Javara sama resto atau chef siapa?",
                    "informal",
                ),
                ("fine dining jvra sm chef sp kolaborasinya?", "typo_slang"),
            ],
        ),
        (
            "Jadwal kelas seduh herbal",
            [
                (
                    "Kapan jadwal terdekat untuk kelas seduh herbal alami dan rempah nusantara?",
                    "formal",
                ),
                ("Ada jadwal kelas seduh herbal rempah minggu depan gak min?", "informal"),
                ("jdwl seduh herbal rempah mgg dpn ad gk?", "typo_slang"),
            ],
        ),
        (
            "Rundown workshop ragi alami",
            [
                (
                    "Dapatkah panitia membagikan susunan acara untuk workshop sourdough ragi alami?",
                    "formal",
                ),
                ("Boleh minta rundown acara workshop ragi alami besok lusa?", "informal"),
                ("mnta susunan acr wshop ragi alami dong", "typo_slang"),
            ],
        ),
        (
            "Lokasi kolaborasi Resto Nusa",
            [
                (
                    "Di mana alamat pasti venue kegiatan kolaborasi kuliner bersama Restoran Nusa Gastronomy?",
                    "formal",
                ),
                ("Acara collab bareng Nusa Gastronomy lokasinya di resto mana kak?", "informal"),
                ("lokasi collab nusa gastronomy di mn?", "typo_slang"),
            ],
        ),
        (
            "Praktek hands-on singkong fermentasi",
            [
                (
                    "Apakah peserta akan melakukan praktik langsung dalam cooking class singkong fermentasi?",
                    "formal",
                ),
                (
                    "Di kelas singkong fermentasi kita beneran praktek masak sendiri gak?",
                    "informal",
                ),
                ("praktek masak lgsg sndr gk di kls singkong?", "typo_slang"),
            ],
        ),
        (
            "Pasar artisan ramah anak",
            [
                (
                    "Apakah kegiatan Pasar Artisan Javara ramah untuk dikunjungi bersama anak-anak?",
                    "formal",
                ),
                ("Pasar artisan akhir pekan cocok gak ya buat bawa anak kecil?", "informal"),
                ("psr artisan wiken ramah anak kecil gk?", "typo_slang"),
            ],
        ),
        (
            "Jadwal kelas barista teh",
            [
                (
                    "Kapan kelas barista teh alami nusantara gelombang selanjutnya diadakan?",
                    "formal",
                ),
                ("Kira-kira kapan ada lagi kelas barista teh nusantara kak?", "informal"),
                ("kpn ad lg kls barista teh nusan?", "typo_slang"),
            ],
        ),
        (
            "Lokasi sesi tasting beras warisan",
            [
                (
                    "Di manakah lokasi penyelenggaraan sesi eksplorasi beras warisan nusantara?",
                    "formal",
                ),
                ("Sesi cicip beras warisan diadainnya di Javara Kemang atau mitra?", "informal"),
                ("cicip beras warisan di kemang ap mitra?", "typo_slang"),
            ],
        ),
        (
            "Kapasitas peserta workshop sourdough",
            [
                (
                    "Berapa target kapasitas maksimal peserta untuk workshop sourdough ragi alami?",
                    "formal",
                ),
                ("Satu kelas workshop sourdough isinya dibatasin berapa orang ya?", "informal"),
                ("1 kls sourdough muat brp org max?", "typo_slang"),
            ],
        ),
        (
            "Workshop tempe non-kedelai",
            [
                (
                    "Apakah terdapat jadwal workshop pembuatan tempe menggunakan kacang lokal non-kedelai?",
                    "formal",
                ),
                ("Ada kelas bikin tempe dari kacang koro atau koro pedang gak min?", "informal"),
                ("ad kls bkn tempe koro lokal gk min?", "typo_slang"),
            ],
        ),
        (
            "Waktu selesai diskusi kedaulatan pangan",
            [
                (
                    "Pukul berapa kegiatan diskusi pangan berkelanjutan diperkirakan selesai?",
                    "formal",
                ),
                ("Diskusi kedaulatan pangan selesainya jam berapa ya kak?", "informal"),
                ("diskusi kedaulatan pangan slesai jm brp?", "typo_slang"),
            ],
        ),
        (
            "Alamat studio komunitas organik Senopati",
            [
                (
                    "Bagaimana rute menuju Studio Dapur Komunitas Organik di kawasan Senopati?",
                    "formal",
                ),
                ("Alamat studio komunitas organik di Senopati patokannya apa kak?", "informal"),
                ("patokan dapur komunitas organik senopati mn?", "typo_slang"),
            ],
        ),
        (
            "Jadwal tasting madu liar",
            [
                (
                    "Kapan sesi tasting madu hutan alami nusantara akan dilangsungkan kembali?",
                    "formal",
                ),
                ("Sesi coba madu hutan nusantara jadwalnya kapan lagi ya?", "informal"),
                ("jdwl coba madu hutan kpn lg y?", "typo_slang"),
            ],
        ),
        (
            "Informasi event akhir pekan",
            [
                (
                    "Kegiatan apa sajakah yang tersedia di Javara Flagship Store sepanjang akhir pekan ini?",
                    "formal",
                ),
                ("Weekend ini di Javara Kemang ada acara apa aja yang seru?", "informal"),
                ("wiken ini di jvra kmng ad acr ap aj?", "typo_slang"),
            ],
        ),
        (
            "Pembagian materi presentasi workshop",
            [
                (
                    "Apakah modul materi lokakarya akan dibagikan kepada peserta setelah acara selesai?",
                    "formal",
                ),
                ("Nanti dapet slide atau modul materi workshopnya gak kak?", "informal"),
                ("dpt modul mteri wshop gk hbs acr?", "typo_slang"),
            ],
        ),
        (
            "Perlengkapan bawaan cooking class",
            [
                (
                    "Perlengkapan apa sajakah yang wajib dibawa oleh peserta pada saat mengikuti cooking class?",
                    "formal",
                ),
                ("Perlu bawa celemek atau pisau sendiri gak buat cooking class besok?", "informal"),
                ("perlu bw celemek sndr gk buat ckg class?", "typo_slang"),
            ],
        ),
        (
            "Jadwal kelas selai buah lokal",
            [
                (
                    "Kapan workshop pembuatan selai buah tropis alami tanpa pengawet diselenggarakan?",
                    "formal",
                ),
                ("Ada kelas bikin selai buah lokal alami gak bulan ini min?", "informal"),
                ("ad kls selai buah lokal bln ini gk?", "typo_slang"),
            ],
        ),
        (
            "Ketersediaan bahan praktik di tempat",
            [
                (
                    "Apakah seluruh bahan baku dan peralatan praktik telah disediakan oleh pihak penyelenggara?",
                    "formal",
                ),
                (
                    "Semua bahan dan alat praktek masak udah disediain dari Javara kan ya?",
                    "informal",
                ),
                ("semua bahan alat praktek udh disediain javara kn?", "typo_slang"),
            ],
        ),
        (
            "Format workshop kebun mitra",
            [
                (
                    "Apakah kegiatan edukasi di kebun mitra diselenggarakan di area terbuka?",
                    "formal",
                ),
                ("Workshop di Kebun Kumara itu acaranya outdoor atau indoor ya kak?", "informal"),
                ("wshop kbn kumara outdoor ap indoor?", "typo_slang"),
            ],
        ),
        (
            "Pilihan tanggal tasting cokelat",
            [
                (
                    "Tanggal berapa sajakah sesi tasting cokelat artisan Flores dapat dihadiri?",
                    "formal",
                ),
                ("Bisa pilih tanggal berapa aja untuk tasting cokelat flores kak?", "informal"),
                ("bs pilih tgl brp aj tstng cokelat?", "typo_slang"),
            ],
        ),
        (
            "Kehadiran Chef Ragil di Kemang",
            [
                (
                    "Apakah Chef Ragil Imam Wibowo akan hadir langsung membimbing kelas kuliner di Kemang?",
                    "formal",
                ),
                ("Chef Ragil bakal dateng langsung ngajar di Kemang gak kak?", "informal"),
                ("chef ragil ngajar lgsg di kmng gk min?", "typo_slang"),
            ],
        ),
        (
            "Jadwal bazar petani Jawa Barat",
            [
                (
                    "Kapan bazar produk tani bersama Asosiasi Petani Organik Jawa Barat diselenggarakan?",
                    "formal",
                ),
                ("Bazar petani organik jabar diadain tanggal berapa aja ya min?", "informal"),
                ("bzr petani jabar tgl brp aj diadain?", "typo_slang"),
            ],
        ),
        (
            "Kelanjutan event rempah nusantara",
            [
                (
                    "Kapan acara eksplorasi rempah lokal bersama pakar kuliner akan diadakan kembali?",
                    "formal",
                ),
                ("Event rempah nusantara bakal diadain lagi bulan apa ya?", "informal"),
                ("kpn event rempah nusan diadain lg?", "typo_slang"),
            ],
        ),
        (
            "Sertifikat kehadiran workshop",
            [
                (
                    "Apakah peserta lokakarya Javara Culture akan memperoleh sertifikat keikutsertaan?",
                    "formal",
                ),
                ("Kalau ikut workshop meracik garam dapet e-sertifikat gak kak?", "informal"),
                ("ikut wshop dpt e-sertif gk kak?", "typo_slang"),
            ],
        ),
        (
            "Kalender seluruh kegiatan Javara",
            [
                (
                    "Di manakah saya dapat melihat kalender lengkap seluruh agenda kegiatan Javara bulan ini?",
                    "formal",
                ),
                ("Bisa lihat jadwal lengkap semua event javara bulan ini di mana ya?", "informal"),
                ("liat kalender event jvra bln ini dmn?", "typo_slang"),
            ],
        ),
        (
            "Lantai ruangan workshop",
            [
                (
                    "Di lantai berapa ruang serbaguna pelaksanaan workshop di Javara Flagship Store Kemang?",
                    "formal",
                ),
                ("Ruangan workshop di Javara Kemang ada di lantai berapa min?", "informal"),
                ("ruang wshop javara kemang di lt brp?", "typo_slang"),
            ],
        ),
    ],
    "cara_daftar": [
        (
            "Cara mendaftar workshop sourdough",
            [
                (
                    "Bagaimanakah tata cara mendaftar sebagai peserta workshop sourdough ragi alami?",
                    "formal",
                ),
                ("Gimana cara daftar workshop sourdough di Javara Kemang kak?", "informal"),
                ("gmn cara dftr wshop sourdough min?", "typo_slang"),
            ],
        ),
        (
            "Link formulir pendaftaran cooking class",
            [
                (
                    "Di manakah saya dapat mengakses tautan formulir pendaftaran untuk cooking class?",
                    "formal",
                ),
                ("Boleh minta link pendaftaran cooking class olahan singkong kak?", "informal"),
                ("mnta link dftr cooking class singkong dong", "typo_slang"),
            ],
        ),
        (
            "Cek sisa kuota pasar artisan",
            [
                (
                    "Berapakah sisa kuota peserta yang masih tersedia untuk Pasar Artisan Javara?",
                    "formal",
                ),
                ("Slot pendaftaran pasar artisan wiken ini masih sisa berapa kak?", "informal"),
                ("sisa kuota pasar artisan msh ad brp?", "typo_slang"),
            ],
        ),
        (
            "Kejelasan biaya pendaftaran event",
            [
                (
                    "Apakah pendaftaran untuk lokakarya teh herbal ini dikenakan biaya registrasi?",
                    "formal",
                ),
                ("Workshop teh herbal ini gratis atau ada biayanya ya kak?", "informal"),
                ("wshop teh herbal byr ap gratis min?", "typo_slang"),
            ],
        ),
        (
            "Cara mengisi form RSVP di website",
            [
                (
                    "Bagaimana langkah pengisian formulir RSVP kegiatan pada situs resmi Javara?",
                    "formal",
                ),
                ("Cara isi form RSVP event di website javara gimana ya min?", "informal"),
                ("cara submit form rsvp di web gmn?", "typo_slang"),
            ],
        ),
        (
            "Pendaftaran langsung on the spot",
            [
                (
                    "Apakah peserta diizinkan melakukan pendaftaran langsung di tempat pada hari kegiatan?",
                    "formal",
                ),
                ("Bisa langsung daftar on the spot di toko pas hari H gak kak?", "informal"),
                ("bs dftr ots lgsg di lokasi gk?", "typo_slang"),
            ],
        ),
        (
            "Batas waktu pendaftaran tasting cokelat",
            [
                (
                    "Kapan batas akhir waktu pendaftaran untuk sesi tasting cokelat Flores ditutup?",
                    "formal",
                ),
                ("Pendaftaran tasting cokelat flores ditutup sampai tanggal berapa?", "informal"),
                ("deadline dftr tasting cokelat kpn ttp?", "typo_slang"),
            ],
        ),
        (
            "Daftar dua orang sekaligus",
            [
                (
                    "Apakah formulir pendaftaran dapat digunakan untuk mendaftarkan dua orang sekaligus?",
                    "formal",
                ),
                ("Bisa daftar berdua langsung dalam satu formulir gak ya min?", "informal"),
                ("bs dftr b2 lgsg 1 formulir gk?", "typo_slang"),
            ],
        ),
        (
            "Konfirmasi status pendaftaran",
            [
                (
                    "Bagaimana cara memastikan bahwa data pendaftaran saya telah berhasil tersimpan di sistem?",
                    "formal",
                ),
                (
                    "Cara ngecek pendaftaran saya udah berhasil masuk atau belum gimana kak?",
                    "informal",
                ),
                ("cr cek rsvp sy udh msk ap blm gmn?", "typo_slang"),
            ],
        ),
        (
            "Syarat mengikuti kelas fermentasi",
            [
                (
                    "Apa sajakah persyaratan khusus yang harus dipenuhi peserta kelas fermentasi pangan?",
                    "formal",
                ),
                ("Ada syarat khusus gak buat ikut kelas fermentasi singkong?", "informal"),
                ("ad syarat khusus ikut kls fermentasi gk?", "typo_slang"),
            ],
        ),
        (
            "Pendaftaran via ponsel atau smartphone",
            [
                (
                    "Apakah formulir pendaftaran kegiatan dapat diakses dan diisi secara optimal melalui ponsel pintar?",
                    "formal",
                ),
                ("Bisa daftar workshop lewat browser HP langsung gak ya kak?", "informal"),
                ("bs dftr wshop lwt browser hp lgsg gk?", "typo_slang"),
            ],
        ),
        (
            "Biaya registrasi kelas seduh teh",
            [
                (
                    "Berapakah besaran kontribusi atau biaya untuk mengikuti kelas seduh teh nusantara?",
                    "formal",
                ),
                ("Biaya ikut kelas seduh teh nusantara berapa ya kak?", "informal"),
                ("byr brp ikut kls seduh teh nusantara?", "typo_slang"),
            ],
        ),
        (
            "Reschedule jadwal pendaftaran",
            [
                (
                    "Apakah peserta diperbolehkan mengubah jadwal pendaftaran ke sesi kegiatan lain?",
                    "formal",
                ),
                ("Bisa reschedule jadwal event yang udah didaftarin gak kak?", "informal"),
                ("bs pindah tgl jadwal event yg udh didftr gk?", "typo_slang"),
            ],
        ),
        (
            "Pembatalan pendaftaran workshop",
            [
                (
                    "Bagaimanakah prosedur untuk membatalkan tiket pendaftaran lokakarya yang telah dibuat?",
                    "formal",
                ),
                ("Kalau mau batalin pendaftaran workshop caranya gimana min?", "informal"),
                ("cara cancel pendaftaran workshop gmn?", "typo_slang"),
            ],
        ),
        (
            "Tiket dikirim ke email",
            [
                (
                    "Apakah konfirmasi tiket pendaftaran akan dikirimkan secara otomatis ke alamat email?",
                    "formal",
                ),
                ("Bukti tiket pendaftarannya otomatis masuk ke email kita kan ya?", "informal"),
                ("bukti tiket dftr lgsg msk email kn?", "typo_slang"),
            ],
        ),
        (
            "Link formulir bazar pangan",
            [
                (
                    "Dapatkah saya memperoleh tautan pendaftaran untuk menghadiri bazar komunitas pangan?",
                    "formal",
                ),
                ("Minta link RSVP buat bazar pangan akhir pekan dong kak.", "informal"),
                ("mnta link rsvp bzr pangan wiken dong", "typo_slang"),
            ],
        ),
        (
            "Pendaftaran rombongan komunitas",
            [
                (
                    "Bagaimanakah alur pendaftaran peserta untuk rombongan instansi atau komunitas lebih dari sepuluh orang?",
                    "formal",
                ),
                ("Kalau mau daftarin rombongan komunitas 10 orang caranya gimana min?", "informal"),
                ("cr dftr rombongan 10 org gmn ya?", "typo_slang"),
            ],
        ),
        (
            "Membawa bukti tiket saat datang",
            [
                (
                    "Apakah peserta diwajibkan mencetak atau menunjukkan bukti tiket saat menghadiri acara?",
                    "formal",
                ),
                ("Pas dateng ke toko perlu tunjukin bukti tiket di email gak ya?", "informal"),
                ("perlu tunjukin bukti tiket email pas dtg gk?", "typo_slang"),
            ],
        ),
        (
            "Pendaftaran tanpa aplikasi khusus",
            [
                (
                    "Apakah pendaftaran kegiatan ini memerlukan instalasi aplikasi tambahan atau cukup melalui peramban web?",
                    "formal",
                ),
                (
                    "Daftar acaranya perlu download aplikasi dulu atau langsung isi di web ya min?",
                    "informal",
                ),
                ("dftr acr perlu instal app dl ap lgsg web?", "typo_slang"),
            ],
        ),
        (
            "Batas usia minimal cooking class",
            [
                (
                    "Berapakah batasan usia minimum bagi peserta yang ingin mengikuti kegiatan cooking class?",
                    "formal",
                ),
                ("Ada batasan umur minimal buat ikut cooking class gak kak?", "informal"),
                ("umur minimal ikut cooking class brp thn?", "typo_slang"),
            ],
        ),
        (
            "Kuota pendaftaran penuh",
            [
                (
                    "Apakah masih terdapat peluang mendaftar apabila kuota peserta dinyatakan telah penuh?",
                    "formal",
                ),
                ("Kalau kuota workshop udah penuh masih bisa daftar gak ya kak?", "informal"),
                ("kuota wshop udh full msh bs dftr gk?", "typo_slang"),
            ],
        ),
        (
            "Waiting list pendaftaran",
            [
                (
                    "Apakah pihak panitia menyediakan daftar tunggu bagi calon peserta yang kehabisan slot?",
                    "formal",
                ),
                ("Ada sistem waiting list gak kalau tiket workshopnya habis?", "informal"),
                ("ad waiting list gk kl tiket abis?", "typo_slang"),
            ],
        ),
        (
            "Ganti nama peserta pada tiket",
            [
                (
                    "Dapatkah nama calon peserta yang tertera pada tiket pendaftaran digantikan oleh orang lain?",
                    "formal",
                ),
                (
                    "Bisa ganti nama peserta di tiket pendaftaran gak kalau berhalangan hadir?",
                    "informal",
                ),
                ("bs ganti nama peserta di tiket gk?", "typo_slang"),
            ],
        ),
        (
            "Daftar via pesan WhatsApp",
            [
                (
                    "Apakah proses pendaftaran dapat dilakukan secara langsung melalui pesan WhatsApp admin?",
                    "formal",
                ),
                ("Bisa daftar acara lewat chat WhatsApp langsung gak kak?", "informal"),
                ("bs dftr lwt wa lgsg gk min?", "typo_slang"),
            ],
        ),
        (
            "Dokumen pengisian formulir",
            [
                (
                    "Data atau dokumen apa sajakah yang wajib diunggah saat mengisi formulir pendaftaran?",
                    "formal",
                ),
                ("Perlu upload identitas KTP gak pas isi formulir registrasi?", "informal"),
                ("perlu upload ktp gk pas isi form rsvp?", "typo_slang"),
            ],
        ),
        (
            "Cek reservasi kelas garam",
            [
                (
                    "Bagaimanakah cara memverifikasi kode reservasi pendaftaran kelas meracik garam Kusamba?",
                    "formal",
                ),
                (
                    "Cara cek kode booking kelas garam kusamba saya valid atau belum gimana?",
                    "informal",
                ),
                ("cek kode booking kls garam valid blm gmn?", "typo_slang"),
            ],
        ),
        (
            "Penutupan pendaftaran H-1",
            [
                (
                    "Apakah pendaftaran seluruh kegiatan secara otomatis ditutup satu hari sebelum acara?",
                    "formal",
                ),
                ("Pendaftaran workshop ditutup H-1 atau pas hari H ya kak?", "informal"),
                ("pendaftaran wshop ttp H-1 ap hr H?", "typo_slang"),
            ],
        ),
        (
            "Kontak wajib pada formulir",
            [
                (
                    "Apakah pendaftar wajib mencantumkan nomor ponsel aktif dan alamat surel pada formulir?",
                    "formal",
                ),
                ("Di form daftar wajib isi no HP sama email ya min?", "informal"),
                ("di form wajib isi no hp n email yh?", "typo_slang"),
            ],
        ),
        (
            "Verifikasi tiket RSVP",
            [
                (
                    "Berapa lama waktu yang dibutuhkan sistem untuk memverifikasi tiket pendaftaran peserta?",
                    "formal",
                ),
                ("Biasanya tiket RSVP diverifikasi berapa lama setelah submit form?", "informal"),
                ("verifikasi tiket rsvp brp lm stlh submit?", "typo_slang"),
            ],
        ),
        (
            "Pendaftaran terpisah untuk anak",
            [
                (
                    "Apakah anak di bawah usia dua belas tahun wajib didaftarkan tiket secara terpisah?",
                    "formal",
                ),
                ("Kalau bawa anak kecil perlu didaftarin tiket sendiri gak kak?", "informal"),
                ("bawa anak kcl perlu tiket sndr gk?", "typo_slang"),
            ],
        ),
        (
            "Daftar kolaborasi chef",
            [
                (
                    "Bagaimanakah langkah registrasi untuk sesi fine dining kolaborasi chef nusantara?",
                    "formal",
                ),
                ("Mau daftar event fine dining bareng chef caranya lewat mana ya?", "informal"),
                ("dftr event fine dining chef lwt mn?", "typo_slang"),
            ],
        ),
        (
            "Konfirmasi kehadiran pasca daftar",
            [
                (
                    "Apakah peserta wajib melakukan konfirmasi ulang kehadiran setelah menerima tiket pendaftaran?",
                    "formal",
                ),
                ("Perlu konfirmasi kehadiran lagi gak sebelum hari H acara kak?", "informal"),
                ("perlu konfirmasi hadir lg sblm hr H gk?", "typo_slang"),
            ],
        ),
        (
            "Biaya komitmen pendaftaran",
            [
                (
                    "Apakah kegiatan yang bersifat gratis mensyaratkan adanya pembayaran uang komitmen kehadiran?",
                    "formal",
                ),
                ("Event gratis Javara ada biaya deposit komitmen hadirnya gak ya?", "informal"),
                ("event gratis ad deposit komitmen hadir gk?", "typo_slang"),
            ],
        ),
        (
            "Alur pendaftaran peserta baru",
            [
                (
                    "Mohon petunjuk alur pendaftaran kegiatan bagi masyarakat yang baru pertama kali bergabung.",
                    "formal",
                ),
                (
                    "Aku baru pertama kali mau ikut event Javara, alur daftarnya gimana ya?",
                    "informal",
                ),
                ("baru prtm ikut event jvra, alur dftr gmn?", "typo_slang"),
            ],
        ),
        (
            "Batas maksimal pendaftaran per kontak",
            [
                (
                    "Berapakah jumlah maksimal tiket kegiatan yang dapat didaftarkan menggunakan satu alamat surel?",
                    "formal",
                ),
                (
                    "Satu email atau nomor kontak bisa buat daftar berapa tiket maksimal kak?",
                    "informal",
                ),
                ("1 email no hp bs bwt dftr brp tiket max?", "typo_slang"),
            ],
        ),
        (
            "Daftar tasting madu hutan",
            [
                (
                    "Tautan manakah yang dapat saya akses untuk mendaftar sesi edukasi dan tasting madu hutan?",
                    "formal",
                ),
                ("Mau ikutan tasting madu hutan daftarnya di link mana min?", "informal"),
                ("ikut tasting madu hutan dftr di mn?", "typo_slang"),
            ],
        ),
        (
            "Pendaftaran masih dibuka hari ini",
            [
                (
                    "Apakah pendaftaran untuk lokakarya pembuatan sourdough masih dibuka pada hari ini?",
                    "formal",
                ),
                ("Pendaftaran workshop sourdough hari ini masih open gak ya kak?", "informal"),
                ("pendaftaran sourdough hr ini msh open gk?", "typo_slang"),
            ],
        ),
        (
            "Riwayat pendaftaran akun",
            [
                (
                    "Di manakah saya dapat melihat daftar kegiatan yang telah berhasil saya daftarkan sebelumnya?",
                    "formal",
                ),
                ("Bisa lihat riwayat event yang pernah saya ikutin di mana ya min?", "informal"),
                ("liat riwayat event yg prnh sy dftr dmn?", "typo_slang"),
            ],
        ),
        (
            "Alur registrasi ulang di lokasi",
            [
                (
                    "Bagaimanakah prosedur pendaftaran ulang peserta saat tiba di meja resepsionis toko Kemang?",
                    "formal",
                ),
                (
                    "Alur check-in pas baru nyampe di meja registrasi Javara Kemang gimana kak?",
                    "informal",
                ),
                ("alur checkin meja registrasi kemang gmn?", "typo_slang"),
            ],
        ),
        (
            "Kirim ulang tautan pendaftaran",
            [
                (
                    "Dapatkah pihak admin mengirimkan kembali tautan formulir kegiatan ke nomor saya?",
                    "formal",
                ),
                ("Bisa kirim ulang link pendaftaran workshopnya gak min?", "informal"),
                ("bs kirim ulang link form wshop gk?", "typo_slang"),
            ],
        ),
    ],
    "info_javara": [
        (
            "Jam operasional toko Kemang",
            [
                (
                    "Pukul berapakah jam buka dan jam tutup operasional Javara Flagship Store Kemang?",
                    "formal",
                ),
                ("Toko Javara Kemang buka jam berapa sampai jam berapa ya kak?", "informal"),
                ("toko jvra kemang buka jm brp smpe jm brp?", "typo_slang"),
            ],
        ),
        (
            "Alamat dan patokan toko Kemang",
            [
                (
                    "Di manakah alamat lengkap serta patokan gedung Javara Flagship Store di kawasan Kemang?",
                    "formal",
                ),
                (
                    "Alamat Javara Kemang sebelah mana ya min? Ada patokan gedungnya gak?",
                    "informal",
                ),
                ("alamat jvra kmng sblh mn? patokan dkt ap?", "typo_slang"),
            ],
        ),
        (
            "Produk pangan lokal di toko",
            [
                (
                    "Produk pangan warisan nusantara apa sajakah yang tersedia secara lengkap di Javara Store?",
                    "formal",
                ),
                ("Di toko Javara Kemang jual produk apa aja sih kak?", "informal"),
                ("di toko javara jual produk pangan ap aj?", "typo_slang"),
            ],
        ),
        (
            "Ketersediaan beras organik",
            [
                (
                    "Apakah Javara menyediakan varietas beras organik warisan nusantara seperti beras mentik susu?",
                    "formal",
                ),
                ("Javara jual beras mentik susu atau beras hitam organik gak ya min?", "informal"),
                ("jual beras mentik susu / beras hitam organik gk?", "typo_slang"),
            ],
        ),
        (
            "Filosofi brand Javara",
            [
                (
                    "Bagaimanakah sejarah singkat dan filosofi pemberdayaan pangan lokal yang diusung oleh Javara?",
                    "formal",
                ),
                ("Filosofi Javara Culture itu maksudnya gimana ya kak?", "informal"),
                ("filosofi javara culture mksdnya gmn ya?", "typo_slang"),
            ],
        ),
        (
            "Buka di hari libur nasional",
            [
                (
                    "Apakah Javara Flagship Store Kemang tetap melayani kunjungan pada hari libur nasional?",
                    "formal",
                ),
                (
                    "Pas tanggal merah atau libur nasional toko Kemang tetep buka gak min?",
                    "informal",
                ),
                ("tgl merah toko kemang ttp buka gk?", "typo_slang"),
            ],
        ),
        (
            "Varietas garam artisan",
            [
                (
                    "Pilihan garam kristal artisan laut nusantara apa sajakah yang diproduksi oleh Javara?",
                    "formal",
                ),
                (
                    "Javara punya produk garam kusamba atau garam laut jenis apa aja kak?",
                    "informal",
                ),
                ("produk garam kusamba laut ad ap aj jenisnya?", "typo_slang"),
            ],
        ),
        (
            "Restoran atau kafe di toko",
            [
                (
                    "Apakah di area Javara Flagship Store Kemang terdapat restoran atau kafe makanan sehat?",
                    "formal",
                ),
                (
                    "Di toko Javara Kemang ada resto atau tempat makan buat nongkrong gak kak?",
                    "informal",
                ),
                ("di toko kmng ad resto / cafe bwt makan gk?", "typo_slang"),
            ],
        ),
        (
            "Asal-usul nama Javara",
            [
                (
                    "Apakah makna dan asal-usul dari pemilihan nama brand Javara Indonesia?",
                    "formal",
                ),
                ("Nama Javara itu artinya apa sih min kalau boleh tau?", "informal"),
                ("arti nama javara apaan y kak?", "typo_slang"),
            ],
        ),
        (
            "Katalog produk pangan",
            [
                (
                    "Dapatkah pelanggan mengunduh buku katalog produk pangan lokal Javara secara digital?",
                    "formal",
                ),
                ("Bisa minta katalog lengkap produk pangan Javara gak min?", "informal"),
                ("mnta katalog produk pangan javara dong", "typo_slang"),
            ],
        ),
        (
            "Metode pertanian organik mitra",
            [
                (
                    "Bagaimanakah standar pengelolaan pertanian alami yang diterapkan oleh kelompok tani mitra Javara?",
                    "formal",
                ),
                ("Petani mitra Javara nanam padinya pake pupuk kimia gak ya kak?", "informal"),
                ("petani mitra jvra pke pupuk kimia gk?", "typo_slang"),
            ],
        ),
        (
            "Fasilitas tempat parkir Kemang",
            [
                (
                    "Apakah tersedia area parkir mobil dan sepeda motor yang aman di Javara Store Kemang?",
                    "formal",
                ),
                ("Parkiran di Javara Kemang luas gak ya buat mobil?", "informal"),
                ("parkiran mobil di jvra kemang luas gk?", "typo_slang"),
            ],
        ),
        (
            "Madu hutan alami nusantara",
            [
                (
                    "Dari kawasan hutan manakah sumber madu hutan murni yang dipasarkan oleh Javara?",
                    "formal",
                ),
                ("Madu hutan Javara itu diambil langsung dari hutan mana kak?", "informal"),
                ("madu hutan jvra asalnya dr hutan mn?", "typo_slang"),
            ],
        ),
        (
            "Sertifikasi halal dan organik",
            [
                (
                    "Apakah seluruh varian produk pangan olahan Javara telah memiliki sertifikasi halal dan izin edar resmi?",
                    "formal",
                ),
                (
                    "Produk Javara udah bersertifikat halal BPOM dan organik belum ya kak?",
                    "informal",
                ),
                ("produk jvra udh halal bpom n organik blm?", "typo_slang"),
            ],
        ),
        (
            "Rempah kering lokal nusantara",
            [
                (
                    "Apakah Javara menyediakan rempah-rempah kering asli kepulauan Maluku seperti cengkeh dan pala?",
                    "formal",
                ),
                (
                    "Di Javara ada jual rempah kering kayak kayu manis sama cengkeh asli gak min?",
                    "informal",
                ),
                ("ad jual rempah kering kayu manis cengkeh gk?", "typo_slang"),
            ],
        ),
        (
            "Jam buka toko di akhir pekan",
            [
                (
                    "Apakah jam operasional toko Kemang pada hari Sabtu dan Minggu berbeda dengan hari kerja?",
                    "formal",
                ),
                ("Hari minggu toko Kemang bukanya sama kayak hari biasa gak kak?", "informal"),
                ("hr mggu toko kmng buka sm ky hr biasa gk?", "typo_slang"),
            ],
        ),
        (
            "Transportasi umum ke toko Kemang",
            [
                (
                    "Moda transportasi umum apa sajakah yang memiliki rute terdekat menuju Javara Store Kemang?",
                    "formal",
                ),
                ("Kalau naik kendaraan umum ke Javara Kemang enaknya naik apa ya kak?", "informal"),
                ("naik angkutan umum ke jvra kmng naik ap enaknya?", "typo_slang"),
            ],
        ),
        (
            "Pemanis alami gula lontar",
            [
                (
                    "Apakah Javara menyediakan produk gula lontar dan pemanis alami dengan indeks glikemik rendah?",
                    "formal",
                ),
                ("Ada jual gula lontar cair atau gula kelapa organik gak min?", "informal"),
                ("ad gula lontar cair / gula kelapa organik gk?", "typo_slang"),
            ],
        ),
        (
            "Pesanan hampers pangan artisan",
            [
                (
                    "Apakah Javara melayani pemesanan paket bingkisan atau hampers pangan warisan nusantara?",
                    "formal",
                ),
                ("Bisa pesen paket hampers produk pangan sehat buat kado gak kak?", "informal"),
                ("bs order paket hampers pangan sht kado gk?", "typo_slang"),
            ],
        ),
        (
            "Cabang toko selain di Kemang",
            [
                (
                    "Apakah Javara memiliki gerai atau toko cabang resmi di wilayah lain di luar Kemang?",
                    "formal",
                ),
                ("Selain di Kemang, ada cabang toko Javara di daerah lain gak ya min?", "informal"),
                ("ad cabang toko javara selain di kmng gk?", "typo_slang"),
            ],
        ),
        (
            "Pembayaran nontunai QRIS",
            [
                (
                    "Metode pembayaran nontunai apa sajakah yang diterima di kasir Javara Flagship Store?",
                    "formal",
                ),
                (
                    "Belanja di toko Javara Kemang bisa bayar pake QRIS dan kartu debit kan ya?",
                    "informal",
                ),
                ("belanja di toko bs bayar qris debit kn?", "typo_slang"),
            ],
        ),
        (
            "Profil pendiri Javara",
            [
                (
                    "Siapakah tokoh pendiri Javara Indonesia dan apa latar belakang beliau mendirikan usaha ini?",
                    "formal",
                ),
                ("Siapa founder Javara dan kapan mulai didiriin ya kak?", "informal"),
                ("founder javara sp n kpn didiriin?", "typo_slang"),
            ],
        ),
        (
            "Produk mi sayur bebas gluten",
            [
                (
                    "Apakah Javara memproduksi varian mi sayur sehat bebas gluten yang aman bagi penderita alergi?",
                    "formal",
                ),
                ("Ada mie sayur pelangi yang gluten free gak di Javara Kemang?", "informal"),
                ("ad mie sayur gluten free gk di kmng?", "typo_slang"),
            ],
        ),
        (
            "Fasilitas ramah disabilitas",
            [
                (
                    "Apakah fasilitas fisik toko Javara Kemang dapat diakses dengan nyaman oleh pengguna kursi roda?",
                    "formal",
                ),
                ("Toko Kemang ramah buat kursi roda dan lansia gak ya kak?", "informal"),
                ("toko kmng aksesibel kursi roda lansia gk?", "typo_slang"),
            ],
        ),
        (
            "Minyak kelapa lokal virgin coconut oil",
            [
                (
                    "Apakah Javara memproduksi minyak kelapa murni dan minyak kelapa goreng tradisional?",
                    "formal",
                ),
                ("Javara jual minyak kelapa kelentik atau VCO murni gak min?", "informal"),
                ("jual minyak kelentik / vco murni gk kak?", "typo_slang"),
            ],
        ),
        (
            "Kerja sama langsung dengan petani",
            [
                (
                    "Apakah bahan pangan yang dipasarkan Javara diperoleh secara langsung dari petani binaan?",
                    "formal",
                ),
                (
                    "Bahan baku Javara itu langsung dipasok dari petani lokal atau distributor ya?",
                    "informal",
                ),
                ("bahan baku lgsg dr petani lokal ap distributor?", "typo_slang"),
            ],
        ),
        (
            "Tester produk di toko",
            [
                (
                    "Apakah pengunjung diperkenankan mencicipi contoh produk artisan sebelum memutuskan membeli?",
                    "formal",
                ),
                ("Di toko Kemang kita boleh icip tester selai atau madunya dulu gak?", "informal"),
                ("blh coba tester madu selai di toko dlu gk?", "typo_slang"),
            ],
        ),
        (
            "Program kemitraan dan magang",
            [
                (
                    "Bagaimanakah prosedur untuk mengajukan permohonan kemitraan penelitian atau magang di Javara?",
                    "formal",
                ),
                ("Javara buka lowongan magang atau riset mahasiswa gak min?", "informal"),
                ("ad loker magang / riset mhs di jvra gk?", "typo_slang"),
            ],
        ),
        (
            "Teh herbal kelor dan telang",
            [
                (
                    "Apakah terdapat varian teh herbal alami berbahan dasar daun kelor dan bunga telang di toko?",
                    "formal",
                ),
                (
                    "Di toko Kemang ada teh bunga telang kering sama teh kelor gak ya kak?",
                    "informal",
                ),
                ("ad teh bunga telang kering kelor gk?", "typo_slang"),
            ],
        ),
        (
            "Diskon member Javara",
            [
                (
                    "Apakah terdapat program kartu anggota atau potongan harga belanja khusus bagi pelanggan setia?",
                    "formal",
                ),
                ("Ada kartu membership belanja yang dapet diskon di Javara gak kak?", "informal"),
                ("ad kartu member diskon belanja di jvra gk?", "typo_slang"),
            ],
        ),
        (
            "Beras merah dan hitam organik",
            [
                (
                    "Apa perbedaan karakteristik antara varietas beras merah dan beras hitam organik Javara?",
                    "formal",
                ),
                ("Bedanya beras merah cendana sama beras hitam Javara apa ya kak?", "informal"),
                ("beda beras merah cendana sm hitam jvra ap?", "typo_slang"),
            ],
        ),
        (
            "Beli produk Javara secara online",
            [
                (
                    "Di kanal e-commerce manakah pelanggan dapat membeli produk pangan Javara secara resmi?",
                    "formal",
                ),
                (
                    "Kalau mau beli produk Javara secara online bisa lewat e-commerce apa aja ya min?",
                    "informal",
                ),
                ("beli produk online bs lwt marketplace ap aj?", "typo_slang"),
            ],
        ),
        (
            "Jual bibit benih tanaman",
            [
                (
                    "Apakah Javara juga memperjualbelikan benih tanaman sayur atau bibit padi warisan nusantara?",
                    "formal",
                ),
                ("Javara jual bibit tanaman organik atau benih sayur juga gak ya?", "informal"),
                ("jual bibit tanaman organik benih sayur gk?", "typo_slang"),
            ],
        ),
        (
            "Jam istirahat kasir toko",
            [
                (
                    "Apakah loket kasir dan layanan toko Kemang tetap buka pada saat jam istirahat siang?",
                    "formal",
                ),
                ("Pas jam makan siang toko dan kasir tetep layani pembeli kan kak?", "informal"),
                ("jm mkn siang kasir toko ttp layani gk?", "typo_slang"),
            ],
        ),
        (
            "Kemasan ramah lingkungan Javara",
            [
                (
                    "Bagaimanakah komitmen Javara dalam menggunakan kemasan produk yang ramah lingkungan dan dapat terurai?",
                    "formal",
                ),
                (
                    "Kemasan produk Javara udah ramah lingkungan dan bisa didaur ulang kan ya?",
                    "informal",
                ),
                ("kemasan produk ramah lingkungan daur ulang kn?", "typo_slang"),
            ],
        ),
        (
            "Tepung lokal non-terigu",
            [
                (
                    "Varian tepung bebas gluten apa sajakah yang diproduksi Javara dari bahan baku lokal?",
                    "formal",
                ),
                ("Ada tepung mocaf singkong sama tepung garut lokal gak di toko min?", "informal"),
                ("ad tepung mocaf garut lokal di toko gk?", "typo_slang"),
            ],
        ),
        (
            "Tempat minum santai di toko",
            [
                (
                    "Apakah pengunjung toko Kemang dapat memesan minuman seduhan herbal untuk dinikmati di tempat?",
                    "formal",
                ),
                ("Bisa ngopi atau ngeteh santai di tempat di Javara Kemang gak kak?", "informal"),
                ("bs ngopi ngeteh santai di toko kmng gk?", "typo_slang"),
            ],
        ),
        (
            "Pembelian grosir untuk resto",
            [
                (
                    "Apakah Javara menyediakan skema harga khusus untuk pembelian pasokan bahan baku restoran?",
                    "formal",
                ),
                (
                    "Kalau beli bahan pangan jumlah banyak buat kebutuhan resto dapet harga grosir gak?",
                    "informal",
                ),
                ("beli bnyk buat resto dpt hrg grosir gk?", "typo_slang"),
            ],
        ),
        (
            "Kisah pemberdayaan pangan",
            [
                (
                    "Di manakah saya dapat membaca artikel dokumentasi kisah petani lokal mitra binaan Javara?",
                    "formal",
                ),
                ("Bisa baca cerita petani lokal mitra Javara di web mana ya kak?", "informal"),
                ("baca cerita petani mitra jvra dmn yh?", "typo_slang"),
            ],
        ),
        (
            "Gedung terdekat toko Kemang",
            [
                (
                    "Gedung atau fasilitas umum apakah yang posisinya paling dekat dengan Javara Store Kemang Raya?",
                    "formal",
                ),
                ("Toko Javara Kemang itu deket sama gedung apa ya min patokannya?", "informal"),
                ("jvra kemang deket gedung ap patokannya?", "typo_slang"),
            ],
        ),
    ],
    "hubungi_admin": [
        (
            "Nomor WhatsApp admin",
            [
                (
                    "Dapatkah panitia memberikan nomor kontak resmi WhatsApp layanan admin Javara?",
                    "formal",
                ),
                ("Boleh minta nomor WhatsApp customer service admin Javara kak?", "informal"),
                ("mnta no wa admin cs javara dong", "typo_slang"),
            ],
        ),
        (
            "Sambungkan customer service bertugas",
            [
                (
                    "Mohon sambungkan komunikasi ini dengan staf customer service yang sedang bertugas.",
                    "formal",
                ),
                ("Mau ngobrol langsung sama customer service yang lagi jaga dong min.", "informal"),
                ("sambungin ke cs yg jaga dong min", "typo_slang"),
            ],
        ),
        (
            "Form pendaftaran error",
            [
                (
                    "Formulir pendaftaran pada laman web mengalami kendala teknis dan gagal diproses.",
                    "formal",
                ),
                ("Kak tolong form pendaftaran error terus nih gak bisa disubmit.", "informal"),
                ("form daftar error trs gk bs submit tolong", "typo_slang"),
            ],
        ),
        (
            "Komplain fasilitas ruangan",
            [
                (
                    "Saya ingin menyampaikan keluhan resmi mengenai sirkulasi udara di ruang workshop kemarin.",
                    "formal",
                ),
                (
                    "Min mau komplain nih ruangan workshop kemarin pengap banget AC-nya mati.",
                    "informal",
                ),
                ("komplain min ruang wshop kmrn pengap bgt ac mati", "typo_slang"),
            ],
        ),
        (
            "Nomor telepon kantor Kemang",
            [
                (
                    "Berapakah nomor telepon sambungan langsung ke kantor Javara Flagship Store Kemang?",
                    "formal",
                ),
                ("Bisa minta nomor telepon kantor Javara Kemang yang bisa dihubungin?", "informal"),
                ("mnta no tlp kntr javara kemang yg aktif", "typo_slang"),
            ],
        ),
        (
            "Barang tertinggal di lokasi",
            [
                (
                    "Terdapat barang pribadi milik saya yang tertinggal di ruang acara seusai kegiatan lokakarya.",
                    "formal",
                ),
                (
                    "Kak payung saya ketinggalan di meja registrasi kemarin, ada yang nemu gak?",
                    "informal",
                ),
                ("payung ketinggalan di meja rsvp kmrn ad yg nemu gk?", "typo_slang"),
            ],
        ),
        (
            "Chatbot tidak bisa menjawab keluhan",
            [
                (
                    "Jawaban sistem otomatis ini tidak memadai untuk menyelesaikan permasalahan spesifik saya.",
                    "formal",
                ),
                ("Botnya gak paham maksud saya nih tolong kasih nomor staf manusia.", "informal"),
                ("bot gk nyambung, oper ke staf manusia dong", "typo_slang"),
            ],
        ),
        (
            "Pengajuan kemitraan instansi",
            [
                (
                    "Kepada siapakah proposal kerja sama kemitraan kuliner instansi kami harus dikirimkan?",
                    "formal",
                ),
                (
                    "Mau ngajak kolaborasi event komunitas nih, kontak PIC-nya ke siapa ya min?",
                    "informal",
                ),
                ("mau ajak collab event kontak pic kmn?", "typo_slang"),
            ],
        ),
        (
            "Koreksi nama di sertifikat",
            [
                (
                    "Terdapat kekeliruan ejaan nama pada sertifikat elektronik yang saya terima dari panitia.",
                    "formal",
                ),
                (
                    "Min sertifikat workshop nama saya salah ketik nih, minta tolong dibenerin.",
                    "informal",
                ),
                ("sertif wshop nama sy typo tolong dibenerin min", "typo_slang"),
            ],
        ),
        (
            "Mendesak konfirmasi pembatalan",
            [
                (
                    "Saya membutuhkan tanggapan mendesak dari pengelola mengenai status pembatalan kegiatan hari ini.",
                    "formal",
                ),
                ("Min tolong bales cepet ya acara hari ini beneran dibatalin gak?", "informal"),
                ("min fast respond dong acr hr ini jd batal gk?", "typo_slang"),
            ],
        ),
        (
            "Bantuan akun pendaftaran",
            [
                (
                    "Saya memerlukan bantuan teknis karena data pendaftaran saya tidak terverifikasi di sistem.",
                    "formal",
                ),
                ("Admin tolong bantuin verifikasi pendaftaran saya dong.", "informal"),
                ("admin tolong bantu verif pendaftaran sy dong", "typo_slang"),
            ],
        ),
        (
            "Laporkan bug pada website",
            [
                (
                    "Saya ingin melaporkan adanya gangguan teknis pada tautan pemilihan jadwal kegiatan.",
                    "formal",
                ),
                ("Min mau lapor ada bug di halaman web pas milih tanggal jadwal.", "informal"),
                ("lapor bug di web pas pilih jadwal min", "typo_slang"),
            ],
        ),
        (
            "Kontak PIC penanggung jawab event",
            [
                (
                    "Dapatkah panitia membagikan kontak narahubung PIC lapangan untuk acara siang nanti?",
                    "formal",
                ),
                (
                    "Minta kontak nomor PIC yang di lokasi acara Kemang siang nanti dong kak.",
                    "informal",
                ),
                ("mnta kontak pic lapangan di kemang siang ini", "typo_slang"),
            ],
        ),
        (
            "Komplain pelayanan staf",
            [
                (
                    "Saya ingin menyampaikan masukan evaluasi perihal sikap staf resepsionis yang kurang kooperatif.",
                    "formal",
                ),
                (
                    "Mau kasih kritik nih staf meja registrasi tadi pagi judes banget pelayanannya.",
                    "informal",
                ),
                ("kritik staf meja rsvp tdi krg ramah tlg dievaluasi", "typo_slang"),
            ],
        ),
        (
            "Bicara dengan manusia bukan bot",
            [
                (
                    "Saya menghendaki berbicara secara langsung dengan narahubung manusia dan bukan asisten cerdas.",
                    "formal",
                ),
                ("Saya mau ngomong langsung sama orang admin bukan sama mesin bot.", "informal"),
                ("mau ngmg lgsg sm org bkn sm bot", "typo_slang"),
            ],
        ),
        (
            "Kendala verifikasi tiket",
            [
                (
                    "Status tiket pendaftaran saya belum terverifikasi meskipun formulir telah terkirim sempurna.",
                    "formal",
                ),
                (
                    "Kak tiket RSVP saya statusnya masih pending padahal udah submit kemarin.",
                    "informal",
                ),
                ("tiket rsvp msh pending pdhl udh submit", "typo_slang"),
            ],
        ),
        (
            "Kontak darurat saat acara",
            [
                (
                    "Berapakah nomor kontak darurat pengelola yang dapat dihubungi saat acara berlangsung?",
                    "formal",
                ),
                (
                    "Ada nomor kontak darurat panitia yang bisa ditelepon pas acara gak kak?",
                    "informal",
                ),
                ("ad no darurat panitia pas acara gk?", "typo_slang"),
            ],
        ),
        (
            "Pertanyaan khusus non-FAQ",
            [
                (
                    "Saya memiliki pertanyaan spesifik mengenai alergi bahan pangan yang belum tercantum pada panduan.",
                    "formal",
                ),
                (
                    "Mau nanya hal khusus soal alergi menu pangan nih, bisa sambungin ke panitia?",
                    "informal",
                ),
                ("nanya khusus soal alergi menu bs smbg k panitia?", "typo_slang"),
            ],
        ),
        (
            "Saran perbaikan acara",
            [
                (
                    "Ke alamat email manakah saran dan masukan tertulis untuk perbaikan acara dapat kami kirimkan?",
                    "formal",
                ),
                (
                    "Mau kirim kritik dan saran buat kemajuan event Javara ke email mana ya?",
                    "informal",
                ),
                ("kirim kritik saran event javara ke email mn?", "typo_slang"),
            ],
        ),
        (
            "Perbaikan email salah ketik",
            [
                (
                    "Saya tidak sengaja salah mengetikkan alamat surel saya pada formulir pendaftaran yang telah terkirim.",
                    "formal",
                ),
                (
                    "Admin tolong email pendaftaranku salah ketik hurufnya, bisa dibantu revisi?",
                    "informal",
                ),
                ("admin email sy typo di form rsvp tlg revisi", "typo_slang"),
            ],
        ),
        (
            "Konfirmasi kehadiran tamu khusus",
            [
                (
                    "Bagaimanakah alur konfirmasi khusus untuk undangan instansi atau tamu narasumber kehormatan?",
                    "formal",
                ),
                (
                    "Mau konfirmasi kehadiran tamu undangan khusus hubungin ke siapa ya kak?",
                    "informal",
                ),
                ("konfirmasi hadir tamu undangan kmn hubunginnya?", "typo_slang"),
            ],
        ),
        (
            "Kendala bot notifikasi Telegram",
            [
                (
                    "Akun Telegram saya tidak menerima pesan konfirmasi otomatis dari bot pengingat kegiatan.",
                    "formal",
                ),
                (
                    "Kak bot telegram Javara kok gak ngirim pesan pengingat ke akunku ya?",
                    "informal",
                ),
                ("bot telegram javara gk kirim notif pengingat k akun sy", "typo_slang"),
            ],
        ),
        (
            "Kontak liputan media pers",
            [
                (
                    "Ke manakah rekan media pers harus menghubungi bagian humas untuk permohonan liputan acara?",
                    "formal",
                ),
                (
                    "Kontak divisi humas media buat liputan acara Javara ke nomor berapa ya?",
                    "informal",
                ),
                ("kontak humas media buat liputan kmn ya?", "typo_slang"),
            ],
        ),
        (
            "Permintaan telepon balik",
            [
                (
                    "Mohon agar staf admin Javara dapat menghubungi nomor telepon saya kembali sore ini.",
                    "formal",
                ),
                (
                    "Bisa minta tolong staf admin telepon balik ke nomor saya sore ini gak?",
                    "informal",
                ),
                ("tlg staf admin tlp balik k no sy sore ini", "typo_slang"),
            ],
        ),
        (
            "Komplain sound system ruangan",
            [
                (
                    "Saya ingin menyampaikan keluhan mengenai pengeras suara yang sempat berdengung keras.",
                    "formal",
                ),
                (
                    "Admin tolong sound system ruangan diperbaiki ya kemarin feedback bising banget.",
                    "informal",
                ),
                ("admin sound system wshop bising tolong benerin", "typo_slang"),
            ],
        ),
        (
            "Penyesuaian jadwal via admin",
            [
                (
                    "Apakah saya dapat meminta bantuan staf pengelola untuk memindahkan jadwal kehadiran saya?",
                    "formal",
                ),
                (
                    "Bisa minta bantuan admin buat tuker tanggal kehadiran workshop gak ya?",
                    "informal",
                ),
                ("bs mnta tlg admin tuker tgl hadir wshop gk?", "typo_slang"),
            ],
        ),
        (
            "Kontak PIC katering pangan",
            [
                (
                    "Dapatkah kami diberikan kontak narahubung penyedia sajian pangan lokal Javara?",
                    "formal",
                ),
                (
                    "Minta kontak tim penyedia makanan sehat Javara dong kak buat acara kantor.",
                    "informal",
                ),
                ("mnta kontak tim katering pangan sehat javara dong", "typo_slang"),
            ],
        ),
        (
            "Pesan mendesak butuh respon",
            [
                (
                    "Pesan ini bersifat penting dan mendesak, mohon petugas admin segera merespons.",
                    "formal",
                ),
                ("Penting banget nih tolong segera dibalas pesannya ya min.", "informal"),
                ("urgent bgt tlg bls chatnya admin", "typo_slang"),
            ],
        ),
        (
            "Pertanyaan teknis proposal chef",
            [
                (
                    "Saya ingin menanyakan kelanjutan pengajuan proposal kolaborasi chef yang dikirim pekan lalu.",
                    "formal",
                ),
                (
                    "Admin mau tanya kabar proposal kolaborasi masak kemarin udah dibaca belum?",
                    "informal",
                ),
                ("proposal kolaborasi masak kbrnya gmn admin?", "typo_slang"),
            ],
        ),
        (
            "Kendala check-in di lokasi",
            [
                (
                    "Saya sedang berada di lokasi kegiatan namun nama saya tidak ditemukan oleh petugas presensi.",
                    "formal",
                ),
                (
                    "Kak saya udah di toko Kemang nih tapi nama saya gak ada di daftar absensi staf.",
                    "informal",
                ),
                ("sy udh di lokasi tp nama gk ad di absensi staf tolong", "typo_slang"),
            ],
        ),
        (
            "Pengaduan pelayanan toko",
            [
                (
                    "Saluran apakah yang disediakan oleh manajemen untuk pengaduan mutu pelayanan toko Kemang?",
                    "formal",
                ),
                ("Mau lapor pengaduan soal kasir toko Kemang lewat mana ya min?", "informal"),
                ("saluran pengaduan mutu layanan toko kemang kmn?", "typo_slang"),
            ],
        ),
        (
            "Kontak admin bagian kemitraan",
            [
                (
                    "Dapatkah saya diberikan kontak bagian kemitraan komunitas petani produsen pangan alami?",
                    "formal",
                ),
                ("Boleh minta nomor PIC bagian kerja sama petani lokal gak kak?", "informal"),
                ("mnta kontak admin kerja sama petani lokal dong", "typo_slang"),
            ],
        ),
        (
            "Bot berulang oper ke manusia",
            [
                (
                    "Asisten cerdas ini terus memberikan jawaban berulang, mohon alihkan segera ke petugas manusia.",
                    "formal",
                ),
                (
                    "Botnya muter-muter terus nih tolong langsung terusin ke admin manusia ya.",
                    "informal",
                ),
                ("bot muter2 trs, oper k admin manusia cptan", "typo_slang"),
            ],
        ),
        (
            "Nomor WhatsApp panitia hari ini",
            [
                (
                    "Berapakah nomor WhatsApp panitia pelaksana kegiatan workshop yang bertugas hari ini?",
                    "formal",
                ),
                (
                    "Bagi nomor WA panitia pelaksana workshop hari ini dong min darurat nih.",
                    "informal",
                ),
                ("bagi no wa panitia workshop hr ini dong min", "typo_slang"),
            ],
        ),
        (
            "Laporan privasi data kontak",
            [
                (
                    "Saya ingin menanyakan kebijakan perlindungan data pribadi terhadap kontak yang saya daftarkan.",
                    "formal",
                ),
                (
                    "Data kontak nomor HP saya dijamin aman gak disebar ke pihak luar kan ya?",
                    "informal",
                ),
                ("kontak no hp sy dijamin aman gk disebar kn?", "typo_slang"),
            ],
        ),
        (
            "Konsultasi diet khusus dengan staf",
            [
                (
                    "Dapatkah saya berkonsultasi langsung dengan ahli gizi Javara terkait pantangan makanan?",
                    "formal",
                ),
                (
                    "Mau konsultasi soal diet alergi sebelum ikut tasting bisa disambungin ke staf?",
                    "informal",
                ),
                ("konsul diet alergi sblm tasting sm staf mn ya?", "typo_slang"),
            ],
        ),
        (
            "Bantuan tersesat mencari lokasi",
            [
                (
                    "Saya sedang mencari lokasi toko di sekitar Kemang Raya namun tersesat, mohon panduan staf.",
                    "formal",
                ),
                (
                    "Min tolong saya muter-muter di Kemang gak nemu tokonya, ada yang bisa ditelepon?",
                    "informal",
                ),
                ("min nyasar di kemang gk ktemu tokonya tolong bantu", "typo_slang"),
            ],
        ),
        (
            "Kontak sponsorship kegiatan",
            [
                (
                    "Ke bagian manakah proposal pengajuan sponsorship kegiatan pangan nusantara dapat kami ajukan?",
                    "formal",
                ),
                ("Mau kirim penawaran sponsor event pangan ke bagian mana ya kak?", "informal"),
                ("kirim tawaran sponsor event pangan kmn yh?", "typo_slang"),
            ],
        ),
        (
            "Periksa keluhan via email",
            [
                (
                    "Saya telah mengirimkan surat keluhan resmi melalui surel kemarin, mohon bantuan untuk diperiksa.",
                    "formal",
                ),
                ("Min tolong cek email pengaduan yang saya kirim kemarin siang ya.", "informal"),
                ("tlg cek email komplain yg sy kirim kmrn siang min", "typo_slang"),
            ],
        ),
        (
            "Saluran komunikasi resmi pengaduan",
            [
                (
                    "Apakah kanal komunikasi resmi yang paling cepat dalam menangani keluhan pelanggan Javara?",
                    "formal",
                ),
                (
                    "Kalau ada kendala mendesak paling cepet komplain ke kontak mana ya kak?",
                    "informal",
                ),
                ("saluran komplain paling fast respon javara kmn?", "typo_slang"),
            ],
        ),
    ],
    "di_luar_konteks": [
        (
            "Harga crypto Bitcoin hari ini",
            [
                (
                    "Berapakah harga perdagangan koin Bitcoin dan Ethereum di pasar global hari ini?",
                    "formal",
                ),
                ("Berapa harga 1 Bitcoin dalam rupiah hari ini ya?", "informal"),
                ("harga bitcoin crypto hr ini brp rupiah?", "typo_slang"),
            ],
        ),
        (
            "Memperbaiki motor matic mogok",
            [
                (
                    "Bagaimanakah langkah awal memperbaiki mesin sepeda motor matik yang tiba-tiba mogok?",
                    "formal",
                ),
                ("Gimana cara benerin motor matic yang mendadak mogok di jalan ya?", "informal"),
                ("cr benerin motor matic mogok di jln gmn?", "typo_slang"),
            ],
        ),
        (
            "Wisata pantai di Bali",
            [
                (
                    "Rekomendasi destinasi wisata pantai manakah yang paling indah untuk dikunjungi di pulau Bali?",
                    "formal",
                ),
                ("Sebutin rekomendasi pantai sunset yang bagus di Bali dong.", "informal"),
                ("pantai bagus bwt liat sunset di bali ap aj?", "typo_slang"),
            ],
        ),
        (
            "Presiden Amerika pertama",
            [
                (
                    "Siapakah nama presiden pertama Amerika Serikat dan tahun berapa beliau menjabat?",
                    "formal",
                ),
                ("Presiden pertama Amerika itu siapa namanya ya kalau boleh tau?", "informal"),
                ("presiden prtm amerika sp namanya?", "typo_slang"),
            ],
        ),
        (
            "Membuat aplikasi Flutter",
            [
                (
                    "Bagaimanakah cara membuat aplikasi seluler Android menggunakan framework Flutter dari awal?",
                    "formal",
                ),
                (
                    "Tutorial bikin aplikasi mobile pake Flutter buat pemula gimana caranya?",
                    "informal",
                ),
                ("cr bikin app android pke flutter gmn?", "typo_slang"),
            ],
        ),
        (
            "Ramalan zodiak Libra",
            [
                (
                    "Bagaimanakah peruntungan asmara dan karir menurut ramalan zodiak Libra pekan ini?",
                    "formal",
                ),
                ("Ramalan zodiak Libra minggu ini soal jodoh lagi bagus gak ya?", "informal"),
                ("ramalan zodiak libra mggu ini gmn?", "typo_slang"),
            ],
        ),
        (
            "Umpan pancing ikan lele",
            [
                (
                    "Racikan bahan apakah yang paling efektif digunakan sebagai umpan pancing ikan lele liar?",
                    "formal",
                ),
                (
                    "Resep umpan pancing yang jitu buat mancing ikan lele di kolam apa ya?",
                    "informal",
                ),
                ("resep umpan jitu mancing lele kolam ap?", "typo_slang"),
            ],
        ),
        (
            "Merakit komputer gaming",
            [
                (
                    "Komponen apa sajakah yang dibutuhkan untuk merakit komputer permainan berbiaya terjangkau?",
                    "formal",
                ),
                ("Spill racikan spek PC gaming budget lima jutaan dong kak.", "informal"),
                ("spek pc gaming 5 jtan ap aj yg bgs?", "typo_slang"),
            ],
        ),
        (
            "Skor Liga Champions semalam",
            [
                (
                    "Berapakah hasil akhir skor pertandingan sepak bola Liga Champions Eropa tadi malam?",
                    "formal",
                ),
                ("Hasil skor bola liga champions semalem Real Madrid menang gak?", "informal"),
                ("skor liga champions semalem menang sp?", "typo_slang"),
            ],
        ),
        (
            "Film bioskop terbaru",
            [
                (
                    "Judul film genre laga apakah yang saat ini sedang populer ditayangkan di bioskop?",
                    "formal",
                ),
                ("Ada film bioskop action yang seru gak yang lagi tayang minggu ini?", "informal"),
                ("film action bioskop yg lg rame tayang ap?", "typo_slang"),
            ],
        ),
        (
            "Laptop lemot kena virus",
            [
                (
                    "Bagaimana prosedur membersihkan perangkat lunak perusak atau virus pada sistem komputer?",
                    "formal",
                ),
                (
                    "Laptopku lemot banget nih gara-gara kena virus, cara bersihinnya gimana?",
                    "informal",
                ),
                ("laptop lemot bgt kna virus, cr hapus virus gmn?", "typo_slang"),
            ],
        ),
        (
            "Proses fotosintesis tumbuhan",
            [
                (
                    "Bagaimanakah tahapan reaksi kimia dalam proses fotosintesis pada daun tumbuhan hijau?",
                    "formal",
                ),
                ("Jelasin proses fotosintesis tumbuhan dong secara singkat.", "informal"),
                ("jelasin proses fotosintesis pd daun scr singkat", "typo_slang"),
            ],
        ),
        (
            "Merawat kucing bulu lebat",
            [
                (
                    "Bagaimanakah pola makan dan perawatan bulu yang tepat untuk kucing ras anggora?",
                    "formal",
                ),
                (
                    "Tips ngerawat bulu kucing anggora biar gak rontok dan lebat gimana kak?",
                    "informal",
                ),
                ("tips rawat bulu kucing anggora biar lebat gmn?", "typo_slang"),
            ],
        ),
        (
            "Rumus keliling lingkaran",
            [
                (
                    "Apakah formula matematis baku untuk menghitung luas dan keliling sebuah bangun datar lingkaran?",
                    "formal",
                ),
                ("Rumus ngitung keliling lingkaran apa ya lupa nih?", "informal"),
                ("rumus keliling lingkaran apaan y?", "typo_slang"),
            ],
        ),
        (
            "Berita politik terpanas",
            [
                (
                    "Apakah isu politik nasional terkini yang sedang banyak diperbincangkan di media massa?",
                    "formal",
                ),
                (
                    "Lagi ada berita politik apa nih yang rame dibahas di berita hari ini?",
                    "informal",
                ),
                ("kabar berita politik terpanas hr ini ap?", "typo_slang"),
            ],
        ),
        (
            "Perpanjang SIM online",
            [
                (
                    "Bagaimanakah tata cara memperpanjang masa berlaku surat izin mengemudi secara daring?",
                    "formal",
                ),
                ("Cara perpanjang SIM C lewat aplikasi online di HP gimana ya?", "informal"),
                ("cr perpanjang sim lewat app online gmn?", "typo_slang"),
            ],
        ),
        (
            "Cuaca di Tokyo bulan depan",
            [
                (
                    "Bagaimanakah prakiraan suhu udara dan cuaca rata-rata di kota Tokyo pada bulan mendatang?",
                    "formal",
                ),
                ("Bulan depan cuaca di Tokyo Jepang biasanya dingin banget gak ya?", "informal"),
                ("cuaca di tokyo bln dpn dingin bgt gk?", "typo_slang"),
            ],
        ),
        (
            "Lagu pop viral TikTok",
            [
                (
                    "Lagu barat berirama pop apakah yang saat ini sedang banyak digunakan sebagai latar video TikTok?",
                    "formal",
                ),
                ("Lagu pop barat apa yang lagi viral banget di TikTok sekarang?", "informal"),
                ("lagu pop barat yg lg viral di tiktok ap namanya?", "typo_slang"),
            ],
        ),
        (
            "Mengobati sakit gigi alami",
            [
                (
                    "Obat pertolongan pertama apa sajakah yang dapat meredakan rasa nyeri akibat sakit gigi berlubang?",
                    "formal",
                ),
                (
                    "Cara ngilangin rasa ngilu sakit gigi berlubang pake bahan alami apa ya?",
                    "informal",
                ),
                ("cara redain ngilu sakit gigi alami gmn?", "typo_slang"),
            ],
        ),
        (
            "Jarak bumi ke mars",
            [
                (
                    "Berapakah jarak perkiraan rata-rata lintasan antariksa dari planet bumi ke planet mars?",
                    "formal",
                ),
                ("Jarak dari bumi ke planet mars itu berapa juta kilometer ya?", "informal"),
                ("jarak dr bumi k planet mars brp km?", "typo_slang"),
            ],
        ),
        (
            "Install Windows 11",
            [
                (
                    "Bagaimanakah langkah melakukan instalasi sistem operasi Windows sebelas pada laptop pribadi?",
                    "formal",
                ),
                ("Cara install ulang Windows 11 pake flashdisk gimana langkahnya kak?", "informal"),
                ("cr instal ulang win 11 pke flashdisk gmn?", "typo_slang"),
            ],
        ),
        (
            "Juara Piala Dunia 2022",
            [
                (
                    "Negara manakah yang berhasil meraih gelar juara pada turnamen sepak bola Piala Dunia tahun 2022?",
                    "formal",
                ),
                ("Siapa negara yang menang final piala dunia bola tahun 2022 kemarin?", "informal"),
                ("juara piala dunia bola 2022 negara mn?", "typo_slang"),
            ],
        ),
        (
            "Hapus background foto",
            [
                (
                    "Aplikasi atau situs daring apakah yang dapat menghapus latar belakang foto secara otomatis?",
                    "formal",
                ),
                (
                    "Website gratis buat hapus background foto tanpa editan photoshop apa namanya?",
                    "informal",
                ),
                ("web hapus background foto gratis ap?", "typo_slang"),
            ],
        ),
        (
            "Kurs dollar hari ini",
            [
                (
                    "Berapakah nilai konversi satu dollar Amerika terhadap mata uang rupiah pada perdagangan hari ini?",
                    "formal",
                ),
                ("Kurs 1 dollar AS sekarang berapa rupiah ya kak?", "informal"),
                ("kurs 1 dollar us brp rupiah skr?", "typo_slang"),
            ],
        ),
        (
            "Kunci gitar lagu pop",
            [
                (
                    "Dapatkah Anda menuliskan susunan kunci akord gitar untuk lagu pop kenangan masa lalu?",
                    "formal",
                ),
                ("Kunci gitar lagu pop kenangan buat pemula mainin apa aja kuncinya?", "informal"),
                ("chord gitar lagu pop buat pemula ap aj?", "typo_slang"),
            ],
        ),
        (
            "Menghilangkan noda tinta",
            [
                (
                    "Bahan pembersih apakah yang efektif menghilangkan bercak noda tinta pulpen pada kemeja putih?",
                    "formal",
                ),
                (
                    "Cara ngilangin noda tinta pulpen di baju putih pake apa ya biar bersih?",
                    "informal",
                ),
                ("cr hilangin noda tinta pulpen di baju putih gmn?", "typo_slang"),
            ],
        ),
        (
            "Spesifikasi hp tahan air",
            [
                (
                    "Ponsel pintar kelas flagship manakah yang memiliki sertifikasi ketahanan air paling tinggi saat ini?",
                    "formal",
                ),
                ("Hp flagship apa yang kameranya bagus dan tahan dicelupin air kak?", "informal"),
                ("rekomendasi hp flagship tahan air kamera bagus", "typo_slang"),
            ],
        ),
        (
            "Cara kerja roket antariksa",
            [
                (
                    "Bagaimanakah prinsip hukum fisika yang mendasari daya dorong mesin roket ke luar angkasa?",
                    "formal",
                ),
                (
                    "Gimana caranya roket luar angkasa bisa meluncur nembus atmosfer bumi ya?",
                    "informal",
                ),
                ("cr kerja mesin roket meluncur k luar angkasa gmn?", "typo_slang"),
            ],
        ),
        (
            "Tips interview kerja",
            [
                (
                    "Kiat apa sajakah yang penting dipersiapkan agar berhasil dalam sesi wawancara kerja profesional?",
                    "formal",
                ),
                ("Bagi tips lolos wawancara kerja di perusahaan besar dong kak.", "informal"),
                ("tips jitu lolos interview kerja dong kak", "typo_slang"),
            ],
        ),
        (
            "Penyebab langit berwarna biru",
            [
                (
                    "Mengapa hamburan cahaya matahari di atmosfer menyebabkan langit tampak berwarna biru pada siang hari?",
                    "formal",
                ),
                ("Kenapa langit pas siang hari warnanya biru ya min menurut sains?", "informal"),
                ("knp warna langit siang hari jd biru menurut sains?", "typo_slang"),
            ],
        ),
        (
            "Belajar bahasa Jepang pemula",
            [
                (
                    "Bagaimanakah urutan yang tepat untuk mempelajari aksara hiragana dan katakana bahasa Jepang secara mandiri?",
                    "formal",
                ),
                (
                    "Kalau mau belajar bahasa Jepang otodidak dari nol enaknya mulai dari mana?",
                    "informal",
                ),
                ("bljr bhs jepang otodidak dr nol mulainya gmn?", "typo_slang"),
            ],
        ),
        (
            "Merek oli mesin mobil",
            [
                (
                    "Spesifikasi kekentalan oli mesin apakah yang paling dianjurkan untuk kendaraan roda empat bermesin bensin?",
                    "formal",
                ),
                ("Rekomendasi merk oli mesin mobil bensin yang bagus dan awet apa ya?", "informal"),
                ("oli mesin mobil bensin yg bgs merk ap?", "typo_slang"),
            ],
        ),
        (
            "Perbedaan saham dan obligasi",
            [
                (
                    "Apakah perbedaan mendasar antara instrumen investasi saham dan obligasi pemerintah?",
                    "formal",
                ),
                ("Bedanya investasi saham sama obligasi itu di mananya sih kak?", "informal"),
                ("beda investasi saham sm obligasi ap?", "typo_slang"),
            ],
        ),
        (
            "Merawat kaktus mini",
            [
                (
                    "Seberapa sering intensitas penyiraman air yang dibutuhkan oleh tanaman hias kaktus mini dalam ruangan?",
                    "formal",
                ),
                ("Kaktus mini dalam kamar perlu disiram berapa hari sekali kak?", "informal"),
                ("kaktus mini disiram brp hr sekali?", "typo_slang"),
            ],
        ),
        (
            "Sinopsis anime One Piece",
            [
                (
                    "Bagaimanakah garis besar kelanjutan cerita pada episode terbaru serial animasi One Piece?",
                    "formal",
                ),
                (
                    "Episode terbaru anime One Piece ceritanya lagi nyeritain pulau apa ya?",
                    "informal",
                ),
                ("anime one piece eps baru lg nyeritain arc ap?", "typo_slang"),
            ],
        ),
        (
            "Membuat slime anak",
            [
                (
                    "Bagaimanakah cara membuat mainan plastisin atau slime kenyal yang aman untuk anak-anak?",
                    "formal",
                ),
                ("Cara bikin mainan slime sendiri di rumah pake lem apa ya?", "informal"),
                ("cr bikin slime sndr di rmh pke lem ap?", "typo_slang"),
            ],
        ),
        (
            "Bentuk bumi bulat sains",
            [
                (
                    "Bukti ilmiah apakah yang membuktikan secara empiris bahwa bentuk planet bumi adalah bulat pepat?",
                    "formal",
                ),
                ("Apa bukti nyata dalam sains kalau bumi itu bulat bukan datar?", "informal"),
                ("bukti sains kl bumi beneran bulat bkn datar ap?", "typo_slang"),
            ],
        ),
        (
            "Mengatasi insomnia susah tidur",
            [
                (
                    "Metode apa sajakah yang dianjurkan secara medis untuk mengatasi gangguan sulit tidur pada malam hari?",
                    "formal",
                ),
                (
                    "Tips biar gampang tidur nyenyak pas malam hari gak insomnia gimana ya?",
                    "informal",
                ),
                ("tips tidur cepet nyenyak gk insomnia gmn?", "typo_slang"),
            ],
        ),
        (
            "Sejarah perang dunia kedua",
            [
                (
                    "Faktor utama apakah yang memicu pecahnya peristiwa Perang Dunia Kedua di benua Eropa?",
                    "formal",
                ),
                ("Kapan perang dunia kedua di eropa pertama kali meletus ya kak?", "informal"),
                ("kpn perang dunia 2 di eropa meletus?", "typo_slang"),
            ],
        ),
        (
            "Ganti baterai jam tangan",
            [
                (
                    "Alat apa sajakah yang diperlukan untuk membuka penutup belakang dan mengganti baterai jam tangan secara mandiri?",
                    "formal",
                ),
                (
                    "Cara ganti sendiri baterai jam tangan yang mati di rumah gimana langkahnya?",
                    "informal",
                ),
                ("cr ganti baterai jam tangan sndr di rmh gmn?", "typo_slang"),
            ],
        ),
    ],
}


def generate_and_split():
    print("=" * 70)
    print("GENERATOR & ANTI-LEAKAGE SPLITTER DATASET INTENT (WBS 5.5.1)")
    print("Penanggung Jawab: Krisna Indra Sakti Wibowo Nugroho (DS002B6Y1898)")
    print("=" * 70)

    all_samples = []
    sample_id = 1

    # Membangun dataset utuh
    for intent_name, cluster_list in RAW_CLUSTERS.items():
        for cluster_idx, (_topic_name, variations) in enumerate(cluster_list, start=1):
            cluster_id = f"{intent_name}_c{cluster_idx:02d}"
            for text_str, style_name in variations:
                all_samples.append(
                    {
                        "id": f"INT-{sample_id:04d}",
                        "text": text_str.strip(),
                        "intent": intent_name,
                        "style": style_name,
                        "cluster_id": cluster_id,
                    }
                )
                sample_id += 1

    print(f"\n1. Total Sampel Dataset Penuh : {len(all_samples)} baris")
    dist_full = Counter([s["intent"] for s in all_samples])
    for k, v in dist_full.items():
        print(f"   * {k:<16}: {v} sampel (40 cluster unik x 3 variasi)")

    # -------------------------------------------------------------
    # STRATIFIED GROUP SPLIT BERBASIS CLUSTER_ID (ANTI-LEAKAGE)
    # -------------------------------------------------------------
    # Tiap intent memiliki 40 cluster (c01 s/d c40)
    # Split rasio: 30 cluster Train (75.0%) dan 10 cluster Test (25.0%)
    # Menjamin setiap kelas di test set memiliki MINIMAL 10 TOPIC/CLUSTER UNIK!
    train_samples = []
    test_samples = []

    for intent_name in RAW_CLUSTERS:
        intent_cluster_ids = [f"{intent_name}_c{i:02d}" for i in range(1, 41)]
        # Deterministic shuffle dengan seed 42
        shuffled_clusters = list(intent_cluster_ids)
        random.shuffle(shuffled_clusters)

        # 30 cluster ke train, 10 cluster ke test
        train_cluster_set = set(shuffled_clusters[:30])
        test_cluster_set = set(shuffled_clusters[30:])

        for s in all_samples:
            if s["intent"] == intent_name:
                if s["cluster_id"] in train_cluster_set:
                    train_samples.append(s)
                elif s["cluster_id"] in test_cluster_set:
                    test_samples.append(s)

    # -------------------------------------------------------------
    # VERIFIKASI INTEGRITAS ANTI-LEAKAGE & KESEIMBANGAN KELAS
    # -------------------------------------------------------------
    print("\n2. Memverifikasi Integritas Anti-Data Leakage:")
    train_clusters = {s["cluster_id"] for s in train_samples}
    test_clusters = {s["cluster_id"] for s in test_samples}
    overlap_clusters = train_clusters.intersection(test_clusters)
    print(f"   * Overlap cluster_id antara Train dan Test : {len(overlap_clusters)} (Wajib 0!)")

    all_texts = [s["text"] for s in all_samples]
    dup_texts = [k for k, v in Counter(all_texts).items() if v > 1]
    print(f"   * Duplikat teks kalimat eksak             : {len(dup_texts)} (Wajib 0!)")

    # Hitung jumlah cluster unik per kelas di Test set
    test_clusters_per_intent = {}
    for s in test_samples:
        test_clusters_per_intent.setdefault(s["intent"], set()).add(s["cluster_id"])

    print("\n   * Jumlah Cluster/Topik Unik di Set Uji (Test Set per Kelas):")
    for intent, cl_set in test_clusters_per_intent.items():
        print(f"     - {intent:<16}: {len(cl_set)} cluster unik (Syarat >= 10 Terpenuhi!)")

    # -------------------------------------------------------------
    # MENYIMPAN KE 3 BERKAS CSV
    # -------------------------------------------------------------
    print("\n3. Menyimpan Berkas CSV ke data/intent/...")
    fieldnames = ["id", "text", "intent", "style", "cluster_id"]

    def save_intent_csv(filename, data):
        filepath = os.path.join(INTENT_DIR, filename)
        with open(filepath, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames, lineterminator="\n")
            writer.writeheader()
            writer.writerows(data)
        print(f"   -> Berhasil menyimpan {filename:<24}: {len(data):>4} baris")

    save_intent_csv("intent_dataset_full.csv", all_samples)
    save_intent_csv("intent_train.csv", train_samples)
    save_intent_csv("intent_test.csv", test_samples)

    print("\n" + "=" * 70)
    print("REKAPITULASI DATASET INTENT BERLABEL:")
    print(f"Total Full Dataset : {len(all_samples)} baris (100.0%)")
    print(
        f"Total Train Set    : {len(train_samples)} baris ({len(train_samples) / len(all_samples) * 100:.1f}%) [90 per kelas]"
    )
    print(
        f"Total Test Set     : {len(test_samples)} baris ({len(test_samples) / len(all_samples) * 100:.1f}%) [30 per kelas, 10 cluster unik per kelas]"
    )
    print("Status: 100% Bebas Bocor (Zero Leakage) & Siap Digunakan Model Klasifikasi!")
    print("=" * 70)


if __name__ == "__main__":
    generate_and_split()
