from flask import Blueprint, render_template, redirect, url_for, flash, request, abort
from flask_login import current_user
from app.extensions import db
from app.decorators import role_required
from app.models import Kategori, Paket, AddOn, Portofolio, Order, UpdateProgres
from app.forms import ProfilWorkerForm, PaketForm, AddOnForm, PortofolioForm, KoordinasiForm, ProgresForm
from app.utils import save_upload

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
    order_aktif = profil.orders.filter(Order.status.in_(["diterima", "koordinasi", "menunggu_dp", "on_progress", "menunggu_pelunasan"])).count()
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
    form = ProfilWorkerForm(obj=profil_obj)
    if request.method == "GET":
        form.nama.data = current_user.nama

    if form.validate_on_submit():
        current_user.nama = form.nama.data.strip()
        profil_obj.kota = form.kota.data.strip()
        profil_obj.bio = form.bio.data.strip()
        profil_obj.kontak_wa = form.kontak_wa.data.strip()
        profil_obj.kontak_email = form.kontak_email.data.strip()
        profil_obj.status_ketersediaan = form.status_ketersediaan.data

        if form.sertifikat.data:
            sert_path = save_upload(form.sertifikat.data, "sertifikat")
            if sert_path:
                profil_obj.file_sertifikat = sert_path

        db.session.commit()
        flash("Profil worker berhasil diperbarui.", "success")
        return redirect(url_for("worker.profil"))

    return render_template("worker/profil.html", profil=profil_obj, form=form)


@worker_bp.route("/portofolio", methods=["GET", "POST"])
@role_required("worker")
def portofolio():
    profil_obj = _get_profil()
    form = PortofolioForm()
    if form.validate_on_submit():
        gambar_path = save_upload(form.gambar.data, "portofolio") if form.gambar.data else ""
        item = Portofolio(
            worker_id=profil_obj.id,
            judul=form.judul.data.strip(),
            deskripsi=form.deskripsi.data.strip(),
            tautan=(form.tautan.data or "").strip(),
            gambar=gambar_path,
        )
        db.session.add(item)
        db.session.commit()
        flash("Karya portofolio ditambahkan.", "success")
        return redirect(url_for("worker.portofolio"))

    items = profil_obj.portofolio_list.order_by(Portofolio.id.desc()).all()
    return render_template("worker/portofolio.html", profil=profil_obj, form=form, items=items)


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
    form = PaketForm()
    form.kategori_id.choices = [(k.id, k.nama) for k in Kategori.query.order_by(Kategori.nama.asc()).all()]

    if form.validate_on_submit():
        paket = Paket(
            worker_id=profil_obj.id,
            kategori_id=form.kategori_id.data,
            judul=form.judul.data.strip(),
            deskripsi=form.deskripsi.data.strip(),
            tarif_per_jam=form.tarif_per_jam.data,
            tarif_per_hari=form.tarif_per_hari.data,
            aktif=form.aktif.data,
            disetujui=False,
        )
        db.session.add(paket)
        db.session.commit()
        flash("Paket baru disimpan. Menunggu persetujuan admin sebelum tampil di katalog.", "success")
        return redirect(url_for("worker.paket_list"))

    paket_items = profil_obj.paket_list.order_by(Paket.id.desc()).all()
    addon_form = AddOnForm()
    return render_template("worker/paket.html", profil=profil_obj, form=form, addon_form=addon_form, paket_items=paket_items)


@worker_bp.route("/paket/<int:paket_id>/edit", methods=["GET", "POST"])
@role_required("worker")
def edit_paket(paket_id):
    profil_obj = _get_profil()
    paket = Paket.query.filter_by(id=paket_id, worker_id=profil_obj.id).first_or_404()
    form = PaketForm(obj=paket)
    form.kategori_id.choices = [(k.id, k.nama) for k in Kategori.query.order_by(Kategori.nama.asc()).all()]

    if form.validate_on_submit():
        paket.kategori_id = form.kategori_id.data
        paket.judul = form.judul.data.strip()
        paket.deskripsi = form.deskripsi.data.strip()
        paket.tarif_per_jam = form.tarif_per_jam.data
        paket.tarif_per_hari = form.tarif_per_hari.data
        paket.aktif = form.aktif.data
        db.session.commit()
        flash("Paket diperbarui.", "success")
        return redirect(url_for("worker.paket_list"))

    return render_template("worker/paket_edit.html", profil=profil_obj, paket=paket, form=form)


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
    form = AddOnForm()
    if form.validate_on_submit():
        db.session.add(AddOn(paket_id=paket.id, nama=form.nama.data.strip(), harga=form.harga.data))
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
    koordinasi_form = KoordinasiForm(obj=order)
    progres_form = ProgresForm()

    if request.method == "POST" and request.form.get("aksi") == "koordinasi":
        if koordinasi_form.validate_on_submit():
            order.ringkasan_kebutuhan = koordinasi_form.ringkasan_kebutuhan.data.strip()
            order.link_meeting = (koordinasi_form.link_meeting.data or "").strip()
            order.total_biaya = koordinasi_form.total_biaya.data
            order.status = "koordinasi"
            order.tarif_disetujui_pembeli = False
            order.tarif_disetujui_admin = False
            db.session.commit()
            flash("Hasil koordinasi disimpan. Menunggu persetujuan pembeli dan admin.", "success")
            return redirect(url_for("worker.order_detail", kode=order.kode))

    return render_template(
        "worker/order_detail.html",
        profil=profil_obj,
        order=order,
        koordinasi_form=koordinasi_form,
        progres_form=progres_form,
    )


@worker_bp.route("/order/<kode>/keputusan", methods=["POST"])
@role_required("worker")
def order_keputusan(kode):
    profil_obj = _get_profil()
    order = Order.query.filter_by(kode=kode.upper(), worker_id=profil_obj.id).first_or_404()
    keputusan = request.form.get("keputusan")
    if order.status != "pending":
        flash("Status pesanan sudah diproses.", "warning")
        return redirect(url_for("worker.order_detail", kode=order.kode))

    if keputusan == "terima":
        order.status = "diterima"
        flash("Pesanan diterima. Silakan koordinasi jadwal dan kebutuhan dengan pembeli.", "success")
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
    form = ProgresForm()
    if form.validate_on_submit():
        foto_path = save_upload(form.foto.data, "progres") if form.foto.data else ""
        db.session.add(
            UpdateProgres(order_id=order.id, catatan=form.catatan.data.strip(), foto=foto_path)
        )
        db.session.commit()
        flash("Update progres dikirim ke pembeli.", "success")
    else:
        flash("Catatan progres minimal 5 karakter.", "danger")
    return redirect(url_for("worker.order_detail", kode=order.kode))

