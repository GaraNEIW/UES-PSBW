import os
from flask import Flask, render_template, send_from_directory
from sqlalchemy.exc import IntegrityError
from config import Config
from app.helpers import db, migrate, login_manager, csrf, jwt, format_rupiah
from app.models import User


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    for folder in (app.instance_path, app.config["UPLOAD_FOLDER"]):
        try:
            os.makedirs(folder, exist_ok=True)
        except OSError:
            pass

    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    csrf.init_app(app)
    jwt.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    app.jinja_env.filters["rupiah"] = format_rupiah

    from app.routes.public import public_bp
    from app.routes.auth import auth_bp
    from app.routes.worker import worker_bp
    from app.routes.admin import admin_bp
    from app.routes.api import api_bp

    app.register_blueprint(public_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(worker_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(api_bp)

    @app.route("/static/uploads/<path:filename>")
    def uploaded_file(filename):
        return send_from_directory(app.config["UPLOAD_FOLDER"], filename)

    @app.errorhandler(404)
    def not_found(e):
        return (
            render_template(
                "errors/error.html",
                code=404,
                title="Halaman Tidak Ditemukan",
                message="Alamat yang Anda buka tidak tersedia.",
            ),
            404,
        )

    @app.errorhandler(403)
    def forbidden(e):
        return (
            render_template(
                "errors/error.html",
                code=403,
                title="Akses Dibatasi",
                message="Peran akun Anda tidak memiliki izin untuk membuka halaman ini.",
            ),
            403,
        )

    with app.app_context():
        db.create_all()
        from app.seed import seed_database

        try:
            seed_database()
        except IntegrityError:
            # Another serverless worker may have seeded concurrently on cold start.
            db.session.rollback()

    return app
