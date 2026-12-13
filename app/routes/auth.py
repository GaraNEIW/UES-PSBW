from flask import Blueprint, render_template, redirect, url_for, flash, session, request
from flask_login import login_user, logout_user, current_user
from app.helpers import db
from app.models import User, ProfilWorker

auth_bp = Blueprint("auth", __name__)


def _redirect_by_role(role):
    if role == "admin":
        return redirect(url_for("admin.dashboard"))
    if role == "worker":
        return redirect(url_for("worker.dashboard"))
    return redirect(url_for("public.pesanan_list"))


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return _redirect_by_role(current_user.role)

    if request.method == "POST":
        ident = (request.form.get("identifier") or "").strip()
        password = request.form.get("password") or ""
        user = User.query.filter((User.username == ident) | (User.email == ident)).first()

        if user and user.check_password(password):
            if not user.aktif:
                flash("Akun Anda sedang dinonaktifkan.", "danger")
                return redirect(url_for("auth.login"))
            session.pop("is_guest", None)
            login_user(user)
            flash(f"Selamat datang, {user.nama}.", "success")
            next_url = request.args.get("next")
            if next_url and next_url.startswith("/"):
                return redirect(next_url)
            return _redirect_by_role(user.role)

        flash("Username/email atau kata sandi salah.", "danger")

    return render_template("auth/login.html")


@auth_bp.route("/daftar", methods=["GET", "POST"])
def daftar():
    if current_user.is_authenticated:
        return _redirect_by_role(current_user.role)

    if request.method == "POST":
        nama = (request.form.get("nama") or "").strip()
        username = (request.form.get("username") or "").strip().lower()
        email = (request.form.get("email") or "").strip().lower()
        role = request.form.get("role") or "pembeli"
        password = request.form.get("password") or ""
        konfirmasi = request.form.get("konfirmasi") or ""

        if not nama or len(username) < 3 or "@" not in email:
            flash("Lengkapi nama, username (min. 3 karakter), dan email yang valid.", "danger")
            return render_template("auth/daftar.html")
        if len(password) < 6 or password != konfirmasi:
            flash("Kata sandi minimal 6 karakter dan harus cocok dengan konfirmasi.", "danger")
            return render_template("auth/daftar.html")
        if role not in ("pembeli", "worker"):
            role = "pembeli"
        if User.query.filter((User.username == username) | (User.email == email)).first():
            flash("Username atau email sudah terdaftar.", "danger")
            return render_template("auth/daftar.html")

        user = User(nama=nama, username=username, email=email, role=role, aktif=True)
        user.set_password(password)
        db.session.add(user)
        db.session.flush()

        if role == "worker":
            db.session.add(
                ProfilWorker(
                    user_id=user.id,
                    kontak_email=email,
                    status_ketersediaan="tersedia",
                    terverifikasi=False,
                )
            )

        db.session.commit()
        session.pop("is_guest", None)
        login_user(user)
        if role == "worker":
            flash("Akun worker dibuat. Lengkapi profil untuk verifikasi admin.", "info")
            return redirect(url_for("worker.profil"))
        flash("Pendaftaran berhasil.", "success")
        return redirect(url_for("public.cari"))

    return render_template("auth/daftar.html")


@auth_bp.route("/guest", methods=["GET", "POST"])
def guest():
    if current_user.is_authenticated:
        logout_user()
    session["is_guest"] = True
    flash("Anda masuk sebagai tamu. Simpan kode pesanan untuk memantau progres.", "info")
    return redirect(url_for("public.cari"))


@auth_bp.route("/logout")
def logout():
    logout_user()
    session.pop("is_guest", None)
    flash("Anda telah keluar.", "info")
    return redirect(url_for("public.index"))
