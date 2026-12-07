from flask import Blueprint, render_template, redirect, url_for, flash, session, request
from flask_login import login_user, logout_user, current_user
from app.extensions import db
from app.models import User, ProfilWorker
from app.forms import LoginForm, RegisterForm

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

    form = LoginForm()
    if form.validate_on_submit():
        ident = form.identifier.data.strip()
        user = User.query.filter((User.username == ident) | (User.email == ident)).first()
        if user and user.check_password(form.password.data):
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

    return render_template("auth/login.html", form=form)


@auth_bp.route("/daftar", methods=["GET", "POST"])
def daftar():
    if current_user.is_authenticated:
        return _redirect_by_role(current_user.role)

    form = RegisterForm()
    if form.validate_on_submit():
        username = form.username.data.strip().lower()
        email = form.email.data.strip().lower()
        if User.query.filter_by(username=username).first():
            flash("Username sudah digunakan.", "danger")
            return render_template("auth/daftar.html", form=form)
        if User.query.filter_by(email=email).first():
            flash("Email sudah terdaftar.", "danger")
            return render_template("auth/daftar.html", form=form)

        user = User(
            nama=form.nama.data.strip(),
            username=username,
            email=email,
            role=form.role.data,
            aktif=True,
        )
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.flush()

        if user.role == "worker":
            profil = ProfilWorker(
                user_id=user.id,
                kontak_email=email,
                status_ketersediaan="tersedia",
                terverifikasi=False,
            )
            db.session.add(profil)

        db.session.commit()
        session.pop("is_guest", None)
        login_user(user)
        if user.role == "worker":
            flash("Akun worker dibuat. Lengkapi profil dan unggah sertifikat untuk verifikasi admin.", "info")
            return redirect(url_for("worker.profil"))
        flash("Pendaftaran berhasil. Anda siap memesan jasa.", "success")
        return redirect(url_for("public.cari"))

    return render_template("auth/daftar.html", form=form)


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

