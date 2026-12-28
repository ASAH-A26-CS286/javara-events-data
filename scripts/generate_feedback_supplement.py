"""Generator data tambahan untuk model sentimen: suplemen latih dan set tantangan.

Dataset utama (`feedback_train.csv`, 320 baris) hampir tidak memuat kata sentimen
sehari-hari ("bagus", "enak", "jelek") maupun negasi yang membalik makna ("tidak
mengecewakan"). Skrip ini menambahkannya tanpa mengubah dataset utama:

- `feedback_train_supplement.csv`: hanya untuk pelatihan. Setiap topik ditulis dua kali,
  positif dan negatif, sehingga topik tidak bisa menjadi petunjuk label. Ditambah pasangan kata sentimen dalam
  bentuk biasa dan dinegasikan ("Sesinya membosankan" / "Sesinya tidak membosankan").
- `feedback_challenge.csv`: hanya untuk evaluasi. Ulasan pendek dan negasi. Jangan dipakai
  melatih, menyetel, atau memilih model.

Seluruh teks sintetis, bukan ulasan peserta Javara.
"""

from __future__ import annotations

import csv
from collections import Counter
from pathlib import Path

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

# Urutan variasi per klaster. Variasi keempat memakai negasi: kata negatif yang dinegasikan
# pada kelas positif ("tidak membosankan") dan sebaliknya ("tidak enak").
VARIATION_STYLES = ("formal", "informal", "typo_slang", "informal")

# (aspek, 4 variasi positif, 4 variasi negatif) untuk satu topik.
Topic = tuple[str, tuple[str, str, str, str], tuple[str, str, str, str]]
TOPICS: list[Topic] = [
    (
        "overall_experience",
        (
            "Secara keseluruhan acara ini bagus.",
            "Acaranya bagus banget!",
            "acranya bgus bgt",
            "Acaranya gak jelek kok, malah di atas dugaan saya.",
        ),
        (
            "Secara keseluruhan acara ini buruk.",
            "Acaranya jelek banget.",
            "acranya jlek bgt",
            "Acaranya gak bagus, di bawah dugaan saya.",
        ),
    ),
    (
        "event_experience",
        (
            "Hidangan yang disajikan enak dan lezat.",
            "Makanannya enak, bumbunya terasa.",
            "mkanannya enk bgt lezat",
            "Masakannya gak hambar sama sekali.",
        ),
        (
            "Hidangan yang disajikan hambar dan dingin.",
            "Makanannya hambar, bumbunya hilang.",
            "mkanannya hambar bgt",
            "Masakannya gak enak sama sekali.",
        ),
    ),
    (
        "event_experience",
        (
            "Minuman racikannya segar dan nikmat.",
            "Minumannya segar, suka banget!",
            "minumannya sgar enk bgt",
            "Minumannya tidak pahit dan tidak bikin enek.",
        ),
        (
            "Minuman racikannya terlalu manis dan membuat mual.",
            "Minumannya aneh, bikin enek.",
            "minumannya kmanisan bkin enek",
            "Minumannya tidak segar dan tidak nikmat.",
        ),
    ),
    (
        "speaker_collaborator",
        (
            "Narasumber menjelaskan dengan jelas dan mudah dipahami.",
            "Pematerinya jelas dan asyik.",
            "pmaterinya jls bgt gmpg dipahami",
            "Cara ngajarnya gak membingungkan.",
        ),
        (
            "Narasumber menjelaskan dengan cara yang membingungkan.",
            "Pematerinya bikin bingung dan kaku.",
            "pmaterinya mbingungin bgt",
            "Cara ngajarnya gak jelas, susah dipahami.",
        ),
    ),
    (
        "venue_facilities",
        (
            "Ruangan acara nyaman dan sejuk.",
            "Tempatnya nyaman, adem lagi.",
            "tmptnya nyamn bgt adem",
            "Ruangannya gak panas dan gak sempit.",
        ),
        (
            "Ruangan acara panas dan sempit.",
            "Tempatnya panas, sumpek lagi.",
            "tmptnya pns bgt sumpek",
            "Ruangannya gak nyaman dan gak adem.",
        ),
    ),
    (
        "event_execution",
        (
            "Acara dimulai dan selesai tepat waktu.",
            "Mulainya tepat waktu, mantap.",
            "mulai tpt wktu mantap",
            "Acaranya gak telat dan gak molor.",
        ),
        (
            "Acara dimulai terlambat dan selesai kemalaman.",
            "Mulainya telat, parah.",
            "mulai tlat parah bgt",
            "Acaranya gak tepat waktu, panitianya santai saja.",
        ),
    ),
    (
        "overall_experience",
        (
            "Harga tiket terjangkau dan sepadan dengan manfaatnya.",
            "Harganya murah buat pengalaman sebagus ini.",
            "hrganya mrh worth it bgt",
            "Tiketnya gak mahal dan gak rugi.",
        ),
        (
            "Harga tiket terlalu mahal dan memberatkan.",
            "Harganya mahal buat pengalaman sejelek ini.",
            "hrganya mhal bgt rugi",
            "Tiketnya gak murah dan gak sepadan.",
        ),
    ),
    (
        "event_execution",
        (
            "Panitia melayani peserta dengan ramah dan sopan.",
            "Panitianya baik dan ramah banget.",
            "panitianya rmh bgt baik2",
            "Panitianya gak jutek, enak diajak ngobrol.",
        ),
        (
            "Panitia melayani peserta dengan kasar dan tidak acuh.",
            "Panitianya jutek dan cuek banget.",
            "panitianya jutek bgt cuek",
            "Panitianya gak ramah, malas diajak ngobrol.",
        ),
    ),
    (
        "material_content",
        (
            "Materi yang diberikan bermanfaat dan mudah diterapkan.",
            "Materinya berguna banget buat saya.",
            "mtrinya brguna bgt",
            "Ilmunya gak sia-sia, langsung saya praktikkan di rumah.",
        ),
        (
            "Materi yang diberikan percuma dan sulit diterapkan.",
            "Materinya sia-sia buat saya.",
            "mtrinya sia2 bgt percuma",
            "Ilmunya gak berguna, gak bisa dipraktikkan di rumah.",
        ),
    ),
    (
        "registration_attendance",
        (
            "Proses pendaftaran mudah dan cepat.",
            "Daftarnya gampang, sebentar beres.",
            "dftrnya gmpang cpt beres",
            "Daftarnya gak ribet dan gak lama.",
        ),
        (
            "Proses pendaftaran rumit dan lambat.",
            "Daftarnya ribet, error terus.",
            "dftrnya ribet lemot error trs",
            "Daftarnya gak gampang dan gak cepat.",
        ),
    ),
    (
        "event_experience",
        (
            "Suasana acara hangat dan menyenangkan.",
            "Suasananya asyik, semua berbaur.",
            "suasananya asik bgt cair",
            "Suasananya gak kaku dan gak canggung.",
        ),
        (
            "Suasana acara kaku dan canggung.",
            "Suasananya garing, semua diam.",
            "suasananya garing bgt kaku",
            "Suasananya gak asyik dan gak hangat.",
        ),
    ),
    (
        "overall_experience",
        (
            "Kualitas produk yang dipamerkan sangat baik.",
            "Produknya keren dan berkualitas.",
            "produknya keren kualitasnya ok",
            "Produknya gak murahan, kelihatan dibuat serius.",
        ),
        (
            "Kualitas produk yang dipamerkan sangat buruk.",
            "Produknya murahan dan asal jadi.",
            "produknya murahan kualitas jlek",
            "Produknya gak berkualitas, kelihatan dibuat asal.",
        ),
    ),
    (
        "event_experience",
        (
            "Kegiatannya seru dan menarik dari awal sampai akhir.",
            "Seru! Waktu tidak terasa.",
            "seru bgt sumpah menarik",
            "Gak bosan sedikit pun selama kelas.",
        ),
        (
            "Kegiatannya membosankan dari awal sampai akhir.",
            "Bosan! Waktu terasa lama.",
            "bosen bgt sumpah ngantuk",
            "Gak seru dan gak menarik selama kelas.",
        ),
    ),
    (
        "overall_experience",
        (
            "Saya ingin mengikuti kegiatan serupa di lain waktu.",
            "Mau ikut lagi kalau ada!",
            "mau ikt lg dong ditunggu",
            "Gak kapok, nanti daftar lagi.",
        ),
        (
            "Saya enggan mengikuti kegiatan serupa di lain waktu.",
            "Kapok ikut acara begini.",
            "kapok bgt cukup skali aja",
            "Gak mau daftar lagi, cukup sekali.",
        ),
    ),
    (
        "overall_experience",
        (
            "Kegiatan ini layak direkomendasikan kepada orang lain.",
            "Rekomendasi banget, wajib coba.",
            "rekomen bgt wajib coba",
            "Gak ragu ngajak saudara ke sini.",
        ),
        (
            "Kegiatan ini sebaiknya dihindari oleh orang lain.",
            "Mending cari acara lain saja.",
            "mending skip aja cari yg lain",
            "Gak rekomendasi, gak usah coba.",
        ),
    ),
    (
        "overall_experience",
        (
            "Saya puas dengan penyelenggaraan kegiatan ini.",
            "Puas banget sama acaranya.",
            "puas bgt sm acranya",
            "Gak kecewa sama sekali ikut kelas ini.",
        ),
        (
            "Saya kecewa dengan penyelenggaraan kegiatan ini.",
            "Kecewa banget sama acaranya.",
            "kcewa bgt sm acranya",
            "Gak puas sama sekali ikut kelas ini.",
        ),
    ),
    (
        "overall_experience",
        (
            "Saya merasa senang dan bahagia setelah kelas selesai.",
            "Senang banget, pulang ketawa terus.",
            "seneng bgt plg happy",
            "Gak ada yang bikin kesal, semuanya lancar.",
        ),
        (
            "Saya merasa kesal dan marah setelah kelas selesai.",
            "Kesal banget, pulang cemberut terus.",
            "kesel bgt plg bete",
            "Gak ada yang bikin senang, semuanya kacau.",
        ),
    ),
    (
        "event_execution",
        (
            "Porsi yang dibagikan cukup banyak dan mengenyangkan.",
            "Porsinya pas, kenyang!",
            "porsinya bnyk kenyang bgt",
            "Porsinya gak pelit, semua kebagian.",
        ),
        (
            "Porsi yang dibagikan sangat sedikit dan tidak mengenyangkan.",
            "Porsinya pelit, masih lapar.",
            "porsinya dikit bgt msh laper",
            "Porsinya gak cukup, banyak yang tidak kebagian.",
        ),
    ),
    (
        "venue_facilities",
        (
            "Area acara bersih dan terawat.",
            "Tempatnya bersih, wangi pula.",
            "tmptnya brsih wangi",
            "Mejanya gak kotor dan gak lengket.",
        ),
        (
            "Area acara kotor dan tidak terawat.",
            "Tempatnya kotor, bau pula.",
            "tmptnya kotor bau bgt",
            "Mejanya gak bersih, lengket semua.",
        ),
    ),
    (
        "event_experience",
        (
            "Sesi praktik menyenangkan dan mudah diikuti.",
            "Praktiknya asyik, semua kebagian giliran.",
            "prakteknya asik gmpang diikutin",
            "Praktiknya gak susah buat pemula.",
        ),
        (
            "Sesi praktik menyusahkan dan sulit diikuti.",
            "Praktiknya kacau, saya tidak dapat giliran.",
            "prakteknya kacau susah diikutin",
            "Praktiknya gak asyik buat pemula.",
        ),
    ),
    (
        "event_execution",
        (
            "Suara mikrofon jelas terdengar di seluruh ruangan.",
            "Suaranya jelas, enak didengar.",
            "suaranya jls enk didenger",
            "Mikrofonnya gak putus-putus dan gak berisik.",
        ),
        (
            "Suara mikrofon pecah dan mengganggu seluruh ruangan.",
            "Suaranya pecah, sakit di telinga.",
            "suaranya pecah berisik ganggu",
            "Mikrofonnya gak jelas, putus-putus terus.",
        ),
    ),
    (
        "venue_facilities",
        (
            "Area parkir luas dan mudah dijangkau.",
            "Parkirnya luas, gampang masuk.",
            "parkirnya luas gmpg",
            "Parkirnya gak susah dan gak mahal.",
        ),
        (
            "Area parkir penuh dan sulit dijangkau.",
            "Parkirnya penuh, muter terus.",
            "parkirnya pnuh susah bgt",
            "Parkirnya gak ada, terpaksa di pinggir jalan.",
        ),
    ),
    (
        "venue_facilities",
        (
            "Lokasi acara strategis dan mudah ditemukan.",
            "Lokasinya enak, dekat stasiun.",
            "lokasinya deket gmpg dicari",
            "Lokasinya gak jauh dan gak bikin nyasar.",
        ),
        (
            "Lokasi acara terpencil dan sulit ditemukan.",
            "Lokasinya jauh, bikin nyasar.",
            "lokasinya jauh bgt nyasar",
            "Lokasinya gak strategis dan gak mudah dicari.",
        ),
    ),
    (
        "venue_facilities",
        (
            "Fasilitas toilet bersih dan airnya lancar.",
            "Toiletnya bersih dan harum.",
            "toiletnya brsih harum",
            "Toiletnya gak bau dan gak antre.",
        ),
        (
            "Fasilitas toilet kotor dan airnya mati.",
            "Toiletnya bau dan becek.",
            "toiletnya bau becek jorok",
            "Toiletnya gak bersih, airnya gak jalan.",
        ),
    ),
    (
        "speaker_collaborator",
        (
            "Juru masak yang diundang hebat dan rendah hati.",
            "Chefnya hebat, sabar banget.",
            "chefnya hebat sabar bgt",
            "Chefnya gak sombong dan gak galak.",
        ),
        (
            "Juru masak yang diundang sombong dan tidak sabar.",
            "Chefnya sombong, galak banget.",
            "chefnya sombong galak bgt",
            "Chefnya gak sabar dan gak mau membantu.",
        ),
    ),
    (
        "event_execution",
        (
            "Durasi kelas sesuai dan tidak melelahkan.",
            "Durasinya pas buat akhir pekan.",
            "durasinya pas gak capek",
            "Durasinya gak kelamaan dan gak kecepatan.",
        ),
        (
            "Durasi kelas terlalu panjang dan melelahkan.",
            "Durasinya kelamaan, capek.",
            "durasinya klamaan capek bgt",
            "Durasinya gak pas, terlalu singkat buat belajar.",
        ),
    ),
    (
        "overall_experience",
        (
            "Bingkisan yang diberikan menarik dan bermanfaat.",
            "Goodie bag-nya keren, isinya banyak.",
            "goodie bagnya keren isinya bnyk",
            "Bingkisannya gak asal, isinya kepakai semua.",
        ),
        (
            "Bingkisan yang diberikan rusak dan mengecewakan.",
            "Goodie bag-nya zonk, isinya brosur.",
            "goodie bagnya zonk isinya brosur doang",
            "Bingkisannya gak menarik, isinya gak kepakai.",
        ),
    ),
    (
        "event_experience",
        (
            "Sesi diskusi hidup dan semua pertanyaan dijawab.",
            "Diskusinya seru, pertanyaanku dijawab tuntas.",
            "diskusinya seru smua dijawab",
            "Pertanyaan peserta gak ada yang diabaikan.",
        ),
        (
            "Sesi diskusi mati dan banyak pertanyaan diabaikan.",
            "Diskusinya payah, pertanyaanku dicuekin.",
            "diskusinya payah dicuekin",
            "Pertanyaan peserta gak ada yang dijawab.",
        ),
    ),
    (
        "material_content",
        (
            "Tampilan slide rapi dan mudah dibaca.",
            "Slidenya bagus, gampang dibaca.",
            "slidenya bgus rapi",
            "Slidenya gak berantakan, urutannya enak.",
        ),
        (
            "Tampilan slide berantakan dan sulit dibaca.",
            "Slidenya jelek, susah dibaca.",
            "slidenya jlek brantakan",
            "Slidenya gak rapi, urutannya kacau.",
        ),
    ),
    (
        "registration_attendance",
        (
            "Antrean masuk tertib dan singkat.",
            "Antrenya cepat, langsung masuk.",
            "antrinya cpt lgsg msk",
            "Gak perlu antre lama di pintu masuk.",
        ),
        (
            "Antrean masuk semrawut dan panjang.",
            "Antrenya lama, kaki pegal.",
            "antrinya lama bgt pegel",
            "Antreannya gak tertib, banyak yang menyerobot.",
        ),
    ),
    (
        "registration_attendance",
        (
            "Pesan pengingat acara membantu saya mengatur jadwal.",
            "Pengingatnya membantu, jadi tidak lupa.",
            "remindernya ngebantu bgt mksh",
            "Pesan pengingatnya gak mengganggu, pas waktunya.",
        ),
        (
            "Pesan pengingat acara mengganggu dan salah jadwal.",
            "Pengingatnya salah tanggal, bikin panik.",
            "remindernya salah tgl bkin panik",
            "Pesan pengingatnya gak membantu, telat datangnya.",
        ),
    ),
    (
        "registration_attendance",
        (
            "Admin menjawab pertanyaan dengan cepat dan sopan.",
            "Adminnya responsif, mantap.",
            "adminnya fast respon mantap",
            "Adminnya gak lama balasnya dan gak judes.",
        ),
        (
            "Admin menjawab pertanyaan dengan lambat dan ketus.",
            "Adminnya judes, payah.",
            "adminnya slow respon payah",
            "Adminnya gak responsif, pesan saya tidak dibalas.",
        ),
    ),
    (
        "overall_experience",
        (
            "Kegiatan ini melebihi harapan saya.",
            "Lebih bagus dari yang saya bayangkan.",
            "lbh bgus dr ekspektasi",
            "Hasilnya gak meleset dari yang dijanjikan.",
        ),
        (
            "Kegiatan ini jauh di bawah harapan saya.",
            "Lebih buruk dari yang saya bayangkan.",
            "jauh dr ekspektasi zonk",
            "Hasilnya gak sesuai dengan yang dijanjikan.",
        ),
    ),
    (
        "overall_experience",
        (
            "Pengalaman ini luar biasa dan patut dikenang.",
            "Pengalaman terbaik saya tahun ini.",
            "pengalaman trbaik thn ini",
            "Pengalaman yang gak akan saya lupakan, indah sekali.",
        ),
        (
            "Pengalaman ini menyebalkan dan ingin saya lupakan.",
            "Pengalaman terburuk saya tahun ini.",
            "pengalaman trburuk thn ini",
            "Pengalaman yang gak mau saya ulangi, kacau sekali.",
        ),
    ),
    (
        "venue_facilities",
        (
            "Dekorasi ruangan indah dan cocok untuk berfoto.",
            "Dekorasinya cantik banget.",
            "dekornya cantik bgt",
            "Dekorasinya gak norak, enak dilihat.",
        ),
        (
            "Dekorasi ruangan kusam dan terkesan asal.",
            "Dekorasinya norak banget.",
            "dekornya norak bgt",
            "Dekorasinya gak cantik, sakit mata lihatnya.",
        ),
    ),
    (
        "venue_facilities",
        (
            "Pencahayaan dan sirkulasi udara di ruangan baik.",
            "Ruangannya terang dan lega.",
            "ruangannya trang lega",
            "Ruangannya gak gelap dan gak pengap.",
        ),
        (
            "Pencahayaan dan sirkulasi udara di ruangan buruk.",
            "Ruangannya gelap dan pengap.",
            "ruangannya glap pengap",
            "Ruangannya gak terang dan gak lega.",
        ),
    ),
    (
        "venue_facilities",
        (
            "Tempat duduk empuk dan jumlahnya mencukupi.",
            "Kursinya empuk, betah duduk lama.",
            "kursinya empuk betah",
            "Kursinya gak keras dan gak rusak.",
        ),
        (
            "Tempat duduk keras dan sebagian rusak.",
            "Kursinya keras, sakit pinggang.",
            "kursinya krs bgt pegel",
            "Kursinya gak empuk dan gak cukup.",
        ),
    ),
    (
        "material_content",
        (
            "Resep yang dibagikan lengkap dan mudah dicoba.",
            "Resepnya gampang, langsung berhasil.",
            "resepnya gmpg lgsg berhasil",
            "Resepnya gak ribet dan gak gagal.",
        ),
        (
            "Resep yang dibagikan salah dan sulit dicoba.",
            "Resepnya ribet, gagal terus.",
            "resepnya ribet gagal trs",
            "Resepnya gak lengkap dan gak berhasil.",
        ),
    ),
    (
        "overall_experience",
        (
            "Penawaran produk seusai kelas menarik dan wajar.",
            "Diskonnya lumayan, saya borong.",
            "diskonnya mantul borong",
            "Penjualnya gak memaksa, belanjanya santai.",
        ),
        (
            "Penawaran produk seusai kelas memaksa dan mengganggu.",
            "Diskonnya bohong, harga dinaikkan.",
            "diskonnya boong males",
            "Penjualnya gak sopan, maksa beli terus.",
        ),
    ),
    (
        "speaker_collaborator",
        (
            "Kisah para petani menyentuh dan menginspirasi.",
            "Cerita petaninya keren, saya terharu.",
            "crita petaninya keren terharu",
            "Cerita petaninya gak ngebosenin.",
        ),
        (
            "Kisah para petani disampaikan datar dan menjemukan.",
            "Cerita petaninya kepanjangan, saya mengantuk.",
            "crita petaninya kpanjangan ngantuk",
            "Cerita petaninya gak menginspirasi.",
        ),
    ),
    (
        "event_experience",
        (
            "Kegiatan ini ramah untuk anak dan keluarga.",
            "Anak saya suka banget, betah.",
            "anakku suka bgt betah",
            "Anak saya gak rewel, asyik ikut praktik.",
        ),
        (
            "Kegiatan ini tidak ramah untuk anak dan keluarga.",
            "Anak saya bosan, minta pulang.",
            "anakku bosen minta plg",
            "Anak saya gak suka, rewel terus.",
        ),
    ),
    (
        "speaker_collaborator",
        (
            "Pembawa acara lucu dan menghidupkan suasana.",
            "MC-nya lucu, ketawa terus.",
            "mcnya lucu bgt ngakak",
            "MC-nya gak garing dan gak bertele-tele.",
        ),
        (
            "Pembawa acara kaku dan bertele-tele.",
            "MC-nya garing, bikin malas.",
            "mcnya garing bgt males",
            "MC-nya gak lucu dan gak jelas.",
        ),
    ),
    (
        "event_execution",
        (
            "Rangkaian acara tersusun rapi dan lancar.",
            "Acaranya rapi, salut sama timnya.",
            "acranya rapi lancar salut",
            "Acaranya gak berantakan walau pesertanya banyak.",
        ),
        (
            "Rangkaian acara berantakan dan tersendat.",
            "Acaranya kacau, timnya bingung sendiri.",
            "acranya kacau brantakan",
            "Acaranya gak rapi dan gak lancar.",
        ),
    ),
    (
        "overall_experience",
        (
            "Saya bersyukur sudah meluangkan waktu untuk hadir.",
            "Untung datang, hari Minggu jadi berarti.",
            "untung dtg gak rugi",
            "Gak menyesal datang jauh-jauh.",
        ),
        (
            "Saya menyesal sudah meluangkan waktu untuk hadir.",
            "Menyesal datang, hari Minggu terbuang.",
            "nyesel dtg buang2 waktu",
            "Gak ada gunanya datang jauh-jauh.",
        ),
    ),
    (
        "event_execution",
        (
            "Pelayanan selama acara baik dan sigap.",
            "Pelayanannya oke, terima kasih ya.",
            "pelayanannya ok mksh ya",
            "Pelayanannya gak lelet dan gak pilih kasih.",
        ),
        (
            "Pelayanan selama acara buruk dan lamban.",
            "Pelayanannya parah, tolong diperbaiki.",
            "pelayanannya parah tlg diperbaiki",
            "Pelayanannya gak oke dan gak sigap.",
        ),
    ),
]

# Kata sentimen dan subjek kalimatnya. Tiap kata ditulis biasa dan dinegasikan, sehingga
# model melihat kedua bentuk dengan label berlawanan.
POSITIVE_WORDS = (
    ("bagus", "Kelasnya"),
    ("enak", "Camilannya"),
    ("lezat", "Sajiannya"),
    ("nikmat", "Jamunya"),
    ("nyaman", "Aulanya"),
    ("ramah", "Stafnya"),
    ("jelas", "Arahannya"),
    ("rapi", "Penataannya"),
    ("bersih", "Dapurnya"),
    ("seru", "Permainannya"),
    ("menarik", "Topiknya"),
    ("menyenangkan", "Sesinya"),
    ("memuaskan", "Hasilnya"),
    ("bermanfaat", "Latihannya"),
    ("berguna", "Tipsnya"),
    ("mudah", "Tekniknya"),
    ("lancar", "Registrasinya"),
    ("lengkap", "Alatnya"),
    ("segar", "Bahannya"),
    ("sopan", "Petugasnya"),
    ("hebat", "Instrukturnya"),
    ("keren", "Konsepnya"),
    ("asyik", "Obrolannya"),
    ("indah", "Tamannya"),
    ("murah", "Biayanya"),
    ("membantu", "Panduannya"),
    ("berkesan", "Penutupannya"),
    ("sepadan", "Biaya kelasnya"),
    ("meriah", "Pembukaannya"),
    ("harum", "Rempahnya"),
)
NEGATIVE_WORDS = (
    ("membosankan", "Sesinya"),
    ("mengecewakan", "Hasilnya"),
    ("menyebalkan", "Permainannya"),
    ("melelahkan", "Kelasnya"),
    ("membingungkan", "Arahannya"),
    ("merugikan", "Biayanya"),
    ("jelek", "Konsepnya"),
    ("buruk", "Penataannya"),
    ("payah", "Instrukturnya"),
    ("parah", "Penutupannya"),
    ("kacau", "Registrasinya"),
    ("berantakan", "Dapurnya"),
    ("ribet", "Tekniknya"),
    ("rumit", "Panduannya"),
    ("sulit", "Latihannya"),
    ("lambat", "Petugasnya"),
    ("telat", "Pembukaannya"),
    ("mahal", "Biaya kelasnya"),
    ("panas", "Aulanya"),
    ("sempit", "Lorongnya"),
    ("kotor", "Alatnya"),
    ("bau", "Bahannya"),
    ("berisik", "Tamannya"),
    ("hambar", "Sajiannya"),
    ("kasar", "Stafnya"),
    ("jutek", "Kasirnya"),
    ("amis", "Camilannya"),
    ("norak", "Hiasannya"),
    ("garing", "Obrolannya"),
    ("kaku", "Topiknya"),
)

# (teks, sentimen, aspek, gaya). Satu baris = satu klaster; tidak ada variasi parafrasa.
CHALLENGE: list[tuple[str, str, str, str]] = [
    ("Mantap!", "positive", "overall_experience", "informal"),
    ("Keren abis", "positive", "overall_experience", "informal"),
    ("Suka deh", "positive", "overall_experience", "informal"),
    ("oke punya", "positive", "overall_experience", "informal"),
    ("Terbaik!", "positive", "overall_experience", "informal"),
    ("Sangat bagus dan informatif", "positive", "material_content", "formal"),
    ("Hebat, lanjutkan!", "positive", "overall_experience", "informal"),
    ("Enak-enak semua cemilannya", "positive", "event_experience", "informal"),
    ("Tehnya wangi dan nikmat sekali", "positive", "event_experience", "formal"),
    ("Kopinya juara", "positive", "event_experience", "informal"),
    ("Kue pandannya lembut, saya sampai nambah", "positive", "event_experience", "informal"),
    ("Nasinya pulen dan harum", "positive", "event_experience", "formal"),
    ("Tidak ada keluhan, semuanya baik", "positive", "overall_experience", "formal"),
    ("Sama sekali tidak membuang waktu", "positive", "overall_experience", "formal"),
    ("Nggak nyangka bakal sebagus ini", "positive", "overall_experience", "informal"),
    ("Ga ada yang kurang, top", "positive", "overall_experience", "informal"),
    ("Tidak rugi bayar tiketnya", "positive", "overall_experience", "informal"),
    ("Chef-nya tidak pelit ilmu", "positive", "speaker_collaborator", "informal"),
    ("Penjelasannya tidak bertele-tele", "positive", "speaker_collaborator", "formal"),
    ("Tempatnya tidak susah dicari", "positive", "venue_facilities", "informal"),
    ("AC-nya dingin, tidak gerah", "positive", "venue_facilities", "informal"),
    ("Antrenya tidak lama kok", "positive", "registration_attendance", "informal"),
    ("Rasanya tidak terlalu manis, pas di lidah", "positive", "event_experience", "informal"),
    ("Saya tidak kecewa sedikit pun", "positive", "overall_experience", "formal"),
    ("ga nyesel jauh2 dr bekasi", "positive", "overall_experience", "typo_slang"),
    ("bgs bgt sih ini", "positive", "overall_experience", "typo_slang"),
    ("mkasih javara, sukses trs", "positive", "overall_experience", "typo_slang"),
    ("pmbicaranya asik jg", "positive", "speaker_collaborator", "typo_slang"),
    ("next event ajak aku lg pls", "positive", "overall_experience", "typo_slang"),
    ("enaaak bangettt sambalnya", "positive", "event_experience", "typo_slang"),
    ("Pembicaranya ramah dan sabar menjawab", "positive", "speaker_collaborator", "formal"),
    ("Ibu narasumbernya baik hati", "positive", "speaker_collaborator", "informal"),
    ("Banyak ilmu baru yang saya dapat", "positive", "material_content", "formal"),
    ("Jadi tahu cara memilih beras yang baik", "positive", "material_content", "informal"),
    ("Modulnya lengkap", "positive", "material_content", "informal"),
    ("Panitia cekatan membantu kami", "positive", "event_execution", "formal"),
    ("Semua berjalan lancar", "positive", "event_execution", "formal"),
    ("Tokonya cantik, betah lama-lama", "positive", "venue_facilities", "informal"),
    ("Ruangannya wangi dan bersih", "positive", "venue_facilities", "informal"),
    ("Pendaftarannya simpel", "positive", "registration_attendance", "informal"),
    ("Kode QR-nya langsung terbaca, praktis", "positive", "registration_attendance", "informal"),
    ("Semoga sering diadakan acara begini", "positive", "overall_experience", "informal"),
    ("Bulan depan saya mau ajak ibu", "positive", "overall_experience", "implicit"),
    ("Sudah tiga kali datang dan selalu betah", "positive", "overall_experience", "implicit"),
    ("Pulangnya saya borong empat botol kecap", "positive", "overall_experience", "implicit"),
    ("Anak saya minta dibuatkan lagi di rumah", "positive", "event_experience", "implicit"),
    ("Bintang lima", "positive", "overall_experience", "informal"),
    ("Pelayanan memuaskan", "positive", "event_execution", "formal"),
    ("Kelasnya menyenangkan", "positive", "event_experience", "informal"),
    ("Cocok buat pemula seperti saya", "positive", "material_content", "informal"),
    ("Payah", "negative", "overall_experience", "informal"),
    ("Zonk", "negative", "overall_experience", "informal"),
    ("Parah sih", "negative", "overall_experience", "informal"),
    ("b aja, malah bikin ngantuk", "negative", "overall_experience", "typo_slang"),
    ("Mengecewakan", "negative", "overall_experience", "informal"),
    ("Sangat buruk dan tidak profesional", "negative", "event_execution", "formal"),
    ("Buang-buang duit", "negative", "overall_experience", "informal"),
    ("Supnya keasinan", "negative", "event_experience", "informal"),
    ("Kopinya basi", "negative", "event_experience", "informal"),
    ("Nasinya keras dan dingin", "negative", "event_experience", "formal"),
    ("Kue-nya alot, saya tidak habiskan", "negative", "event_experience", "informal"),
    ("Tehnya terlalu pahit buat saya", "negative", "event_experience", "informal"),
    ("Tidak ada yang bisa dibanggakan dari acara ini", "negative", "overall_experience", "formal"),
    ("Sama sekali tidak menghibur", "negative", "event_experience", "formal"),
    ("Nggak lagi-lagi deh", "negative", "overall_experience", "informal"),
    ("Ga worth it", "negative", "overall_experience", "informal"),
    ("Tidak sebanding dengan harga tiketnya", "negative", "overall_experience", "formal"),
    ("Chef-nya tidak ramah", "negative", "speaker_collaborator", "informal"),
    ("Penjelasannya tidak nyambung", "negative", "speaker_collaborator", "informal"),
    ("Tempatnya tidak layak", "negative", "venue_facilities", "formal"),
    ("AC-nya mati, gerah", "negative", "venue_facilities", "informal"),
    ("Antrenya tidak masuk akal", "negative", "registration_attendance", "informal"),
    ("Rasanya kurang nendang", "negative", "event_experience", "informal"),
    ("Saya tidak puas dengan kelas ini", "negative", "overall_experience", "formal"),
    ("ga jelas acaranya mau ngapain", "negative", "event_execution", "typo_slang"),
    ("jlek bgt sih ini", "negative", "overall_experience", "typo_slang"),
    ("kpok dtg lg", "negative", "overall_experience", "typo_slang"),
    ("pmbicaranya ngebosenin", "negative", "speaker_collaborator", "typo_slang"),
    ("nunggu lama bgt pdhl udh dtg pagi", "negative", "registration_attendance", "typo_slang"),
    ("paraaah panitianya cuek", "negative", "event_execution", "typo_slang"),
    ("Pembicaranya terburu-buru dan tidak ramah", "negative", "speaker_collaborator", "formal"),
    ("Narasumbernya tidak menguasai topik", "negative", "speaker_collaborator", "formal"),
    ("Tidak ada ilmu baru yang saya dapat", "negative", "material_content", "formal"),
    ("Isinya cuma teori yang bisa dicari di internet", "negative", "material_content", "informal"),
    ("Modulnya tidak dibagikan", "negative", "material_content", "informal"),
    ("Panitia lambat membantu kami", "negative", "event_execution", "formal"),
    ("Semua serba mendadak dan berantakan", "negative", "event_execution", "informal"),
    ("Tokonya sumpek, ingin cepat pulang", "negative", "venue_facilities", "informal"),
    ("Ruangannya bau apek", "negative", "venue_facilities", "informal"),
    ("Pendaftarannya bikin pusing", "negative", "registration_attendance", "informal"),
    ("Kode QR-nya gagal terus", "negative", "registration_attendance", "informal"),
    ("Tolong lebih serius kalau bikin acara", "negative", "overall_experience", "informal"),
    ("Separuh peserta pulang sebelum selesai", "negative", "overall_experience", "implicit"),
    ("Saya makan lagi di warung sebelah setelahnya", "negative", "event_experience", "implicit"),
    ("Sampai rumah saya langsung minta uang kembali", "negative", "overall_experience", "implicit"),
    ("Satu wajan dipakai bergantian dua belas orang", "negative", "event_execution", "implicit"),
    ("Bintang satu", "negative", "overall_experience", "informal"),
    ("Pelayanan mengecewakan", "negative", "event_execution", "formal"),
    ("Kelasnya bikin stres", "negative", "event_experience", "informal"),
    ("Terlalu sulit buat pemula seperti saya", "negative", "material_content", "informal"),
]


def _row(
    row_id: str, text: str, sentiment: str, aspect: str, style: str, cluster: str
) -> dict[str, str]:
    return {
        "feedback_id": row_id,
        "text": text,
        "sentiment": sentiment,
        "source_type": "synthetic",
        "aspect": aspect,
        "style": style,
        "cluster_id": cluster,
    }


def build_supplement() -> list[dict[str, str]]:
    """Baris suplemen latih. ID melanjutkan dataset utama (SFB-0400).

    Versi positif dan negatif satu topik berbagi `cluster_id`, sehingga validasi silang
    per klaster selalu menaruh pasangan itu di fold yang sama.
    """
    rows: list[dict[str, str]] = []
    for sentiment, position in (("positive", 1), ("negative", 2)):
        for number, topic in enumerate(TOPICS, start=1):
            for text, style in zip(topic[position], VARIATION_STYLES, strict=True):
                rows.append(
                    _row(
                        f"SFB-{401 + len(rows):04d}",
                        text,
                        sentiment,
                        topic[0],
                        style,
                        f"sup_c{number:02d}",
                    )
                )
    pairs = (
        ("positive", "negative", POSITIVE_WORDS, "p"),
        ("negative", "positive", NEGATIVE_WORDS, "n"),
    )
    for label, opposite, words, code in pairs:
        for number, (word, subject) in enumerate(words, start=1):
            for text, sentiment, style in (
                (f"{subject} {word}", label, "informal"),
                (f"{subject} tidak {word}", opposite, "formal"),
                (f"{subject} sama sekali gak {word}", opposite, "informal"),
            ):
                rows.append(
                    _row(
                        f"SFB-{401 + len(rows):04d}",
                        text,
                        sentiment,
                        "overall_experience",
                        style,
                        f"sup_{code}{number:02d}",
                    )
                )
    return rows


def build_challenge() -> list[dict[str, str]]:
    """Baris set tantangan (prefix SFC), satu klaster per baris."""
    return [
        _row(f"SFC-{number:04d}", text, sentiment, aspect, style, f"cha_c{number:03d}")
        for number, (text, sentiment, aspect, style) in enumerate(CHALLENGE, start=1)
    ]


def write_csv(path: Path, rows: list[dict[str, str]]) -> None:
    """Tulis CSV UTF-8 tanpa BOM dengan line ending LF konsisten."""
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main() -> int:
    """Tulis kedua CSV dan cetak ringkasan distribusi."""
    SENTIMENT_DIR.mkdir(parents=True, exist_ok=True)
    for name, rows in (
        ("feedback_train_supplement.csv", build_supplement()),
        ("feedback_challenge.csv", build_challenge()),
    ):
        write_csv(SENTIMENT_DIR / name, rows)
        print(
            f"{name}: {len(rows)} baris, "
            f"sentimen {dict(Counter(r['sentiment'] for r in rows))}, "
            f"gaya {dict(Counter(r['style'] for r in rows))}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
