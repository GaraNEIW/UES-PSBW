import os
import secrets
from flask import current_app
from werkzeug.utils import secure_filename


def allowed_file(filename):
    if "." not in filename:
        return False
    ext = filename.rsplit(".", 1)[1].lower()
    return ext in current_app.config["ALLOWED_EXTENSIONS"]


def save_upload(file_storage, subfolder):
    if not file_storage or not file_storage.filename:
        return ""
    if not allowed_file(file_storage.filename):
        return ""
    clean_name = secure_filename(file_storage.filename)
    token = secrets.token_hex(6)
    final_name = f"{token}_{clean_name}"
    target_dir = os.path.join(current_app.config["UPLOAD_FOLDER"], subfolder)
    os.makedirs(target_dir, exist_ok=True)
    file_storage.save(os.path.join(target_dir, final_name))
    return f"uploads/{subfolder}/{final_name}"


def generate_order_code():
    return "OFA-" + secrets.token_hex(3).upper()


def format_rupiah(angka):
    try:
        nilai = int(angka or 0)
    except (TypeError, ValueError):
        nilai = 0
    return "Rp " + f"{nilai:,}".replace(",", ".")

