from datetime import datetime, timezone
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app.extensions import db


def utc_now():
    return datetime.now(timezone.utc)


class User(UserMixin, db.Model):
    __tablename__ = "user"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="pembeli")
    nama = db.Column(db.String(120), nullable=False)
    aktif = db.Column(db.Boolean, default=True, nullable=False)
    dibuat = db.Column(db.DateTime, default=utc_now, nullable=False)

    profil_worker = db.relationship(
        "ProfilWorker", backref="user", uselist=False, cascade="all, delete-orphan"
    )
    orders_sebagai_pembeli = db.relationship(
        "Order", foreign_keys="Order.pembeli_id", backref="pembeli", lazy="dynamic"
    )

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    @property
    def is_active(self):
        return self.aktif


class ProfilWorker(db.Model):
    __tablename__ = "profil_worker"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), unique=True, nullable=False)
    bio = db.Column(db.Text, default="", nullable=False)
    kota = db.Column(db.String(80), default="", nullable=False)
    kontak_wa = db.Column(db.String(32), default="", nullable=False)
    kontak_email = db.Column(db.String(120), default="", nullable=False)
    status_ketersediaan = db.Column(db.String(20), default="tersedia", nullable=False)
    terverifikasi = db.Column(db.Boolean, default=False, nullable=False)
    file_sertifikat = db.Column(db.String(255), default="", nullable=False)
    foto = db.Column(db.String(255), default="", nullable=False)

    paket_list = db.relationship("Paket", backref="worker", cascade="all, delete-orphan", lazy="dynamic")
    portofolio_list = db.relationship("Portofolio", backref="worker", cascade="all, delete-orphan", lazy="dynamic")
    orders = db.relationship("Order", foreign_keys="Order.worker_id", backref="worker", lazy="dynamic")

    @property
    def inisial(self):
        parts = (self.user.nama or self.user.username).strip().split()
        if len(parts) >= 2:
            return (parts[0][0] + parts[1][0]).upper()
        return (parts[0][:2]).upper() if parts else "OF"


class Kategori(db.Model):
    __tablename__ = "kategori"

    id = db.Column(db.Integer, primary_key=True)
    nama = db.Column(db.String(80), unique=True, nullable=False)
    ikon = db.Column(db.String(40), default="briefcase", nullable=False)

    paket_list = db.relationship("Paket", backref="kategori", lazy="dynamic")


class Paket(db.Model):
    __tablename__ = "paket"

    id = db.Column(db.Integer, primary_key=True)
    worker_id = db.Column(db.Integer, db.ForeignKey("profil_worker.id"), nullable=False)
    kategori_id = db.Column(db.Integer, db.ForeignKey("kategori.id"), nullable=False)
    judul = db.Column(db.String(140), nullable=False)
    deskripsi = db.Column(db.Text, nullable=False)
    tarif_per_jam = db.Column(db.Integer, default=0, nullable=False)
    tarif_per_hari = db.Column(db.Integer, default=0, nullable=False)
    aktif = db.Column(db.Boolean, default=True, nullable=False)
    disetujui = db.Column(db.Boolean, default=False, nullable=False)

    addon_list = db.relationship("AddOn", backref="paket", cascade="all, delete-orphan", lazy="dynamic")
    orders = db.relationship("Order", backref="paket", lazy="dynamic")


class AddOn(db.Model):
    __tablename__ = "add_on"

    id = db.Column(db.Integer, primary_key=True)
    paket_id = db.Column(db.Integer, db.ForeignKey("paket.id"), nullable=False)
    nama = db.Column(db.String(120), nullable=False)
    harga = db.Column(db.Integer, nullable=False, default=0)


class Portofolio(db.Model):
    __tablename__ = "portofolio"

    id = db.Column(db.Integer, primary_key=True)
    worker_id = db.Column(db.Integer, db.ForeignKey("profil_worker.id"), nullable=False)
    judul = db.Column(db.String(140), nullable=False)
    deskripsi = db.Column(db.Text, default="", nullable=False)
    gambar = db.Column(db.String(255), default="", nullable=False)
    tautan = db.Column(db.String(255), default="", nullable=False)


class Order(db.Model):
    __tablename__ = "order"

    id = db.Column(db.Integer, primary_key=True)
    kode = db.Column(db.String(24), unique=True, nullable=False, index=True)
    pembeli_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=True)
    nama_tamu = db.Column(db.String(120), default="", nullable=False)
    kontak_tamu = db.Column(db.String(120), default="", nullable=False)
    worker_id = db.Column(db.Integer, db.ForeignKey("profil_worker.id"), nullable=False)
    paket_id = db.Column(db.Integer, db.ForeignKey("paket.id"), nullable=False)
    deskripsi_pekerjaan = db.Column(db.Text, nullable=False)
    tanggal_perkiraan = db.Column(db.String(40), default="", nullable=False)
    kontak_pembeli = db.Column(db.String(120), default="", nullable=False)

    # Detailed internal status mapped to 3 buyer-facing groups via status_pembeli.
    status = db.Column(db.String(32), default="pending", nullable=False)
    ringkasan_kebutuhan = db.Column(db.Text, default="", nullable=False)
    link_meeting = db.Column(db.String(255), default="", nullable=False)
    total_biaya = db.Column(db.Integer, default=0, nullable=False)
    tarif_disetujui_pembeli = db.Column(db.Boolean, default=False, nullable=False)
    tarif_disetujui_admin = db.Column(db.Boolean, default=False, nullable=False)
    dibuat = db.Column(db.DateTime, default=utc_now, nullable=False)
    diperbarui = db.Column(db.DateTime, default=utc_now, onupdate=utc_now, nullable=False)

    addon_items = db.relationship("OrderAddOn", backref="order", cascade="all, delete-orphan", lazy="dynamic")
    pembayaran_list = db.relationship("Pembayaran", backref="order", cascade="all, delete-orphan", lazy="dynamic")
    progres_list = db.relationship(
        "UpdateProgres", backref="order", cascade="all, delete-orphan", order_by="UpdateProgres.dibuat.desc()"
    )

    @property
    def nama_pemesan(self):
        if self.pembeli:
            return self.pembeli.nama
        return self.nama_tamu or "Tamu"

    @property
    def status_pembeli(self):
        if self.status == "ditolak":
            return "Ditolak"
        if self.status in ("pending", "diterima", "koordinasi", "menunggu_dp"):
            return "Pending"
        if self.status in ("on_progress", "menunggu_pelunasan"):
            return "On Progress"
        return "Done"

    @property
    def nominal_dp(self):
        return self.total_biaya // 2

    @property
    def nominal_pelunasan(self):
        return self.total_biaya - self.nominal_dp

    @property
    def kontak_worker_terbuka(self):
        # Contacts are revealed only after the worker accepts the order to prevent off-platform bypass.
        return self.status not in ("pending", "ditolak")


class OrderAddOn(db.Model):
    __tablename__ = "order_add_on"

    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey("order.id"), nullable=False)
    addon_id = db.Column(db.Integer, db.ForeignKey("add_on.id"), nullable=True)
    nama_addon = db.Column(db.String(120), nullable=False)
    jumlah = db.Column(db.Integer, default=1, nullable=False)
    harga_saat_ini = db.Column(db.Integer, default=0, nullable=False)


class Pembayaran(db.Model):
    __tablename__ = "pembayaran"

    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey("order.id"), nullable=False)
    jenis = db.Column(db.String(20), nullable=False)
    metode = db.Column(db.String(20), nullable=False)
    jumlah = db.Column(db.Integer, nullable=False)
    bukti = db.Column(db.String(255), default="", nullable=False)
    status_verifikasi = db.Column(db.String(20), default="menunggu", nullable=False)
    catatan_admin = db.Column(db.String(255), default="", nullable=False)
    dibuat = db.Column(db.DateTime, default=utc_now, nullable=False)


class UpdateProgres(db.Model):
    __tablename__ = "update_progres"

    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey("order.id"), nullable=False)
    catatan = db.Column(db.Text, nullable=False)
    foto = db.Column(db.String(255), default="", nullable=False)
    dibuat = db.Column(db.DateTime, default=utc_now, nullable=False)

