from flask import Blueprint, render_template, redirect, url_for, flash, request, session, abort
from flask_login import current_user
from app.helpers import db, generate_order_code, save_upload
from app.models import Kategori, ProfilWorker, Paket, Order, Pembayaran, User

public_bp = Blueprint("public", __name__)


@public_bp.route("/")
def index():
    kategori_list = Kategori.query.order_by(Kategori.nama.asc()).all()
    worker_list = (
        ProfilWorker.query.join(User)
        .filter(User.aktif.is_(True))
        .order_by(ProfilWorker.terverifikasi.desc(), ProfilWorker.id.desc())
        .limit(6)
        .all()
    )
    paket_terbaru = (
        Paket.query.filter_by(aktif=True, disetujui=True)
        .order_by(Paket.id.desc())
        .limit(6)
        .all()
    )
    return render_template(
        "public/index.html",
        kategori_list=kategori_list,
        worker_list=worker_list,
        paket_terbaru=paket_terbaru,
    )


@public_bp.route("/cari")
def cari():
    q = (request.args.get("q") or "").strip()
    kategori_id = request.args.get("kategori", type=int)
    urut = request.args.get("urut") or "terbaru"

    kategori_list = Kategori.query.order_by(Kategori.nama.asc()).all()
    query = Paket.query.join(ProfilWorker).join(User).filter(Paket.aktif.is_(True), Paket.disetujui.is_(True))
    if kategori_id:
        query = query.filter(Paket.kategori_id == kategori_id)
    if q:
        like_term = f"%{q}%"
        query = query.filter(
            (Paket.judul.ilike(like_term))
            | (Paket.deskripsi.ilike(like_term))
            | (User.nama.ilike(like_term))
            | (ProfilWorker.kota.ilike(like_term))
        )

    if urut == "termurah":
        query = query.order_by(Paket.tarif_per_jam.asc())
    elif urut == "termahal":
        query = query.order_by(Paket.tarif_per_jam.desc())
    else:
        query = query.order_by(Paket.id.desc())

    return render_template(
        "public/cari.html",
        paket_list=query.all(),
        kategori_list=kategori_list,
        q=q,
        kategori_id=kategori_id,
        urut=urut,
    )


@public_bp.route("/w/<username>")
def worker_profil(username):
    user = User.query.filter_by(username=username, role="worker", aktif=True).first_or_404()
    profil = user.profil_worker
    if not profil:
        abort(404)
    paket_list = profil.paket_list.filter_by(aktif=True, disetujui=True).all()
    portofolio_list = profil.portofolio_list.all()
    return render_template(
        "public/worker_profil.html",
        profil=profil,
        paket_list=paket_list,
        portofolio_list=portofolio_list,
    )


@public_bp.route("/paket/<int:paket_id>")
def paket_detail(paket_id):
    paket = Paket.query.filter_by(id=paket_id, aktif=True, disetujui=True).first_or_404()
    addons = paket.addon_list.all()
    return render_template("public/paket_detail.html", paket=paket, addons=addons)


@public_bp.route("/order/<int:paket_id>", methods=["GET", "POST"])
def buat_order(paket_id):
    paket = Paket.query.filter_by(id=paket_id, aktif=True, disetujui=True).first_or_404()

    if request.method == "POST":
        nama = (request.form.get("nama_pemesan") or "").strip()
        kontak = (request.form.get("kontak_pemesan") or "").strip()
        tanggal = (request.form.get("tanggal_perkiraan") or "").strip()
        deskripsi = (request.form.get("deskripsi_pekerjaan") or "").strip()

        if len(nama) < 2 or len(kontak) < 5 or not tanggal or len(deskripsi) < 5:
            flash("Lengkapi nama, kontak aktif, tanggal perkiraan, dan deskripsi pekerjaan.", "danger")
            return render_template("public/order_form.html", paket=paket)

        kode = generate_order_code()
        while Order.query.filter_by(kode=kode).first() is not None:
            kode = generate_order_code()

        order = Order(
            kode=kode,
            pembeli_id=current_user.id if current_user.is_authenticated else None,
            nama_tamu="" if current_user.is_authenticated else nama,
            kontak_tamu="" if current_user.is_authenticated else kontak,
            worker_id=paket.worker_id,
            paket_id=paket.id,
            deskripsi_pekerjaan=deskripsi,
            tanggal_perkiraan=tanggal,
            kontak_pembeli=kontak,
            status="pending",
            total_biaya=paket.tarif_per_hari or paket.tarif_per_jam,
        )
        db.session.add(order)
        db.session.commit()

        if not current_user.is_authenticated:
            guest_orders = session.get("guest_orders", [])
            if kode not in guest_orders:
                guest_orders.insert(0, kode)
                session["guest_orders"] = guest_orders[:10]

        flash(f"Pesanan {kode} berhasil dibuat. Menunggu konfirmasi worker.", "success")
        return redirect(url_for("public.pesanan_detail", kode=kode))

    return render_template("public/order_form.html", paket=paket)


@public_bp.route("/pesanan")
def pesanan_list():
    kode_cari = (request.args.get("kode") or "").strip().upper()
    if kode_cari:
        order = Order.query.filter_by(kode=kode_cari).first()
        if order:
            return redirect(url_for("public.pesanan_detail", kode=kode_cari))
        flash(f"Pesanan dengan kode {kode_cari} tidak ditemukan.", "warning")

    if current_user.is_authenticated:
        if current_user.role == "worker":
            return redirect(url_for("worker.order_list"))
        if current_user.role == "admin":
            return redirect(url_for("admin.order_list"))
        orders = current_user.orders_sebagai_pembeli.order_by(Order.dibuat.desc()).all()
    else:
        guest_codes = session.get("guest_orders", [])
        orders = Order.query.filter(Order.kode.in_(guest_codes)).order_by(Order.dibuat.desc()).all() if guest_codes else []

    return render_template("public/pesanan_list.html", orders=orders, kode_cari=kode_cari)


@public_bp.route("/pesanan/<kode>")
def pesanan_detail(kode):
    order = Order.query.filter_by(kode=kode.upper()).first_or_404()
    pembayaran_list = order.pembayaran_list.order_by(Pembayaran.dibuat.desc()).all()
    dp_terverifikasi = any(p.jenis == "dp" and p.status_verifikasi == "terverifikasi" for p in pembayaran_list)
    return render_template(
        "public/pesanan_detail.html",
        order=order,
        pembayaran_list=pembayaran_list,
        dp_terverifikasi=dp_terverifikasi,
    )


@public_bp.route("/pesanan/<kode>/setujui-biaya", methods=["POST"])
def setujui_biaya(kode):
    order = Order.query.filter_by(kode=kode.upper()).first_or_404()
    if order.status not in ("koordinasi", "menunggu_dp"):
        flash("Pesanan belum berada pada tahap persetujuan biaya.", "warning")
        return redirect(url_for("public.pesanan_detail", kode=order.kode))

    order.tarif_disetujui_pembeli = True
    order.status = "menunggu_dp"
    db.session.commit()
    flash("Total biaya disetujui. Silakan lanjutkan pembayaran DP 50%.", "success")
    return redirect(url_for("public.pesanan_detail", kode=order.kode))


@public_bp.route("/bayar/<kode>", methods=["GET", "POST"])
def bayar(kode):
    order = Order.query.filter_by(kode=kode.upper()).first_or_404()
    if order.status not in ("menunggu_dp", "on_progress", "menunggu_pelunasan"):
        flash("Pembayaran belum tersedia untuk status pesanan saat ini.", "warning")
        return redirect(url_for("public.pesanan_detail", kode=order.kode))

    dp_sudah = order.pembayaran_list.filter_by(jenis="dp", status_verifikasi="terverifikasi").first() is not None
    jenis = "pelunasan" if dp_sudah else "dp"
    jumlah = order.nominal_pelunasan if jenis == "pelunasan" else order.nominal_dp

    if request.method == "POST":
        metode = request.form.get("metode") or "qris"
        bukti_file = request.files.get("bukti")
        bukti_path = save_upload(bukti_file, "bukti")
        if not bukti_path:
            flash("Unggah file bukti pembayaran berformat gambar atau PDF.", "danger")
            return render_template("public/bayar.html", order=order, jenis=jenis, jumlah=jumlah)

        db.session.add(
            Pembayaran(
                order_id=order.id,
                jenis=jenis,
                metode=metode,
                jumlah=jumlah,
                bukti=bukti_path,
                status_verifikasi="menunggu",
            )
        )
        if jenis == "pelunasan":
            order.status = "menunggu_pelunasan"
        db.session.commit()
        flash("Bukti pembayaran terkirim. Menunggu verifikasi admin.", "success")
        return redirect(url_for("public.pesanan_detail", kode=order.kode))

    return render_template("public/bayar.html", order=order, jenis=jenis, jumlah=jumlah)


@public_bp.route("/kontak", methods=["GET", "POST"])
def kontak():
    if request.method == "POST":
        nama = (request.form.get("nama") or "").strip()
        email = (request.form.get("email") or "").strip()
        pesan = (request.form.get("pesan") or "").strip()
        if len(nama) < 2 or "@" not in email or len(pesan) < 5:
            flash("Lengkapi nama, email valid, dan isi pesan.", "danger")
            return render_template("public/kontak.html")
        flash("Pesan Anda telah kami terima.", "success")
        return redirect(url_for("public.kontak"))
    return render_template("public/kontak.html")
