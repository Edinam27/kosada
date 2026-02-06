import os


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY") or os.urandom(24)
    DEBUG = False
    TESTING = False
    UPLOAD_FOLDER = "static/uploads"
    ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif"}

    # Database config (to be implemented with a real database)
    DATABASE_URI = os.environ.get("DATABASE_URI") or "sqlite:///nora_car_parts.db"

    # Payment gateway configs
    # For Mobile Money integration (example placeholder)
    MOMO_API_KEY = os.environ.get("MOMO_API_KEY")
    MOMO_SECRET_KEY = os.environ.get("MOMO_SECRET_KEY")
    MOMO_CALLBACK_URL = os.environ.get("MOMO_CALLBACK_URL")

    # For Visa/Card payments (example placeholder)
    CARD_PAYMENT_API_KEY = os.environ.get("CARD_PAYMENT_API_KEY")
    CARD_PAYMENT_SECRET = os.environ.get("CARD_PAYMENT_SECRET")
    CARD_PAYMENT_CALLBACK_URL = os.environ.get("CARD_PAYMENT_CALLBACK_URL")


class DevelopmentConfig(Config):
    DEBUG = True


class TestingConfig(Config):
    TESTING = True
    DEBUG = True


class ProductionConfig(Config):
    DEBUG = False


# Configuration dictionary
config = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig,
    "default": DevelopmentConfig,
}
