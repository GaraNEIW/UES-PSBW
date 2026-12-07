from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed
from wtforms import (
    StringField,
    PasswordField,
    TextAreaField,
    SelectField,
    IntegerField,
    BooleanField,
)
from wtforms.validators import DataRequired, Email, Length, EqualTo, NumberRange, Optional


class LoginForm(FlaskForm):
    identifier = StringField("Username atau Email", validators=[DataRequired(), Length(max=120)])
    password = PasswordField("Kata Sandi", validators=[DataRequired()])


class RegisterForm(FlaskForm):
    nama = StringField("Nama Lengkap", validators=[DataRequired(), Length(min=2, max=120)])
    username = StringField("Username", validators=[DataRequired(), Length(min=3, max=64)])
    email = StringField("Email", validators=[DataRequired(), Email(), Length(max=120)])
    role = SelectField(
        "Daftar Sebagai",
        choices=[("pembeli", "Pembeli Jasa"), ("worker", "Worker (Penyedia Jasa)")],
        validators=[DataRequired()],
    )
    password = PasswordField("Kata Sandi", validators=[DataRequired(), Length(min=6, max=128)])
    konfirmasi = PasswordField(
        "Ulangi Kata Sandi",
        validators=[DataRequired(), EqualTo("password", message="Kata sandi tidak cocok.")],
    )


class OrderForm(FlaskForm):
    nama_pemesan = StringField("Nama Pemesan", validators=[DataRequired(), Length(min=2, max=120)])
    kontak_pemesan = StringField("Nomor WA / Email Aktif", validators=[DataRequired(), Length(min=5, max=120)])
    tanggal_perkiraan = StringField("Tanggal Perkiraan", validators=[DataRequired(), Length(max=40)])
    deskripsi_pekerjaan = TextAreaField("Gambaran Besar Pekerjaan", validators=[DataRequired(), Length(min=10, max=2000)])


class KoordinasiForm(FlaskForm):
    ringkasan_kebutuhan = TextAreaField("Ringkasan Hasil Koordinasi", validators=[DataRequired(), Length(min=5, max=2000)])
    link_meeting = StringField("Link Meeting (Opsional)", validators=[Optional(), Length(max=255)])
    total_biaya = IntegerField("Total Biaya Akhir (Rp)", validators=[DataRequired(), NumberRange(min=1000)])


class PembayaranForm(FlaskForm):
    metode = SelectField(
        "Metode Pembayaran",
        choices=[("qris", "QRIS OFA (Simulasi)"), ("transfer", "Transfer Bank BCA / Mandiri (Simulasi)")],
        validators=[DataRequired()],
    )
    bukti = FileField(
        "Unggah Bukti Pembayaran",
        validators=[DataRequired(), FileAllowed(["png", "jpg", "jpeg", "webp", "pdf"], "Format harus gambar atau PDF.")],
    )


class ProfilWorkerForm(FlaskForm):
    nama = StringField("Nama Tampilan", validators=[DataRequired(), Length(min=2, max=120)])
    kota = StringField("Kota Domisili", validators=[DataRequired(), Length(max=80)])
    bio = TextAreaField("Bio Singkat", validators=[DataRequired(), Length(max=600)])
    kontak_wa = StringField("Nomor WhatsApp", validators=[DataRequired(), Length(max=32)])
    kontak_email = StringField("Email Kontak", validators=[DataRequired(), Email(), Length(max=120)])
    status_ketersediaan = SelectField(
        "Status Ketersediaan",
        choices=[("tersedia", "Tersedia"), ("sibuk", "Sibuk"), ("libur", "Libur")],
        validators=[DataRequired()],
    )
    sertifikat = FileField(
        "Unggah Sertifikat Keahlian (Opsional)",
        validators=[Optional(), FileAllowed(["png", "jpg", "jpeg", "webp", "pdf"], "Format harus gambar atau PDF.")],
    )


class PaketForm(FlaskForm):
    kategori_id = SelectField("Kategori", coerce=int, validators=[DataRequired()])
    judul = StringField("Judul Paket", validators=[DataRequired(), Length(min=4, max=140)])
    deskripsi = TextAreaField("Deskripsi Paket", validators=[DataRequired(), Length(min=10, max=2000)])
    tarif_per_jam = IntegerField("Tarif per Jam (Rp)", validators=[DataRequired(), NumberRange(min=0)])
    tarif_per_hari = IntegerField("Tarif per Hari (Rp)", validators=[DataRequired(), NumberRange(min=0)])
    aktif = BooleanField("Paket Aktif", default=True)


class AddOnForm(FlaskForm):
    nama = StringField("Nama Add-On", validators=[DataRequired(), Length(min=2, max=120)])
    harga = IntegerField("Harga Tambahan (Rp)", validators=[DataRequired(), NumberRange(min=0)])


class PortofolioForm(FlaskForm):
    judul = StringField("Judul Karya", validators=[DataRequired(), Length(min=3, max=140)])
    deskripsi = TextAreaField("Deskripsi Singkat", validators=[DataRequired(), Length(max=600)])
    tautan = StringField("Tautan Eksternal (Opsional)", validators=[Optional(), Length(max=255)])
    gambar = FileField(
        "Gambar Portofolio (Opsional)",
        validators=[Optional(), FileAllowed(["png", "jpg", "jpeg", "webp"], "Format harus gambar.")],
    )


class ProgresForm(FlaskForm):
    catatan = TextAreaField("Catatan Progres", validators=[DataRequired(), Length(min=5, max=1500)])
    foto = FileField(
        "Foto Progres (Opsional)",
        validators=[Optional(), FileAllowed(["png", "jpg", "jpeg", "webp"], "Format harus gambar.")],
    )


class KontakForm(FlaskForm):
    nama = StringField("Nama Anda", validators=[DataRequired(), Length(min=2, max=120)])
    email = StringField("Email", validators=[DataRequired(), Email(), Length(max=120)])
    pesan = TextAreaField("Pesan", validators=[DataRequired(), Length(min=10, max=2000)])

