import os
from dotenv import load_dotenv

load_dotenv()


class BaseConfig:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-degistir")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # İki yol desteklenir:
    # 1) DATABASE_URL tek parça bağlantı string'i (Neon/Render/Railway gibi bulut
    #    sağlayıcılarının verdiği standart format) — varsa öncelik bunda.
    # 2) Ayrı DB_USER/DB_PASSWORD/... değişkenleri (yerel geliştirme için pratik).
    _database_url = os.getenv("DATABASE_URL")

    if _database_url:
        # Bazı sağlayıcılar "postgres://" döndürür; SQLAlchemy 2.x bunu kabul etmiyor.
        if _database_url.startswith("postgres://"):
            _database_url = _database_url.replace("postgres://", "postgresql://", 1)
        SQLALCHEMY_DATABASE_URI = _database_url
    else:
        DB_USER = os.getenv("DB_USER", "postgres")
        DB_PASSWORD = os.getenv("DB_PASSWORD", "postgres")
        DB_HOST = os.getenv("DB_HOST", "localhost")
        DB_PORT = os.getenv("DB_PORT", "5432")
        DB_NAME = os.getenv("DB_NAME", "football_ai_db")
        SQLALCHEMY_DATABASE_URI = (
            f"postgresql+psycopg2://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
        )


class DevelopmentConfig(BaseConfig):
    DEBUG = True


class ProductionConfig(BaseConfig):
    DEBUG = False


config_by_name = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
}
