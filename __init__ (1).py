from flask import Flask, jsonify

from app.extensions import db, migrate, cors
from app.config import config_by_name


def create_app(env: str = "development") -> Flask:
    app = Flask(__name__)
    app.config.from_object(config_by_name[env])

    # Extension'ları başlat
    db.init_app(app)
    migrate.init_app(app, db)
    cors.init_app(app, resources={r"/api/*": {"origins": "*"}})

    # Modelleri import et ki Flask-Migrate şemayı görsün
    from app.models import team, match, prediction  # noqa: F401

    # Tabloları otomatik oluştur (idempotent — zaten varsa dokunmaz). Bu sayede
    # Render gibi platformlarda manuel "flask db upgrade" çalıştırmak için shell'e
    # ihtiyaç kalmıyor; ilk deploy'da tablolar kendiliğinden hazır olur.
    with app.app_context():
        db.create_all()

    # Blueprint'leri kaydet
    from app.api.teams import teams_bp
    from app.api.matches import matches_bp
    from app.api.predictions import predictions_bp

    app.register_blueprint(teams_bp, url_prefix="/api/teams")
    app.register_blueprint(matches_bp, url_prefix="/api/matches")
    app.register_blueprint(predictions_bp, url_prefix="/api/predictions")

    @app.get("/api/health")
    def health_check():
        return jsonify({"status": "ok", "service": "football-ai-backend"})

    return app
