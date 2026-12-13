import os
import secrets
from functools import wraps
from flask import abort, current_app, flash, redirect, url_for
from flask_login import LoginManager, current_user
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_wtf.csrf import CSRFProtect
from flask_jwt_extended import JWTManager
from werkzeug.utils import secure_filename

db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()
csrf = CSRFProtect()
jwt = JWTManager()

login_manager.login_view = "auth.login"
login_manager.login_message = "Silakan masuk terlebih dahulu untuk mengakses halaman ini."
login_manager.login_message_category = "warning"


def role_required(*roles):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            if not current_user.is_authenticated:
                flash("Silakan masuk terlebih dahulu.", "warning")
                return redirect(url_for("auth.login"))
            if current_user.role not in roles:
                abort(403)
            return fn(*args, **kwargs)

        return wrapper

    return decorator


def save_upload(file_storage, subfolder):
    if not file_storage or not file_storage.filename or "." not in file_storage.filename:
        return ""
    ext = file_storage.filename.rsplit(".", 1)[1].lower()
    if ext not in current_app.config["ALLOWED_EXTENSIONS"]:
        return ""
    final_name = f"{secrets.token_hex(6)}_{secure_filename(file_storage.filename)}"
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

