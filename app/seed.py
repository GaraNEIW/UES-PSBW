from app.helpers import db
from app.models import User, ProfilWorker, Kategori, Paket, AddOn, Portofolio


def seed_database():
    if Kategori.query.first() is not None:
        return

    kategori_list = ["Desain Grafis", "Pengembangan Web", "Fotografi & Video", "Guru Panggilan", "Pangkas & Perawatan"]
    kategori_map = {}
    for nama in kategori_list:
        kat = Kategori(nama=nama)
        db.session.add(kat)
        kategori_map[nama] = kat
    db.session.flush()

    admin = User(username="admin", email="admin@ofa.id", role="admin", nama="Admin OFA", aktif=True)
    admin.set_password("admin123")
    pembeli = User(username="budi", email="budi@contoh.id", role="pembeli", nama="Budi Santoso (Demo)", aktif=True)
    pembeli.set_password("pembeli123")
    db.session.add_all([admin, pembeli])

    demo_workers = [
        ("nadia_desain", "nadia@contoh.id", "Nadia Kusuma (Demo)", "Bandung", "Desainer logo, kemasan UMKM, dan konten media sosial.", "6281234567801", "tersedia", True,
         "Desain Grafis", "Desain Identitas Merek UMKM", "Logo utama, palet warna, dan panduan ringkas siap cetak.", 75000, 350000, "File Sumber Vektor (AI/SVG)", 100000,
         "Rebranding Kopi Senja", "Logo dan kemasan kedai kopi lokal."),
        ("rizky_web", "rizky@contoh.id", "Rizky Pratama (Demo)", "Surabaya", "Pengembang website profil usaha dan katalog produk.", "6281234567802", "tersedia", True,
         "Pengembangan Web", "Website Profil Usaha Responsif", "Halaman profil usaha ramah layar ponsel dengan formulir kontak.", 120000, 600000, "Pemasangan Domain & Hosting", 150000,
         "Situs Klinik Gigi Sehat", "Sistem informasi jadwal praktik dan reservasi."),
        ("sari_privat", "sari@contoh.id", "Sari Wulandari (Demo)", "Yogyakarta", "Pengajar privat matematika SMP dan SMA.", "6281234567803", "sibuk", False,
         "Guru Panggilan", "Les Privat Matematika SMP/SMA", "Pertemuan tatap muka atau daring dengan modul latihan soal.", 85000, 240000, "Modul Cetak Latihan Soal", 45000,
         "Persiapan Ujian Akhir SMA", "Pendampingan intensif 8 pertemuan."),
    ]

    for uname, email, nama, kota, bio, wa, status, verified, kat_nama, p_judul, p_desk, jam, hari, a_nama, a_harga, porto_j, porto_d in demo_workers:
        u = User(username=uname, email=email, role="worker", nama=nama, aktif=True)
        u.set_password("worker123")
        db.session.add(u)
        db.session.flush()

        pw = ProfilWorker(user_id=u.id, bio=bio, kota=kota, kontak_wa=wa, kontak_email=email, status_ketersediaan=status, terverifikasi=verified)
        db.session.add(pw)
        db.session.flush()

        pkt = Paket(worker_id=pw.id, kategori_id=kategori_map[kat_nama].id, judul=p_judul, deskripsi=p_desk, tarif_per_jam=jam, tarif_per_hari=hari, aktif=True, disetujui=True)
        db.session.add(pkt)
        db.session.flush()

        db.session.add(AddOn(paket_id=pkt.id, nama=a_nama, harga=a_harga))
        db.session.add(Portofolio(worker_id=pw.id, judul=porto_j, deskripsi=porto_d))

    db.session.commit()
