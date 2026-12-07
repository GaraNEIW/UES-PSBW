from app.extensions import db
from app.models import User, ProfilWorker, Kategori, Paket, AddOn, Portofolio


def seed_database():
    if Kategori.query.first() is not None:
        return

    kategori_data = [
        ("Desain Grafis", "palette"),
        ("Pengembangan Web", "code"),
        ("Fotografi & Video", "camera"),
        ("Guru Panggilan", "book"),
        ("Pangkas & Perawatan", "scissors"),
        ("Penulisan & Terjemahan", "pen"),
    ]
    kategori_map = {}
    for nama, ikon in kategori_data:
        kat = Kategori(nama=nama, ikon=ikon)
        db.session.add(kat)
        kategori_map[nama] = kat
    db.session.flush()

    admin = User(
        username="admin",
        email="admin@ofa.id",
        role="admin",
        nama="Admin OFA",
        aktif=True,
    )
    admin.set_password("admin123")
    db.session.add(admin)

    pembeli = User(
        username="budi",
        email="budi@contoh.id",
        role="pembeli",
        nama="Budi Santoso (Demo)",
        aktif=True,
    )
    pembeli.set_password("pembeli123")
    db.session.add(pembeli)

    worker_specs = [
        {
            "username": "nadia_desain",
            "email": "nadia@contoh.id",
            "nama": "Nadia Kusuma (Demo)",
            "kota": "Bandung",
            "bio": "Desainer identitas merek, kemasan UMKM, dan materi media sosial.",
            "wa": "6281234567801",
            "status": "tersedia",
            "terverifikasi": True,
            "paket": [
                {
                    "kategori": "Desain Grafis",
                    "judul": "Desain Identitas Merek UMKM",
                    "deskripsi": "Pembuatan logo utama, palet warna, dan panduan penggunaan ringkas siap cetak.",
                    "jam": 75000,
                    "hari": 350000,
                    "disetujui": True,
                    "addons": [
                        ("File Sumber Vektor (AI/SVG)", 100000),
                        ("Desain Kartu Nama & Kop Surat", 125000),
                    ],
                },
                {
                    "kategori": "Desain Grafis",
                    "judul": "Paket Konten Feed Instagram (10 Slide)",
                    "deskripsi": "Desain konten promosi produk yang konsisten dan siap unggah.",
                    "jam": 60000,
                    "hari": 250000,
                    "disetujui": True,
                    "addons": [("Revisi Tambahan (2x)", 50000)],
                },
            ],
            "portofolio": [
                ("Rebranding Kopi Senja", "Logo, gelas kemasan, dan menu kedai kopi lokal."),
                ("Katalog Produk Tenun Nusantara", "Layout katalog digital 24 halaman."),
            ],
        },
        {
            "username": "rizky_web",
            "email": "rizky@contoh.id",
            "nama": "Rizky Pratama (Demo)",
            "kota": "Surabaya",
            "bio": "Pengembang website profil usaha, toko katalog, dan integrasi formulir.",
            "wa": "6281234567802",
            "status": "tersedia",
            "terverifikasi": True,
            "paket": [
                {
                    "kategori": "Pengembangan Web",
                    "judul": "Website Profil Usaha Responsif",
                    "deskripsi": "Halaman profil usaha hingga 5 bagian, ramah layar ponsel, dan formulir kontak.",
                    "jam": 120000,
                    "hari": 600000,
                    "disetujui": True,
                    "addons": [
                        ("Pemasangan Domain & Hosting", 150000),
                        ("Halaman Katalog Produk", 250000),
                    ],
                }
            ],
            "portofolio": [
                ("Situs Klinik Gigi Sehat", "Sistem informasi jadwal praktik dan reservasi."),
            ],
        },
        {
            "username": "sari_privat",
            "email": "sari@contoh.id",
            "nama": "Sari Wulandari (Demo)",
            "kota": "Yogyakarta",
            "bio": "Pengajar privat matematika dan bahasa Inggris untuk tingkat SMP dan SMA.",
            "wa": "6281234567803",
            "status": "sibuk",
            "terverifikasi": True,
            "paket": [
                {
                    "kategori": "Guru Panggilan",
                    "judul": "Les Privat Matematika SMP/SMA",
                    "deskripsi": "Pertemuan tatap muka atau daring dengan modul latihan soal terstruktur.",
                    "jam": 85000,
                    "hari": 240000,
                    "disetujui": True,
                    "addons": [("Modul Cetak Latihan Soal", 45000)],
                }
            ],
            "portofolio": [
                ("Program Persiapan Ujian Akhir SMA", "Pendampingan intensif 8 pertemuan."),
            ],
        },
        {
            "username": "dimas_foto",
            "email": "dimas@contoh.id",
            "nama": "Dimas Saputra (Demo)",
            "kota": "Jakarta",
            "bio": "Fotografer produk katalog makanan, fesyen, dan dokumentasi acara.",
            "wa": "6281234567804",
            "status": "tersedia",
            "terverifikasi": False,
            "paket": [
                {
                    "kategori": "Fotografi & Video",
                    "judul": "Foto Produk Katalog (15 Foto)",
                    "deskripsi": "Pemotretan studio mini dengan pencahayaan bersih dan olah warna.",
                    "jam": 150000,
                    "hari": 700000,
                    "disetujui": True,
                    "addons": [("Sewa Properti Latar Tambahan", 120000)],
                }
            ],
            "portofolio": [
                ("Katalog Menu Restoran Rasa", "20 foto hidangan utama untuk buku menu."),
            ],
        },
    ]

    for spec in worker_specs:
        user = User(
            username=spec["username"],
            email=spec["email"],
            role="worker",
            nama=spec["nama"],
            aktif=True,
        )
        user.set_password("worker123")
        db.session.add(user)
        db.session.flush()

        profil = ProfilWorker(
            user_id=user.id,
            bio=spec["bio"],
            kota=spec["kota"],
            kontak_wa=spec["wa"],
            kontak_email=spec["email"],
            status_ketersediaan=spec["status"],
            terverifikasi=spec["terverifikasi"],
        )
        db.session.add(profil)
        db.session.flush()

        for p_spec in spec["paket"]:
            paket = Paket(
                worker_id=profil.id,
                kategori_id=kategori_map[p_spec["kategori"]].id,
                judul=p_spec["judul"],
                deskripsi=p_spec["deskripsi"],
                tarif_per_jam=p_spec["jam"],
                tarif_per_hari=p_spec["hari"],
                aktif=True,
                disetujui=p_spec["disetujui"],
            )
            db.session.add(paket)
            db.session.flush()
            for a_nama, a_harga in p_spec["addons"]:
                db.session.add(AddOn(paket_id=paket.id, nama=a_nama, harga=a_harga))

        for judul_porto, desk_porto in spec["portofolio"]:
            db.session.add(
                Portofolio(
                    worker_id=profil.id,
                    judul=judul_porto,
                    deskripsi=desk_porto,
                )
            )

    db.session.commit()

