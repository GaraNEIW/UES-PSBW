from flask import Blueprint, jsonify, request
from flask_jwt_extended import create_access_token, jwt_required
from app.extensions import csrf
from app.models import User, ProfilWorker, Paket

api_bp = Blueprint("api", __name__, url_prefix="/api")
csrf.exempt(api_bp)


@api_bp.route("/login", methods=["POST"])
def api_login():
    data = request.get_json(silent=True) or {}
    ident = (data.get("username") or data.get("email") or "").strip()
    password = data.get("password") or ""
    user = User.query.filter((User.username == ident) | (User.email == ident)).first()
    if not user or not user.check_password(password):
        return jsonify({"error": "Kredensial tidak valid"}), 401
    token = create_access_token(identity=str(user.id), additional_claims={"role": user.role})
    return jsonify({"access_token": token, "role": user.role, "username": user.username})


@api_bp.route("/worker", methods=["GET"])
@jwt_required()
def api_worker_list():
    workers = ProfilWorker.query.join(User).filter(User.aktif.is_(True)).all()
    hasil = []
    for w in workers:
        hasil.append(
            {
                "id": w.id,
                "username": w.user.username,
                "nama": w.user.nama,
                "kota": w.kota,
                "status_ketersediaan": w.status_ketersediaan,
                "terverifikasi": w.terverifikasi,
            }
        )
    return jsonify({"workers": hasil})


@api_bp.route("/worker/<int:worker_id>/paket", methods=["GET"])
@jwt_required()
def api_worker_paket(worker_id):
    profil = ProfilWorker.query.get_or_404(worker_id)
    paket_items = profil.paket_list.filter_by(aktif=True, disetujui=True).all()
    hasil = []
    for p in paket_items:
        hasil.append(
            {
                "id": p.id,
                "judul": p.judul,
                "kategori": p.kategori.nama,
                "tarif_per_jam": p.tarif_per_jam,
                "tarif_per_hari": p.tarif_per_hari,
                "addons": [{"id": a.id, "nama": a.nama, "harga": a.harga} for a in p.addon_list],
            }
        )
    return jsonify({"worker": profil.user.nama, "paket": hasil})


@api_bp.route("/ketersediaan", methods=["GET"])
def api_ketersediaan():
    workers = ProfilWorker.query.join(User).filter(User.aktif.is_(True)).all()
    return jsonify(
        {
            w.user.username: {
                "status": w.status_ketersediaan,
                "terverifikasi": w.terverifikasi,
            }
            for w in workers
        }
    )


@api_bp.route("/cari", methods=["GET"])
def api_cari():
    q = (request.args.get("q") or "").strip().lower()
    kategori_id = request.args.get("kategori", type=int)
    urut = request.args.get("urut") or "terbaru"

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

    paket_list = query.all()
    return jsonify(
        {
            "hasil": [
                {
                    "id": p.id,
                    "judul": p.judul,
                    "deskripsi": p.deskripsi,
                    "kategori": p.kategori.nama,
                    "tarif_per_jam": p.tarif_per_jam,
                    "tarif_per_hari": p.tarif_per_hari,
                    "worker_nama": p.worker.user.nama,
                    "worker_username": p.worker.user.username,
                    "worker_kota": p.worker.kota,
                    "worker_terverifikasi": p.worker.terverifikasi,
                    "worker_status": p.worker.status_ketersediaan,
                    "worker_inisial": p.worker.inisial,
                }
                for p in paket_list
            ]
        }
    )

