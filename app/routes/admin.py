from flask import Blueprint, render_template, redirect, url_for, flash, request
from app.extensions import db
from app.decorators import role_required
from app.models import ProfilWorker, Paket, Order, Pembayaran

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.route("")
@role_required("admin")
def dashboard():
    worker_menunggu = ProfilWorker.query.filter_by(terverifikasi=False).count()
    paket_menunggu = Paket.query.filter_by(disetujui=False).count()
    bayar_menunggu = Pembayaran.query.filter_by(status_verifikasi="menunggu").count()
    order_aktif = Order.query.filter(Order.status.notin_(["done", "ditolak"])).count()
    pembayaran_terbaru = Pembayaran.query.order_by(Pembayaran.dibuat.desc()).limit(5).all()
    return render_template(
        "admin/dashboard.html",
        worker_menunggu=worker_menunggu,
        paket_menunggu=paket_menunggu,
        bayar_menunggu=bayar_menunggu,
        order_aktif=order_aktif,
        pembayaran_terbaru=pembayaran_terbaru,
    )


@admin_bp.route("/worker")
@role_required("admin")
def worker_list():
    workers = ProfilWorker.query.order_by(ProfilWorker.terverifikasi.asc(), ProfilWorker.id.desc()).all()
    return render_template("admin/worker.html", workers=workers)


@admin_bp.route("/worker/<int:worker_id>/verifikasi", methods=["POST"])
@role_required("admin")
def verifikasi_worker(worker_id):
    profil = ProfilWorker.query.get_or_404(worker_id)
    aksi = request.form.get("aksi")
    if aksi == "setujui":
        profil.terverifikasi = True
        flash(f"Worker {profil.user.nama} terverifikasi.", "success")
    else:
        profil.terverifikasi = False
        flash(f"Verifikasi {profil.user.nama} dicabut.", "info")
    db.session.commit()
    return redirect(url_for("admin.worker_list"))


@admin_bp.route("/paket")
@role_required("admin")
def paket_list():
    paket_items = Paket.query.order_by(Paket.disetujui.asc(), Paket.id.desc()).all()
    return render_template("admin/paket.html", paket_items=paket_items)


@admin_bp.route("/paket/<int:paket_id>/setujui", methods=["POST"])
@role_required("admin")
def setujui_paket(paket_id):
    paket = Paket.query.get_or_404(paket_id)
    aksi = request.form.get("aksi")
    if aksi == "setujui":
        paket.disetujui = True
        flash(f"Paket '{paket.judul}' disetujui.", "success")
    else:
        paket.disetujui = False
        flash(f"Persetujuan paket '{paket.judul}' dibatalkan.", "info")
    db.session.commit()
    return redirect(url_for("admin.paket_list"))


@admin_bp.route("/order")
@role_required("admin")
def order_list():
    orders = Order.query.order_by(Order.dibuat.desc()).all()
    return render_template("admin/order.html", orders=orders)


@admin_bp.route("/order/<kode>/setujui-tarif", methods=["POST"])
@role_required("admin")
def setujui_tarif(kode):
    order = Order.query.filter_by(kode=kode.upper()).first_or_404()
    order.tarif_disetujui_admin = True
    if order.tarif_disetujui_pembeli and order.status == "koordinasi":
        order.status = "menunggu_dp"
    db.session.commit()
    flash(f"Tarif pesanan {order.kode} disetujui admin.", "success")
    return redirect(url_for("admin.order_list"))


@admin_bp.route("/pembayaran")
@role_required("admin")
def pembayaran_list():
    pembayaran_items = Pembayaran.query.order_by(Pembayaran.dibuat.desc()).all()
    return render_template("admin/pembayaran.html", pembayaran_items=pembayaran_items)


@admin_bp.route("/pembayaran/<int:bayar_id>/verifikasi", methods=["POST"])
@role_required("admin")
def verifikasi_pembayaran(bayar_id):
    bayar = Pembayaran.query.get_or_404(bayar_id)
    aksi = request.form.get("aksi")
    order = bayar.order
    if aksi == "setujui":
        bayar.status_verifikasi = "terverifikasi"
        if bayar.jenis == "dp":
            order.status = "on_progress"
            flash(f"DP {order.kode} terverifikasi. Status pesanan menjadi On Progress.", "success")
        else:
            order.status = "done"
            flash(f"Pelunasan {order.kode} terverifikasi. Status Done, dana diteruskan ke worker.", "success")
    else:
        bayar.status_verifikasi = "ditolak"
        flash(f"Pembayaran {order.kode} ditolak.", "warning")
    db.session.commit()
    return redirect(url_for("admin.pembayaran_list"))

