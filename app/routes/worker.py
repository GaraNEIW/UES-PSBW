from flask import Blueprint, render_template, redirect, url_for, flash, request, abort
from flask_login import current_user
from app.helpers import db, role_required, save_upload
from app.models import Kategori, Paket, AddOn, Portofolio, Order, UpdateProgres

worker_bp = Blueprint("worker", __name__, url_prefix="/worker")


def _get_profil():
    if not current_user.profil_worker:
        abort(404)
    return current_user.profil_worker


@worker_bp.route("")
@role_required("worker")
def dashboard():
    profil = _get_profil()
    total_paket = profil.paket_list.count()
    order_pending = profil.orders.filter_by(status="pending").count()
    order_aktif = profil.orders.filter(
        Order.status.in_(["diterima", "koordinasi", "menunggu_dp", "on_progress", "menunggu_pelunasan"])
    ).count()
    order_selesai = profil.orders.filter_by(status="done").count()
    order_terbaru = profil.orders.order_by(Order.dibuat.desc()).limit(5).all()
    return render_template(
        "worker/dashboard.html",
        profil=profil,
        total_paket=total_paket,
        order_pending=order_pending,
        order_aktif=order_aktif,
        order_selesai=order_selesai,
        order_terbaru=order_terbaru,
    )


@worker_bp.route("/profil", methods=["GET", "POST"])
@role_required("worker")
def profil():
    profil_obj = _get_profil()
    if request.method == "POST":
        nama = (request.form.get("nama") or "").strip()
        if len(nama) < 2:
            flash("Nama tampilan minimal 2 karakter.", "danger")
            return render_template("worker/profil.html", profil=profil_obj)

        current_user.nama = nama
        profil_obj.kota = (request.form.get("kota") or "").strip()
        profil_obj.bio = (request.form.get("bio") or "").strip()
        profil_obj.kontak_wa = (request.form.get("kontak_wa") or "").strip()
        profil_obj.kontak_email = (request.form.get("kontak_email") or "").strip()
        status_baru = request.form.get("status_ketersediaan") or "tersedia"
        if status_baru in ("tersedia", "sibuk", "libur"):
            profil_obj.status_ketersediaan = status_baru

        sert_file = request.files.get("sertifikat")
        if sert_file and sert_file.filename:
            sert_path = save_upload(sert_file, "sertifikat")
            if sert_path:
                profil_obj.file_sertifikat = sert_path

        db.session.commit()
        flash("Profil worker diperbarui.", "success")
        return redirect(url_for("worker.profil"))

    return render_template("worker/profil.html", profil=profil_obj)


@worker_bp.route("/portofolio", methods=["GET", "POST"])
@role_required("worker")
def portofolio():
    profil_obj = _get_profil()
    if request.method == "POST":
        judul = (request.form.get("judul") or "").strip()
        deskripsi = (request.form.get("deskripsi") or "").strip()
        tautan = (request.form.get("tautan") or "").strip()
        if len(judul) < 3:
            flash("Judul portofolio minimal 3 karakter.", "danger")
        else:
            gambar_path = save_upload(request.files.get("gambar"), "portofolio")
            db.session.add(
                Portofolio(
                    worker_id=profil_obj.id,
                    judul=judul,
                    deskripsi=deskripsi,
                    tautan=tautan,
                    gambar=gambar_path,
                )
            )
            db.session.commit()
            flash("Karya portofolio ditambahkan.", "success")
            return redirect(url_for("worker.portofolio"))

    items = profil_obj.portofolio_list.order_by(Portofolio.id.desc()).all()
    return render_template("worker/portofolio.html", profil=profil_obj, items=items)


@worker_bp.route("/portofolio/<int:item_id>/hapus", methods=["POST"])
@role_required("worker")
def hapus_portofolio(item_id):
    profil_obj = _get_profil()
    item = Portofolio.query.filter_by(id=item_id, worker_id=profil_obj.id).first_or_404()
    db.session.delete(item)
    db.session.commit()
    flash("Item portofolio dihapus.", "info")
    return redirect(url_for("worker.portofolio"))


@worker_bp.route("/paket", methods=["GET", "POST"])
@role_required("worker")
def paket_list():
    profil_obj = _get_profil()
    kategori_list = Kategori.query.order_by(Kategori.nama.asc()).all()

    if request.method == "POST":
        kategori_id = request.form.get("kategori_id", type=int)
        judul = (request.form.get("judul") or "").strip()
        deskripsi = (request.form.get("deskripsi") or "").strip()
        tarif_jam = request.form.get("tarif_per_jam", type=int) or 0
        tarif_hari = request.form.get("tarif_per_hari", type=int) or 0
        aktif = request.form.get("aktif") == "on"

        if not kategori_id or len(judul) < 4 or len(deskripsi) < 5:
            flash("Lengkapi kategori, judul paket, dan deskripsi.", "danger")
        else:
            db.session.add(
                Paket(
                    worker_id=profil_obj.id,
                    kategori_id=kategori_id,
                    judul=judul,
                    deskripsi=deskripsi,
                    tarif_per_jam=max(0, tarif_jam),
                    tarif_per_hari=max(0, tarif_hari),
                    aktif=aktif,
                    disetujui=False,
                )
            )
            db.session.commit()
            flash("Paket baru disimpan. Menunggu persetujuan admin.", "success")
            return redirect(url_for("worker.paket_list"))

    paket_items = profil_obj.paket_list.order_by(Paket.id.desc()).all()
    return render_template(
        "worker/paket.html",
        profil=profil_obj,
        kategori_list=kategori_list,
        paket_items=paket_items,
    )


@worker_bp.route("/paket/<int:paket_id>/edit", methods=["GET", "POST"])
@role_required("worker")
def edit_paket(paket_id):
    profil_obj = _get_profil()
    paket = Paket.query.filter_by(id=paket_id, worker_id=profil_obj.id).first_or_404()
    kategori_list = Kategori.query.order_by(Kategori.nama.asc()).all()

    if request.method == "POST":
        paket.kategori_id = request.form.get("kategori_id", type=int) or paket.kategori_id
        paket.judul = (request.form.get("judul") or paket.judul).strip()
        paket.deskripsi = (request.form.get("deskripsi") or paket.deskripsi).strip()
        paket.tarif_per_jam = max(0, request.form.get("tarif_per_jam", type=int) or 0)
        paket.tarif_per_hari = max(0, request.form.get("tarif_per_hari", type=int) or 0)
        paket.aktif = request.form.get("aktif") == "on"
        db.session.commit()
        flash("Paket diperbarui.", "success")
        return redirect(url_for("worker.paket_list"))

    return render_template("worker/paket_edit.html", profil=profil_obj, paket=paket, kategori_list=kategori_list)


@worker_bp.route("/paket/<int:paket_id>/hapus", methods=["POST"])
@role_required("worker")
def hapus_paket(paket_id):
    profil_obj = _get_profil()
    paket = Paket.query.filter_by(id=paket_id, worker_id=profil_obj.id).first_or_404()
    if paket.orders.count() > 0:
        paket.aktif = False
        db.session.commit()
        flash("Paket memiliki riwayat pesanan sehingga dinonaktifkan.", "info")
    else:
        db.session.delete(paket)
        db.session.commit()
        flash("Paket dihapus.", "info")
    return redirect(url_for("worker.paket_list"))


@worker_bp.route("/paket/<int:paket_id>/addon", methods=["POST"])
@role_required("worker")
def tambah_addon(paket_id):
    profil_obj = _get_profil()
    paket = Paket.query.filter_by(id=paket_id, worker_id=profil_obj.id).first_or_404()
    nama = (request.form.get("nama") or "").strip()
    harga = request.form.get("harga", type=int) or 0
    if len(nama) >= 2 and harga >= 0:
        db.session.add(AddOn(paket_id=paket.id, nama=nama, harga=harga))
        db.session.commit()
        flash("Add-on ditambahkan.", "success")
    else:
        flash("Data add-on tidak valid.", "danger")
    return redirect(url_for("worker.paket_list"))


@worker_bp.route("/addon/<int:addon_id>/hapus", methods=["POST"])
@role_required("worker")
def hapus_addon(addon_id):
    profil_obj = _get_profil()
    addon = AddOn.query.join(Paket).filter(AddOn.id == addon_id, Paket.worker_id == profil_obj.id).first_or_404()
    db.session.delete(addon)
    db.session.commit()
    flash("Add-on dihapus.", "info")
    return redirect(url_for("worker.paket_list"))


@worker_bp.route("/order")
@role_required("worker")
def order_list():
    profil_obj = _get_profil()
    orders = profil_obj.orders.order_by(Order.dibuat.desc()).all()
    return render_template("worker/order_list.html", profil=profil_obj, orders=orders)


@worker_bp.route("/order/<kode>", methods=["GET", "POST"])
@role_required("worker")
def order_detail(kode):
    profil_obj = _get_profil()
    order = Order.query.filter_by(kode=kode.upper(), worker_id=profil_obj.id).first_or_404()

    if request.method == "POST" and request.form.get("aksi") == "koordinasi":
        ringkasan = (request.form.get("ringkasan_kebutuhan") or "").strip()
        link_meeting = (request.form.get("link_meeting") or "").strip()
        total_biaya = request.form.get("total_biaya", type=int) or 0
        if len(ringkasan) < 5 or total_biaya < 1000:
            flash("Isi ringkasan koordinasi dan total biaya minimal Rp 1.000.", "danger")
        else:
            order.ringkasan_kebutuhan = ringkasan
            order.link_meeting = link_meeting
            order.total_biaya = total_biaya
            order.status = "koordinasi"
            order.tarif_disetujui_pembeli = False
            db.session.commit()
            flash("Hasil koordinasi disimpan. Menunggu persetujuan biaya dari pembeli.", "success")
            return redirect(url_for("worker.order_detail", kode=order.kode))

    return render_template("worker/order_detail.html", profil=profil_obj, order=order)


@worker_bp.route("/order/<kode>/keputusan", methods=["POST"])
@role_required("worker")
def order_keputusan(kode):
    profil_obj = _get_profil()
    order = Order.query.filter_by(kode=kode.upper(), worker_id=profil_obj.id).first_or_404()
    if order.status != "pending":
        flash("Pesanan sudah diproses.", "warning")
        return redirect(url_for("worker.order_detail", kode=order.kode))

    keputusan = request.form.get("keputusan")
    if keputusan == "terima":
        order.status = "diterima"
        flash("Pesanan diterima. Silakan koordinasi jadwal dengan pembeli.", "success")
    elif keputusan == "tolak":
        order.status = "ditolak"
        flash("Pesanan ditolak.", "info")
    db.session.commit()
    return redirect(url_for("worker.order_detail", kode=order.kode))


@worker_bp.route("/order/<kode>/progres", methods=["POST"])
@role_required("worker")
def order_progres(kode):
    profil_obj = _get_profil()
    order = Order.query.filter_by(kode=kode.upper(), worker_id=profil_obj.id).first_or_404()
    catatan = (request.form.get("catatan") or "").strip()
    if len(catatan) < 5:
        flash("Catatan progres minimal 5 karakter.", "danger")
        return redirect(url_for("worker.order_detail", kode=order.kode))

    foto_path = save_upload(request.files.get("foto"), "progres")
    db.session.add(UpdateProgres(order_id=order.id, catatan=catatan, foto=foto_path))
    db.session.commit()
    flash("Update progres dikirim ke pembeli.", "success")
    return redirect(url_for("worker.order_detail", kode=order.kode))
